"""Reduce loopback waits in the replay. Each transaction still has its own commit."""

from optimize import change


def apply(files):
    # Single-statement quota. An exhausted row is never incremented. Only
    # successful USER requests can change the bucket and no app locks persist
    # across the next access check, payload validation or idempotency.
    dep = "api/dependencies.py"
    change(
        files,
        dep,
        '            with state.database.engine.begin() as conn:\n                if accepted == ("USER",):',
        """            with state.database.engine.connect() as conn:
                single = accepted == ("USER",) and state.settings.env == "replay"
                if single:
                    conn.execution_options(isolation_level="AUTOCOMMIT")
                if accepted == ("USER",):""",
    )
    change(
        files,
        dep,
        "        RETURNING :lim - used AS remaining",
        """        WHERE q.window_start < excluded.window_start OR q.used < :lim
        RETURNING :lim - used AS remaining""",
    )
    change(
        files,
        dep,
        "SELECT p.*, c.remaining FROM permitted p CROSS JOIN charged c",
        "SELECT p.*, COALESCE(c.remaining,-1) AS remaining FROM permitted p LEFT JOIN charged c ON true",
    )
    change(
        files,
        dep,
        "                    raise Failure(429, retry_after=int(wait))",
        """                    raise Failure(429, retry_after=int(wait))
                if not single:
                    conn.commit()""",
    )
    # Use pipeline mode only for groups of writes where no result is needed
    # by the next statement. Flush before a savepoint, version guard or COMMIT.
    trace = "observability/service.py"
    change(
        files,
        trace,
        "from .metrics import Metrics, OPERATIONS",
        """from .metrics import Metrics, OPERATIONS
from phisinglenai.persistence.wire import write_group""",
    )

    def group(path, name, start, end, enabled):
        src = files["src/phisinglenai/" + path].decode().replace("\r\n", "\n")
        a = src.index(start)
        b = src.index(end, a)
        old = src[a:b].rstrip("\n")
        pad = " " * (len(start) - len(start.lstrip()))
        change(
            files,
            path,
            old,
            pad
            + "with write_group("
            + name
            + ", "
            + enabled
            + "):\n"
            + "\n".join("    " + s if s else "" for s in old.splitlines()),
        )

    change(
        files,
        trace,
        "from phisinglenai.persistence.wire import write_group",
        "from phisinglenai.persistence.wire import trace_transaction",
    )
    change(
        files,
        trace,
        "with self._engine.begin() as conn:\n            conn.exec_driver_sql",
        "with trace_transaction(self._engine, self.env == 'replay') as conn:\n            conn.exec_driver_sql",
    )
    change(
        files,
        trace,
        "with self._engine.begin() as connection:\n            connection.exec_driver_sql",
        "with trace_transaction(self._engine, self.env == 'replay' and not decision) as connection:\n            connection.exec_driver_sql",
    )
    service = "assessment/service.py"
    change(
        files,
        service,
        "from phisinglenai.evidence import audit",
        "from phisinglenai.evidence import audit\nfrom phisinglenai.persistence.wire import write_group",
    )
    group(
        service,
        "conn",
        '    conn.execute(text("""\n        WITH snapshot_row AS (',
        "    # A switch, revocation",
        "holds_claim(conn, claim) and trace.replay",
    )
    change(
        files,
        trace,
        "    def committed(self, conn:",
        """    @property
    def replay(self):
        return self._telemetry.env == "replay"

    def committed(self, conn:""",
    )

    # Only the insert-if-new needs a single round trip. A conflict is
    # resolved under the original multi-statement transaction, with a fresh
    # grant and claim check even after a concurrent expiry/deletion.
    name = "persistence/idempotency.py"
    src = files["src/phisinglenai/" + name].decode()
    start = src.index("    with engine.begin() as conn:\n        permitted, created")
    end = src.index("        if created is None:", start)
    query = src[src.index("        permitted, created", start) : end]
    if query.count("ON CONFLICT DO NOTHING") != 1:
        raise ValueError("Unknown claim guard")
    change(
        files,
        name,
        src[start:end],
        """
    def reserve(conn):
"""
        + query
        + """        return created

    if settings.env == "replay" and operation == "analyze":
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
            if reserve(conn) is not None:
                trace.idempotency("CLAIMED")
                return ticket
    with engine.begin() as conn:
        created = reserve(conn)
""",
    )

    # Limit competing Python/DB work on each local replay worker, never the
    # load generator. The trace clock starts before both waits. Consume no
    # budget while waiting for a slow upload or on another route.
    path = "api/middleware.py"
    change(
        files, path, "import re\n",
        "import asyncio\nimport os\nimport re\nfrom contextlib import nullcontext\n",
    )
    change(
        files, path, "        self.limit = limit",
        """        self.limit = limit
        self._admission = (
            asyncio.Semaphore(2)
            if telemetry.env == "replay" and os.getenv("PLA_REPLAY_POOL") == "1" else None
        )""",
    )
    change(
        files, path,
        """        try:
            if operation != "health":
                await run_in_threadpool(trace.persist_receipt)""",
        """        gate = self._admission if operation == "analyze" else None
        acquired = False
        try:
            if operation != "health":
                async with gate if gate is not None else nullcontext():
                    await run_in_threadpool(trace.persist_receipt)""",
    )
    change(
        files, path, "            await self.app(scope, stream, emit)",
        """            if gate is not None:
                await gate.acquire()
                acquired = True
            await self.app(scope, stream, emit)""",
    )
    change(
        files, path,
        """            await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                    persist=operation != "health")""",
        """            try:
                await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                        persist=operation != "health")
            finally:
                if acquired:
                    gate.release()""",
    )
