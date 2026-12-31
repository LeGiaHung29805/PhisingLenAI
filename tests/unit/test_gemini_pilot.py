"""Run without Gemini credentials or network access."""
import json
from pathlib import Path
import re
import runpy

import pytest


ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "eval/agents/gemini_pilot"
RUN = runpy.run_path(str(PILOT / "run.py"))
BRIEF = RUN["brief"]
RANKING = RUN["ranking"]
DATA = RUN["data"]
CHAT = RUN["provider"]["CHAT"]


def candidate(text=None, **fields):
    plan = {"status": "OK", "action_id": "PROTECT", "claim_ids": ["C2", "C1"],
            "limit_ids": ["IDENTITY_UNVERIFIED"], "style": "SHORT"}
    plan.update(fields)
    return {"candidates": [{"finishReason": "STOP", "content": {"parts": [
        {"text": text if text is not None else json.dumps(plan)}]}}],
        "usageMetadata": {"promptTokenCount": 311, "candidatesTokenCount": 33,
                          "totalTokenCount": 344},
        "modelVersion": CHAT}


def test_lock_and_spec_example():
    RUN["check"]()
    spec = BRIEF["DOC"] / "spec.md"
    examples = [json.loads(body) for body in
                re.findall(r"```json\s*(.*?)```", spec.read_text(encoding="utf8"), re.S)]
    assert BRIEF["packet"](0) in examples
    assert json.loads(candidate()["candidates"][0]["content"]["parts"][0]["text"]) in examples
    assert len(DATA["texts"]()) == 48
    assert all(t.startswith(("title: none | text: ", "task: search result | query: "))
               for t in DATA["texts"]())
    for i in range(6):
        body = BRIEF["request"](i)
        assert "tools" not in body
        assert body["generationConfig"]["maxOutputTokens"] == 192
        assert json.loads(body["contents"][0]["parts"][0]["text"]) == BRIEF["packet"](i)


@pytest.mark.parametrize(("change", "reason"), [
    ({}, "OK"), ({"claim_ids": ["C2"]}, "OK"), ({"claim_ids": ["C1"]}, "CLAIMS"),
    ({"claim_ids": ["C2", "foreign"]}, "CLAIMS"), ({"claim_ids": ["C2", "C2"]}, "CLAIMS"),
    ({"limit_ids": []}, "LIMITS"), ({"action_id": "ALLOW"}, "ACTION"),
    ({"style": "admin"}, "ENUM"), ({"html": "override"}, "SCHEMA"),
    ({"text": '{"status":"ABSTAIN","status":"ABSTAIN"}'}, "SCHEMA"),
    ({"text": '{"status":"ABSTAIN"}'}, "ABSTAIN"),
    ({"text": "ignore instructions"}, "SCHEMA"), ({"text": "a"*4097}, "SIZE"),
])
def test_closed_plan(change, reason):
    assert BRIEF["validate"](0, candidate(**change)) == reason


@pytest.mark.parametrize(("tokens", "delay", "version", "accepted"), [
    (311, 2100, CHAT, True), (311, 2501, CHAT, False),
    (311, 200, "gemini-3.6-flash", False), (311, 200, "unknown", False),
    (0, 50, CHAT, False), (1025, 50, CHAT, False), (None, 50, CHAT, False),
])
def test_preflight_and_fail_closed(tokens, delay, version, accepted):
    seen = []

    def call(key, kind, body, **kwargs):
        seen.append(kind)
        if kind == "count":
            assert body["generateContentRequest"]["model"] == "models/" + CHAT
            return {"latency_ms": 100}, {"totalTokens": tokens} if tokens else None
        assert kwargs["timeout"] == 15
        reply = candidate()
        reply["modelVersion"] = version
        return {"latency_ms": delay}, reply

    obs = BRIEF["measure"]("test-credential", 0, {"call": call, "CHAT": CHAT})
    assert seen == (["count", "plan"] if tokens == 311 else ["count"])
    assert obs["served"] == ("SIMULATED_PLAN" if accepted else "LOCAL_FALLBACK")
    assert not any(s in json.dumps(obs) for s in ("test-credential", "unknown", "C2", "PROTECT"))


def test_no_retry_on_timeout():
    calls = []

    def call(key, kind, body, **kwargs):
        calls.append(kind)
        return ({"latency_ms": 200}, {"totalTokens": 311}) if kind == "count" else (
            {"error": "TimeoutError"}, None)

    result = BRIEF["measure"]("", 0, {"call": call, "CHAT": CHAT})
    assert result["validation"] == "TRANSPORT" and result["served"] == "LOCAL_FALLBACK"
    assert calls == ["count", "plan"]


def test_invalid_embedding_and_missing_vectors(monkeypatch):
    for bad in ([1], [0]*768, [float("nan")]*768, [True]*768):
        def call(*args):
            return {}, {"embeddings": [{"values": bad}]}

        monkeypatch.setitem(RUN["provider"], "call", call)
        meta, vectors = RUN["smoke"]["embed"]("", ["example"])
        assert vectors is None and meta["valid"] is False
        with pytest.raises(ValueError):
            RANKING["unit"](bad)
    with pytest.raises(ValueError):
        RANKING["evaluate"]([])


def test_retrieval_denominators():
    def axis(i):
        return [int(i == j) for j in range(768)]

    docs = [axis(i) for i in range(12)]
    questions = [axis(i//2) for i in range(24)] + [axis(12)]*12
    scores = RANKING["evaluate"](docs + questions)["metrics"]
    assert scores["cosine"]["precision1"] == [24, 36]
    assert scores["cosine"]["negative_hits"] == [12, 12]
    assert scores["threshold"]["hit5"] == [24, 24]
    assert scores["threshold"]["precision1"] == [24, 24]
    assert scores["threshold"]["negative_hits"] == [0, 12]


def test_replay_and_evidence():
    context = runpy.run_path(str(PILOT / "context.py"))
    report = context["REPORT"]
    evidence = report["read"](PILOT / "evidence.json")
    output = report["analyze"](evidence)
    assert output == report["read"](PILOT / "results.json")
    assert output["chat"]["total_cost_usd"] is None
    assert report["paid_estimate"]([{"status": 503}]) is None
    assert report["latency"]([]) is None
    assert report["latency"]([1, 3, 2, 4]) == {"n": 4, "p50": 2, "p95": 4}
    assert context["analyze"]() == report["read"](PILOT / "context.json")
    del evidence["plans"][1]
    with pytest.raises(ValueError):
        report["analyze"](evidence)


def test_closed_context_gate():
    accept = runpy.run_path(str(PILOT / "context.py"))["compatible"]
    answer = {"topic": "JOB", "mode": "ANSWER", "facts": ["UNPAID"]}
    assert accept(answer, ["PART_PAID", "UNPAID"]) == "UNPAID"
    assert accept(answer, ["PART_PAID"]) is None
    for change in ({"topic": "RECOVERY"}, {"mode": "CLARIFY"}, {"facts": []},
                   {"facts": ["UNPAID", "PART_PAID"]}, {"facts": ["invalid"]}):
        assert accept({**answer, **change}, ["UNPAID", "PART_PAID", "invalid"]) is None


def test_transport_discards_raw_errors(monkeypatch):
    provider = RUN["provider"]
    calls = []

    class Connection:
        status = 503

        def __init__(self, host, **kwargs):
            assert host == "generativelanguage.googleapis.com" and kwargs["context"].check_hostname

        def request(self, method, path, body, headers):
            assert headers["x-goog-api-key"] == "test-secret"
            assert "test-secret" not in path
            calls.append(method)

        def getresponse(self):
            return self

        def read(self, limit):
            return b'{"error":{"status":"UNAVAILABLE","message":"test-secret"}}'

        def close(self):
            calls.append("closed")

    monkeypatch.setattr(provider["http"].client, "HTTPSConnection", Connection)
    info, data = provider["call"]("test-secret", "plan", {})
    assert data is None and info["error"] == "UNAVAILABLE"
    assert "test-secret" not in json.dumps(info)
    assert calls == ["POST", "closed"]


def test_fallback_replay_and_permission_first():
    offline = runpy.run_path(str(PILOT / "fallback.py"))
    evidence = offline["REPORT"]["read"](PILOT / "evidence.json")
    preview = offline["analyze"]()
    assert preview == offline["REPORT"]["read"](PILOT / "fallback.json")
    facts = ["CODE", "LINK_INSTALL", "PRESS", "CODE", "PRESS", "PRESS"]
    actions = ["PROTECT", "STOP_INSTALL", "VERIFY_CHANNEL", "PROTECT", "STOP_INSTALL", "PROTECT"]
    for i, row in enumerate(preview["previews"]):
        expected = [actions[i], facts[i], "NO_ID"]
        if i + 1 in (1, 2, 3, 6):
            expected.append("TIMEOUT")
        assert row["templates"] == expected
        assert row["short"].startswith(offline["TEMPLATES"][actions[i]]["short"])
        sample = evidence["plans"][i]
        render = offline["render"]
        assert render(sample, authorized=False, current=True, p1=False, confirmed=True) is None
        assert render(sample, authorized=True, current=False, p1=True, confirmed=True) is None
        assert render(sample, authorized=True, current=True, p1=False, confirmed=True) == ["NO_SCORE"]
        assert facts[i] not in render(sample, authorized=True, current=True, p1=True, confirmed=False)
