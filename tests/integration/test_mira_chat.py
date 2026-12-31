"""The same account, ownership, revocation and no-reanalysis rules apply to chat."""
from tests.integration.test_knowledge import (  # noqa: F401
    PUBLISH, REVOKE, admin, deploy, package, post, prepared, publish, revoke, version,
)
from tests.integration.test_advice import Receiver, begin, client, consent, finish, ledger
from tests.api.test_integration_contract import schema_for
from tests.integration.test_orchestrator import (  # noqa: F401
    ANALYZE, case, error, identity, ok, request,
)

PATH = "/api/v1/phishing/mira/chat"


def test_chat_owner_evidence_and_no_mutation(case):
    with case.client() as client:
        item = ok(client.post(ANALYZE, json=request()))
        before = case.counts()
        query = dict(intent="SCORE", assessment_id=item["assessment_id"])
        response = client.get(PATH, params=query)
        assert response.status_code == 200, response.text
        data = response.json()
        schema_for("MiraReply").validate(data)
        assert data["source"] == "ASSESSMENT"
        assert data["evidence"] and set(data["evidence"]) <= {e["id"] for e in item["evidence"]}
        assert "no-store" in response.headers["cache-control"]
        error(client.get(PATH, params=query, headers=case.other), 404)
        error(client.get(PATH, params={**query, "text": "secret-marker"}), 422)
        error(client.get(PATH + "?intent=OTP&intent=JOB"), 422)
        error(client.get(PATH, params={"intent": "secret-marker"}), 422)
        query.update(intent="EVIDENCE", evidence_id="E99")
        assert "không thấy" in client.get(PATH, params=query).json()["message"]
        assert case.counts() == before
        assert case.stub.calls == ["B1"]


def test_chat_scoped_retrieval(case):
    with case.client() as client:
        error(client.get(PATH, params={"intent": "HELLO"}), 422)
        case.stub.score = .34
        low = ok(client.post(ANALYZE, json=request()))
        error(client.get(PATH, params={"intent": "JOB", "assessment_id": low["assessment_id"]}), 422)
        case.stub.score = .35
        aid = ok(client.post(ANALYZE, json=request()))["assessment_id"]
        hello = client.get(PATH, params={"intent": "HELLO", "assessment_id": aid})
        assert hello.status_code == 200 and not hello.json()["gemini_available"]
        unknown = client.get(PATH, params={"intent": "JOB", "assessment_id": aid})
        assert unknown.status_code == 200, unknown.text
        assert unknown.json()["references"] == []
        assert unknown.json()["source"] == "LOCAL"
        assert "guide" not in unknown.text


def test_chat_rechecks_source_and_never_uses_a_draft(admin, case):
    deploy(admin)
    doc = package(admin.source)
    doc["codes"] = [dict(topic="JOB", code="UNPAID", slot=0, item_id="guard", mappings=[])]
    kb = prepared(admin, doc)
    with case.client() as api:
        aid = ok(api.post(ANALYZE, json=request()))["assessment_id"]
        def ask():
            reply = api.get(PATH, params={"intent": "JOB", "assessment_id": aid})
            assert reply.status_code == 200, reply.text
            return reply.json()
        assert not ask()["references"]
        post(admin, PUBLISH, publish(kb, version(admin)))
        assert not ask()["references"]  # old assessments stay pinned
        aid = ok(api.post(ANALYZE, json=request()))["assessment_id"]
        assert ask()["references"] == [f'ITEM:{kb["id"]}:guard']
        post(admin, REVOKE, revoke(kb, version(admin), "ITEM", "guard"), "RevokeReceipt")
        assert not ask()["references"]


def test_chat_only_reads_confirmed_explanation_and_honours_withdrawal(admin, case):
    deploy(admin)
    receiver = Receiver()
    with client(case, receiver) as api:
        revision = consent(api, True)
        item, session = begin(api)
        query = dict(assessment_id=item["assessment_id"], intent="NEXT")
        assert api.get(PATH, params=query).json()["source"] == "ASSESSMENT"
        assert not receiver.calls
        result = finish(api, session, "YES", "NO")
        assert result["advice_mode"] == "EXPLAIN"
        for _ in range(2):
            answer = api.get(PATH, params=query).json()
            assert answer["message"].endswith(result["advice"])
            if result.get("guidance"):
                assert answer["message"].startswith(result["guidance"]["actions"][0])
            assert answer["evidence"] == result["citations"]
            assert answer["source"] == "GEMINI"
        consent(api, False, revision)
        assert api.get(PATH, params=query).json()["source"] != "GEMINI"
        assert len(receiver.calls) == 1
        assert ledger(case, item["assessment_id"])[1] == 1
