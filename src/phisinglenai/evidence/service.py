"""Ground adapter observations in the exact snapshot before allocating public E-IDs."""
from dataclasses import dataclass
from math import isclose, isfinite
import re
from typing import Protocol
from uuid import UUID

from phisinglenai.assessment.policy import RULE_FEATURES, rule_hits
from phisinglenai.evidence import audit
from phisinglenai.evidence.locators import locator
from phisinglenai.evidence.snapshot import RATIOS, URL_FIELDS, Snapshot
from phisinglenai.inference.bundle import Identity
from phisinglenai.inference.registry import (
    InferenceInput, LabelScore, Prediction, Registry, bounded_call, probability,
)

LABELS = tuple(f"T{i:02}" for i in range(1, 8))


@dataclass(frozen=True)
class Observation:
    snapshot_id: UUID
    feature: str
    value: float


class EvidenceProvider(Protocol):
    def observe(self, item: InferenceInput, prediction: Prediction) -> tuple[Observation, ...]:
        """Return up to five feature observations. The server derives all locators and excerpts."""
        ...


class EvidenceMismatch(ValueError):
    pass


def verify(provider: EvidenceProvider | Registry | None, item: InferenceInput, result: Prediction,
           html: str | None, deadline: float):
    if result.snapshot_id != item.snapshot_id or result.bundle != item.deployment.bundle:
        raise EvidenceMismatch()
    if isinstance(provider, Registry):
        try:
            return bounded_call(deadline, lambda: _explain(provider, item, result, html, deadline))
        except TimeoutError:
            return _missing(result, "XAI_TIMEOUT")

    def run():
        observations = provider.observe(item, result) if provider is not None else ()
        if not isinstance(observations, tuple) or len(observations) > 5:
            raise EvidenceMismatch()
        reasons = set()
        verified = {}
        seen = set()
        for obs in observations:
            if (not isinstance(obs, Observation) or obs.snapshot_id != item.snapshot_id
                    or obs.feature not in item.features or obs.feature in seen
                    or type(obs.value) not in (int, float) or not isfinite(obs.value)
                    or not isclose(obs.value, item.features[obs.feature], rel_tol=1e-9, abs_tol=1e-12)):
                raise EvidenceMismatch()
            seen.add(obs.feature)
            match = locator(obs.feature, item.url, html or "")
            if match is None:
                reasons.add("LOCATOR_UNAVAILABLE")
                continue
            location, value = match
            if not isclose(value, obs.value, rel_tol=1e-9, abs_tol=1e-12):
                raise EvidenceMismatch()
            verified[obs.feature] = {
                "id": f"E{len(verified) + 1:02}",
                "snapshot_id": str(item.snapshot_id),
                "source": "URL" if location == "url" or location.startswith("url.") else "HTML",
                "locator": location,
                "excerpt": f"{obs.feature} = {value:.12g}",
            }
        if not verified:
            reasons.add("NO_VERIFIED_EVIDENCE")
        labels = _labels(result.labels, verified, reasons)
        return list(verified.values()), labels, sorted(reasons), None

    return bounded_call(deadline, run)


def _labels(scores: tuple[LabelScore, ...], verified: dict, reasons: set[str]) -> list[dict]:
    if not isinstance(scores, tuple) or len(scores) > len(LABELS):
        raise EvidenceMismatch()
    candidates = {}
    for entry in scores:
        if (not isinstance(entry, LabelScore) or entry.label not in LABELS or entry.label in candidates
                or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", entry.model)
                or not probability(entry.score) or not probability(entry.threshold)
                or len(entry.features) != len(set(entry.features))):
            raise EvidenceMismatch()
        candidates[entry.label] = entry
    labels = []
    for code in LABELS:
        score = candidates.get(code)
        if not score or not score.features or not all(k in verified for k in score.features):
            reasons.add("LABEL_NO_EVIDENCE" if score else "LABEL_UNAVAILABLE")
            labels.append({"id": code, "model": "UNAVAILABLE", "state": "ABSTAIN",
                           "score": None, "threshold": None, "evidence_ids": []})
        else:
            labels.append({"id": code, "model": score.model, "score": score.score,
                           "threshold": score.threshold,
                           "state": "SUSPECTED" if score.score >= score.threshold else "BELOW_THRESHOLD",
                           "evidence_ids": [verified[k]["id"] for k in score.features]})
    return labels


def _missing(result, code):
    reasons = {code, "NO_VERIFIED_EVIDENCE"}
    labels = _labels(result.labels, {}, reasons)
    return [], labels, sorted(reasons), {"xai_unavailable": code}


def _explain(registry, item, result, html, deadline):
    # Same manifest as scoring, never the latest deployment in another request.
    from .explain import decompose

    loaded = registry.resolve(Identity.pinned(item.deployment))
    full = item.deployment.mode == "B3"
    try:
        values = decompose(loaded, item, deadline)
        top = values.ranked()
    except TimeoutError:
        raise
    except Exception:
        # SHAP library failures must not manufacture terms or change a valid score.
        return _missing(result, "XAI_UNAVAILABLE")
    if not isclose(result.score, values.score, rel_tol=0, abs_tol=1e-8):
        raise EvidenceMismatch()

    snapshot = Snapshot(item.url, html if full else None)
    verified, terms, reasons = {}, [], set()

    def ground(feature):
        if feature in verified:
            return verified[feature]["id"], None
        if feature == audit.LEXICAL and not full:
            return None, "HASHED_GROUP"
        if feature not in item.features:
            raise EvidenceMismatch()
        observed = snapshot.locate(feature)
        if observed is None:
            if feature not in RATIOS:
                return None, "LOCATOR_UNAVAILABLE"
            if item.features[feature] != 0:
                raise EvidenceMismatch()
            return None, "NO_DENOMINATOR"
        if not isclose(observed.value, item.features[feature], rel_tol=1e-9, abs_tol=1e-12):
            raise EvidenceMismatch()
        ref = f"E{len(verified) + 1:02}"
        verified[feature] = {
            "id": ref, "snapshot_id": str(item.snapshot_id),
            "source": "URL" if feature in URL_FIELDS else "HTML",
            "locator": observed.locator, "excerpt": observed.excerpt(feature),
        }
        return ref, None

    for i in top:
        feature = values.names[i]
        ref, reason = ground(feature)
        if reason:
            reasons.add(reason)
        terms.append(dict(feature=feature, contribution=float(values.terms[i]),
                          evidence_id=ref, reason=reason))

    # B0 observations reuse matching E-IDs but never take a place in the model ranking.
    hits = rule_hits(item.features)
    for feature, code in RULE_FEATURES.items():
        if code in hits and not ground(feature)[0]:
            raise EvidenceMismatch()

    evidence = list(verified.values())
    if not evidence:
        reasons.add("NO_VERIFIED_EVIDENCE")
    summary, components = values.audit(top)
    cal = loaded.manifest.calibration
    record = dict(
        xai=dict(**summary, version=audit.VERSION, snapshot_id=str(item.snapshot_id), class_index=1,
                 method="B3_TREE_SHAP" if full else "B1_REFERENCE",
                 output_space="CATBOOST_RAW" if full else "LOGISTIC_MARGIN"),
        attribution=terms, components=components, intercept=cal.intercept,
        slope=cal.slope if full else None,
    )
    try:
        audit.validate(record, mode=item.deployment.mode, snapshot_id=item.snapshot_id,
                       score=result.score, evidence=evidence, hits=hits)
    except audit.AdditivityError:
        reasons.add("ADDITIVITY_FAILED")
        record = {"xai_unavailable": "ADDITIVITY_FAILED"}
    labels = _labels(result.labels, verified, reasons)
    return evidence, labels, sorted(reasons), record
