"""CPU admission stays bounded by caller deadline. No live model or database."""

from threading import BoundedSemaphore
from time import monotonic

import pytest

from phisinglenai.inference import registry


def test_busy_worker_can_admit_until_original_deadline(monkeypatch):
    from threading import Event

    done = Event()
    calls = []

    class Slots:
        def acquire(self, blocking=True, timeout=None):
            calls.append((blocking, timeout))
            return blocking

        def release(self):
            done.set()

    monkeypatch.setattr(registry, "_SLOTS", Slots())
    assert registry.bounded_call(monotonic() + 2, lambda: 42) == 42
    assert done.wait(2)
    assert calls[0] == (False, None) and calls[1][0] and 0 < calls[1][1] <= 2


def test_backlog_full_or_expired_never_enqueues(monkeypatch):
    slots, waiters = BoundedSemaphore(1), BoundedSemaphore(1)
    monkeypatch.setattr(registry, "_SLOTS", slots)
    monkeypatch.setattr(registry, "_WAITERS", waiters)
    with slots, waiters, pytest.raises(TimeoutError):
        registry.bounded_call(monotonic() + 2, lambda: pytest.fail("admitted"))
    with slots, pytest.raises(TimeoutError):
        registry.bounded_call(monotonic() + 0.01, lambda: pytest.fail("expired"))
    assert waiters.acquire(blocking=False)
    waiters.release()
    assert registry.bounded_call(monotonic() + 2, lambda: 7) == 7
