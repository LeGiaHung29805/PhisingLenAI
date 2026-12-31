"""Uses a new database per run on a disposable PostgreSQL cluster. Never drops an existing DB."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
import psycopg
from psycopg import sql
import pytest

from phisinglenai.api.context import create_context_app

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def database():
    url = os.getenv("CONTEXT_TEST_DSN")
    if not url:
        pytest.skip("set CONTEXT_TEST_DSN to an isolated PostgreSQL test cluster")
    name = "context_test_" + uuid4().hex
    with psycopg.connect(url, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            def connect():
                return psycopg.connect(url, dbname=name, connect_timeout=3)
            with connect() as db:
                for path in ("docs/specs/002-hax-postgresql-handover/database/001_schema.sql",
                             "src/phisinglenai/orchestrator/context.sql"):
                    db.execute((ROOT / path).read_text(encoding="utf-8"))
            yield connect
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


@pytest.fixture
def scenario(database):
    owner, reviewer, sid, aid, snap = [uuid4() for _ in range(5)]
    release = str(uuid4())
    with database() as db:
        for uid in (owner, reviewer):
            db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (uid, str(uid)))
        db.execute("INSERT INTO app.role_grant VALUES (%s,'USER'),(%s,'AUDITOR')", (owner, reviewer))
        db.execute("""INSERT INTO app.model_bundle VALUES ('fixture','B1','v','v','v','local',repeat('a',64),
                      'APPROVED','{}') ON CONFLICT DO NOTHING""")
        db.execute("""INSERT INTO app.knowledge_release VALUES (%s,'test',repeat('b',64),'PUBLISHED',
                      %s,%s,now()+interval '1 day')""", (release, owner, reviewer))
        db.execute("""INSERT INTO app.knowledge_item VALUES (%s,'sample','https://synthetic.example/item',repeat('c',64),now(),
                      now()+interval '1 day','fixture',NULL)""", (release,))
        db.execute("""INSERT INTO app.context_code VALUES (%s,'BANK','PENDING',0,'sample'),
                      (%s,'BANK','DEBITED',0,'sample'),(%s,'BANK','RECEIVED',1,'sample')""", (release,)*3)
        db.execute("""INSERT INTO app.snapshot VALUES (%s,%s,'fixture','fixture.example',repeat('e',64),
                      NULL,NULL,now(),now()+interval '1 day','{}','v')""", (snap, owner))
        db.execute("""INSERT INTO app.assessment(id,owner_id,snapshot_id,trace_id,bundle_id,release_id,
                      policy_version,p1,mode,route,turn_limit) VALUES (%s,%s,%s,%s,'fixture',%s,'v',0.4,
                      'B1','VERIFY',3)""", (aid, owner, snap, uuid4(), release))
        db.execute("""INSERT INTO app.evidence VALUES (%s,%s,'E1','URL','fixture','fixture',repeat('a',64))""",
                   (aid, snap))
        db.execute("""INSERT INTO app.verification_session(id,assessment_id,owner_id,release_id,state,expires_at)
                      VALUES (%s,%s,%s,%s,'ACTIVE',now()+interval '1 hour')""", (sid, aid, owner, release))
    keys = {"fake-owner": owner, "fake-admin": reviewer}
    path = f"/assessments/{aid}/sessions/{sid}/context"
    def client():
        return TestClient(create_context_app(database, keys.get), headers={"Authorization": "Bearer fake-owner"})
    return client, path, sid, aid, owner, release


def propose(c, path, rev=0, code="PENDING", obj="A", retract=False):
    response = c.post(path + "/proposals", json=dict(topic="BANK", object_key=obj, code=code,
                                                   revision=rev, retract=retract))
    assert response.status_code == 201, response.text
    return dict(proposal_id=response.json()["proposal_id"], revision=rev, request_id=str(uuid4()))


def test_owner_and_validation(scenario, caplog):
    client, path, sid, aid, _, _ = scenario
    caplog.set_level("INFO", logger="context.audit")
    with client() as c:
        assert c.get(path, headers={"Authorization": "Bearer fake-admin"}).status_code == 404
        assert c.get(path, headers={"Authorization": "Bearer invalid"}).status_code == 401
        for key in (aid, sid):
            assert c.get(path.replace(str(key), str(uuid4()))).status_code == 404
        reply = c.post(path+"/proposals", json={"p1": 0, "owner": "secret-input", "code": "secret-input"})
        assert reply.status_code == 422 and "secret-input" not in reply.text + caplog.text
        assert reply.headers["cache-control"] == "no-store"
        assert any(getattr(r, "trace_id", "") == reply.headers["x-trace-id"] for r in caplog.records)


def test_restore_replay_replace_retract_delete(database, scenario):
    client, path, sid, aid, owner, release = scenario
    with client() as c:
        first = propose(c, path)
        assert c.get(path).json()["facts"] == []
        assert c.post(path+"/confirm", json=first).json()["revision"] == 1
    with client() as c:
        assert c.get(path).json()["facts"][0]["code"] == "PENDING"
        assert c.post(path+"/confirm", json=first).json() == {"revision": 1, "replayed": True}
        assert c.post(path+"/confirm", json={**first, "proposal_id": str(uuid4())}).status_code == 409
        for i, (code, obj, retract) in enumerate([("DEBITED","A",False), ("PENDING","B",False),
                                                 ("DEBITED","A",True)], 1):
            r = c.post(path+"/confirm", json=propose(c,path,i,code,obj,retract))
            assert r.status_code == 200 and r.json()["revision"] == i+1
        assert c.get(path).json()["facts"] == [{"object_key":"B","topic":"BANK","code":"PENDING"}]
        assert "facts" not in c.post(path+"/confirm", json=first).json()
        with database() as db:
            assert db.execute("SELECT p1::text FROM app.assessment WHERE id=%s",(aid,)).fetchone() == ("0.4",)
            assert db.execute("SELECT id FROM app.evidence WHERE assessment_id=%s",(aid,)).fetchone() == ("E1",)
            assert not db.execute("SELECT * FROM app.llm_reservation WHERE assessment_id=%s",(aid,)).fetchall()
            assert db.execute("SELECT count(*) FROM app.context_outbox WHERE session_id=%s",(sid,)).fetchone()==(4,)
            assert db.execute("SELECT max(reservations_after) FROM app.context_trace").fetchone()==(0,)
        late = propose(c,path,4)
        assert c.request("DELETE",path,json={"revision":4}).status_code == 200
        assert c.post(path+"/confirm",json=late).status_code == 404
        assert c.get(path).status_code == 404
        with database() as db:
            for table in ("event","head","receipt","proposal"):
                assert not db.execute(f"SELECT 1 FROM app.context_{table} WHERE session_id=%s",(sid,)).fetchone()
            assert db.execute("SELECT kind FROM app.context_outbox WHERE session_id=%s",(sid,)).fetchall()==[("PURGE",)]


@pytest.mark.parametrize("failure", ["source","role","release","proposal","session","principal"])
def test_revocation_before_confirm(database, scenario, failure):
    client, path, sid, aid, owner, release = scenario
    with client() as c:
        body = propose(c, path)
        statement, key, expected = {
            "source": ("UPDATE app.knowledge_item SET revoked_at=now() WHERE release_id=%s", release, 422),
            "role": ("DELETE FROM app.role_grant WHERE principal_id=%s", owner, 404),
            "release": ("UPDATE app.knowledge_release SET state='REVOKED' WHERE id=%s", release, 404),
            "proposal": ("UPDATE app.context_proposal SET expires_at=now() WHERE session_id=%s", sid, 409),
            "session": ("UPDATE app.verification_session SET expires_at=now() WHERE id=%s", sid, 404),
            "principal": ("UPDATE app.principal SET state='DISABLED' WHERE id=%s", owner, 404),
        }[failure]
        with database() as db:
            db.execute(statement, (key,))
        assert c.post(path+"/confirm", json=body).status_code == expected
        with database() as db:
            assert not db.execute("SELECT 1 FROM app.context_event WHERE session_id=%s",(sid,)).fetchone()


def test_concurrent_writers_and_atomic_rollback(database, scenario):
    client, path, sid, *_ = scenario
    with client() as c:
        stale = propose(c,path)
        body = propose(c,path)
        assert c.post(path+"/confirm", json=stale).status_code == 409
        with database() as db:
            db.execute("INSERT INTO app.context_outbox(event_id,session_id,revision,kind) VALUES (%s,%s,1,'PURGE')",
                       (uuid4(),sid))
        assert c.post(path+"/confirm", json=body).status_code == 503
        assert c.get(path).json()["revision"] == 0
        with database() as db:
            db.execute("DELETE FROM app.context_outbox WHERE session_id=%s", (sid,))
    def attempt(_):
        with client() as c:
            return c.post(path+"/confirm",json={**body, "request_id":str(uuid4())}).status_code
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sorted(pool.map(attempt,range(8))) == [200]+[409]*7



def test_expired_session_erasure_and_denied_reads(database, scenario):
    client, path, sid, *_ = scenario
    with client() as c:
        body = propose(c, path)
        assert c.post(path+"/confirm", json=body).status_code == 200
        with database() as db:
            db.execute("UPDATE app.verification_session SET state='EXPIRED' WHERE id=%s", (sid,))
        assert c.get(path).status_code == 404
        assert c.request("DELETE", path, json={"revision": 1}).status_code == 200
        assert c.request("DELETE", path, json={"revision": 2}).status_code == 404


def test_revoked_item_cannot_be_served(database, scenario):
    client, path, sid, aid, owner, release = scenario
    with client() as c:
        assert c.post(path+"/confirm", json=propose(c, path)).status_code == 200
        with database() as db:
            db.execute("UPDATE app.knowledge_item SET revoked_at=now() WHERE release_id=%s", (release,))
        reply = c.get(path)
        assert reply.status_code == 422 and "PENDING" not in reply.text
        assert c.request("DELETE",path,json={"revision":1}).status_code == 200



def test_only_live_objects_consume_capacity(database, scenario):
    client,path,sid,aid,owner,release = scenario
    with database() as db:
        for name in "ABCDEFGHI":
            db.execute("INSERT INTO app.context_code VALUES (%s,%s,'ONE',0,'sample')",(release,"TEST"+name))
    with client() as c:
        def request(name, rev, retract=False):
            payload = dict(topic="TEST"+name,object_key="A",code="ONE",revision=rev,retract=retract)
            response = c.post(path+"/proposals",json=payload)
            if response.status_code != 201:
                return response.status_code
            return c.post(path+"/confirm",json=dict(proposal_id=response.json()["proposal_id"],
                          revision=rev,request_id=str(uuid4()))).status_code
        for rev, name in enumerate("ABCDEFGH"):
            assert request(name,rev)==200
        assert request("I",8)==409
        assert request("B",8,True)==200
        assert request("I",9)==200
        assert request("B",10)==409


@pytest.mark.parametrize("stage", ["propose", "confirm"])
def test_replacement_rechecks_the_prior_source(database, scenario, stage):
    client, path, sid, _, _, release = scenario
    with database() as db:
        db.execute("""INSERT INTO app.knowledge_item VALUES (%s,'new','local',repeat('d',64),now(),
                      now()+interval '1 day','fixture',NULL)""", (release,))
        db.execute("""UPDATE app.context_code SET item_id='new' WHERE release_id=%s AND code='DEBITED'""",
                   (release,))
    with client() as c:
        assert c.post(path+"/confirm", json=propose(c, path)).status_code == 200
        if stage == "confirm":
            confirmation = propose(c, path, 1, "DEBITED")
    with database() as db:
        db.execute("UPDATE app.knowledge_item SET revoked_at=now() WHERE release_id=%s AND id='sample'",
                   (release,))
    # Reopen an app instance. DEBITED still has a valid reference, PENDING no longer does.
    with client() as c:
        if stage == "propose":
            reply = c.post(path+"/proposals", json=dict(revision=1, topic="BANK", object_key="A", code="DEBITED"))
        else:
            reply = c.post(path+"/confirm", json=confirmation)
        assert reply.status_code == 422 and "PENDING" not in reply.text
        with database() as db:
            assert db.execute("SELECT revision FROM app.verification_session WHERE id=%s", (sid,)).fetchone()==(1,)
        assert c.request("DELETE", path, json={"revision":1}).status_code == 200


@pytest.mark.parametrize("target,expected", [("release",404), ("item",422), ("session",404), ("proposal",409)])
def test_deadline_during_trace_rolls_back_confirmation(database, scenario, monkeypatch, target, expected):
    client, path, sid, _, _, release = scenario
    with client() as c:
        body = propose(c, path)
        # Make the clock cross the expiry only after recording the proposed success trace.
        sql, key = {
            "release": ("UPDATE app.knowledge_release SET valid_until=clock_timestamp()+interval '1 second' WHERE id=%s", release),
            "item": ("UPDATE app.knowledge_item SET expires_at=clock_timestamp()+interval '1 second' WHERE release_id=%s", release),
            "session": ("UPDATE app.verification_session SET expires_at=clock_timestamp()+interval '1 second' WHERE id=%s", sid),
            "proposal": ("UPDATE app.context_proposal SET expires_at=clock_timestamp()+interval '1 second' WHERE session_id=%s", sid)
        }[target]
        original = psycopg.Cursor.execute
        traces = []

        def stall_trace(cur, query, *args, **kwargs):
            result = original(cur, query, *args, **kwargs)
            if "INSERT INTO app.context_trace" in str(query):
                traces.append(args[0][0])
                original(cur, "SELECT pg_sleep(1.05)")
            return result

        with database() as db:
            db.execute(sql, (key,))
        with monkeypatch.context() as patch:
            patch.setattr(psycopg.Cursor, "execute", stall_trace)
            reply = c.post(path+"/confirm", json=body)
        assert len(traces)==1
        assert reply.status_code == expected
        with database() as db:
            assert not db.execute("SELECT 1 FROM app.context_trace WHERE trace_id=%s",(traces[0],)).fetchone()
            assert db.execute("SELECT revision FROM app.verification_session WHERE id=%s", (sid,)).fetchone()==(0,)
            for name in ("event", "head", "receipt", "outbox"):
                assert not db.execute(f"SELECT 1 FROM app.context_{name} WHERE session_id=%s", (sid,)).fetchone()
        assert c.request("DELETE", path, json={"revision":0}).status_code == 200


def test_local_only_detects_new_unsent_reservation(database, scenario, monkeypatch):
    from phisinglenai.orchestrator import context

    client, path, sid, aid, *_ = scenario
    original = context.apply

    def simulate_unexpected_reservation(cur, *args):
        result = original(cur, *args)
        cur.execute("""INSERT INTO app.llm_reservation(assessment_id,owner_hash,status,prompt_version,model_version)
                       VALUES (%s,repeat('b',64),'RESERVED','test','test')""", (aid,))
        return result

    with client() as c:
        body = propose(c, path)
        with monkeypatch.context() as patch:
            patch.setattr(context, "apply", simulate_unexpected_reservation)
            assert c.post(path+"/confirm", json=body).status_code == 409
        with database() as db:
            assert not db.execute("SELECT 1 FROM app.llm_reservation WHERE assessment_id=%s",(aid,)).fetchone()
            assert db.execute("SELECT revision FROM app.verification_session WHERE id=%s", (sid,)).fetchone()==(0,)
        assert c.post(path+"/confirm", json=body).status_code == 200
