"""Public API coverage and additional protected routes in a test harness."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
import time
from types import SimpleNamespace
from uuid import UUID, uuid4

from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key
from fastapi import Depends, Request
from fastapi.testclient import TestClient
import jwt
from pydantic import BaseModel, ConfigDict
import pytest
from sqlalchemy.exc import DBAPIError, OperationalError

from phisinglenai.api.dependencies import (
    Principal, change_principal, owned_assessment, owned_session, require_role,
)
from phisinglenai.api.errors import Failure
from phisinglenai.api.main import BASE, create_app
from phisinglenai.api.settings import Settings
from tests.api.test_context import scenario


@pytest.fixture(scope="module")
def identity(tmp_path_factory):
    key = generate_private_key(public_exponent=65537, key_size=2048)
    public = jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
    path = tmp_path_factory.mktemp("keys") / "keys.json"
    path.write_text(json.dumps({"keys": [dict(public, kid="test", use="sig", alg="RS256")]}))
    settings = Settings(env="test", issuer="https://id.example", audience="test-api",
                        jwks_file=str(path), max_request_bytes=512)

    def bearer(subject, *, headers=None, signer=key, **updates):
        now = int(time.time())
        claims = dict(iss=settings.issuer, aud=settings.audience, iat=now, exp=now + 300,
                      sub=str(subject), client_id="client", jti=str(uuid4()))
        claims.update(updates)
        token = jwt.encode(claims, signer, algorithm="RS256",
                           headers={"typ": "at+jwt", "kid": "test", **(headers or {})})
        return {"Authorization": "Bearer " + token}

    return settings, bearer


class Query(BaseModel):
    model_config = ConfigDict(extra="forbid")
    resource_id: UUID


def harness(db, settings, **options):
    api = create_app(settings, database=db, **options)

    @api.post("/only-in-tests")
    def query(request: Request, body: Query, user: Principal = Depends(require_role("USER"))):
        with db.engine.begin() as conn:
            root = owned_assessment(conn, user.id, body.resource_id)
            request.state.trace.link_root(root)
            return {"id": body.resource_id}

    @api.get("/only-in-tests/conflict")
    def conflict():
        raise Failure(409, retry_after=12)

    @api.get("/only-in-tests/crash")
    def crash():
        raise RuntimeError("secret-marker")

    return api


def error(response, status):
    assert response.status_code == status, response.text
    data = response.json()
    assert set(data) == {"code", "message_vi", "trace_id", "retryable"}
    assert response.headers["x-trace-id"] == data["trace_id"]
    assert response.headers["cache-control"] == "no-store"
    assert "secret-marker" not in response.text
    return UUID(data["trace_id"])


def test_public_routes_and_config():
    api = create_app(Settings.load({}))
    assert set(api.openapi()["paths"]) == {
        BASE + path for path in (
            "/mira/chat", "/releases/current", "/health", "/ready", "/analyze", "/analyze/batch", "/assessments/{id}",
            "/assessments", "/deletions/{id}", "/feedback",
            "/verify/start", "/verify/answer", "/verify/sessions/{id}", "/preferences",
            "/assessments/{assessment}/sessions/{session}/context",
            "/assessments/{assessment}/sessions/{session}/context/proposals",
            "/assessments/{assessment}/sessions/{session}/context/confirm",
        )
    } | {"/api/v1/context/cards", "/api/v1/context/decision",
         "/api/v1/admin/monitoring/traces/{id}", "/api/v1/admin/models",
         "/api/v1/admin/models/promote", "/api/v1/admin/rollback"} | {
        "/api/v1/admin/" + path for path in (
            "access",
            "users",
            "users/{id}/state",
            "users/{id}/roles",
            "users/{id}/proposals",
            "feedback",
            "feedback/{id}/review",
            "monitoring/summary",
            "monitoring/traces",
            "monitoring/compare",
            "agentops",
            "llmops",
            "monitoring/incidents",
            "monitoring/incidents/{id}/transition",
            "monitoring/controls",
            "audit-events",
            "ml/runs",
            "monitoring/quality",
            "monitoring/exports",
            "monitoring/exports/{id}",
            "monitoring/exports/{id}/download",
            "collection/jobs", "collection/jobs/{id}/stop",
            "sources", "sources/{id}", "knowledge/releases", "knowledge/gaps",
            "knowledge/drafts", "knowledge/review", "knowledge/publish", "knowledge/revoke")
    }
    with TestClient(api) as client:
        assert client.get(BASE + "/health").json() == {"status": "ok"}
        error(client.get(BASE + "/ready"), 503)
        error(client.get(BASE + "/releases/current"), 401)
        error(client.get("/api/v1/admin/sources"), 401)
        error(client.post("/api/v1/admin/sources"), 401)
        error(client.patch(f"/api/v1/admin/sources/{uuid4()}"), 401)
        error(client.get("/api/v1/admin/knowledge/releases"), 401)
        for path in ("drafts", "review", "publish", "revoke"):
            error(client.post("/api/v1/admin/knowledge/" + path), 401)
        error(client.get("/api/v1/admin/models"), 401)
        error(client.post("/api/v1/admin/models/promote"), 401)
        error(client.post("/api/v1/admin/rollback"), 401)
        error(client.post(BASE + "/analyze"), 401)
        error(client.post(BASE + "/analyze/batch"), 401)
        error(client.get(BASE + f"/assessments/{uuid4()}"), 401)
        context = BASE + f"/assessments/{uuid4()}/sessions/{uuid4()}/context"
        for path in ("/verify/start", "/verify/answer"):
            error(client.post(BASE + path), 401)
        error(client.delete(BASE + f"/verify/sessions/{uuid4()}"), 401)
        error(client.get(BASE + "/preferences"), 401)
        error(client.patch(BASE + "/preferences"), 401)
        error(client.get(context), 401)
        error(client.delete(context), 401)
        error(client.post(context + "/proposals"), 401)
        error(client.post(context + "/confirm"), 401)
        error(client.get(BASE + "/assessments"), 401)
        error(client.delete(BASE + "/assessments"), 401)
        error(client.delete(BASE + "/assessments/" + str(uuid4())), 401)
        error(client.get(BASE + "/deletions/" + str(uuid4())), 401)
        error(client.post(BASE + "/feedback"), 401)
        error(client.get(f"/api/v1/admin/monitoring/traces/{uuid4()}"), 401)
        error(client.post(BASE + "/health"), 405)
    assert "secret-marker" not in repr(Settings(database_url="secret-marker"))
    for values in ({"APP_ENV": "invalid"}, {"MAX_REQUEST_BYTES": "4194305"},
                   {"REQUESTS_PER_MINUTE": "0"}, {"OIDC_ISSUER": "http://id.example"},
                   {"IDEMPOTENCY_LEASE_SECONDS": "86400"}):
        with pytest.raises(ValueError):
            Settings.load(values)


def test_bad_token_and_jwks(identity, tmp_path):
    settings, bearer = identity
    wrong_key = generate_private_key(public_exponent=65537, key_size=2048)
    tokens = [{}, {"Authorization": "Bearer malformed"}, bearer("user", exp=0),
              bearer("user", iss="https://other.example"), bearer("user", aud="other"),
              bearer("user", signer=wrong_key), bearer("user", sub=""),
              bearer("user", headers={"typ": "JWT"}), bearer("user", headers={"kid": "other"}),
              bearer("user", headers={"jku": "https://untrusted.example/keys"}),
              bearer("user", nbf=int(time.time()) + 3600)]
    with TestClient(harness(None, settings)) as client:
        for headers in tokens:
            reply = client.post("/only-in-tests", headers=headers, json={"resource_id": str(uuid4())})
            error(reply, 401)
            assert reply.headers["www-authenticate"] == "Bearer"
    path = tmp_path / "invalid.json"
    path.write_text('{"keys":[]}')
    with pytest.raises(ValueError):
        create_app(replace(settings, jwks_file=str(path)))


def test_authorize_and_link_after_owner_check(access_db, scenario, identity, capsys):
    _, _, sid, aid, owner, _ = scenario
    settings, bearer = identity
    api = harness(access_db.runtime, settings)
    other = uuid4()
    with access_db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (other, str(other)))
        root = db.execute("SELECT trace_id FROM app.assessment WHERE id=%s", (aid,)).fetchone()[0]
    data = {"resource_id": str(aid)}
    with TestClient(api) as client:
        def post(subject, **extra):
            return client.post("/only-in-tests", headers=bearer(subject, roles=["USER"]),
                               json={**data, **extra})
        error(post(other), 403)
        with access_db.owner.connect() as db:
            db.execute("INSERT INTO app.role_grant VALUES (%s,'USER')", (other,))
        denied = error(post(other), 404)
        assert all(not r["root_trace_id"] for r in api.state.telemetry.lookup(denied))
        error(post(owner, owner_id="secret-marker"), 422)
        ok = post(owner)
        assert ok.json() == {"id": str(aid)}
        events = api.state.telemetry.lookup(UUID(ok.headers["x-trace-id"]))
        assert events[-1]["root_trace_id"] == str(root)
        with access_db.runtime.engine.connect() as conn:
            assert owned_session(conn, owner, sid) == root
            with pytest.raises(Failure) as exc:
                owned_session(conn, other, sid)
            assert exc.value.status == 404
        with access_db.owner.connect() as db:
            db.execute("UPDATE app.principal SET state='DISABLED' WHERE id=%s", (owner,))
        error(post(owner), 403)
    logs = capsys.readouterr().out
    assert all(value not in logs for value in ("secret-marker", str(owner), str(other), str(aid)))


def test_request_limits_traces_and_exception_filter(access_db, scenario, identity, capsys):
    _, _, _, aid, owner, _ = scenario
    settings, bearer = identity
    settings = replace(settings, requests_per_minute=1)
    api = harness(access_db.runtime, settings)
    with TestClient(api, headers=bearer(owner)) as client:
        path = "/only-in-tests"
        data = {"resource_id": str(aid)}
        error(client.post(path, content=b"x" * 513, headers={"Content-Length": "1"}), 413)
        error(client.post(path, content=iter([b"x" * 512, b"x"])), 413)
        error(client.post(path, content=b"x", headers={"Content-Length": "bad"}), 400)
        assert client.post(path, json=data).status_code == 200
        with TestClient(harness(access_db.runtime, settings), headers=bearer(owner)) as second:
            denied = second.post(path, json=data)
            error(denied, 429)
            assert 1 <= int(denied.headers["retry-after"]) <= 60
        conflict = client.get(path + "/conflict")
        error(conflict, 409)
        assert conflict.headers["retry-after"] == "12" and conflict.json()["retryable"]
        response = client.get(path + "/crash?secret-marker=1", headers={"X-Trace-Id": "secret-marker"})
        failed = error(response, 500)
        assert api.state.telemetry.lookup(failed)[-1]["reason_code"] == "INTERNAL_ERROR"
    assert "secret-marker" not in capsys.readouterr().out


def test_readiness_requires_real_adapter_and_unrevoked_release(access_db, scenario, identity):
    _, _, _, _, _, release = scenario
    settings, _ = identity
    db = access_db.runtime
    ready = BASE + "/ready"
    def accepts(*identity):
        return identity == ("fixture", "a" * 64, "v", "v", "v")
    with TestClient(create_app(settings, database=db, predictor=object(), model_ready=accepts)) as client:
        error(client.get(ready), 503)
        with access_db.owner.connect() as conn:
            conn.execute("INSERT INTO app.deployment(scope,bundle_id) VALUES ('MODEL_B1','fixture')")
            conn.execute("INSERT INTO app.deployment(scope,release_id) VALUES ('KNOWLEDGE',%s)", (release,))
        error(client.get(ready), 503)
        with access_db.owner.connect() as conn:
            conn.execute("INSERT INTO app.question VALUES (%s,'Q1','CTX_R01','test','test',0.5)",
                         (release,))
        assert client.get(ready).json() == {"status": "ready"}
        def offline(*args):
            raise TimeoutError("secret-marker")
        # The injected predictor's own readiness takes precedence over any test callback.
        with TestClient(create_app(settings, database=db, predictor=SimpleNamespace(ready=offline),
                                   model_ready=accepts)) as broken:
            error(broken.get(ready), 503)
        with TestClient(create_app(settings, database=db, model_ready=accepts)) as only_callback:
            error(only_callback.get(ready), 503)
        with TestClient(create_app(settings, database=db)) as no_model:
            error(no_model.get(ready), 503)
        with access_db.owner.connect() as conn:
            conn.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id='fixture'")
        error(client.get(ready), 503)
        with access_db.owner.connect() as conn:
            conn.execute("UPDATE app.model_bundle SET state='APPROVED' WHERE id='fixture'")
            conn.execute("UPDATE app.knowledge_item SET revoked_at=now() WHERE release_id=%s", (release,))
        error(client.get(ready), 503)


def test_outage_keeps_health_and_terminal_log(access_db, identity, capsys, monkeypatch):
    api = create_app(identity[0], database=access_db.runtime)
    def unavailable():
        raise OperationalError(None, None, Exception("secret-marker"))
    monkeypatch.setattr(access_db.runtime.engine, "connect", unavailable)
    with TestClient(api) as client:
        assert client.get(BASE + "/health").status_code == 200
        trace = error(client.get(BASE + "/ready"), 503)
    logs = capsys.readouterr().out
    assert "secret-marker" not in logs and str(trace) in logs and "TRACE_WRITE_FAILED" in logs
    assert api.state.telemetry.metrics.snapshot()["trace_failures"] == 1
    assert api.state.telemetry.metrics.snapshot()["ingress_failures"] == 1
    assert "INGRESS_WRITE_FAILED" in logs


def test_principal_changes_are_authorized_atomic_and_audited(access_db, scenario):
    _, _, _, _, target, _ = scenario
    actor = Principal(uuid4(), "RELEASER")
    with access_db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (actor.id, str(actor.id)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,'RELEASER')", (actor.id,))

    def change(who=actor, subject=target, revision=0, reason="TEAM_CHANGE", **kwargs):
        with access_db.runtime.engine.begin() as conn:
            return change_principal(conn, who, subject, revision, reason, uuid4(), **kwargs)

    for status, params in [
        (403, dict(who=Principal(target, "RELEASER"), subject=actor.id)),
        (403, dict(subject=actor.id)), (404, dict(subject=uuid4())),
        (422, dict(reason="secret-marker")), (422, dict(reason="SECRET_MARKER")),
        (409, dict(revision=9)),
    ]:
        with pytest.raises(Failure) as exc:
            change(**params, state="DISABLED")
        assert exc.value.status == status
    with pytest.raises(Failure) as exc:
        change(roles=["UNKNOWN"])
    assert exc.value.status == 422

    def competing_writer(role):
        try:
            return change(roles=[role])
        except Failure as exc:
            return exc.status

    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(competing_writer, ["SUPPORT", "AUDITOR"])) == [1, 409]
    assert change(revision=1, state="DISABLED") == 2
    with access_db.owner.connect() as db:
        assert db.execute("SELECT state, revision FROM app.principal WHERE id=%s",
                          (target,)).fetchone() == ("DISABLED", 2)
        audit = db.execute("""
            SELECT action, reason, result, trace_id, before_version, after_version
            FROM app.audit_event WHERE actor_id=%s ORDER BY id
        """, (actor.id,)).fetchall()
        assert [row[0] for row in audit] == ["PRINCIPAL_ROLES", "PRINCIPAL_STATE"]
        assert all(row[1:3] == ("TEAM_CHANGE", "COMMITTED") and row[3] for row in audit)
        assert audit[0][4] == "0/USER" and audit[1][5] == "2/DISABLED"
        db.execute("DELETE FROM app.role_grant WHERE principal_id=%s", (actor.id,))
    with pytest.raises(Failure) as exc:
        change(revision=2, state="ACTIVE")
    assert exc.value.status == 403


def test_missing_audit_rolls_back_privileged_action(access_db, scenario):
    _, _, _, _, target, _ = scenario
    actor = Principal(uuid4(), "RELEASER")
    with access_db.owner.connect() as db:
        db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (actor.id, str(actor.id)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,'RELEASER')", (actor.id,))
        db.execute("ALTER TABLE app.audit_event ADD CONSTRAINT deny_insert CHECK(false) NOT VALID")
    try:
        with pytest.raises(DBAPIError), access_db.runtime.engine.begin() as conn:
            change_principal(conn, actor, target, 0, "REVIEWED", uuid4(), roles=["AUDITOR"])
        with access_db.owner.connect() as db:
            assert db.execute("SELECT revision FROM app.principal WHERE id=%s", (target,)).fetchone() == (0,)
            assert db.execute("SELECT role FROM app.role_grant WHERE principal_id=%s",
                              (target,)).fetchall() == [("USER",)]
    finally:
        with access_db.owner.connect() as db:
            db.execute("ALTER TABLE app.audit_event DROP CONSTRAINT deny_insert")


def test_batch_quota_charges_malformed_items_and_preserves_order(access_db, scenario, identity):
    _, _, _, _, owner, _ = scenario
    settings, bearer = identity
    api = create_app(replace(settings, requests_per_minute=3), database=access_db.runtime)
    # Seed one consumed unit and pin the window across a possible minute boundary.
    with access_db.owner.connect() as conn:
        conn.execute("INSERT INTO app.request_quota VALUES (%s,now()+interval '1 minute',1)", (owner,))
    with TestClient(api, headers=bearer(owner)) as client:
        path = BASE + "/analyze/batch"
        response = client.post(path, json={"items": [{}, None, {}]})
        assert response.status_code == 200
        items = response.json()["results"]
        assert [item["error"]["code"] for item in items] == [
            "INVALID_REQUEST", "INVALID_REQUEST", "RATE_LIMITED",
        ]
        for index, item in enumerate(items):
            events = api.state.telemetry.lookup(UUID(item["error"]["trace_id"]))
            assert events[0]["data_redacted"] == {
                "operation": "analyze_item", "batch_trace_id": response.headers["x-trace-id"],
                "item_index": index,
            }
            assert events[-1]["reason_code"] == item["error"]["code"]
        error(client.post(path, json={"items": [{}]}), 429)
