"""Offline vectors only. Never send the fixture or its answers to a provider."""
import json

import pytest

from eval.agents.gemini_pilot import retrieval as bench


def axis(i, scale=1.0):
    v = [0.0] * 768
    v[i] = scale
    return v


def test_requests_exact_order_and_no_gold_or_source_metadata():
    cards = bench.Search(fixture=True).cards
    questions = json.loads((bench.FIXTURE / "queries.json").read_text(encoding="utf8"))
    payload = bench.requests()
    assert len(payload) == 73
    assert payload[:23] == [f"title: none | text: {c['context_note']}" for c in cards.values()]
    assert payload[23:] == [f"task: search result | query: {q['query']}" for q in questions]


def test_cosine_and_pinned_bm25_have_separate_denominators():
    vectors = [axis(i, 3) for i in range(23)] + [axis(22, 7)] * 50
    result = bench.evaluate(vectors)
    assert result["status"] == "QUARANTINE"
    assert not result["publishable"] and not result["raw_verified"]
    assert result["bm25"] == dict(hit5=[33, 34], mrr5=.9706, recall5=.9706,
                                  top1=[33, 34], precision1=[33, 33], negative_hits=[0, 16])
    assert result["threshold"] == .55
    assert result["embedding"]["negative_hits"] == [16, 16]
    assert result["embedding_thresholded"] == dict(
        hit5=[1, 34], mrr5=.0294, recall5=.0294, top1=[1, 34],
        precision1=[1, 1], negative_hits=[0, 16])
    assert [c["index"] for c in result["cases"]] == list(range(50))
    for c in result["cases"]:
        assert set(c) == {"index", "embedding_ids", "bm25_ids", "rank1_score"}
        if c["index"] == 21:
            assert c["embedding_ids"][0] == "K25" and c["rank1_score"] == 1
        else:
            assert c["embedding_ids"] == ["K01", "K02", "K03", "K04", "K05"]
            assert c["rank1_score"] == 0
    assert json.loads(json.dumps(result, allow_nan=False)) == result


def test_multiple_targets_and_negative_returns():
    questions = [{"targets": ["a", "b"]}, {"targets": ["c"]}, {"targets": []}]
    assert bench._metrics(questions, [["x", "b"], [], ["x"]]) == dict(
        hit5=[1, 2], mrr5=.25, recall5=.25, top1=[0, 2],
        precision1=[0, 2], negative_hits=[1, 1])


def test_pool_checks_scope_before_similarity():
    search = bench.Search(fixture=True)
    card = search.cards["K25"]
    text, facts = card["context_note"], card["requires"]
    assert "K25" in bench._eligible(search, text, facts)
    assert "K25" not in bench._eligible(search, text, facts[:-1])
    assert "K25" not in bench._eligible(search, text, facts, at=bench.AT.replace(hour=15))
    for opts in (dict(public=False), dict(release="other"), dict(at=bench.rag["END"])):
        assert not bench._eligible(search, text, facts, **opts)
    search.cards["K01"]["context_note"] = "modified"
    assert "K01" not in bench._eligible(search, text, facts)
    search.revoke(card["source"])
    assert "K25" not in bench._eligible(search, text, facts)
    assert not bench._eligible(bench.Search(), text, facts)


@pytest.mark.parametrize("bad", [[], [0.0] * 768, axis(1, float("nan")), axis(1, float("inf")),
                                 axis(1, True), axis(1, "unknown")])
def test_invalid_provider_vector(bad):
    with pytest.raises(ValueError, match="embedding"):
        bench.evaluate([axis(0)] * 72 + [bad])


def test_invalid_provider_count_and_query_pin(monkeypatch):
    with pytest.raises(ValueError, match="count"):
        bench.evaluate([axis(0)] * 72)
    monkeypatch.setattr(bench, "QUERIES_SHA256", "incorrect")
    with pytest.raises(ValueError, match="drift"):
        bench.requests()
