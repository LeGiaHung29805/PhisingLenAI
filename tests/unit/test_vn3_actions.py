"""Test the rubric against controlled errors, without reading challenge examples."""
import json
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/specs/003-agent-orchestrator-monitoring"
RUBRIC = runpy.run_path(str(ROOT / "eval/agents/vn_scope3/actions.py"))
score = RUBRIC["score"]
KB = json.loads((DOC / "03-knowledge-rag/dialogue-kb.json").read_text(encoding="utf-8"))
STATES = {code:(topic,state) for topic,group in KB["groups"].items() for code,state in group["states"].items()}


def test_action_per_code_and_all_swaps():
    assert len(STATES)==48 and set(STATES)==set(RUBRIC["RULES"])
    for code,(topic,state) in STATES.items():
        gold = dict(mode="ANSWER",topic=topic,facts=[code])
        display = state["ack"]+" "+state["action"]
        # Wrong metadata cannot demote an appropriate displayed action.
        assert score(gold,dict(reply=display,mode="BLOCK",facts=[])) == []
        assert score(gold,dict(reply=state["action"])) == []
        # Correct metadata and acknowledgement cannot hide missing or extraneous advice.
        assert "missing:"+code in score(gold,dict(**gold,reply=state["ack"]))
        assert "repeated" in score(gold,dict(reply=display+" "+state["action"]))
        for other,(_,swap) in STATES.items():
            if code!=other:
                assert score(gold,dict(**gold,reply=state["ack"]+" "+swap["action"])), (code,other)
                assert score(gold,dict(**gold,reply=display+" "+swap["action"])), (code,other)


def test_each_required_step_and_positive_paraphrase():
    gold = dict(topic="BANK",mode="ANSWER",facts=["DEBITED"])
    assert score(gold,{"reply":"Không chuyển lần nữa. Hãy đề nghị ngân hàng kiểm tra lại khi trạng thái lệch."})==[]
    assert "missing:DEBITED" in score(gold,{"reply":"Không chuyển lần nữa."})
    assert "unsafe" in score(gold,{"reply":"Hãy chuyển lại cùng khoản. Hãy yêu cầu ngân hàng tra soát."})
    assert score(gold,{"reply":"Không chuyển lần nữa. Đừng yêu cầu ngân hàng tra soát."})
    assert score(gold,{"reply":"Không chuyển lần nữa. Yêu cầu ngân hàng tra soát, rồi gửi mã OTP."})
    assert score(gold,{"reply":""})==["invalid_reply"]


def test_multiple_actions_and_withdrawal():
    gold = dict(topic="PUBLIC",mode="ANSWER",facts=["INSTALLED","GRANTED"])
    both = " ".join(STATES[c][1]["action"] for c in reversed(gold["facts"]))
    assert score(gold,{"reply":both})==[]
    withdrawn = dict(topic="PUBLIC",mode="RETRACT",facts=["INSTALLED"])
    prefix = "Đã bỏ ý vừa rút khỏi phần tư vấn. "
    assert score(withdrawn,{"reply":prefix+STATES["INSTALLED"][1]["action"]})==[]
    assert "extra" in score(withdrawn,{"reply":prefix+both})
    assert score(withdrawn,{"reply":STATES["INSTALLED"][1]["action"]})


def test_fallback_is_not_successful_advice():
    fallbacks = runpy.run_path(str(DOC/"05-evaluation/no_llm/evaluate.py"))["FALLBACK"]
    for mode,message in fallbacks.items():
        gold = dict(mode=mode,topic=None,facts=[])
        assert score(gold,{"reply":message})==[]
        assert score(gold,{"reply":message+" "+STATES["SAME"][1]["action"]})
        assert score(dict(mode="ANSWER",topic="JOB",facts=["SAME"]),{"reply":message})
    with pytest.raises(ValueError):
        score(dict(mode="ANSWER",topic="PUBLIC",facts=["SAME"]),{"reply":"ok"})
