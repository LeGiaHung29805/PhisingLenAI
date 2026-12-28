"""Read redacted model metadata and atomically move an approved B1 or B3 pointer."""

import re
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text

from phisinglenai.inference.bundle import Identity, digest, encode
from phisinglenai.inference.registry import Registry, probability
from phisinglenai.knowledge.contracts import Rollback
from phisinglenai.knowledge.service import change
from phisinglenai.observability.audit import record

from ..dependencies import Principal, check_active, require_role
from ..errors import Failure

router = APIRouter(prefix="/api/v1/admin")
readers = require_role("ML_ENGINEER", "AUDITOR", "RELEASER")
releaser = require_role("RELEASER")
_ID = r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}"
_VERSION = _ID + r"@[0-9a-f]{64}"


@router.get("/models")
def models(
    request: Request,
    limit: int = Query(default=20, ge=1, le=100),
    cursor: str = Query(default="", max_length=64),
    actor: Principal = Depends(readers),
):
    if "cursor" in request.query_params and not re.fullmatch(_ID, cursor):
        raise Failure(422)
    with request.app.state.database.engine.begin() as conn:
        check_active(conn, actor)
        rows = (
            conn.execute(
                text("""
            SELECT b.id, b.mode, b.state, b.feature_schema, b.artifact_hash, d.revision,
                   b.metrics->'recall' AS recall, b.metrics->'fpr' AS fpr,
                   b.metrics->'coverage' AS coverage, b.metrics->>'data_card' AS card
              FROM app.model_bundle b LEFT JOIN app.deployment d
                ON d.bundle_id=b.id AND d.scope='MODEL_' || b.mode
             WHERE b.mode IN ('B1','B3') AND b.id > :cursor AND b.id ~ :identifier
             ORDER BY b.id LIMIT :amount
        """),
                {"cursor": cursor, "identifier": "^" + _ID + "$", "amount": limit + 1},
            )
            .mappings()
            .all()
        )
        active = {"B1": "NONE@0", "B3": "NONE@0"}
        for item in conn.execute(
            text("""
            SELECT b.mode,b.id,b.artifact_hash,d.revision FROM app.deployment d
              JOIN app.model_bundle b ON b.id=d.bundle_id AND d.scope='MODEL_' || b.mode
             WHERE b.mode IN ('B1','B3')
        """)
        ):
            if re.fullmatch(_ID, item.id):
                active[item.mode] = f"{item.id}@{item.artifact_hash}@{item.revision}"
        record(conn, request, actor, "MODELS_READ", rows=min(len(rows), limit))
    items = []
    for row in rows[:limit]:
        metrics = {
            key: row[key] if probability(row[key]) else None for key in ("recall", "fpr", "coverage")
        }
        items.append(
            {
                "bundle": row["id"],
                "state": row["state"],
                "mode": row["mode"],
                "schema": row["feature_schema"]
                if re.fullmatch(_ID, row["feature_schema"])
                else "unavailable",
                "artifact_hash": row["artifact_hash"],
                "active_revision": row["revision"],
                "metrics": metrics,
                "data_card": (row["card"] if re.fullmatch(_ID, row["card"] or "") else "unavailable"),
            }
        )
    return {
        "items": items,
        "active": active,
        "next_cursor": items[-1]["bundle"] if len(rows) > limit else None,
    }


class Change(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    scope: Literal["MODEL"]
    target_version: str = Field(pattern=f"^{_VERSION}$")
    current_version: str = Field(pattern=rf"^(NONE@0|{_VERSION}@[0-9]{{1,10}})$")
    reason: Literal["REVIEWED", "QUALITY", "RECOVERY", "INCIDENT"]
    idempotency_key: str = Field(min_length=1, max_length=200)


def switch(request, actor, body, operation):
    state = request.app.state
    registry = state.assessments.predictor
    target, expected_hash = body.target_version.split("@")
    params = {
        "actor": actor.id,
        "operation": operation,
        "reason": body.reason,
        "trace": request.state.trace_id,
        "idem": digest(body.idempotency_key.encode()),
        "expected": body.current_version,
        "target": target,
        "payload": digest(encode([operation, body.model_dump(exclude={"idempotency_key"})])),
    }
    with state.database.engine.begin() as conn:
        check_active(conn, actor)
        prior = conn.execute(
            text("""
            SELECT payload_hash, revision FROM app.model_change WHERE actor_id=:actor AND key_hash=:idem
        """),
            params,
        ).first()
        if prior:
            if prior.payload_hash != params["payload"]:
                raise Failure(409)
            record(conn, request, actor, "MODEL_REPLAY", result="REPLAY", reason=body.reason)
            return {"status": "ok"}
        row = conn.execute(
            text("""
            SELECT id, mode, artifact_hash, feature_schema, extractor, calibration, artifact_uri
              FROM app.model_bundle WHERE id=:target AND mode IN ('B1','B3') AND state='APPROVED'
        """),
            params,
        ).first()
    if not row or row.artifact_hash != expected_hash:
        raise Failure(409)
    if not isinstance(registry, Registry):
        raise Failure(503)
    identity = Identity(*row)
    try:
        registry.resolve(identity)
    except Exception:
        raise Failure(409) from None
    # SQL checks live grants, the entire validated identity and the old pointer under locks.
    with state.database.engine.begin() as conn:
        conn.execute(
            text(
                "SELECT set_config('pla.environment',:env,true),set_config('pla.actor_role',:role,true)"
            ),
            {"env": state.settings.env, "role": actor.role},
        )
        result = conn.scalar(
            text("""
            SELECT app.switch_model(:actor, :idem, :payload, :operation, :reason, :trace, :expected,
                                    :target, :mode, :artifact_hash, :schema, :extractor, :calibration,
                                    :artifact_uri)
        """),
            params | vars(identity),
        )
        if result < 0:
            raise Failure(-result)
        # A concurrent identical command can win the deployment lock between the
        # initial lookup and switch_model. Its receipt belongs to another trace.
        if not conn.scalar(text("SELECT 1 FROM app.audit_projection WHERE trace_id=:trace"), params):
            record(conn, request, actor, "MODEL_REPLAY", result="REPLAY", reason=body.reason)
    return {"status": "ok"}


@router.post("/models/promote")
def promote(body: Change, request: Request, actor: Principal = Depends(releaser)):
    return switch(request, actor, body, "MODEL_PROMOTE")


@router.post("/rollback")
def rollback(body: Change | Rollback, request: Request, actor: Principal = Depends(releaser)):
    if isinstance(body, Rollback):
        return change(request.app.state.database, actor, request.state.trace, "KB_ROLLBACK", body)
    return switch(request, actor, body, "MODEL_ROLLBACK")
