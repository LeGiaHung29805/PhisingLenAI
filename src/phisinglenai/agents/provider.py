"""One bounded EXPLAIN attempt. Provider text, HTML and URLs never cross this boundary."""
from collections.abc import Callable
from concurrent.futures import Future
from contextvars import ContextVar
from dataclasses import dataclass
from decimal import Decimal
from http.client import HTTPSConnection
import json
import re
from threading import BoundedSemaphore, Thread
from time import monotonic
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field

from phisinglenai.knowledge.contracts import unique_keys


@dataclass(frozen=True)
class Prompt:
    action: str
    facts: tuple[str, ...]
    evidence: tuple[str, ...]

    def encode(self, model: str) -> bytes:
        return json.dumps(dict(purpose="EXPLAIN", prompt_version="m9-1", model=model,
                               action=self.action, facts=self.facts, evidence=self.evidence,
                               styles=["BRIEF", "STEPS"]), separators=(",", ":")).encode()


class Reply(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    style: Literal["BRIEF", "STEPS"]
    action: str
    facts: list[str] = Field(min_length=1, max_length=7)
    evidence: list[str] = Field(min_length=1, max_length=5)
    tokens: int | None = Field(default=None, ge=0, le=1000000)
    cost: str | None = Field(default=None, pattern=r"^(0|[1-9][0-9]{0,6})(\.[0-9]{1,9})?$")


@dataclass(frozen=True)
class Outcome:
    status: str
    style: str | None = None
    tokens: int | None = None
    cost: Decimal | None = None


# Capture only a typed receipt callback. A late worker can never modify the advice or ledger.
delivery_observer: ContextVar[Callable[[bool, bool, int], None] | None] = ContextVar(
    "delivery_observer", default=None
)


class Gateway:
    """Injected by the server only. A transport performs one send without retry or redirect."""

    def __init__(self, model: str, transport: Callable[[bytes, float], bytes],
                 *, timeout_ms: int = 1500, concurrency: int = 4):
        if (not re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", model)
                or not 10 <= timeout_ms <= 5000 or not 1 <= concurrency <= 16):
            raise ValueError("Invalid EXPLAIN settings")
        self.model = model
        self.transport = transport
        self.timeout = timeout_ms / 1000
        self._slots = BoundedSemaphore(concurrency)

    @classmethod
    def https(cls, model: str, endpoint: str, bearer: str, **limits):
        url = urlsplit(endpoint)
        if (url.scheme != "https" or not url.hostname or url.username is not None or url.query
                or url.fragment or not re.fullmatch(r"[A-Za-z0-9._~+/=-]+", bearer)):
            raise ValueError("Invalid server EXPLAIN endpoint")

        def send(data, timeout):
            conn = HTTPSConnection(url.hostname, url.port, timeout=timeout)
            try:
                conn.request("POST", url.path or "/", data, headers={
                    "Content-Type": "application/json", "Authorization": "Bearer " + bearer})
                response = conn.getresponse()
                if response.status != 200:
                    raise ValueError("Provider unavailable")
                return response.read(4097)
            finally:
                conn.close()

        return cls(model, send, **limits)

    def once(self, prompt: Prompt, commit_sent: Callable[[], bool]) -> Outcome:
        # Reserve capacity before recording SENT. A late worker keeps its slot
        # until it exits, never a DB connection, session lock or callback.
        if not self._slots.acquire(blocking=False):
            return Outcome("CANCELLED")
        result = Future()
        observe = delivery_observer.get()

        def run(deadline):
            received = False
            try:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise TimeoutError
                data = self.transport(prompt.encode(self.model), remaining)
                received = isinstance(data, bytes)
                if not isinstance(data, bytes) or len(data) > 4096:
                    raise ValueError("Invalid reply")
                reply = Reply.model_validate(json.loads(data, object_pairs_hook=unique_keys))
                if (reply.action, tuple(reply.facts), tuple(reply.evidence)) != (
                        prompt.action, prompt.facts, prompt.evidence):
                    raise ValueError("Ungrounded reply")
                outcome = Outcome("SUCCESS", reply.style, reply.tokens,
                                  None if reply.cost is None else Decimal(reply.cost))
            except TimeoutError:
                outcome = Outcome("TIMEOUT")
            except Exception:
                outcome = Outcome("ERROR")
            finally:
                self._slots.release()
            done = monotonic()
            late = done >= deadline
            result.set_result(Outcome("TIMEOUT") if late else outcome)
            if received and observe is not None:
                observe(late, outcome.status == "SUCCESS", max(0, round((done-deadline+self.timeout)*1000)))

        started = False
        try:
            if not commit_sent():
                return Outcome("CANCELLED")
            deadline = monotonic() + self.timeout
            Thread(target=run, args=(deadline,), daemon=True).start()
            started = True
            return result.result(timeout=max(0, deadline - monotonic()))
        except TimeoutError:
            return Outcome("TIMEOUT")
        finally:
            if not started:
                self._slots.release()
