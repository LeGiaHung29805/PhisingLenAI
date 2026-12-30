"""Transaction-local optimizations applied to the pinned Python sources."""

from optimize import change


def apply(files):
    def block(path, left, right, replacement, checks):
        source = files["src/phisinglenai/" + path].decode().replace("\r\n", "\n")
        start = source.index(left)
        end = source.index(right, start)
        old = source[start:end]
        if any(old.count(token) != n for token, n in checks.items()):
            raise ValueError("Unexpected guard in " + path)
        change(files, path, old, replacement)

    # Only a USER token may use the combined lookup. Administrative callers
    # still check token age before charging. Rejections roll back the charge.
    dep = "api/dependencies.py"
    src = files["src/phisinglenai/" + dep].decode()
    charge = src.split('    remaining = conn.scalar(text("""', 1)[1].split('""")', 1)[0]
    quota = charge[charge.index("        ON CONFLICT") :].replace(
        "RETURNING :lim - used", "RETURNING :lim - used AS remaining"
    )
    if quota.count("RETURNING :lim - used AS remaining") != 1:
        raise ValueError("Unknown quota calculation")
    old = src[
        src.index("                row = conn.execute") : src.index("                if row is None")
    ]
    change(
        files,
        dep,
        old,
        '''                if accepted == ("USER",):
                    row = conn.execute(text("""
                        WITH permitted AS MATERIALIZED (
                            SELECT p.id, g.role, p.privileges_changed_at FROM app.principal p
                            JOIN app.role_grant g ON g.principal_id = p.id
                            WHERE p.subject = :sub AND p.state = 'ACTIVE' AND g.role = 'USER'
                            LIMIT 1
                        ), charged AS (
                            INSERT INTO app.request_quota AS q (principal_id, window_start, used)
                            SELECT id, date_trunc('minute', statement_timestamp()), 1 FROM permitted
'''
        + quota
        + '''                        )
                        SELECT p.*, c.remaining FROM permitted p CROSS JOIN charged c
                    """), {"sub": subject, "lim": state.settings.requests_per_minute}).first()
                else:
'''
        + "".join("    " + line for line in old.splitlines(keepends=True)),
    )
    change(
        files,
        dep,
        "                charge(conn, row.id, state.settings.requests_per_minute)",
        """                if accepted != ("USER",):
                    charge(conn, row.id, state.settings.requests_per_minute)
                elif row.remaining < 0:
                    wait = conn.scalar(text("SELECT 60 - floor(extract(second FROM clock_timestamp()))"))
                    raise Failure(429, retry_after=int(wait))""",
    )

    idem = "persistence/idempotency.py"
    change(files, idem, "import hashlib", "import hashlib\nfrom contextvars import ContextVar")
    # Tie already held locks to this callback, exact ticket and exact root
    # transaction. A savepoint, connection reuse or direct call is not a proof.
    change(
        files,
        idem,
        "def complete(engine:",
        """_locked = ContextVar("locked_claim", default=None)


def holds_claim(conn, ticket):
    guard = _locked.get()
    return bool(guard and guard[0] is conn and guard[1] is ticket
                and guard[2] is not None and guard[2] is conn.get_transaction()
                and guard[2].is_active and not conn.in_nested_transaction())


def complete(engine:""",
    )
    change(
        files,
        idem,
        "        resource = write(conn)",
        """        token = _locked.set((conn, ticket, conn.get_transaction()))
        try:
            resource = write(conn)
        finally:
            _locked.reset(token)""",
    )
    # The row-level locks in permitted are retained for the transaction.
    # Ineligible principals cannot enter either the INSERT or the row lock.
    permitted = """            WITH permitted AS MATERIALIZED (
                SELECT p.id FROM app.principal p JOIN app.role_grant g ON g.principal_id = p.id
                WHERE p.id = :owner AND p.state = 'ACTIVE' AND g.role = :role FOR SHARE OF p, g
            )"""
    block(
        idem,
        "        check_active(conn, principal)\n        created =",
        "        if created is None:",
        '''        permitted, created = conn.execute(text("""
'''
        + permitted
        + ''', inserted AS (
                INSERT INTO app.idempotency
                    (owner_id, operation, key, payload_hash, status, expires_at, lease_until, generation)
                SELECT id, :operation, :key, :digest, 'PENDING',
                       clock_timestamp() + make_interval(hours => :ttl),
                       clock_timestamp() + make_interval(secs => :lease), :generation FROM permitted
                ON CONFLICT DO NOTHING RETURNING generation
            )
            SELECT EXISTS(SELECT FROM permitted), (SELECT generation FROM inserted)
        """), dict(params, role=principal.role)).one()
        if not permitted:
            raise Failure(403)
''',
        {"check_active": 1, "ON CONFLICT DO NOTHING": 1, "clock_timestamp()": 2},
    )
    block(
        idem,
        "        check_active(conn, ticket.principal)\n        params = ticket.params()",
        '            trace.idempotency("CONFLICT")',
        '''        params = ticket.params()
        permitted, live = conn.execute(text("""
'''
        + permitted
        + '''
            SELECT EXISTS(SELECT FROM permitted), EXISTS(
                SELECT FROM app.idempotency WHERE owner_id IN (SELECT id FROM permitted)
                AND """ + LIVE + " FOR UPDATE)"), dict(params, role=ticket.principal.role)).one()
        if not permitted:
            raise Failure(403)
        if not live:
''',
        {"check_active": 1, "LIVE": 1, "FOR UPDATE": 1},
    )

    svc = "assessment/service.py"
    change(files, svc, "import LIVE, Claim", "import LIVE, Claim, holds_claim")
    left = "    _require_user(conn, claim.principal)"
    right = "    dto = _validate(result, snapshot.id)"
    src = files["src/phisinglenai/" + svc].decode()
    standalone = src[src.index(left) : src.index(right)]
    block(
        svc,
        left,
        right,
        """    if holds_claim(conn, claim):
        if claim.principal.role != "USER":
            raise Failure(403)
        if claim.operation != "analyze":
            raise Failure(409)
    else:
"""
        + "".join("    " + line for line in standalone.splitlines(keepends=True)),
        {"LIVE": 1, "FOR UPDATE": 1, "_require_user": 1},
    )

    # A lock on assessment is already held by read_assessment. The normal
    # case (no session) needs no parent or child reread on the same connection.
    verification = "verification/service.py"
    anchor = '        s = _lock(cur, owner, assessment)\n        if "id" not in s:'
    change(
        files,
        verification,
        anchor,
        """        if not cur.execute("SELECT 1 FROM app.verification_session WHERE assessment_id=%s AND owner_id=%s",
                           (assessment, owner)).fetchone():
            return
"""
        + anchor,
    )

    # Keep EXISTS correlated. The unbounded semi-join decoded JSON, verified
    # digests and scanned items of *other* published releases on PG15.
    change(
        files,
        svc,
        "FROM app.live_knowledge l WHERE l.id=r.id)",
        "FROM app.live_knowledge l WHERE l.id=r.id OFFSET 0)",
    )

    # One statement both pins the actual consent and writes the seal. Absent
    # preference still allows the invitation but never authorizes an explanation.
    block(
        svc,
        "    preference = conn.execute",
        "        INSERT INTO app.assessment_manifest",
        '''    conn.execute(text("""
        WITH preference AS MATERIALIZED (
            SELECT invite_verify, allow_explain, explain_generation FROM app.preference
            WHERE principal_id=:owner FOR SHARE
        )
''',
        {"FOR SHARE": 1, "preference.allow_explain": 1, 'dto["route"]': 1},
    )
    block(
        svc,
        "        VALUES (:aid, :generation, CAST(:versions",
        '    """), {"aid": aid, "generation":',
        """        SELECT :aid, :generation, CAST(:versions AS jsonb), :artifact, :kb_hash,
               :model_rev, :kb_rev, :status, :level, :rules, :reasons, CAST(:xai AS jsonb),
               :selector, CASE WHEN allow_explain AND explain_generation IS NOT NULL THEN :model END,
               CASE WHEN allow_explain AND CAST(:model AS text) IS NOT NULL THEN explain_generation END,
               COALESCE(invite_verify, true)
        FROM (VALUES(1)) AS one(dummy) LEFT JOIN preference ON true
""",
        {":consent": 1, ":invite": 1},
    )
    block(
        svc,
        '           "selector": selector, "model": explain_model',
        '"xai": None if explanation is None else json.dumps',
        """           "selector": selector, "owner": owner,
           "model": explain_model if explain_model and dto["route"] == "VERIFY" else None,
           """,
        {"preference.invite_verify": 1, '"consent"': 1},
    )
    # The post-lock deployment query already has a fresh snapshot. Test the
    # application expiry with the DB clock as its last output column.
    change(
        files,
        svc,
        "mode: str, *, lock: bool = False) -> Deployment",
        "mode: str, *, lock: bool = False, expires=None) -> Deployment",
    )
    # Return database time instead of binding a new timestamp. This makes
    # this statement identical to the prewarmed B1/B3 read on the pool.
    change(
        files,
        svc,
        "r.content_hash, b.artifact_uri\n",
        "r.content_hash, b.artifact_uri, clock_timestamp()\n",
    )
    change(
        files,
        svc,
        "    return None if row is None else Deployment(*row)",
        """    if row is None or (expires is not None and expires <= row[-1]):
        return None
    return Deployment(*row[:-1])""",
    )
    # A B1 prediction selects exactly one read-only snapshot before inference.
    # This connection holds no row locks and never carries the business write.
    change(
        files,
        "orchestrator/service.py",
        '            b3 = select_deployment(conn, "B3") if parsed.dom else None',
        """            if not parsed.dom and self.settings.env == "replay":
                conn.execution_options(isolation_level="AUTOCOMMIT")
            b3 = select_deployment(conn, "B3") if parsed.dom else None""",
    )
    block(
        svc,
        "    if (select_deployment(conn, deployment.mode) != deployment",
        "        raise Failure(503)\n    return aid",
        """    if select_deployment(conn, deployment.mode, expires=snapshot.expires_at) != deployment:
""",
        {"clock_timestamp()": 1, "snapshot.expires_at": 1},
    )

    # New writes are bound, never interpolated. For the local replay only,
    # ping at least every 250 ms per active connection. No
    # request is retried after a driver error.
    pool = "persistence/session.py"
    change(
        files,
        pool,
        "    return create_engine(",
        """    import os
    from time import monotonic
    from sqlalchemy import event, exc
    hot = (os.getenv("PLA_REPLAY_POOL") == "1" and
           psycopg.conninfo.conninfo_to_dict(target).get("host") == "127.0.0.1")
    engine = create_engine(""",
    )
    change(files, pool, "        pool_pre_ping=True,", "        pool_pre_ping=not hot,")
    change(
        files,
        pool,
        "        hide_parameters=True,\n    )",
        """        hide_parameters=True,
    )
    if hot:
        @event.listens_for(engine, "connect")
        def prepare(conn, record):
            record.info["live"] = monotonic()
            record.info["replay_batch"] = os.getenv("PLA_WIRE_BATCH", "1") == "1"

        @event.listens_for(engine, "checkout")
        def check(conn, record, proxy):
            if conn.closed or conn.broken:
                raise exc.DisconnectionError()
            if monotonic() - record.info["live"] >= .25:
                try:
                    if not engine.dialect.do_ping(conn):
                        raise exc.DisconnectionError()
                except psycopg.Error as error:
                    raise exc.DisconnectionError() from error
                record.info["live"] = monotonic()
    return engine""",
    )
