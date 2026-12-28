"""Independent consent flags. No preference can grant a role or start a provider call."""
from typing import Self

from fastapi import APIRouter, Request
from pydantic import Field, StrictBool, model_validator

from phisinglenai.verification.transaction import receipt, transaction

from ..errors import Failure
from ..middleware import BASE
from .verification import Command, User

router = APIRouter(prefix=BASE)


class PreferencePatch(Command):
    expected_revision: int = Field(strict=True, ge=0, le=2147483646)
    invite_verify: StrictBool | None = None
    allow_explain: StrictBool | None = None
    remember_presentation: StrictBool | None = None
    contribute_context: StrictBool | None = None
    concise: StrictBool | None = None

    @model_validator(mode="after")
    def has_change(self) -> Self:
        if len(self.model_fields_set) < 3:
            raise ValueError("At least one preference is required")
        return self


def _preferences(cur, owner, *, lock=False):
    row = cur.execute("""
        SELECT invite_verify,allow_explain,remember_presentation,contribute_context,concise,revision
        FROM app.preference WHERE principal_id=%s
    """ + (" FOR UPDATE" if lock else ""), (owner,)).fetchone()
    return row or dict(invite_verify=True, allow_explain=False, remember_presentation=False,
                       contribute_context=False, concise=False, revision=0)


@router.get("/preferences")
def read(request: Request, actor: User):
    with transaction(request.app.state.database, actor) as cur:
        return _preferences(cur, actor.id)


@router.patch("/preferences")
def patch(request: Request, actor: User, body: PreferencePatch):
    with transaction(request.app.state.database, actor) as cur:
        cur.execute("INSERT INTO app.preference(principal_id) VALUES (%s) ON CONFLICT DO NOTHING",
                    (actor.id,))
        current = _preferences(cur, actor.id, lock=True)
        fields = body.model_dump(exclude_unset=True, exclude={"idempotency_key"})
        if receipt(cur, request.state.trace, actor.id, "patch_preferences", body.idempotency_key,
                   fields, actor.id):
            return current
        if fields.pop("expected_revision") != current["revision"]:
            raise Failure(409)
        current.update(fields)
        cur.execute("""
            UPDATE app.preference SET invite_verify=%(invite_verify)s,allow_explain=%(allow_explain)s,
              contribute_context=%(contribute_context)s,concise=%(concise)s,
              remember_presentation=%(remember_presentation)s,revision=revision+1
            WHERE principal_id=%(owner)s AND revision=%(revision)s
        """, dict(current, owner=actor.id))
        if cur.rowcount != 1:
            raise Failure(409)
        return _preferences(cur, actor.id)
