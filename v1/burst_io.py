"""Reduce replay round trips inside the admitted request, without changing slots."""

from optimize import change


def apply(files):
    service = "assessment/service.py"
    change(
        files,
        "orchestrator/service.py",
        """            conn.execute(text("SELECT set_config('statement_timeout', :limit, true)"),
                         {"limit": f"{ms}ms"})
            if reference""",
        """            grouped = (self.settings.env == "replay" and deployment.mode == "B1"
                       and not reference and not uri and conn.info.get("replay_batch"))
            if not grouped:
                conn.execute(text("SELECT set_config('statement_timeout', :limit, true)"),
                             {"limit": f"{ms}ms"})
            if reference""",
    )
    change(
        files,
        "orchestrator/service.py",
        "                                    selector=self.selector,",
        """                                    selector=self.selector, timeout_ms=ms if grouped else None,""",
    )
    change(
        files,
        service,
        "from phisinglenai.persistence.wire import write_group",
        "from phisinglenai.persistence.wire import assessment_writes, first_read",
    )
    change(
        files,
        service,
        """def _confirm_pinned(conn, deployment, expires):
    from phisinglenai.persistence.wire import deployment_reads
    pair = deployment_reads(conn, "SELECT epoch FROM app.knowledge_control FOR SHARE",
                            _selection("B1", True), _selection("B1", False))""",
        """def _pin_sql():
    return ("SELECT epoch FROM app.knowledge_control FOR SHARE",
            _selection("B1", True), _selection("B1", False))


def _confirm_pinned(conn, deployment, expires, queued=None):
    from phisinglenai.persistence.wire import deployment_reads
    pair = queued[0] if queued else deployment_reads(conn, *_pin_sql())""",
    )
    change(
        files,
        service,
        'selector: str = "V2") -> UUID:',
        'selector: str = "V2", timeout_ms: int | None = None) -> UUID:',
    )
    change(
        files,
        service,
        "    with write_group(conn, holds_claim(conn, claim) and trace.replay):",
        """    batch = holds_claim(conn, claim) and trace.replay
    checks = _pin_sql() if batch and deployment.mode == "B1" else None
    with assessment_writes(conn, batch, checks) as queued:
        if timeout_ms is not None:
            conn.execute(text("SELECT set_config('statement_timeout', :limit, true)"),
                         {"limit": f"{timeout_ms}ms"})""",
    )
    change(
        files,
        service,
        "_confirm_pinned(conn, deployment, snapshot.expires_at)",
        "_confirm_pinned(conn, deployment, snapshot.expires_at, queued=queued)",
    )
    change(
        files,
        service,
        'row = conn.execute(text(f"""\n        {grant}',
        'row = first_read(conn, text(f"""\n        {grant}',
    )
    change(
        files,
        service,
        '{"aid": assessment_id, "owner": principal.id}).one_or_none()\n    if row is None:\n        if fresh_trace',
        """{"aid": assessment_id, "owner": principal.id},
         enabled=fresh_trace is not None, named=True)
    if row is None:
        if fresh_trace""",
    )
    change(
        files,
        "persistence/idempotency.py",
        '        permitted, live = conn.execute(text("""',
        '''        from phisinglenai.persistence.wire import first_read
        permitted, live = first_read(conn, text("""''',
    )
    change(
        files,
        "persistence/idempotency.py",
        "dict(params, role=ticket.principal.role)).one()",
        """dict(params, role=ticket.principal.role),
            enabled=ticket.operation == "analyze" and getattr(trace, "replay", False) is True)""",
    )
