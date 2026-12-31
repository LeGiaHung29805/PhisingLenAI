"""M4 support read is authorized, redacted and correlated to a durable audit event."""
from uuid import UUID, uuid4

import pytest

from tests.api.test_integration_contract import schema_for
from tests.integration.test_access import error, identity
from tests.integration.test_orchestrator import ANALYZE, case, request

DETAIL = "/api/v1/admin/monitoring/traces/"


def grant(case, identity, role):
    actor = uuid4()
    with case.db.owner.connect() as db:
        db.execute("INSERT INTO app.principal (id,subject) VALUES (%s,%s)", (actor, str(actor)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,%s)", (actor, role))
    headers = identity[1](actor)
    if role in {"SUPPORT", "AUDITOR", "RELEASER"}:
        headers.update(ticket(case, actor, role))
    return actor, headers


def ticket(case, actor, role, *, root=None, subject=None, purpose=None):
    from phisinglenai.observability.audit import issue_ticket

    if purpose is None:
        purpose = "SUPPORT_CASE" if root or subject else "INCIDENT" if role!="AUDITOR" else "AUDIT"
    with case.db.owner.engine.begin() as conn:
        key = issue_ticket(conn, actor=actor, role=role, env=case.settings.env,
                           purpose=purpose, minutes=60, root=root, subject=subject)
    return {"X-Access-Purpose": purpose, "X-Ticket-Ref": str(key)}


def audit(case, response):
    with case.db.owner.connect() as db:
        return db.execute("""
            SELECT actor_id, action, resource, reason, result FROM app.audit_event WHERE trace_id=%s
        """, (response.headers["x-trace-id"],)).fetchall()


@pytest.mark.parametrize("role", ["SUPPORT", "AUDITOR"])
def test_lookup(case, identity, role):
    actor, headers = grant(case, identity, role)
    with case.client(use_stub=False) as client:
        target = str(error(client.post(ANALYZE, json=request()), 503))
        error(client.get(DETAIL + target), 403)
        error(client.get(DETAIL + "invalid", headers=headers), 422)
        error(client.get(DETAIL + str(UUID(int=0)), headers=headers), 422)
        error(client.get(DETAIL.rstrip("/"), headers=headers), 422)
        response = client.get(DETAIL + target, headers=headers)
        assert response.status_code == 200 and response.headers["cache-control"] == "no-store"
        data = response.json()
        schema_for("Trace").validate(data)
        assert response.headers["x-audit-result"] == "OK"
        assert data["trace_id"] == target != response.headers["x-trace-id"]
        assert all(field not in response.text for field in (
            "data_redacted", "secret-marker", "example", str(case.owner), "Bearer",
        ))
        assert any(s["stage"] == "bundle_selected" and s["status"] == "ERROR" for s in data["stages"])
        assert data["stages"][-1]["reason"] == "NOT_READY"
        assert audit(case, response) == [(actor, "TRACE_READ", target, "SUPPORT_DIAGNOSTIC", "OK")]


def test_trace_missing_partial_and_untrusted(case, identity):
    actor, headers = grant(case, identity, "SUPPORT")
    with case.client() as client:
        result = client.post(ANALYZE, json=request())
        target = result.headers["x-trace-id"]
        assert result.status_code == 200
        assert any(s["stage"] == "assessment_committed"
                   for s in client.get(DETAIL + target, headers=headers).json()["stages"])
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.trace_event SET env='local' WHERE trace_id=%s AND seq=1", (target,))
        for key in (target, str(uuid4())):
            response = client.get(DETAIL + key, headers=headers)
            data = response.json()
            assert data["trace_id"] == key and data["stages"] == []
            if key == target:
                assert data["attempt"]["status"] == "PARTIAL" and data["events"]
            else:
                assert data == {"trace_id": key, "stages": []}
            assert audit(case, response)[0][-1] == response.headers["x-audit-result"] == "MISSING"
        with case.db.owner.connect() as db:
            db.execute("""UPDATE app.trace_event SET data_redacted='{"raw":"secret-marker"}'
                       WHERE trace_id=%s AND seq=2""", (target,))
        failed = client.get(DETAIL + target, headers=headers)
        error(failed, 503)
        assert audit(case, failed)[0][-1] == "ERROR"


def test_recheck_after_lookup_and_no_disclosure_if_audit_fails(case, identity, monkeypatch):
    actor, headers = grant(case, identity, "SUPPORT")
    with case.client() as client:
        target = client.post(ANALYZE, json=request()).headers["x-trace-id"]
        old = client.app.state.telemetry.lookup

        def revoke(trace):
            rows = old(trace)
            with case.db.owner.connect() as db:
                db.execute("DELETE FROM app.role_grant WHERE principal_id=%s", (actor,))
            return rows

        monkeypatch.setattr(client.app.state.telemetry, "lookup", revoke)
        error(client.get(DETAIL + target, headers=headers), 403)
        monkeypatch.undo()
        with case.db.owner.connect() as db:
            db.execute("INSERT INTO app.role_grant VALUES (%s,'SUPPORT')", (actor,))
            db.execute("ALTER TABLE app.audit_event ADD CHECK (action <> 'TRACE_READ') NOT VALID")
        try:
            response = client.get(DETAIL + target, headers=headers)
            error(response, 503)
            assert "x-audit-result" not in response.headers
            # A failed privileged read is logged independently, without exposing the target.
            assert audit(case, response) == [(actor, "READ_TRACE", "ADMIN", "HTTP_503", "ERROR")]
        finally:
            with case.db.owner.connect() as db:
                db.execute("ALTER TABLE app.audit_event DROP CONSTRAINT audit_event_action_check")
