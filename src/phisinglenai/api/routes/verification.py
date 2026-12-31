"""Gate 2 and context P0 share the protected application boundary."""
from typing import Annotated, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from phisinglenai.verification.service import answer, start, supplement

from ..context import Confirm, Proposal, Revision
from ..dependencies import Principal, require_role
from ..errors import Failure
from ..middleware import BASE

router = APIRouter(prefix=BASE)
User = Annotated[Principal, Depends(require_role("USER"))]
Key = Annotated[str, Field(min_length=1, max_length=200)]
CONTEXT = "/assessments/{assessment}/sessions/{session}/context"


class Command(BaseModel):
    model_config = ConfigDict(extra="forbid")
    idempotency_key: Key

    @model_validator(mode="after")
    def reject_null(self) -> Self:
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Omit unused fields")
        return self


class Start(Command):
    assessment_id: UUID
    deep_check: StrictBool = False
    resume_session_id: UUID | None = None


class Answer(Command):
    session_id: UUID
    session_version: int = Field(strict=True, ge=0, le=2147483646)
    question_id: str = Field(min_length=1)
    answer: Literal["YES", "NO", "UNKNOWN"] | None = None
    option_code: str | None = Field(default=None, max_length=40, pattern=r"^CTX_R0[1-7]_[A-Z_]+$")
    skip: StrictBool | None = None
    replaces_turn_id: UUID | None = None

    @model_validator(mode="after")
    def exactly_one(self) -> Self:
        if self.skip is not None:
            if not self.skip or self.answer or self.option_code or self.replaces_turn_id:
                raise ValueError("Cannot edit or answer when skipping")
        elif not self.answer:
            raise ValueError("Expected a confirmed answer")
        return self


class ContextProposal(Proposal):
    idempotency_key: Key


def deletion_key(request: Request):
    keys = request.headers.getlist("idempotency-key")
    if len(keys) != 1:
        raise Failure(422)
    return keys[0]


@router.post("/verify/start")
def verify_start(request: Request, actor: User, body: Start):
    return start(request.app.state.database, actor, request.state.trace, body)


@router.post("/verify/answer")
def verify_answer(request: Request, actor: User, body: Answer):
    return answer(request.app.state.database, actor, request.state.trace, body, request.app.state.explainer)


@router.delete("/verify/sessions/{id}", status_code=204)
def verify_delete(request: Request, actor: User, id: UUID):
    supplement(request.app.state.database, actor, request.state.trace, "DELETE", id,
               key=deletion_key(request))
    return Response(status_code=204)


@router.get(CONTEXT)
def read_context(request: Request, actor: User, assessment: UUID, session: UUID):
    return supplement(request.app.state.database, actor, request.state.trace, "READ", session,
                      assessment=assessment)


@router.post(CONTEXT + "/proposals", status_code=201)
def propose(request: Request, actor: User, assessment: UUID, session: UUID, body: ContextProposal):
    return supplement(request.app.state.database, actor, request.state.trace, "PROPOSE", session,
                      assessment=assessment, body=body)


@router.post(CONTEXT + "/confirm")
def confirm(request: Request, actor: User, assessment: UUID, session: UUID, body: Confirm):
    return supplement(request.app.state.database, actor, request.state.trace, "CONFIRM", session,
                      assessment=assessment, body=body)


@router.delete(CONTEXT)
def forget(request: Request, actor: User, assessment: UUID, session: UUID, body: Revision):
    return supplement(request.app.state.database, actor, request.state.trace, "DELETE", session,
                      assessment=assessment, body=body, key=deletion_key(request))
