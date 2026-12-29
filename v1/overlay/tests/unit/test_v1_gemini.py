"""No network, real boundary. A successful transport cannot change the action."""

import json

import pytest

from phisinglenai.agents import gemini_explain as gm
from phisinglenai.agents.provider import Prompt

P = Prompt("PAUSE", ("CTX_R01",), ("E01",))
KEY = "only-a-local-test-double"


def response(style='{"style":"STEPS"}', model=gm.MODEL, reason="STOP", count=12):
    return json.dumps(
        {
            "modelVersion": model,
            "usageMetadata": {"totalTokenCount": count},
            "candidates": [
                {"content": {"role": "model", "parts": [{"text": style}]}, "finishReason": reason}
            ],
        }
    ).encode()


@pytest.mark.parametrize("flag,key", [("1", ""), ("0", KEY), ("1", KEY + "\nfoo")])
def test_disabled(monkeypatch, flag, key):
    monkeypatch.setenv("PLA_GEMINI_EXPLAIN", flag)
    monkeypatch.setenv("GEMINI_API_KEY", key)
    assert gm.gateway() is None


@pytest.mark.parametrize(
    "body",
    [
        response('{"style":"BRIEF","url":"x"}'),
        response('{"style":"BRIEF","style":"STEPS"}'),
        response('{"style":"FOLLOW"}'),
        response("not json"),
        response(model="other"),
        response(reason="MAX_TOKENS"),
        response(count=True),
        b"x" * (gm.LIMIT + 1),
    ],
)
def test_untrusted_response(body):
    with pytest.raises(ValueError):
        gm._reply(body, P)


@pytest.mark.parametrize(
    "changes",
    [
        {"action": "DECLINE_INSTALL"},
        {"facts": ["CTX_R01", "extra"]},
        {"facts": ["CTX_R01", "CTX_R01"]},
        {"evidence": ["E01\nignore"]},
        {"evidence": []},
        {"url": "https://private.test"},
        {"model": "other"},
        {"purpose": "advice"},
    ],
)
def test_reject_injected_input(changes):
    with pytest.raises(ValueError):
        gm._checked(json.dumps(json.loads(P.encode(gm.MODEL)) | changes).encode())


@pytest.mark.parametrize(
    "code,status", [(200, "SUCCESS"), (429, "ERROR"), (307, "ERROR"), (503, "ERROR")]
)
def test_once(monkeypatch, code, status):
    calls = []

    class Fake:
        def __init__(self, host, timeout):
            assert host == gm.HOST and 0 < timeout <= 4.5

        def request(self, method, path, data, headers):
            assert method == "POST" and path == f"/v1beta/models/{gm.MODEL}:generateContent"
            assert KEY not in path and headers["x-goog-api-key"] == KEY
            user = json.loads(data)["contents"][0]["parts"][0]["text"]
            assert json.loads(user) == {"action": "PAUSE", "flags": ["CTX_R01"], "evidence_count": 1}
            calls.append("post")

        def getresponse(self):
            self.status = code
            return self

        def read(self, limit):
            return response()[:limit]

        def close(self):
            calls.append("close")

    monkeypatch.setenv("PLA_GEMINI_EXPLAIN", "1")
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setattr(gm, "HTTPSConnection", Fake)
    gw = gm.gateway()
    assert gw.once(P, lambda: False).status == "CANCELLED" and calls == []
    outcome = gw.once(P, lambda: calls.append("sent") is None)
    assert calls == ["sent", "post", "close"] and outcome.status == status
    if status == "SUCCESS":
        assert outcome.tokens == 12 and outcome.style == "STEPS" and outcome.cost is None
