"""Offline-only VN-SCOPE-3 ranking comparison for locally computed embeddings.

This quarantined fixture is for in-house evaluation. Never forward its notes or
questions to Google or any other external service. No publication or live calls.
"""
from datetime import datetime
import json
import math
from pathlib import Path
import runpy


FIXTURE = Path(__file__).resolve().parents[1] / "vn_scope3"
_search = runpy.run_path(str(FIXTURE / "search.py"))
Search = _search["Search"]
rag = _search["rag"]
RELEASE = "VN-20261226"
AT = rag["AS_OF"].replace(hour=20)
QUERIES_SHA256 = "189fda4b6d2e56225d297fb366d53c7ec4063ebff7720d877a369a66f2527de1"
DIMENSIONS = 768
THRESHOLD = 0.55  # Fixed before collecting embeddings. No calibration on these cases.


def _eligible(search, text, bindings, *, public=True, at=AT, release=RELEASE):
    """Mirror Search.rank metadata gates without imposing lexical overlap."""
    if (not search.enabled or public is not True or release != "VN-20261226"
            or not isinstance(at, datetime) or at.utcoffset() is None
            or not rag["AS_OF"] <= at < rag["END"]
            or not isinstance(text, str) or len(text) > 500
            or not isinstance(bindings, (tuple, list, set, frozenset))
            or not all(type(v) is str for v in bindings) or not _search["terms"](text)):
        return []
    return [
        key for key in search.words
        if search.cards.get(key) == search._originals[key]
        and search.cards[key]["source"] not in search.blocked
        and set(search.cards[key].get("requires", ())) <= set(bindings)
        and ("fetched_at" not in search.cards[key]
             or datetime.fromisoformat(search.cards[key]["fetched_at"]) <= at)
    ]


def _fixture():
    search = Search(fixture=True)  # Verifies source, guide and supplement pins.
    raw = (FIXTURE / "queries.json").read_text(encoding="utf8")
    if rag["digest"](raw) != QUERIES_SHA256:
        raise ValueError("query fixture drift")
    questions = json.loads(raw)
    pools = [_eligible(search, q["query"], q.get("bindings", ()), at=AT, release=RELEASE)
             for q in questions]
    if (len(search.cards) != 23 or len(questions) != 50
            or sum(bool(q["targets"]) for q in questions) != 34
            or set().union(*pools) != search.cards.keys()
            or any(not set(q["targets"]) <= set(pool)
                   for q, pool in zip(questions, pools, strict=True))):
        raise ValueError("invalid VN-SCOPE-3 fixture")
    return search, questions, pools


def requests() -> list[str]:
    """Local encoder inputs in pinned file order. Never transmit these texts."""
    search, questions, _ = _fixture()
    documents = [f"title: none | text: {c['context_note']}" for c in search.cards.values()]
    return documents + [f"task: search result | query: {q['query']}" for q in questions]


def _unit(vector):
    if (not isinstance(vector, list) or len(vector) != DIMENSIONS
            or not all(type(x) in (int, float) and math.isfinite(x) for x in vector)):
        raise ValueError("invalid embedding")
    norm = math.hypot(*vector)
    if not norm or not math.isfinite(norm):
        raise ValueError("invalid embedding norm")
    return [x / norm for x in vector]


def _metrics(questions, rankings):
    """Macro recall and MRR on positives. Precision includes all returned negatives."""
    positives = hits = correct = returned = false_hits = 0
    recall = reciprocal = 0.0
    for case, ids in zip(questions, rankings, strict=True):
        expected = set(case["targets"])
        returned += bool(ids)
        if not expected:
            false_hits += bool(ids)
            continue
        positives += 1
        correct += bool(ids) and ids[0] in expected
        hits += bool(expected.intersection(ids))
        recall += len(expected.intersection(ids)) / len(expected)
        reciprocal += next((1 / i for i, key in enumerate(ids, 1) if key in expected), 0)
    return dict(hit5=[hits, positives], recall5=round(recall / positives, 4),
                mrr5=round(reciprocal / positives, 4), top1=[correct, positives],
                precision1=[correct, returned], negative_hits=[false_hits, len(questions) - positives])


def evaluate(vectors: list[list[float]]) -> dict:
    """Compare strict BM25 with exact cosine, before and after a fixed cutoff."""
    search, questions, pools = _fixture()
    n = len(search.cards)
    if not isinstance(vectors, list) or len(vectors) != n + len(questions):
        raise ValueError("embedding count mismatch")
    docs = dict(zip(search.cards, map(_unit, vectors[:n]), strict=True))
    cases, filtered = [], []
    for i, (q, pool, vector) in enumerate(zip(questions, pools, vectors[n:], strict=True)):
        query = _unit(vector)
        scores = {key: min(1.0, max(-1.0, math.sumprod(query, docs[key]))) for key in pool}
        ids = sorted(scores, key=lambda key: (-scores[key], key))[:5]
        filtered.append([key for key in ids if scores[key] >= THRESHOLD])
        bm25 = search.rank(q["query"], bindings=q.get("bindings", ()), strict=True,
                           at=AT, release=RELEASE)
        cases.append(dict(index=i, bm25_ids=bm25, embedding_ids=ids,
                          rank1_score=scores[ids[0]] if ids else None))
    return dict(status="QUARANTINE", publishable=False, raw_verified=search.raw_verified,
                release=RELEASE, at=AT.isoformat(), dimensions=DIMENSIONS, threshold=THRESHOLD,
                documents=n, positives=34, negatives=16,
                bm25=_metrics(questions, (c["bm25_ids"] for c in cases)),
                embedding=_metrics(questions, (c["embedding_ids"] for c in cases)),
                embedding_thresholded=_metrics(questions, filtered), cases=cases)
