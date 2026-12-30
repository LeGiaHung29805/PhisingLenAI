"""Apply the V1 delivery policy to the pinned M11 service, keeping its SQL."""

from optimize import change


def apply(files):
    name = "observability/service.py"
    source = files["src/phisinglenai/" + name].decode().replace("\r\n", "\n")
    start = source.index("    def _admit(")
    end = source.index("    def lookup(", start)
    source = source[start:end]
    save = source.index("    def _save(")

    def body(part):
        # Lift the complete original transaction including its decision savepoint.
        first = part.index("        try:\n") + len("        try:\n")
        last = part.index("\n        except Exception:", first)
        return "\n".join(line[4:] for line in part[first:last].splitlines())

    admission, events = body(source[:save]), body(source[save:])
    if (
        "ON CONFLICT DO NOTHING" not in admission
        or events.count("begin_nested()") != 1
        or events.count("ON CONFLICT") != 2
        or events.count("_BATCH") != 1
        or not events.endswith("return True")
    ):
        raise ValueError("Review new delivery semantics before enabling retries")
    change(
        files,
        name,
        source,
        """    def _insert_ingress(self, event):
"""
        + admission
        + """

    def _insert_events(self, events, decision):
"""
        + events
        + """

    _spool = None

    @property
    def durable(self):
        return self._spool is not None

    def enable_spool(self, path):
        from .durable import Journal
        self._spool = Journal(path, self)

    def drain_spool(self):
        return self._spool.drain()

    def _defer(self, event, args, ingress, state):
        from .durable import Unavailable
        kind = "ingress" if ingress else "events"
        try:
            if ingress:
                self._spool.enqueue(kind, [event])
            else:
                self._spool.enqueue(kind, *args)
        except Exception:
            self.metrics.ingress_failed() if ingress else self.metrics.trace_failed()
            self._log({"reason_code": "TRACE_JOURNAL_UNAVAILABLE", "env": self.env})
            raise Unavailable from None
        self._log({"reason_code": "TRACE_JOURNAL_STORED", "db_state": state, "env": self.env})
        return True

    @staticmethod
    def _cause(error):
        # Only a closed classification can enter logs. A cancelled query can
        # also mean an operator cancellation, not necessarily a timeout.
        cause = getattr(error, "orig", error)
        code = getattr(cause, "sqlstate", None)
        if not isinstance(code, str) or not re.fullmatch(r"[A-Z0-9]{5}", code):
            code = "DISCONNECT" if getattr(error, "connection_invalidated", False) else "UNKNOWN"
        return code

    def _deliver(self, event, insert, args, *, ingress=False, receipt=False):
        if self._engine is None:
            if self.durable:
                return self._defer(event, args, ingress, "NO_ENGINE")
            return False
        # Never retry a handler, assessment_committed, decision computation,
        # or provider. The first receipt is retained on failure and included
        # in the terminal batch instead. Reuse IDs even after ambiguous commit.
        for attempt in range(2):
            try:
                insert(*args)
            except Exception as error:
                state = self._cause(error)
                if receipt:
                    if self.durable:
                        return self._defer(event, args, ingress, state)
                    return False
                transient = state in {"55P03", "57014", "40P01", "40001", "DISCONNECT",
                                      "08000", "08003", "08006", "08007", "08001"}
                if transient and attempt == 0:
                    first = state
                    continue
                if self.durable:
                    return self._defer(event, args, ingress, state)
                if ingress:
                    self.metrics.ingress_failed()
                else:
                    self.metrics.trace_failed()
                self._log({"trace_id": event["trace_id"], "env": self.env, "db_state": state,
                           "attempts": attempt + 1,
                           "reason_code": "INGRESS_WRITE_FAILED" if ingress else "TRACE_WRITE_FAILED"})
                return False
            if attempt:
                self._log({"trace_id": event["trace_id"], "env": self.env,
                           "db_state": first, "attempts": 2,
                           "reason_code": "INGRESS_WRITE_RECOVERED" if ingress else "TRACE_WRITE_RECOVERED"})
            return True

    def _admit(self, event):
        self._deliver(event, self._insert_ingress, (event,), ingress=True)

    def _save(self, events, *, receipt=False, decision=None):
        return self._deliver(events[0], self._insert_events, (events, decision), receipt=receipt)

""",
    )
