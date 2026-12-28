"""Offline transport boundary. No user-controlled address, retries or generated text."""
from threading import Event

import pytest

from phisinglenai.agents.provider import Gateway, Prompt

PROMPT = Prompt("PAUSE", ("CTX_R01",), ("E01",))


@pytest.mark.parametrize("target", [
    "http://agent.example/api", "https://name@agent.example/api",
    "https://agent.example/api?param=test", "https://agent.example/path#fragment", "https:///empty",
])
def test_server_endpoint_validation(target):
    with pytest.raises(ValueError):
        Gateway.https("test", target, "example")


@pytest.mark.parametrize("status", [200, 307, 503])
def test_bounded_https_adapter(monkeypatch, status):
    steps = []

    class Transport:
        def __init__(self, host, port, timeout):
            assert (host, port) == ("agent.example", 444) and 0 < timeout <= 1
            self.status = status

        def request(self, method, path, body, headers):
            assert method == "POST" and path == "/explain"
            assert body == PROMPT.encode("test")
            assert headers["Authorization"] == "Bearer example"
            steps.append("post")

        def getresponse(self):
            return self

        def read(self, size):
            assert size == 4097
            return b'{"style":"BRIEF","action":"PAUSE","facts":["CTX_R01"],"evidence":["E01"]}'

        def close(self):
            steps.append("close")

    monkeypatch.setattr("phisinglenai.agents.provider.HTTPSConnection", Transport)
    gateway = Gateway.https("test", "https://agent.example:444/explain", "example", timeout_ms=1000)
    assert gateway.once(PROMPT, lambda: False).status == "CANCELLED"
    assert not steps

    def claim():
        steps.append("commit")
        return True

    outcome = gateway.once(PROMPT, claim)
    assert steps == ["commit", "post", "close"]
    assert outcome.status == ("SUCCESS" if status == 200 else "ERROR")
    assert outcome.tokens is outcome.cost is None


def test_slow_receiver_limits_concurrency_and_does_not_hold_the_caller():
    done, started = Event(), Event()

    def transport(data, timeout):
        started.set()
        done.wait(5)
        return b"late"

    gateway = Gateway("test", transport, concurrency=1, timeout_ms=250)
    try:
        assert gateway.once(PROMPT, lambda: True).status == "TIMEOUT"
        assert started.is_set()
        assert gateway.once(PROMPT, lambda: pytest.fail("must not spend")).status == "CANCELLED"
    finally:
        done.set()
