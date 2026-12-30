"""A01–A12 in the React build, through HTTPS/OIDC and two restricted API workers."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from frontend.tests.test_assessment_browser import run_browser
from phisinglenai.observability.audit import issue_ticket
from phisinglenai.observability.worker import collect
from tests.integration.conftest import access_db
from tests.integration.test_access import identity
from tests.integration.test_advice import (
    Receiver,
    begin,
    card,
    client,
    consent,
    finish,
    reply,
)
from tests.integration.test_knowledge import DRAFT, admin, deploy, draft, package, post
from tests.integration.test_ops_reports import seed
from tests.integration.test_orchestrator import ANALYZE, BASE, HTML, READ, case, request
from tests.integration.test_verification import confirm, propose


def prepare_admin(case, accounts):
    with case.db.owner.connect() as db:
        for name, roles in {
            "auditor": ["AUDITOR"],
            "release": ["RELEASER"],
            "ops": ["SUPPORT", "AUDITOR", "KB_REVIEWER", "ML_ENGINEER", "RELEASER"],
            "editor": ["KB_EDITOR"],
        }.items():
            accounts[name] = uuid4()
            db.execute(
                "INSERT INTO app.principal(id,subject) VALUES (%s,%s)",
                (accounts[name], str(accounts[name])),
            )
            for role in roles:
                db.execute("INSERT INTO app.role_grant VALUES (%s,%s)", (accounts[name], role))
        db.execute("INSERT INTO app.ops_violation(env,rule) VALUES ('test','MISSING_AUDIT')")
    yesterday = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
    seed(case, yesterday, accounts["auditor"], accounts["ops"], 0, 10)
    with case.client() as browser_client:
        for i in range(12):
            body = request(**({"html": HTML} if i % 3 else {}))
            result = browser_client.post(ANALYZE, json=body)
            assert result.status_code == 200
        aid = result.json()["assessment_id"]
        response = browser_client.post(
            BASE + "/feedback",
            json={
                "assessment_id": aid,
                "target": "ASSESSMENT",
                "kind": "UNCLEAR",
                "idempotency_key": str(uuid4()),
            },
        )
        assert response.status_code == 202
    with case.client(use_stub=False) as browser_client:
        failure = browser_client.post(ANALYZE, json=request())
        assert failure.status_code == 503
    with case.db.owner.engine.begin() as conn:
        collect(conn, "test")
        audit = issue_ticket(
            conn, actor=accounts["auditor"], role="AUDITOR", env="test", purpose="AUDIT", minutes=20
        )
        incident = issue_ticket(
            conn, actor=accounts["ops"], role="SUPPORT", env="test", purpose="INCIDENT", minutes=20
        )
    return {
        "M11_ADMIN_DRILL": "1",
        "M11_TARGET": failure.headers["X-Trace-Id"],
        "M11_AUDIT": str(audit),
        "M11_INCIDENT": str(incident),
        "M11_SUBJECT": str(case.owner),
    }


def test_admin_browser(case, identity, tmp_path, admin):
    bank = deploy(admin)
    proposed = package(admin.source)
    proposed.update(id="review-example", question_version="bank-review")
    proposed["items"][0]["guide"] = "Dừng giao dịch và gọi ngân hàng qua kênh chính thức."
    proposed["questions"][1]["id"] = "payment"
    proposed["questions"][1]["prompt"] = "Bạn đã chuyển tiền chưa?"
    proposed["codes"][0]["mappings"][0]["answer"] = "UNKNOWN"
    post(admin, DRAFT, draft(proposed), "KnowledgeRelease", "editor")
    receiver = Receiver()
    receiver.handler = lambda data: reply(data, tokens=18, cost="0.012")
    with client(case, receiver) as api:
        consent(api, True)
        _, first = begin(api)
        assert finish(api, first, "YES", "NO")["advice_mode"] == "EXPLAIN"
        card(case, bank)
        for _ in range(3):
            _, second = begin(api)
            assert finish(api, second, "YES", "NO")["advice_mode"] == "TEMPLATE"
        original, last = begin(api)
        path = READ + original["assessment_id"] + "/sessions/" + last["session_id"] + "/context"
        confirm(api, path, propose(api, path, 0, "URGENT"))
    assert len(receiver.calls) == 1
    run_browser(case, identity, tmp_path, admin=prepare_admin)
    assert len(receiver.calls) == 1
    with case.db.owner.connect() as db:
        assert db.execute("SELECT count(*) FROM app.assessment").fetchone() == (27,)
        assert db.execute("SELECT count(*) FROM app.llm_reservation WHERE sent_count=1").fetchone() == (
            1,
        )
        assert db.execute("SELECT state FROM app.feedback").fetchone() == ("REVIEWED",)
        assert db.execute("SELECT state FROM app.principal WHERE id=%s", (case.owner,)).fetchone() == (
            "DISABLED",
        )
        assert db.execute(
            "SELECT state FROM app.ops_incident WHERE rule='MISSING_AUDIT'"
        ).fetchone() == ("ACKNOWLEDGED",)
        assert db.execute(
            "SELECT decision FROM app.knowledge_document WHERE release_id='review-example'"
        ).fetchone() == ("APPROVED",)
        actions = {r[0] for r in db.execute("SELECT DISTINCT action FROM app.audit_event")}
        assert {
            "CARD_REVOKE", "JOB_CREATE", "JOB_STOP",
            "KB_REVIEW",
            "TRACE_SEARCH",
            "TRACE_READ",
            "TRACE_COMPARE",
            "ADMIN_STATE",
            "AUDIT_LIST",
            "INCIDENT_TRANSITION",
            "FEEDBACK_REVIEW",
            "AGENTOPS_READ",
            "LLMOPS_READ",
            "EXPORT_PREPARE",
            "EXPORT_STATUS",
            "EXPORT_DOWNLOAD",
        } <= actions
