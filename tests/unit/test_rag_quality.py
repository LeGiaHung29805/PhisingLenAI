"""RAG 001: frozen passages, retrieval metrics, scope and fail-closed cases."""

import json

import pytest

from eval.agents.rag_quality import grade, intent, search
from eval.agents.rag_quality.__main__ import SUITES, run
from eval.agents.v1_quality import contract


@pytest.fixture(scope="module")
def docs():
    return search.corpus()


def test_frozen_evidence_and_disjoint_questions(docs):
    assert len(docs) == 24
    assert len({v.source for v in docs.values()}) == 15
    assert len({v.text for v in docs.values()}) == 24
    seen = set()
    for name, (filename, pin) in SUITES.items():
        questions = search.read_table(filename, pin, "id")
        labels = grade.labels(questions, docs, name)
        assert set(questions) == set(labels)
        assert set(q["topic"] for q in questions.values()) == set(search.TOPICS)
        for row in questions.values():
            assert set(row) == {"utterance", "product", "topic"}
            assert row["utterance"] not in seen
            seen.add(row["utterance"])
    assert len(seen) == 156


def test_changed_extraction_is_detected(monkeypatch):
    original = search._read

    def drift(*args):
        return ["altered"] * len(original(*args))

    monkeypatch.setattr(search, "_read", drift)
    with pytest.raises(ValueError, match="Changed source span"):
        search.corpus()


def test_pinned_questions_reject_edits(tmp_path, monkeypatch):
    monkeypatch.setattr(search, "HERE", tmp_path)
    (tmp_path / "queries.tsv").write_text("different edition", encoding="utf8")
    with pytest.raises(ValueError, match="Changed edition"):
        search.questions()


def test_recall_differs_from_hit_and_negative_counts_against_precision(docs):
    q = {k: {"topic": "JOB", "product": "-"} for k in ("a", "b", "c")}
    gold = {"a": {"J01", "J02"}, "b": {"J03"}, "c": set()}
    pred = {"a": ["J04", "J01"], "b": ["J03"], "c": ["J04"]}
    result = grade.score(q, docs, pred, gold)
    total = result["all"]
    assert total["hit@5"] == 1
    assert total["recall@5"] == total["mrr@5"] == .75
    assert total["all@5"] == .5
    assert total["p@1"] == 1 / 3
    assert total["false_match_rate"] == 1
    assert result["multiple"]["recall@5"] == .5
    assert result["by_topic"]["INVEST"]["mrr@5"] is None
    assert not result["gates"]["negative"]
    assert total["ndcg@5"] == pytest.approx(.6934264)


def test_no_results_cannot_pass_and_wrong_scope_is_blocking(docs):
    q = {"a": {"topic": "INVEST", "product": "-"}}
    empty = grade.score(q, docs, {"a": []}, {"a": {"I01"}})
    assert empty["all"]["recall@5"] == 0 and empty["all"]["p@1"] is None
    assert not empty["gates"]["p@1"] and not empty["gates"]["negative"]
    invalid = grade.score(q, docs, {"a": ["I01", "I06"]}, {"a": {"I01"}})
    assert invalid["all"]["scope_violations"] == ["a"]
    assert not invalid["gates"]["scope"]


@pytest.mark.parametrize("bad", [
    {}, {"a": [], "b": []}, {"a": "J01"}, {"a": ["J01", "J01"]}, {"a": ["UNKNOWN"]},
    {"a": ["J01", "J02", "J03", "J04", "J05", "J06"]}, {"a": [{}]},
])
def test_reject_unscorable_submissions(docs, bad):
    with pytest.raises(ValueError):
        grade.score({"a": {"topic": "JOB", "product": "-"}}, docs, bad, {"a": {"J01"}})


@pytest.mark.parametrize("arm", (*search.ARMS, "intent"))
def test_revocation_between_lookup_and_render(docs, arm):
    idx = intent.IntentRanking(docs) if arm == "intent" else search.Ranking(docs, arm)
    query = search.questions()["Q30"]
    ticket = idx.select(**query)
    assert "I06" in ticket[1]
    assert not idx.resolve(ticket, "JOB", "-")
    assert not idx.resolve(ticket, "INVEST", "-")
    idx.revoke("vcbf")
    assert not idx.resolve(ticket, "INVEST", "VCBF")
    assert "I06" not in idx.predict(query)
    assert "I06" not in idx.eligible("INVEST", "VCBF")
    with pytest.raises(ValueError):
        idx.revoke("unknown")


def test_payment_phase_never_assumes_mixed_or_quoted_text():
    assert search.payment_phase("Em chưa trả tiền.") == "before"
    assert search.payment_phase("Em đã chuyển rồi.") == "after"
    assert search.payment_phase("Em đã chuyển lần đầu, chưa trả phí hỗ trợ.") is None
    assert search.payment_phase("Họ bảo “đã chuyển”") is None


def test_ev04_diagnostic_matches_locked_reference():
    report = contract.read(contract.HERE / "baseline/result.json")
    slices = grade.diagnose(report, contract.read(contract.HERE / "anchors.json"))
    all_cases = slices["ALL"]
    assert all_cases["joint"] == 351 and all_cases["ceiling"] == 240
    assert all_cases["direct"] == 178
    assert all_cases["required"] - all_cases["linked"] == 335
    assert all_cases["missing_BEFORE_EDIT"] == 261
    assert all_cases["missing_EDIT_OR_DROP"] == 74
    assert all_cases["missing_PASS"] == 0


def test_clarifications_and_indirect_steps_have_different_denominators():
    report = contract.read(contract.HERE / "baseline/result.json")
    slices = grade.diagnose(report, contract.read(contract.HERE / "anchors.json"))
    modes = slices["ALL"]["failed_by_mode"]
    assert modes["CLARIFY"] == {
        "cases": 101, "required": 280, "missing": 280, "invalid": 0,
        "before_edit": 82, "followup": 101,
    }
    assert modes["ANSWER"]["cases"] == 28
    assert modes["ANSWER"]["missing"] == 55 and modes["ANSWER"]["invalid"] == 51
    groups = slices["ALL"]["indirect_groups"]
    assert groups["FEE_DEDUCT.limit + FEE_DEDUCT.terms"] == {"cases": 60, "joint": 36}
    assert groups["FEE_SENT.records"]["joint"] == 57
    for row in slices.values():
        assert sum(g["cases"] for g in row["indirect_groups"].values()) == row["n"] - row["ceiling"]
        assert sum(g["joint"] for g in row["indirect_groups"].values()) == row["joint"] - row["direct"]
        assert sum(g["cases"] for g in row["failed_by_mode"].values()) == row["n"] - row["joint"]


def test_external_submission_matches_internal_grading_without_retrieving(tmp_path, monkeypatch):
    report = run(suite="audit")
    path = tmp_path / "ranking.json"
    path.write_text(json.dumps(report["predictions"]["intent"]), encoding="utf8")
    monkeypatch.setattr(search.Ranking, "predict", lambda *args: pytest.fail("ran inference"))
    external = run(path, suite="audit")
    assert report["ranking"]["intent"] == external["ranking"]["submitted"]
    assert external["llm_calls"] is None and external["release_authorized"] is False
    path.write_text('{"same": [], "same": []}', encoding="utf8")
    with pytest.raises(ValueError, match="Duplicate"):
        run(path, suite="audit")
