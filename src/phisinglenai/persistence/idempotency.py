"""Short claim transaction and a fenced, atomic business commit. No external retries."""
import hashlib
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from phisinglenai.api.dependencies import Principal, check_active, owned_assessment
from phisinglenai.api.errors import Failure
from phisinglenai.api.settings import Settings

IDENTITY = "owner_id = :owner AND operation = :operation AND key = :key"
LIVE = IDENTITY + """ AND generation = :generation AND status = 'PENDING'
    AND lease_until > clock_timestamp() AND expires_at > clock_timestamp()"""
OwnerCheck = Callable[[Connection, UUID, UUID], UUID | None]


@dataclass(frozen=True)
class Claim:
    principal: Principal
    operation: str
    key: str = field(repr=False)
    generation: UUID

    def params(self) -> dict:
        return {"owner": self.principal.id, "operation": self.operation, "key": self.key,
                "generation": self.generation}


@dataclass(frozen=True)
class Replay:
    resource_id: UUID


def fingerprint(normalized: Mapping) -> str:
    """Call with validated, normalized fields including resource/version, excluding the key."""
    data = json.dumps(dict(normalized), sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def claim(engine: Engine, settings: Settings, principal: Principal, operation: str,
          key: str, normalized: Mapping, trace, *,
          owner_check: OwnerCheck = owned_assessment) -> Claim | Replay:
    if not 1 <= len(key) <= 200 or not key.strip() or "\0" in key:
        raise Failure(422)
    ticket = Claim(principal, operation, key, uuid4())
    params = dict(ticket.params(), digest=fingerprint(normalized), ttl=settings.ttl_hours,
                  lease=settings.lease_seconds)
    with engine.begin() as conn:
        check_active(conn, principal)
        created = conn.scalar(text("""
            INSERT INTO app.idempotency
                (owner_id, operation, key, payload_hash, status, expires_at, lease_until, generation)
            VALUES (:owner, :operation, :key, :digest, 'PENDING',
                    clock_timestamp() + make_interval(hours => :ttl),
                    clock_timestamp() + make_interval(secs => :lease), :generation)
            ON CONFLICT DO NOTHING RETURNING generation
        """), params)
        if created is None:
            row = conn.execute(text("""
                SELECT status, payload_hash, resource_id, expires_at <= clock_timestamp() AS expired,
                       ceil(extract(epoch FROM lease_until - clock_timestamp())) AS remaining
                FROM app.idempotency WHERE """ + IDENTITY + " FOR UPDATE"), params).one()
            if not row.expired:
                if row.payload_hash != params["digest"]:
                    trace.idempotency("CONFLICT")
                    raise Failure(409)
                if row.status == "DELETED":
                    trace.idempotency("DELETED")
                    raise Failure(410)
                # A persisted result always wins, including during recovery of older records.
                if row.resource_id is not None:
                    check_active(conn, principal)
                    root = owner_check(conn, principal.id, row.resource_id)
                    if root is not None:
                        trace.link_root(root)
                    trace.idempotency("REPLAY")
                    return Replay(row.resource_id)
                if row.status == "COMPLETE":
                    raise Failure(503)
                if row.status == "PENDING" and row.remaining and row.remaining > 0:
                    trace.idempotency("PENDING")
                    raise Failure(409, retry_after=int(row.remaining))
            conn.execute(text("""
                UPDATE app.idempotency SET status = 'PENDING', generation = :generation,
                    payload_hash = :digest, resource_id = NULL,
                    expires_at = clock_timestamp() + make_interval(hours => :ttl),
                    lease_until = clock_timestamp() + make_interval(secs => :lease)
                WHERE """ + IDENTITY), params)
    trace.idempotency("CLAIMED")
    return ticket


def complete(engine: Engine, ticket: Claim, write: Callable[[Connection], UUID], trace) -> UUID:
    """Only transactional writes in write(). Do expensive work before entering this section."""
    with engine.begin() as conn:
        check_active(conn, ticket.principal)
        params = ticket.params()
        if not conn.scalar(text("SELECT 1 FROM app.idempotency WHERE " + LIVE + " FOR UPDATE"), params):
            trace.idempotency("CONFLICT")
            raise Failure(409)
        resource = write(conn)
        if not isinstance(resource, UUID):
            raise ValueError("Expected persisted resource UUID")
        updated = conn.scalar(text("""
            UPDATE app.idempotency SET resource_id = :resource, status = 'COMPLETE',
                lease_until = NULL, generation = NULL WHERE """ + LIVE + " RETURNING resource_id"),
            dict(params, resource=resource))
        if updated is None:
            trace.idempotency("CONFLICT")
            raise Failure(409)
    trace.idempotency("COMPLETE")
    return resource


def fail(engine: Engine, ticket: Claim, trace) -> None:
    """Release only this generation after a known rollback."""
    with engine.begin() as conn:
        changed = conn.scalar(text("""
            UPDATE app.idempotency SET status = 'FAILED', lease_until = NULL, generation = NULL
            WHERE """ + LIVE + " RETURNING 1"), ticket.params())
        if not changed:
            raise Failure(409)
    trace.idempotency("FAILED")


def tombstone(conn: Connection, principal: Principal, resource_id: UUID) -> int:
    """Call in the owner-checked deletion transaction before removing the resource."""
    check_active(conn, principal)
    return conn.execute(text("""
        UPDATE app.idempotency SET status = 'DELETED', resource_id = NULL, generation = NULL,
            lease_until = NULL, expires_at = greatest(expires_at, clock_timestamp() + interval '90 days')
        WHERE owner_id = :owner AND resource_id = :resource AND status = 'COMPLETE'
    """), {"owner": principal.id, "resource": resource_id}).rowcount
