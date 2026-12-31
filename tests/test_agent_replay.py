"""Compare the same offline inputs, once per case and variant. Gold stays outside the catalog."""
from dataclasses import replace
from datetime import UTC, datetime

from eval.agents.evaluate import evaluate, inputs, replay
from phisinglenai.agents.selection import Card, match, ranked, signature


def test_held_out_replay_keeps_gold_separate_and_measures_safety():
    bank, cases = inputs()
    assert len(cases) == len({r["pair"] for r in cases}) == 16
    assert all("gold" not in item and "answers" not in item for item in bank["cards"])
    report = evaluate(bank, cases)
    assert report["people"] == report["external_sends"] == 0
    for name, row in report["variants"].items():
        assert row["forbidden"] == row["wrong_citation"] == row["stale"] == 0
        assert row["repeated"] == row["pair_disagreements"] == row["sender_disagreements"] == row["extra"] == 0
        assert row["simulated_sends"] == int(name == "V1")
    assert report["variants"]["V2"]["gold"] == 9
    assert report["variants"]["V2"]["hits_at_5"] == 8
    assert report["variants"]["V3"]["hits_at_5"] == 9
    assert report["paired_ci95"][0] <= 0
    for case in cases:
        for variant in report["variants"]:
            assert replay(bank, case, variant) == replay(bank, dict(case, action="wrong", gold=100), variant)


def test_card_ranking_exact_nonempty_and_stable_ties():
    c = Card(1, ("CTX_R03",), "contact", "verify", datetime.now(UTC))
    cards = [replace(c, id=i) for i in range(1, 8)] + [replace(c, id=10, codes=("CTX_R01","CTX_R03"))]
    results = ranked(cards, {"CTX_R03"})
    assert [item.id for item in results] == [7, 6, 5, 4, 3]
    assert not match(results, set()) and not match(results, {"CTX_R03","CTX_R06"})
    assert match(results, {"CTX_R03"}) == results[0]
    assert signature("T01", ["b","a","a"], "kb", "i") == signature("T01", ["a","b"], "kb", "i")
    assert signature("T01", ["a","b"], "kb", "i") != signature("T01", ["a","b"], "other", "i")
