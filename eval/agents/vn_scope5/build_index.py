"""One opt-in batch. Only reviewed synthetic document and query texts can leave."""

import argparse
import hashlib
import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOC = ROOT / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5"
MODEL = "gemini-embedding-2"
DIM = 768
ALLOWED = "87fc72bfe0f5faa4ef7d8e957ebd2bba39a8f15653da09eca34b8dedd1607d99"


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def packets():
    cards = load(DOC / "cards.json")["cards"]
    profiles = load(DOC / "queries.json")
    docs = [(c["code"], c["text"]) for c in cards]
    docs += [(c["topic"], c["text"]) for c in profiles["controls"]]
    queries = [(q["id"], q["text"]) for q in profiles["profiles"]]
    texts = ["title: none | text: " + text for _, text in docs]
    texts += ["task: search result | query: " + text for _, text in queries]
    return [k for k, _ in docs], [k for k, _ in queries], texts


def digest(value):
    b = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf8")
    return hashlib.sha256(b).hexdigest()


def unit(v):
    if (
        not isinstance(v, list)
        or len(v) != DIM
        or not all(type(x) in (int, float) and math.isfinite(x) for x in v)
    ):
        raise ValueError("invalid vector")
    norm = math.hypot(*v)
    if not 0 < norm < math.inf:
        raise ValueError("invalid length")
    return [x / norm for x in v]


def reduce_batch(meta, vectors):
    docs, queries, texts = packets()
    if (
        meta.get("valid") is not True
        or meta.get("status") != 200
        or len(vectors) != len(texts)
        or digest(packets()) != ALLOWED
    ):
        raise ValueError("incomplete or unpinned batch")
    items = list(map(unit, vectors))
    matrix = {}
    for q, vec in zip(queries, items[len(docs) :], strict=True):
        matrix[q] = {
            k: round(math.sumprod(vec, d), 8) for k, d in zip(docs, items[: len(docs)], strict=True)
        }
    return {
        "edition": "VN-SCOPE-5",
        "model": MODEL,
        "dimensions": DIM,
        "payload_sha256": ALLOWED,
        "normalized": "L2",
        "scores": matrix,
        "batch": {k: meta[k] for k in ("time", "latency_ms", "status", "received")},
    }


def run():
    if digest(packets()) != ALLOWED:
        raise ValueError("unreviewed outbound content")
    smoke = runpy.run_path(str(HERE.parent / "gemini_pilot/smoke.py"))
    if smoke["provider"]["EMBED"] != MODEL or smoke["data"]["DIM"] != DIM:
        raise ValueError("encoder drift")
    out = ROOT / "artifacts/runs/vn5-index.json"
    out.parent.mkdir(exist_ok=True, parents=True)
    if out.exists():
        raise FileExistsError("Choose a fresh worktree. The original must not be overwritten.")
    meta, vectors = smoke["embed"](smoke["provider"]["secret"](), packets()[2])
    print(json.dumps(meta))
    if not vectors:
        raise SystemExit("Batch failed. No automatic retry.")
    data = reduce_batch(meta, vectors)
    with out.open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live-synthetic", required=True, action="store_true")
    parser.parse_args()
    run()
