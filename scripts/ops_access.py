"""M11 administration by the identity desk. Never put credentials or ticket references in argv."""

import argparse
import getpass
import os
from uuid import UUID, uuid4

from sqlalchemy import text

from phisinglenai.observability.alerts import CRITICAL, Signal, persist
from phisinglenai.observability.audit import issue_ticket
from phisinglenai.observability.service import _ENVS
from phisinglenai.persistence import Database


def revoke(conn, env, code):
    if not conn.scalar(
        text("""
        UPDATE app.access_ticket SET revoked_at=clock_timestamp()
          WHERE id=:id AND env=:env AND revoked_at IS NULL RETURNING id
    """),
        dict(id=code, env=env),
    ):
        raise ValueError("Unknown or inactive ticket")
    conn.execute(
        text("""
        INSERT INTO app.audit_event(action,resource,reason,result,env,ticket_id)
        VALUES ('TICKET_REVOKED','ACCESS','IDENTITY_DESK','COMMITTED',:env,:id)
    """),
        dict(env=env, id=code),
    )


def attest(conn, *, env, action, reviewer, sha256, incident_id=None):
    """Link the pre-reviewed evidence artifact by hash only. The operator must retain the artifact."""
    if (
        action not in {"SMOKE_RAG", "SMOKE_EXPLAIN", "OPS_REPAIR", "RESOLUTION_CHECK"}
        or (action in {"OPS_REPAIR", "RESOLUTION_CHECK"}) != (incident_id is not None)
        or len(sha256) != 64
        or any(c not in "0123456789abcdef" for c in sha256)
        or env not in _ENVS
    ):
        raise ValueError("Invalid proof")
    trace = uuid4()
    params = dict(
        action=action, env=env, reviewer=reviewer, trace=trace, sha=sha256, incident=incident_id
    )
    if incident_id is not None and not conn.scalar(
        text("""
        SELECT 1 FROM app.ops_incident WHERE id=:incident AND env=:env
          AND CASE WHEN :action='OPS_REPAIR' THEN state='ACKNOWLEDGED'
                   ELSE state='MITIGATED' AND severity IN ('P0','P1')
                    AND :reviewer<>acknowledged_by AND :reviewer<>mitigated_by END
            FOR SHARE
    """),
        params,
    ):
        raise ValueError("Incident is outside the review scope")
    if not conn.scalar(
        text("""
        WITH reviewer AS (
            SELECT p.id,p.revision FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id
             WHERE p.id=:reviewer AND g.role='AUDITOR' AND p.state='ACTIVE' FOR SHARE OF p,g
        ), proof AS (
            INSERT INTO app.ops_attestation(trace_id,env,action,incident_id,reviewer_id,reviewer_revision,sha256)
            SELECT :trace,:env,:action,:incident,id,revision,:sha FROM reviewer
            RETURNING *
        )
        INSERT INTO app.audit_event(actor_id,actor_role,action,resource,reason,result,env,trace_id,after_version)
        SELECT reviewer_id,'AUDITOR',action,coalesce(incident_id::text,'OPS'),'VERIFIED','COMMITTED',
               env,trace_id,sha256 FROM proof
        RETURNING trace_id
    """),
        params,
    ):
        raise ValueError("Inactive reviewer")
    return trace


def report_violation(conn, env, rule):
    """Accept a confirmed, allowlisted finding from an independent monitor. Open an incident now."""
    if env not in _ENVS or rule not in CRITICAL - {"INVALID_TELEMETRY"}:
        raise ValueError("Invalid finding")
    conn.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:env,11025))"), {"env": env})
    detected = conn.scalar(
        text("""
        INSERT INTO app.ops_violation(env,rule) VALUES (:env,:rule) RETURNING detected_at
    """),
        dict(env=env, rule=rule),
    )
    incident = persist(conn, env, detected, Signal(rule, "P0", "RELEASER", 1, 1, True))
    conn.execute(
        text("""
        INSERT INTO app.audit_event(action,resource,reason,result,env,trace_id)
        VALUES ('VIOLATION_REPORTED',:id,:rule,'COMMITTED',:env,gen_random_uuid())
    """),
        dict(env=env, rule=rule, id=str(incident)),
    )
    return incident


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_subparsers(dest="command", required=True)
    ticket = group.add_parser("issue")
    ticket.add_argument("--actor", type=UUID, required=True)
    ticket.add_argument("--role", choices=("AUDITOR", "SUPPORT", "RELEASER"), required=True)
    ticket.add_argument(
        "--purpose", choices=("SUPPORT_CASE", "INCIDENT", "AUDIT", "QUALITY_REVIEW"), required=True
    )
    ticket.add_argument("--minutes", type=int, default=30)
    scope = ticket.add_mutually_exclusive_group()
    scope.add_argument("--root", type=UUID)
    scope.add_argument("--subject", type=UUID)
    revoke_parser = group.add_parser("revoke")
    proof = group.add_parser("attest")
    proof.add_argument(
        "--action",
        choices=("SMOKE_RAG", "SMOKE_EXPLAIN", "OPS_REPAIR", "RESOLUTION_CHECK"),
        required=True,
    )
    proof.add_argument("--incident-id", type=UUID, help="Required for OPS_REPAIR or RESOLUTION_CHECK")
    proof.add_argument("--reviewer", type=UUID, required=True)
    proof.add_argument("--sha256", required=True)
    violation = group.add_parser("violation")
    violation.add_argument("--rule", choices=sorted(CRITICAL - {"INVALID_TELEMETRY"}), required=True)
    purge = group.add_parser("cleanup")
    for command in (ticket, revoke_parser, proof, violation):
        command.add_argument("--env", choices=sorted(_ENVS), required=True)
    purge.add_argument("--batches", type=int, choices=range(1, 101), default=1, metavar="1..100")
    opts = vars(parser.parse_args())
    command = opts.pop("command")
    db = None
    try:
        dsn = os.environ["CLEANUP_DATABASE_URL" if command == "cleanup" else "MIGRATION_DATABASE_URL"]
        db = Database(dsn, pool_size=1)
        if command == "cleanup":
            total = 0
            for _ in range(opts["batches"]):
                with db.engine.begin() as conn:
                    removed = conn.scalar(text("SELECT app.expire_operations()"))
                total += removed
                if removed < 10000:
                    break
            print("expired_trace_events", total)
            return
        if command == "revoke":
            opts["code"] = UUID(getpass.getpass("Ticket reference (hidden) "))
        with db.engine.begin() as conn:
            command_fn = {
                "issue": issue_ticket,
                "revoke": revoke,
                "attest": attest,
                "violation": report_violation,
            }[command]
            result = command_fn(conn, **opts)
        # Print only after a successful commit. Ticket stdout is sensitive, do not ship it to log sinks.
        if result is not None:
            print(result)
    except Exception:
        raise SystemExit("OPS_ADMIN_FAILED") from None
    finally:
        if db:
            db.close()


if __name__ == "__main__":
    main()
