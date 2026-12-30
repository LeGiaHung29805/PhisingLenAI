"""No benchmark-side throttling. Only single-URL replay work shares permits."""

import asyncio
from unittest.mock import Mock

from phisinglenai.api.middleware import BASE, RequestBoundary


def test_replay_cap(monkeypatch):
    monkeypatch.setenv("PLA_REPLAY_POOL", "1")
    asyncio.run(exercise())


async def exercise():
    active = 0
    both = asyncio.Event()
    entered = []
    release = asyncio.Event()
    slow = asyncio.Event()
    arrived = asyncio.Event()
    telemetry = Mock(env="replay")

    async def handler(scope, receive, send):
        nonlocal active
        if scope["path"].endswith("/health"):
            return
        entered.append(scope["number"])
        active += 1
        try:
            assert active <= 2
            if active == 2:
                both.set()
            await release.wait()
        finally:
            active -= 1

    app = RequestBoundary(handler, telemetry=telemetry, limit=1024)

    async def call(number, health=False):
        async def receive():
            if number < 0:
                arrived.set()
                await slow.wait()
            return {"type": "http.request", "body": b"{}"}

        scope = {
            "type": "http",
            "method": "GET" if health else "POST",
            "path": BASE + ("/health" if health else "/analyze"),
            "headers": [],
            "number": number,
        }
        await app(scope, receive, None)

    async with asyncio.timeout(8):
        upload = asyncio.create_task(call(-1))
        await arrived.wait()
        tasks = [asyncio.create_task(call(i)) for i in range(6)]
        await both.wait()
        await call(10, health=True)
        assert len(entered) == 2
        assert telemetry.start.call_count == 8
        cancelled = tasks[entered[0]]
        cancelled.cancel()
        await asyncio.gather(cancelled, return_exceptions=True)
        assert cancelled.cancelled()
        release.set()
        slow.set()
        await asyncio.gather(upload, *(task for task in tasks if task is not cancelled))
        assert sorted(entered) == list(range(-1, 6))
        assert telemetry.start.return_value.finish.call_count == 8
        assert app._admission._value == 2


def test_other_profiles_unchanged(monkeypatch):
    monkeypatch.setenv("PLA_REPLAY_POOL", "1")
    assert RequestBoundary(None, telemetry=Mock(env="production"), limit=1)._admission is None
    monkeypatch.delenv("PLA_REPLAY_POOL")
    assert RequestBoundary(None, telemetry=Mock(env="replay"), limit=1)._admission is None
