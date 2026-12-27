"""Ground adapter observations in the exact snapshot before allocating public E-IDs."""
from dataclasses import dataclass
from math import isclose, isfinite
import re
from typing import Protocol
from uuid import UUID

from phisinglenai.evidence.locators import locator
from phisinglenai.inference.registry import (
    InferenceInput, LabelScore, Prediction, bounded_call, probability,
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


def verify(provider: EvidenceProvider | None, item: InferenceInput, result: Prediction,
           html: str | None, deadline: float) -> tuple[list[dict], list[dict], list[str]]:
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
        return list(verified.values()), labels, sorted(reasons)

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
