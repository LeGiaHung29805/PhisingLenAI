"""The reviewed bytes are a complete, bounded KB + question-bank document."""
import json
import re
from hashlib import sha256
from typing import Annotated, Literal, Self
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import (
    AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field, StrictBool, field_validator,
    model_validator,
)

ID = r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}"
HASH = r"[0-9a-f]{64}"
Identifier = Annotated[str, Field(pattern=f"^{ID}$")]
Digest = Annotated[str, Field(pattern=f"^{HASH}$")]
Version = Annotated[str, Field(pattern=rf"^(NONE@0|{ID}@{HASH}@[0-9]{{1,10}})$")]
Code = Annotated[str, Field(pattern=r"^CTX_R0[1-7]$")]
Reason = Literal["REVIEWED", "QUALITY", "EXPIRED", "INCIDENT", "RECOVERY",
                 "LICENSE", "SOURCE_REVOKED", "OUTDATED", "CORRECTION"]


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})",
            value):
        raise ValueError("Expected a timestamp with an explicit timezone")
    return value


Deadline = Annotated[AwareDatetime, BeforeValidator(timestamp)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)


class Command(Strict):
    idempotency_key: str = Field(min_length=1, max_length=200)

    @field_validator("idempotency_key")
    @classmethod
    def key_valid(cls, value: str):
        if not value.strip() or "\x00" in value:
            raise ValueError("Invalid key")
        return value


class SourceRegistration(Command):
    uri: str = Field(max_length=1024)
    license: str = Field(min_length=1, max_length=160)
    content_hash: Digest
    expires_at: Deadline

    @field_validator("uri")
    @classmethod
    def public_reference(cls, value):
        # Registration records a reference. No URL is ever fetched.
        parts = urlsplit(value)
        if (not value.isascii() or not value.startswith("https://")
                or not re.fullmatch(r"(?:[A-Za-z0-9._~!$&'()*+,=:/-]|%[0-9a-fA-F]{2})*", parts.path)
                or not parts.hostname or "." not in parts.hostname
                or parts.netloc != parts.hostname or not re.fullmatch(r"[a-z0-9.-]+", parts.hostname)
                or any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-")
                       for label in parts.hostname.split("."))
                or re.search(r"[?#\\@\s\x00-\x1f\x7f]", value)):
            raise ValueError("Expected an HTTPS reference without credentials, fragment or query")
        return value

    @field_validator("license")
    @classmethod
    def license_present(cls, value):
        return plain_text(value)


def plain_text(value):
    if not value.strip() or re.search(r"[\x00-\x1f\x7f<>]|\b(?:https?://|bearer\s)", value, re.I):
        raise ValueError("Expected reviewed plain text")
    return value


class SourceChange(Command):
    state: Literal["APPROVED", "REJECTED", "REVOKED"]
    expected_revision: int = Field(ge=0, le=2147483646, strict=True)
    reason: Reason


class Item(Strict):
    id: Identifier
    source_id: UUID
    source_hash: Digest
    expires_at: Deadline
    guide: str = Field(min_length=1, max_length=2000)

    _guide = field_validator("guide")(plain_text)


class Question(Strict):
    id: Identifier
    context_code: Code
    prompt: str = Field(min_length=1, max_length=360)
    why: str = Field(min_length=1, max_length=360)
    separate_event: StrictBool = False
    priority: int = Field(default=100, ge=0, le=1000, strict=True)

    _text = field_validator("prompt", "why")(plain_text)


class Mapping(Strict):
    object_key: Literal["A", "B", "C"]
    context_code: Code
    answer: Literal["YES", "NO", "UNKNOWN"]
    separate_event: StrictBool = False


class Option(Strict):
    topic: str = Field(pattern="^[A-Z_]{2,24}$")
    code: str = Field(pattern="^[A-Z_]{2,32}$")
    slot: int = Field(ge=0, le=7, strict=True)
    item_id: Identifier
    mappings: list[Mapping] = Field(default_factory=list, max_length=3)


class Package(Strict):
    id: Identifier
    question_version: Identifier
    valid_until: Deadline
    items: list[Item] = Field(min_length=1, max_length=64)
    questions: list[Question] = Field(min_length=1, max_length=7)
    codes: list[Option] = Field(default_factory=list, max_length=128)

    @model_validator(mode="after")
    def linked(self) -> Self:
        items = {i.id for i in self.items}
        events = {q.context_code for q in self.questions}
        if (len(items) != len(self.items) or len(events) != len(self.questions)
                or len({q.id for q in self.questions}) != len(self.questions)
                or len({(c.topic, c.code) for c in self.codes}) != len(self.codes)
                or any(i.expires_at < self.valid_until for i in self.items)):
            raise ValueError("Duplicate identifier or insufficient validity")
        for c in self.codes:
            if (c.item_id not in items or len({m.object_key for m in c.mappings}) != len(c.mappings)
                    or any(m.context_code not in events for m in c.mappings)):
                raise ValueError("Invalid mapping")
        return self


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


class Draft(Command):
    source_ids: list[UUID] = Field(min_length=1, max_length=64)
    diff: str = Field(min_length=1, max_length=200000)
    hash: Digest

    @model_validator(mode="after")
    def checked(self) -> Self:
        if sha256(self.diff.encode()).hexdigest() != self.hash:
            raise ValueError("Unexpected digest")
        try:
            obj = json.loads(self.diff, object_pairs_hook=unique_keys)
            package = Package.model_validate(obj)
        except (RecursionError, OverflowError):
            raise ValueError("Invalid package") from None
        if (len(set(self.source_ids)) != len(self.source_ids)
                or set(self.source_ids) != {item.source_id for item in package.items}):
            raise ValueError("Inconsistent sources")
        return self


class Review(Command):
    candidate_id: Identifier
    hash: Digest
    decision: Literal["APPROVED", "REJECTED"]
    reason: Reason


class Publish(Command):
    kb: Identifier
    questions: Identifier
    hash: Digest
    current_version: Version
    reason: Reason


class Rollback(Command):
    scope: Literal["KNOWLEDGE"]
    target_version: str = Field(pattern=f"^{ID}@{HASH}$")
    current_version: Version
    reason: Reason


class Revoke(Command):
    scope: Literal["RELEASE", "ITEM", "CARD"]
    release_id: Identifier
    target_id: Identifier
    current_version: Version
    reason: Reason

    @model_validator(mode="after")
    def target(self) -> Self:
        if self.scope == "RELEASE" and self.release_id != self.target_id:
            raise ValueError("Release id mismatch")
        if self.scope == "CARD" and not re.fullmatch("[1-9][0-9]{0,18}", self.target_id):
            raise ValueError("Invalid card id")
        return self
