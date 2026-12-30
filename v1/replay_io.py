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
        files,
        path,
        "import re\n",
        "import asyncio\nimport os\nimport re\nfrom contextlib import nullcontext\nfrom phisinglenai.observability.durable import Unavailable\n",
    )
    change(
        files,
        path,
        "        self.limit = limit",
        """        self.limit = limit
        self._admission = (
            asyncio.Semaphore(2)
            if telemetry.env == "replay" and os.getenv("PLA_REPLAY_POOL") == "1" else None
        )
        self._receipts = asyncio.Semaphore(1) if self._admission is not None else None""",
    )
    change(
        files,
        path,
        """        try:
            if operation != "health":
                await run_in_threadpool(trace.persist_receipt)""",
        """        gate = self._admission if operation == "analyze" else None
        acquired = False
        try:
            if operation != "health":
                async with self._receipts if gate is not None else nullcontext():
                    try:
                        await run_in_threadpool(trace.persist_receipt)
                    except Unavailable:
                        # Neither durable store can accept the request. Do not
                        # run the handler or try to record a fictitious success.
                        finalized = True
                        raise""",
    )
    change(
        files,
        path,
        "            await self.app(scope, stream, emit)",
        """            if gate is not None:
                await gate.acquire()
                acquired = True
            await self.app(scope, stream, emit)""",
    )
    change(
        files,
        path,
        """            await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                    persist=operation != "health")""",
        """            try:
                await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                        persist=operation != "health")
            finally:
                if acquired:
                    gate.release()""",
    )

    change(
        files,
        path,
        "            nonlocal started, status",
        "            nonlocal started, status, acquired, finalized",
    )
    change(
        files,
        path,
        '                started, status = True, message["status"]',
        '                status = message["status"]',
    )
    change(
        files,
        path,
        "            await send(message)",
        """                if self.telemetry.durable is True and operation != "health" and not finalized:
                    if acquired:
                        gate.release()
                        acquired = False
                    finalized = True
                    await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"))
                started = True
            await send(message)""",
    )
    change(
        files,
        path,
        "        acquired = False\n        try:",
        """        acquired = finalized = False
        try:""",
    )
    change(
        files,
        path,
        "503 if isinstance(exc, SQLAlchemyError)",
        "503 if isinstance(exc, (SQLAlchemyError, Unavailable))",
    )
    change(
        files,
        path,
        """                await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                        persist=operation != "health")""",
        """                if not finalized:
                    await run_in_threadpool(trace.finish, status, reason_code=state.get("reason"),
                                            persist=operation != "health")""",
    )
    change(
        files,
        "api/main.py",
        "        try:\n            if database and isinstance(adapter, Registry):",
        """        import os
        journal = os.getenv("PLA_TRACE_SPOOL")
        if database and journal and settings.env == "replay":
            api.state.telemetry.enable_spool(journal)
            api.state.telemetry._spool.start()
        try:
            if database and isinstance(adapter, Registry):""",
    )
    change(
        files,
        "api/main.py",
        "            if owns_pool:\n                database.close()",
        """            if api.state.telemetry.durable:
                await run_in_threadpool(api.state.telemetry._spool.close)
            if owns_pool:
                database.close()""",
    )

    change(
        files,
        trace,
        "_COMMIT_MARKER = text(_EVENT_SQL)",
        """_WIRE_BATCH = _BATCH.text.replace(":batch", "%s")
_COMMIT_MARKER = text(_EVENT_SQL)""",
    )
    change(
        files,
        trace,
        "    def enable_spool(self, path):",
        '''    _wire = False

    def _fast_receipt(self, event):
        from phisinglenai.persistence.wire import send_trace
        try:
            return send_trace(self._engine, _WIRE_BATCH, [event], receipt=True)
        except Exception as exc:
            state = self._cause(exc)
            self._log({"reason_code": "TRACE_PAIR_UNCONFIRMED", "env": self.env, "db_state": state})
            # First COMMIT may already have succeeded. Replay each component
            # separately, once, with the same keys. Keep the durable fallback.
            for ingress, insert, args in ((True, self._insert_ingress, (event,)),
                                            (False, self._insert_events, ([event], None))):
                try:
                    insert(*args)
                except Exception as error:
                    self._defer(event, args, ingress, self._cause(error))
            return True

    def enable_spool(self, path, *, wire=False):
        self._wire = wire and self.env == "replay"''',
    )
    change(
        files,
        trace,
        "                self._telemetry._admit(self._events[0])",
        """                if self._telemetry._wire and self._telemetry._fast_receipt(self._events[0]):
                    self._events.clear()
                    return
                self._telemetry._admit(self._events[0])""",
    )
    change(
        files,
        trace,
        "    def _insert_events(self, events, decision):",
        """    def _insert_events(self, events, decision):
        if self._wire and not decision:
            from phisinglenai.persistence.wire import send_trace
            if send_trace(self._engine, _WIRE_BATCH, events):
                return True""",
    )
    change(
        files,
        "api/main.py",
        "api.state.telemetry.enable_spool(journal)",
        'api.state.telemetry.enable_spool(journal, wire=os.getenv("PLA_REPLAY_POOL") == "1")',
    )

    # New POSTs read back the just-committed assessment. Read authorization,
    # its immutable projection and session existence at one statement snapshot.
    # Existing sessions and idempotency replays keep the full lock protocol.
    path = "assessment/service.py"
    change(
        files,
        path,
        "def read_assessment(conn: Connection, principal: Principal, assessment_id: UUID) -> dict:",
        "def read_assessment(conn: Connection, principal: Principal, assessment_id: UUID, *, fresh_trace=None) -> dict:",
    )
    change(
        files,
        path,
        '''    _require_user(conn, principal)
    row = conn.execute(text("""
        SELECT a.id, a.trace_id, a.snapshot_id, a.mode, a.p1, a.route, a.turn_limit,''',
        '''    if fresh_trace is not None:
        if principal.role != "USER":
            raise Failure(403)
        grant = """WITH permitted AS MATERIALIZED (
            SELECT p.id FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
             WHERE p.id=:owner AND p.state='ACTIVE' AND g.role='USER' FOR SHARE OF p,g
        )"""
        predicate = "AND a.owner_id IN (SELECT id FROM permitted)"
        session = """EXISTS(SELECT FROM app.verification_session v
                             WHERE v.assessment_id=a.id AND v.owner_id=a.owner_id)"""
    else:
        _require_user(conn, principal)
        grant, predicate, session = "", "", "true"
    row = conn.execute(text(f"""
        {grant}
        SELECT {session} AS has_session,
               a.id, a.trace_id, a.snapshot_id, a.mode, a.p1, a.route, a.turn_limit,''',
    )
    change(
        files,
        path,
        "         WHERE a.id = :aid AND a.owner_id = :owner\n         FOR SHARE OF a",
        "         WHERE a.id = :aid AND a.owner_id = :owner {predicate}\n         FOR SHARE OF a",
    )
    change(
        files,
        path,
        "    if row is None:\n        gone = conn.scalar",
        """    if row is None:
        if fresh_trace is not None:
            _require_user(conn, principal)
        gone = conn.scalar""",
    )
    change(
        files,
        path,
        "    return result | public",
        """    result = result | public
    if fresh_trace is not None:
        fresh_trace.link_root(UUID(result["trace_id"]))
        if row.has_session:
            from phisinglenai.verification.service import attach_session
            attach_session(conn, principal.id, assessment_id, result, fresh_trace)
    return result""",
    )
    change(
        files,
        "orchestrator/service.py",
        "        return self.get(principal, trace, committed)",
        """        if self.settings.env == "replay" and not html and not snapshot_ref:
            with self.engine.begin() as conn:
                return read_assessment(conn, principal, committed, fresh_trace=trace)
        return self.get(principal, trace, committed)""",
    )

    # Same three statements, same transaction and lock order. Fetch both
    # versions before the caller checks its lease and commits any change.
    path = "assessment/service.py"
    change(
        files,
        path,
        '    guard = " FOR SHARE" if lock else ""',
        '''    row = conn.execute(text(_selection(mode, lock))).one_or_none()
    if row is None or (expires is not None and expires <= row[-1]):
        return None
    return Deployment(*row[:-1])


@lru_cache(maxsize=4)
def _selection(mode, lock):
    guard = " FOR SHARE" if lock else ""''',
    )
    change(files, path, '    row = conn.execute(text(f"""\n        SELECT b.id, b.mode,',
           '    return f"""\n        SELECT b.id, b.mode,')
    change(
        files,
        path,
        '''         {guard}
    """)).one_or_none()
    if row is None or (expires is not None and expires <= row[-1]):
        return None
    return Deployment(*row[:-1])''',
        '''         {guard}
    """


def _confirm_pinned(conn, deployment, expires):
    from phisinglenai.persistence.wire import deployment_reads
    pair = deployment_reads(conn, "SELECT epoch FROM app.knowledge_control FOR SHARE",
                            _selection("B1", True), _selection("B1", False))
    if pair is None:
        return False
    locked, latest = pair
    if (len(locked) != 1 or len(latest) != 1 or expires <= latest[0][-1]
            or Deployment(*locked[0][:-1]) != deployment
            or Deployment(*latest[0][:-1]) != deployment):
        raise Failure(503)
    return True''',
    )
    change(
        files,
        path,
        "    if select_deployment(conn, deployment.mode, lock=True) != deployment:",
        """    if (trace.replay and deployment.mode == "B1" and holds_claim(conn, claim)
            and _confirm_pinned(conn, deployment, snapshot.expires_at)):
        return aid
    if select_deployment(conn, deployment.mode, lock=True) != deployment:""",
    )
