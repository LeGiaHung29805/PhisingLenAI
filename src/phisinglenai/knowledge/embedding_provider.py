"""Offline embedding-provider boundary for approved synthetic profile retrieval.

An operator selects a complete snapshot out of band. No provider SDK, key,
endpoint, conversational input or network request belongs on this path.
"""

import copy
import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass

CORPUS_PIN = "814cd35facaddba15d46ddd588e32e28e4e09e5977b2ebccd10ca35f9110b0c4"
VERSION = "PROFILE-COSINE-1"
GEMINI_PIN = "0e03baf861bb99ca7da12997b2e56cad71e4bc2e5df7467f4bb423afef8afbf0"


def digest(data):
    wire = json.dumps(
        data, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")
    )
    return hashlib.sha256(wire.encode()).hexdigest()


@dataclass(frozen=True)
class Space:
    provider: str
    model: str
    revision: str
    template: str
    dimensions: int

    def __post_init__(self):
        for label in (self.provider, self.model, self.revision, self.template):
            if not isinstance(label, str) or not re.fullmatch(
                r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}", label
            ):
                raise ValueError("invalid provider identifier")
        if type(self.dimensions) is not int or not 2 <= self.dimensions <= 8192:
            raise ValueError("invalid provider dimensions")


def corpus(directory):
    """Original texts by ID. Formatting for a new provider stays in its build adapter."""

    def read(name):
        return json.loads((directory / name).read_text(encoding="utf-8-sig"))

    cards, queries = read("cards.json"), read("queries.json")
    docs = {c["code"]: c["text"] for c in cards["cards"]}
    docs.update({c["topic"]: c["text"] for c in queries["controls"]})
    prompts = {q["id"]: q["text"] for q in queries["profiles"]}
    if len(docs) != 21 or len(prompts) != 36 or set(docs) & set(prompts):
        raise ValueError("invalid corpus")
    return {"documents": docs, "queries": prompts}


def normal(vector, size):
    if (
        not isinstance(vector, (list, tuple))
        or len(vector) != size
        or any(type(x) not in (float, int) or not -1e30 <= x <= 1e30 for x in vector)
    ):
        raise ValueError("invalid vector")
    scale = math.hypot(*vector)
    if scale == 0:
        raise ValueError("empty vector")
    return tuple(x / scale for x in vector)


def compile_snapshot(space, catalog, encode):
    """Offline builder. encode gets the role and a separate copy of canonical inputs.

    Both batches must report the selected model identity, the exact input digest
    and every requested ID. Outputs never contain the original vectors.
    """
    if not isinstance(space, Space) or not callable(encode):
        raise TypeError("invalid builder")
    expected = digest(catalog)
    if expected != CORPUS_PIN:
        raise ValueError("catalog not approved")
    vectors = {}
    for role in ("documents", "queries"):
        inputs = catalog[role]
        identity, receipt, values = encode(role, inputs.copy())
        if (
            identity != space
            or receipt != digest([role, inputs])
            or not isinstance(values, dict)
            or values.keys() != inputs.keys()
        ):
            raise ValueError("provider or batch mismatch")
        vectors[role] = {k: normal(v, space.dimensions) for k, v in values.items()}
    scores = {
        q: {
            doc: round(math.sumprod(qv, dv), 8)
            for doc, dv in vectors["documents"].items()
        }
        for q, qv in vectors["queries"].items()
    }
    compiled = {
        "schema": VERSION,
        "space": asdict(space),
        "corpus": expected,
        "scores": scores,
    }
    validate(compiled, catalog, space, digest(compiled))
    return compiled


def validate(bundle, catalog, selected, pin):
    if (
        not isinstance(bundle, dict)
        or not isinstance(selected, Space)
        or set(bundle) != {"schema", "space", "corpus", "scores"}
        or bundle["schema"] != VERSION
        or bundle["space"] != asdict(selected)
        or bundle["corpus"] != CORPUS_PIN
        or digest(catalog) != CORPUS_PIN
        or digest(bundle) != pin
    ):
        raise ValueError("untrusted snapshot")
    scores = bundle["scores"]
    if (
        not isinstance(scores, dict)
        or scores.keys() != catalog["queries"].keys()
        or any(
            not isinstance(row, dict)
            or row.keys() != catalog["documents"].keys()
            or any(
                type(x) not in (float, int) or not -1 <= x <= 1 for x in row.values()
            )
            for row in scores.values()
        )
    ):
        raise ValueError("invalid scores")


def gemini(directory):
    """Translate the original, separately pinned Gemini artifact into the common schema."""
    text = (directory / "index.json").read_text(encoding="utf-8-sig")
    if hashlib.sha256(text.encode()).hexdigest() != GEMINI_PIN:
        raise ValueError("Gemini index drift")
    original = json.loads(text)
    selected = Space(
        "google",
        original["model"],
        "batch-20261227",
        "search-result-v1",
        original["dimensions"],
    )
    bundle = {
        "schema": VERSION,
        "space": asdict(selected),
        "corpus": CORPUS_PIN,
        "scores": original["scores"],
    }
    return selected, bundle


def mount(base, catalog, selected, bundle, *, pin):
    """Build a separate index. The caller installs it before starting a session."""
    validate(bundle, catalog, selected, pin)
    if (
        not base.enabled
        or base.epoch
        or base.revoked
        or base.topic.keys() != catalog["documents"].keys()
        or base.matrix.keys() != catalog["queries"].keys()
    ):
        raise ValueError("requires new catalog")
    instance = copy.deepcopy(base)
    instance.matrix = copy.deepcopy(bundle["scores"])
    # Scope result epochs by the selected artifact. A revoked hint stays unusable.
    instance.epoch = int(pin, 16) << 32
    return instance
