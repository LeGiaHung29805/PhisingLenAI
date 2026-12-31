"""Single trusted OIDC issuer, DB-backed authorization and request budgets."""
import json
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

import jwt
from fastapi import Request
from sqlalchemy import text
from sqlalchemy.engine import Connection

from .errors import Failure
from .settings import Settings


class AccessTokens:
    """Accept only signed access tokens. Replace the trusted key file and restart to rotate."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.keys = {}
        if not settings.jwks_file:
            return
        try:
            keys = json.loads(Path(settings.jwks_file).read_text(encoding="utf-8"))["keys"]
            for item in keys:
                if (item.get("kty") != "RSA" or item.get("use", "sig") != "sig"
                        or item.get("alg", "RS256") != "RS256"
                        or "verify" not in item.get("key_ops", ["verify"])):
                    continue
                kid = item["kid"]
                if not isinstance(kid, str) or not kid or kid in self.keys or "d" in item:
                    raise ValueError()
                key = jwt.PyJWK.from_dict(item, algorithm="RS256").key
                if key.key_size < 2048:
                    raise ValueError()
                self.keys[kid] = key
            if not self.keys:
                raise ValueError()
        except (OSError, KeyError, ValueError, AttributeError, TypeError, jwt.PyJWTError):
            raise ValueError("Invalid public OIDC_JWKS_FILE") from None

    def subject(self, headers: list[str]) -> str:
        return self.identity(headers)[0]

    def identity(self, headers: list[str]) -> tuple[str, int]:
        if len(headers) != 1 or len(headers[0]) > 16384:
            raise Failure(401)
        scheme, _, token = headers[0].partition(" ")
        if scheme.lower() != "bearer" or not token or " " in token:
            raise Failure(401)
        if not self.keys:
            raise Failure(503)
        try:
            header = jwt.get_unverified_header(token)
            if (header.get("typ", "").lower() not in {"at+jwt", "application/at+jwt"}
                    or header.get("alg") != "RS256"
                    or any(k in header for k in ("jku", "jwk", "x5u", "crit"))):
                raise Failure(401)
            claims = jwt.decode(
                token, self.keys[header["kid"]], algorithms=["RS256"],
                issuer=self.settings.issuer, audience=self.settings.audience,
                options={"require": ["exp", "iat", "iss", "aud", "sub", "client_id", "jti"]},
            )
            if any(not isinstance(claims[k], str) or not claims[k].strip() or "\0" in claims[k]
                   for k in ("sub", "client_id", "jti")):
                raise Failure(401)
            if type(claims["iat"]) is not int:
                raise Failure(401)
            return claims["sub"], claims["iat"]
        except (KeyError, TypeError, AttributeError, ValueError, OverflowError, jwt.PyJWTError):
            raise Failure(401) from None


@dataclass(frozen=True)
class Principal:
    id: UUID
    role: str


def check_active(conn: Connection, principal: Principal) -> None:
    granted = conn.scalar(text("""
        SELECT 1 FROM app.principal p JOIN app.role_grant g ON g.principal_id = p.id
        WHERE p.id = :id AND p.state = 'ACTIVE' AND g.role = :role FOR SHARE OF p, g
    """), {"id": principal.id, "role": principal.role})
    if not granted:
        raise Failure(403)


def charge(conn: Connection, owner: UUID, limit: int, units: int = 1) -> None:
    """One row per principal. Shared across workers, uses the database clock."""
    if units < 1:
        raise ValueError("Invalid quota charge")
    remaining = conn.scalar(text("""
        INSERT INTO app.request_quota AS q (principal_id, window_start, used)
        VALUES (:id, date_trunc('minute', statement_timestamp()), :units)
        ON CONFLICT (principal_id) DO UPDATE SET
          window_start = GREATEST(q.window_start, excluded.window_start),
          used = CASE WHEN q.window_start < excluded.window_start THEN excluded.used
                      ELSE q.used + excluded.used END
        RETURNING :lim - used
    """), {"id": owner, "units": units, "lim": limit})
    if remaining < 0:
        wait = conn.scalar(text("SELECT 60 - floor(extract(second FROM clock_timestamp()))"))
        raise Failure(429, retry_after=int(wait))


def _check_admin_query(request: Request) -> None:
    """The route and its dependencies declare all scalar filters, including their aliases."""
    if not request.url.path.startswith(("/api/v1/admin/", "/api/v1/context/")) or not request.query_params:
        return
    fields = set()
    pending = [request.scope["route"].dependant]
    while pending:
        dependency = pending.pop()
        fields.update(field.alias for field in dependency.query_params)
        pending.extend(dependency.dependencies)
    if any(name not in fields or len(request.query_params.getlist(name)) != 1
           for name in request.query_params):
        raise Failure(422)


def require_role(*accepted: str):
    if not accepted:
        raise ValueError("Specify the required role")

    def authorize(request: Request) -> Principal:
        state = request.app.state
        trace = request.state.trace
        try:
            subject, issued = state.tokens.identity(request.headers.getlist("authorization"))
            if state.database is None:
                raise Failure(503)
            with state.database.engine.begin() as conn:
                row = conn.execute(text("""
                    SELECT p.id, g.role, p.privileges_changed_at FROM app.principal p
                    JOIN app.role_grant g ON g.principal_id = p.id
                    WHERE p.subject = :sub AND p.state = 'ACTIVE' AND g.role = ANY(:roles)
                    ORDER BY g.role LIMIT 1
                """), {"sub": subject, "roles": list(accepted)}).first()
                if row is None:
                    if request.url.path.startswith(("/api/v1/admin/", "/api/v1/context/")):
                        request.state.denied_id = conn.scalar(text(
                            "SELECT id FROM app.principal WHERE subject=:sub"
                        ), {"sub": subject})
                    raise Failure(403)
                if row.role != "USER" and row.privileges_changed_at and issued < row.privileges_changed_at.timestamp():
                    request.state.denied_id = row.id
                    raise Failure(401)
                charge(conn, row.id, state.settings.requests_per_minute)
        except Failure as exc:
            if exc.status in (401, 403):
                trace.access(False)
            raise
        trace.access(True)
        request.state.principal = Principal(row.id, row.role)
        _check_admin_query(request)
        return request.state.principal

    return authorize


def owned_assessment(conn: Connection, owner: UUID, resource: UUID) -> UUID:
    root = conn.scalar(text("""
        SELECT trace_id FROM app.assessment WHERE owner_id = :owner AND id = :resource
    """), {"owner": owner, "resource": resource})
    if root is None:
        raise Failure(404)
    return root


def owned_session(conn: Connection, owner: UUID, resource: UUID) -> UUID:
    root = conn.scalar(text("""
        SELECT a.trace_id FROM app.verification_session s
        JOIN app.assessment a ON (a.id, a.owner_id) = (s.assessment_id, s.owner_id)
        WHERE s.owner_id = :owner AND s.id = :resource
    """), {"owner": owner, "resource": resource})
    if root is None:
        raise Failure(404)
    return root


def change_principal(conn: Connection, actor: Principal, target: UUID, expected_revision: int,
                     reason_code: str, trace_id: UUID, *, state: str | None = None,
                     roles: list[str] | None = None) -> int:
    """CAS, live authorizer check and append-only audit in the caller's transaction."""
    if actor.role != "RELEASER":
        raise Failure(403)
    version = conn.scalar(text("""
        SELECT app.change_principal(:actor, :target, CAST(:rev AS integer), :reason, :trace,
                                    :state, CAST(:roles AS text[]))
    """), {"actor": actor.id, "target": target, "rev": expected_revision, "reason": reason_code,
           "trace": trace_id, "state": state, "roles": roles})
    if version < 0:
        raise Failure(-version)
    return version
