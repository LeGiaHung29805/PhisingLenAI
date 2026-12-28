"""Validate the sealed XAI record both before commit and on owner-scoped history reads."""
from math import exp, fsum, isclose, isfinite, log
import re
from typing import Annotated, Literal, TypedDict

from pydantic import ConfigDict, Field, TypeAdapter, with_config

from phisinglenai.assessment.policy import RULE_FEATURES
from phisinglenai.evidence.snapshot import RATIOS, URL_FIELDS
from phisinglenai.features.schema import A, NAMES

_Strict = with_config(ConfigDict(strict=True, extra="forbid", allow_inf_nan=False))
LEXICAL = "host_path_ngrams"
TOLERANCE = 0.001
VERSION = "snapshot-xai-v1"


@_Strict
class Term(TypedDict):
    feature: str
    contribution: float
    evidence_id: str | None
    reason: Literal["HASHED_GROUP", "NO_DENOMINATOR", "LOCATOR_UNAVAILABLE"] | None


@_Strict
class Summary(TypedDict):
    version: Literal["snapshot-xai-v1"]
    method: Literal["B1_REFERENCE", "B3_TREE_SHAP"]
    output_space: Literal["LOGISTIC_MARGIN", "CATBOOST_RAW"]
    class_index: Literal[1]
    snapshot_id: str
    base_value: float
    raw_output: float
    remainder: float


@_Strict
class Part(TypedDict):
    base_value: float
    raw_output: float
    remainder: float
    weight: float
    top: Annotated[list[float], Field(max_length=5)]


@_Strict
class Chart(TypedDict):
    xai: Summary
    attribution: Annotated[list[Term], Field(max_length=5)]
    components: dict[Literal["linear_svc", "extra_trees"], Part]
    intercept: float
    slope: float | None


@_Strict
class Missing(TypedDict):
    xai_unavailable: Literal["ADDITIVITY_FAILED", "XAI_TIMEOUT", "XAI_UNAVAILABLE"]


_RECORD = TypeAdapter(Chart | Missing)


class AdditivityError(ValueError):
    pass


def check_sum(summary, terms):
    total = fsum([summary["base_value"], *terms, summary["remainder"]])
    if abs(total - summary["raw_output"]) >= TOLERANCE:
        raise AdditivityError("Model contributions do not reconstruct output")


def sigmoid(x):
    t = exp(-abs(x))
    return 1 / (1 + t) if x >= 0 else t / (1 + t)


_MEASUREMENT = re.compile(r"([a-z0-9_]+) = (\d+(?:\.\d+)?(?:e[+-]?\d+)?)(?: \((\d+)/([1-9]\d*)\))?")
_LOCATION = re.compile(r"(?:[a-z*]+|h1)(?:\.[a-z]+|\+url\.[a-z]+|\[(?:href|src|rel|\d+(?::\d+)?)\])*")


def _references(evidence, snapshot_id, mode, hits):
    refs, rules = {}, {}
    for number, e in enumerate(evidence, 1):
        match = _MEASUREMENT.fullmatch(e["excerpt"])
        if (not match or not _LOCATION.fullmatch(e["locator"]) or e["id"] != f"E{number:02}"
                or e["snapshot_id"] != str(snapshot_id)):
            raise ValueError("Invalid snapshot reference")
        feature, value, num, den = match.groups()
        if (feature in refs or feature not in (NAMES if mode == "B3" else A)
                or not isfinite(float(value))
                or (feature in URL_FIELDS) != e["locator"].startswith("url")
                or (feature in RATIOS and not den)
                or e["source"] != ("URL" if feature in URL_FIELDS else "HTML")
                or (den and not isclose(float(value), int(num) / int(den), rel_tol=1e-10))):
            raise ValueError("Invalid measurement")
        refs[feature] = e["id"]
        rule = RULE_FEATURES.get(feature)
        if rule in hits:
            if not float(value) > 0:
                raise ValueError("Unconfirmed rule")
            rules[rule] = e["id"]
    return refs, rules


def validate(record, *, mode, snapshot_id, score, evidence, hits):
    """Return only public fields. Component coefficients stay inside the sealed DB record."""
    if record is None:  # Legacy M3–M5
        return {}
    data = _RECORD.validate_python(record)
    refs, rules = _references(evidence, snapshot_id, mode, hits)
    if "xai_unavailable" in data:
        if evidence and data["xai_unavailable"] != "ADDITIVITY_FAILED":
            raise ValueError("Unexpected references")
        return {**data, "rule_evidence": rules}
    if set(rules) != set(hits):
        raise ValueError("Missing rule evidence")
    summary, top, parts = data["xai"], data["attribution"], data["components"]
    full = mode == "B3"
    allowed = NAMES if full else A + (LEXICAL,)
    if (mode not in ("B1", "B3") or summary["snapshot_id"] != str(snapshot_id)
            or summary["method"] != ("B3_TREE_SHAP" if full else "B1_REFERENCE")
            or summary["output_space"] != ("CATBOOST_RAW" if full else "LOGISTIC_MARGIN")
            or set(parts) != (set() if full else {"linear_svc", "extra_trees"})
            or (data["slope"] is not None) != full or (full and data["slope"] <= 0)):
        raise ValueError("Wrong explanation identity")
    seen = set()
    linked = []
    for term in top:
        feature, ref = term["feature"], term["evidence_id"]
        if (feature not in allowed or feature in seen or term["contribution"] == 0
                or (ref is None) != (term["reason"] is not None)
                or (feature == LEXICAL) != (term["reason"] == "HASHED_GROUP")
                or (term["reason"] == "NO_DENOMINATOR" and feature not in RATIOS)):
            raise ValueError("Invalid attribution")
        seen.add(feature)
        if ref is not None:
            linked.append((ref, feature))
    remaining = {ref for ref, _ in linked} | set(rules.values())
    if (linked != [(ref, name) for name, ref in list(refs.items())[:len(linked)]]
            or remaining != set(refs.values())):
        raise ValueError("Unbound evidence")
    if top != sorted(top, key=lambda t: (-abs(t["contribution"]), allowed.index(t["feature"]))):
        raise ValueError("Unordered contributions")

    raw = summary["raw_output"]
    if full:
        p = min(max(sigmoid(raw), 1e-7), 1 - 1e-7)
        margin = data["slope"] * log(p / (1 - p)) + data["intercept"]
    else:
        margin = raw
        for part in parts.values():
            if len(part["top"]) != len(top):
                raise AdditivityError()
            check_sum(part, part["top"])
        for key in ("base_value", "raw_output", "remainder"):
            combined = fsum(part["weight"] * part[key] for part in parts.values())
            if key != "remainder":
                combined += data["intercept"]
            if abs(combined - summary[key]) >= TOLERANCE:
                raise AdditivityError()
        for i, term in enumerate(top):
            combined = fsum(part["weight"] * part["top"][i] for part in parts.values())
            if abs(combined - term["contribution"]) >= TOLERANCE:
                raise AdditivityError()
    check_sum(summary, [term["contribution"] for term in top])
    if not isclose(sigmoid(margin), score, rel_tol=0, abs_tol=1e-8):
        raise ValueError("Calibration does not reproduce P1")
    return {"xai": summary, "attribution": top, "rule_evidence": rules}
