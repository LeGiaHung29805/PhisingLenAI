"""In-memory single-process trial. Call only after resolving identity and assessment server-side."""
import copy
import threading
import time


class VerifiedSession:
    """Preview is ephemeral. Confirmation performs a compare-and-swap on the current revision."""
    def __init__(self, engine, owner, assessment, session, expires_at, clock=time.monotonic):
        if not all((owner, assessment, session)):
            raise ValueError("missing session binding")
        self._binding = (owner, assessment, session)
        self._live = engine
        self._pending = None
        self._lock = threading.RLock()
        self._now = clock
        self._expires = expires_at
        self._head = 0
        self._token = 0

    def _gate(self, binding, revision):
        if binding != self._binding:
            raise PermissionError("wrong scope")
        if self._now() >= self._expires or self._live is None:
            self._live = self._pending = None
            raise PermissionError("expired")
        if revision != self._head:
            raise ValueError("stale revision")

    def preview(self, binding, revision, text, deadline):
        with self._lock:
            self._gate(binding, revision)
            self._pending = None
            start = self._now()
            draft = copy.deepcopy(self._live)
            result = draft.step(text) if start < deadline else None
            end = self._now()
            self._gate(binding, revision)
            if result is None or end >= deadline:
                result = {"mode": "TIMEOUT", "facts": [], "reply": "Hãy thử lại hoặc chọn tình huống."}
            mode = result["mode"]
            token = None
            if mode in {"ANSWER", "RETRACT"}:
                self._token += 1
                token = self._token
                self._pending = (token, draft)
            elif mode == "CLARIFY":
                # Suppress stale advice immediately. No change to confirmed event heads.
                self._live.suspended = True
                self._live.reason = draft.reason
                self._live.pending_topic = draft.pending_topic
                result["reply"] = draft.prompt()
            trace = {"route": "LOCAL_ONLY", "mode": mode, "llm_calls": 0,
                     "duration_ms": round((end - start) * 1000), "facts": len(result["facts"])}
            # Withhold personalized actions until the user confirms the proposed codes.
            if token is not None:
                result["reply"] = "Xác nhận những ý này trước khi nhận hướng dẫn."
            return result, token, trace

    def confirm(self, binding, revision, token):
        with self._lock:
            self._gate(binding, revision)
            if self._pending is None or token != self._pending[0]:
                raise ValueError("proposal invalidated")
            self._live = self._pending[1]
            self._pending = None
            self._head += 1
            mode = "RETRACT" if self._live.reason == "retract" else "ANSWER"
            return self._head, self._live.reply(mode)

    def delete(self, binding, revision):
        with self._lock:
            self._gate(binding, revision)
            self._live = self._pending = None
