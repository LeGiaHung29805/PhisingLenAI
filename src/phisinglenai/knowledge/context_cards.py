"""Review an aggregate without disclosing any contributor or support count."""

from typing import Literal

from pydantic import Field
from sqlalchemy import text

from ..api.errors import Failure
from .contracts import Command, Digest, Reason


class Decision(Command):
    card_id: int = Field(strict=True, ge=1, le=2**63 - 1)
    action: Literal["approve", "reject", "publish", "revoke"]
    current_version: Digest
    reason: Reason


def _public(row):
    result = dict(row)
    result["positive"] = [int(code.removeprefix("CTX_R")) for code in result.pop("positive_codes")]
    return result


def cards(conn):
    rows = conn.execute(text("SELECT * FROM app.card_console ORDER BY card_id DESC")).mappings()
    return [_public(row) for row in rows]


def require_visible(conn, card_id):
    # The receipt may outlive the unpublished cohort after consent withdrawal.
    if not conn.scalar(text("SELECT 1 FROM app.card_console WHERE card_id=:id"), {"id": card_id}):
        raise Failure(404)


def decide(conn, actor, body: Decision):
    status = conn.scalar(
        text("SELECT app.card_decide(:actor,:id,:action,:version,:why)"),
        dict(
            actor=actor.id,
            id=body.card_id,
            action=body.action,
            version=body.current_version,
            why=body.reason,
        ),
    )
    if status != 200:
        raise Failure(status)
    row = (
        conn.execute(text("SELECT * FROM app.card_console WHERE card_id=:id"), dict(id=body.card_id))
        .mappings()
        .first()
    )
    if not row:
        raise Failure(409)
    return _public(row), body.current_version, row["current_version"]
