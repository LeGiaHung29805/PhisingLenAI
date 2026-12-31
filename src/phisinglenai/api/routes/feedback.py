"""Only structured feedback enters the moderation queue."""
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import Field

from phisinglenai.feedback.service import submit

from ..middleware import BASE
from .verification import Command, User

router = APIRouter(prefix=BASE)


class Feedback(Command):
    assessment_id: UUID
    kind: Literal["FALSE_POSITIVE", "MISSED_SIGN", "UNCLEAR", "IRRELEVANT_QUESTION", "UNHELPFUL"]
    target: str = Field(pattern=r"^(ASSESSMENT|ADVICE|E[0-9]{2,6}|QUESTION:[A-Za-z0-9_-]{1,64})$")


@router.post("/feedback", status_code=202)
def feedback(request: Request, actor: User, body: Feedback):
    return submit(request.app.state.database, actor, request.state.trace, body)
