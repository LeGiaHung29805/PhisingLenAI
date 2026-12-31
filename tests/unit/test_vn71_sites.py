"""Protect SITE draft attribution, version order and post-confirmation boundaries."""

import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
scoped = runpy.run_path(str(HERE / "check_site_scope.py"))
review = scoped["REVIEW"]
check = scoped["CHECK"]
lab = scoped["LAB"]
intent = runpy.run_path(str(HERE / "site_scope.py"))
bank = lab["compile_bank"]()


@pytest.mark.parametrize(
    ("runner", "report"),
    [
        (check, "site-lab.json"),
        (review, "site-review.json"),
        (scoped, "site-scope.json"),
    ],
)
def test_reports_require_exact_stages_and_keep_human_review_open(runner, report):
    board = runner["run"]()
    assert board == json.loads((HERE / report).read_text(encoding="utf8"))
    assert board["provider_calls"] == board["automatic_writes"] == 0
    assert board["semantic_review"] == "NOT_RUN"
    assert board["template_id_and_nonempty_checks"] == 156
    assert board["edits"]["confirmed_mapping_checks"] == 12
    for row in board["tests"].values():
        m = row["metrics"]["ALL"]
        assert (m["n"], m["negative_trials"], m["specialized_expected"]) == (
            156,
            36,
            120,
        )
        assert m["tp"] + m["fn"] == 132
        assert m["exact_with_topic"] + len(row["mismatches"]) == 156
        assert m["exact_with_topic"] <= m["exact"]


def test_panels_do_not_overwrite_pre_review_misses():
    old = lab["read"](HERE / "site-lab.json")
    pre = lab["read"](HERE / "site-review.json")
    after = lab["read"](HERE / "site-scope.json")
    assert [
        old["tests"][name]["metrics"]["ALL"]["exact_with_topic"]
        for name in (
            "lexicon_known",
            "lexicon_inferred",
            "expanded_known",
            "expanded_inferred",
        )
    ] == [45, 30, 87, 56]
    previous = pre["fresh_48"]["review"]["metrics"]["ALL"]
    assert (previous["topic"], previous["exact"], previous["exact_with_topic"]) == (
        44,
        44,
        42,
    )
    assert after["development_48"]["scope"]["metrics"]["ALL"]["exact_with_topic"] == 48
    panel = after["post_lock_36"]
    assert [
        panel[name]["metrics"]["ALL"]["exact_with_topic"]
        for name in ("lexicon", "expanded", "review", "scope")
    ] == [12, 20, 22, 35]
    assert panel["scope"]["mismatches"] == [
        {
            "id": "P32",
            "expected_group": "INVEST",
            "predicted_group": "INVEST",
            "missing": ["Q35_DISPLAY"],
            "extra": [],
        }
    ]
    totals = panel["scope"]["metrics"]["ALL"]
    assert (
        totals["n"],
        totals["negative_trials"],
        totals["tp"],
        totals["negative_with_offer"],
    ) == (36, 18, 17, 0)


@pytest.mark.parametrize(
    "field",
    ["id", "propose", "relation_after_confirmation", "after_confirm", "group", "gates"],
)
def test_no_extra_labels(field):
    record = {"scene": "tin tuyển dụng", "text": "em ứng trước", field: "whatever"}
    with pytest.raises(ValueError, match="oracle"):
        check["predict"]([record], "scope")
    with pytest.raises(ValueError):
        intent["propose"](record, intent["prepare"]())


def test_only_related_confirmed_current_codes_can_compose():
    render = lab["render"]
    for topic, item in bank[0].items():
        combination = item["combination"]
        codes = combination["requires"]
        rel = combination["relation"]
        for bad in (None, "DIFFERENT_EVENT", "UNKNOWN"):
            assert not render(bank, topic, codes, relation=bad, **check["PERMIT"])
        approved = render(
            bank, topic, list(reversed(codes)), relation=rel, **check["PERMIT"]
        )
        assert approved == [(combination["template_id"], combination["reply"])]
        for flag in ("allowed", "current", "pending"):
            state = check["PERMIT"].copy()
            state[flag] = not state[flag]
            for partial in (codes, codes[:1], codes[1:]):
                assert not render(bank, topic, partial, relation=rel, **state)
        for bad in ([], ["UNKNOWN"], codes * 2, codes[:1] * 2):
            assert not render(bank, topic, bad, relation=rel, **check["PERMIT"])


def test_competing_active_offer_and_uncertainty_do_not_authorize_personalization():
    bundle = intent["prepare"]()
    scene = "Dịch vụ thu hồi tiền đã mất trên sàn đầu tư"

    def predict(text, context=scene):
        return intent["propose"]({"scene": context, "text": text}, bundle)

    assert predict("Tôi chủ động gọi họ trước.") == {
        "topic": "RECOVERY",
        "propose": ["Q41_SELF"],
    }
    for text in (
        "Tôi hỏi hộ người quen, họ tự liên hệ trước.",
        "Không nhớ ai tìm bên đó trước, mang máng họ chủ động gọi.",
        "Tôi quên mất có ai đòi phí trước không nữa.",
        "Phí cũ thôi, bên cũ bảo phải chuyển tiền trước đó.",
        "Họ có đòi ứng phí không?",
        "Ví dụ như họ đòi phí trước.",
    ):
        assert not predict(text)["propose"]
    assert predict("Tôi chủ động gọi họ trước.", scene + " và mời đầu tư mới.") == {
        "topic": None,
        "propose": [],
    }


def test_site_child_blocks_network_and_files_after_loading():
    for key in ("open", "socket.connect", "subprocess.Popen", "ctypes.dlopen"):
        with pytest.raises(PermissionError):
            lab["boundary"](key, ())


def test_vi_a_does_not_convert_unseen_codes_or_zero_denominators_to_success():
    module = runpy.run_path(str(HERE / "site_metrics.py"))
    report = module["run"]()
    assert report == lab["read"](HERE / "site-metrics.json")
    panel = report["panels"]["priority_36"]
    stats = panel["stages"]["scope"]
    assert panel["scope_minus_review"]["scenes"] == 6
    assert stats["codes"]["Q35_DISPLAY"] == {
        "tp": 0,
        "fp": 0,
        "fn": 1,
        "precision": None,
        "recall": 0,
    }
    assert stats["codes_without_support_or_prediction"] == 36
    assert stats["macro_recall_by_code"]["n"] == 12
    assert stats["macro_precision_by_code"]["n"] == 11


def test_vi_a_rejects_unexplained_counter_drift():
    module = runpy.run_path(str(HERE / "site_metrics.py"))
    rows, labels = review["extra"](bank)
    assert len(rows) == 48
    stage = lab["read"](HERE / "site-review.json")["fresh_48"]["review"]
    stage["metrics"]["ALL"]["tp"] += 1
    with pytest.raises(ValueError, match="totals disagree"):
        module["classify"](labels, stage, set(bank[2]))
