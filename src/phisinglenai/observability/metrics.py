"""Bounded, per-process HTTP metrics. No trace IDs or request data in labels."""
from dataclasses import dataclass, field
from threading import Lock

from .operations import ADMIN


OPERATIONS = frozenset({
    *ADMIN.values(),
    "health", "ready", "analyze", "analyze_batch", "analyze_item", "verify_start", "verify_answer",
    "mira_chat", "read_assessment", "read_trace", "admin_roles", "admin_state", "unknown",
    "verify_delete", "context_read", "context_propose", "context_confirm", "context_delete",
    "history", "delete_assessment", "delete_history", "deletion_progress", "feedback",
    "read_preferences", "patch_preferences",
    "current_knowledge", "register_source", "read_sources",
    "read_cards", "decide_card", "read_jobs", "queue_job", "stop_job", "change_source", "draft_knowledge",
    "read_knowledge", "review_knowledge", "publish_knowledge", "revoke_knowledge",
    "read_models", "promote_model", "rollback_model", "rollback",
})
_BOUNDS_MS = (5, 10, 25, 50, 100, 150, 250, 500, 1000, 1500, 2500, 5000, 10000)


@dataclass
class _Histogram:
    count: int = 0
    sum_ms: int = 0
    buckets: dict[str, int] = field(default_factory=lambda: dict.fromkeys(map(str, _BOUNDS_MS), 0))

    def add(self, ms: int) -> None:
        self.count += 1
        self.sum_ms += ms
        for bound in _BOUNDS_MS:
            if ms <= bound:
                self.buckets[str(bound)] += 1


class Metrics:
    def __init__(self) -> None:
        self._lock = Lock()
        self._requests: dict[tuple[str, str], _Histogram] = {}
        self._trace_failures = 0
        self._ingress_failures = 0
        self._audit_failures = 0
        self._log_failures = 0

    def observe(self, operation: str, code: int, ms: int) -> None:
        if operation not in OPERATIONS or not 100 <= code <= 599 or ms < 0:
            raise ValueError("Invalid HTTP observation")
        key = (operation, f"{code // 100}xx")
        with self._lock:
            if key not in self._requests:
                self._requests[key] = _Histogram()
            self._requests[key].add(ms)

    def trace_failed(self) -> None:
        with self._lock:
            self._trace_failures += 1

    def ingress_failed(self) -> None:
        with self._lock:
            self._ingress_failures += 1

    def audit_failed(self) -> None:
        with self._lock:
            self._audit_failures += 1

    def log_failed(self) -> None:
        with self._lock:
            self._log_failures += 1

    def snapshot(self) -> dict:
        """Return detached cumulative buckets. The caller supplies worker and environment."""
        with self._lock:
            return {
                "trace_failures": self._trace_failures,
                "ingress_failures": self._ingress_failures,
                "audit_failures": self._audit_failures,
                "log_failures": self._log_failures,
                "requests": [
                    {
                        "operation": op, "status_class": status, "count": hist.count,
                        "sum_ms": hist.sum_ms, "buckets": {**hist.buckets, "+Inf": hist.count},
                    }
                    for (op, status), hist in sorted(self._requests.items())
                ],
            }
