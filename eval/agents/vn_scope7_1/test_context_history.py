"""Cross-client, two-owner checks against the pinned context API and a disposable DB.

Only the seed codes below are installed in the fixture. They are a reversible
adapter for 002's letters-only ABI, not a publication of the question bank.
"""

import json
import os
import re
import runpy
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import UUID, uuid4

import pytest

HERE = Path(__file__).resolve().parent
BACKEND = Path.cwd() / "tests/api/test_context.py"
if not BACKEND.is_file():
    pytest.skip(
        "requires the context backend and test database", allow_module_level=True
    )
fixtures = runpy.run_path(str(BACKEND))
database = fixtures["database"]
scenario = fixtures["scenario"]
api = fixtures["create_context_app"]
pg = fixtures["psycopg"]
Client = fixtures["TestClient"]
SPEC = HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring"
SLOTS = {"ORDER": 0, "PAID": 1, "CTX_R03": 2, "CHECK_PATH": 3}
OPTIONS = {
    "Q17_PENDING": "ORDER_PENDING",
    "Q17_NONE": "ORDER_NONE",
    "Q13_PARTIAL": "PAID_PARTIAL",
    "Q13_NOT_DONE": "PAID_NOT_DONE",
    "Q03_NO": "CODE_NO",
    "Q03_UNKNOWN": "CODE_UNKNOWN",
    "Q11_SAME": "PATH_SAME",
}


def load(name):
    return json.loads((SPEC / name).read_text(encoding="utf8"))


def mapping():
    rows = load("02-agent-rules-risk/questions.json")["items"]
    by_key = {r["code"]: r["write"] for q in rows for r in q["options"]}
    assert len(set(OPTIONS.values())) == len(OPTIONS)
    return {wire: by_key[name] for name, wire in OPTIONS.items()}


def view(response, revision, release, expected, definitions):
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    obj = response.json()
    assert obj["revision"] == revision and obj["release"] == release
    assert len(obj["facts"]) == len(expected)
    assert all(r["topic"] == "HISTORY" and r["object_key"] == "A" for r in obj["facts"])
    result = [definitions[r["code"]] for r in obj["facts"]]
    assert {v["key"]: v["value"] for v in result} == expected


def reload_heads():
    # A new Python process, new FastAPI app and new PostgreSQL session.
    data = json.loads(sys.stdin.buffer.read())
    name = data["database"]
    if not re.fullmatch("context_test_[0-9a-f]{32}", name):
        raise ValueError("invalid disposable database")

    def connect():
        return pg.connect(
            os.environ["CONTEXT_TEST_DSN"], dbname=name, connect_timeout=4
        )

    principals = {k: UUID(v["owner"]) for k, v in data["people"].items()}
    app = api(connect, principals.get)
    with Client(app) as client:
        for key, user in data["people"].items():
            for token in principals:
                response = client.get(
                    user["path"], headers={"Authorization": "Bearer " + token}
                )
                if token == key:
                    view(
                        response,
                        user["revision"],
                        user["release"],
                        user["facts"],
                        mapping(),
                    )
                else:
                    assert (
                        response.status_code == 404 and "facts" not in response.json()
                    )
    print("two isolated owners")


def post(client, path, revision, code, retract=False):
    form = {
        "topic": "HISTORY",
        "object_key": "A",
        "code": code,
        "revision": revision,
        "retract": retract,
    }
    result = client.post(path + "/proposals", json=form)
    assert result.status_code == 201 and result.json()["revision"] == revision
    return {
        "request_id": str(uuid4()),
        "proposal_id": result.json()["proposal_id"],
        "revision": revision,
    }


def install(db, release):
    for code, definition in mapping().items():
        db.execute(
            "INSERT INTO app.context_code VALUES (%s,'HISTORY',%s,%s,'sample')",
            (release, code, SLOTS[definition["key"]]),
        )


def test_two_owner_history_and_application_restart(database, scenario):
    history = load("03-knowledge-rag/context-history.json")
    assert history["scope"] == "OFFLINE_ONLY"
    assert [x["id"] for x in history["items"]] == [f"H{i:02}" for i in range(1, 11)]
    other = fixtures["scenario"].__wrapped__(database)
    sessions = {"V1": scenario, "V2": other}
    people = {
        k: {"path": p, "owner": str(o), "release": rel, "revision": 0, "facts": {}}
        for k, (_, p, _, _, o, rel) in sessions.items()
    }
    with database() as db:
        name = db.info.dbname
        for user in people.values():
            install(db, user["release"])
    definitions = mapping()
    previous = {}
    events = {}
    for row in history["items"]:
        who = row["session"]
        user = people[who]
        make, path, sid, aid, _, _ = sessions[who]
        changed = OPTIONS[row["option"]] if row["option"] else previous[row["previous"]]
        previous[row["id"]] = changed
        with make() as c:
            receipt = post(c, path, user["revision"], changed, row["op"] == "RETRACT")
            view(
                c.get(path),
                user["revision"],
                user["release"],
                user["facts"],
                definitions,
            )
            answer = c.post(path + "/confirm", json=receipt)
            assert answer.status_code == 200
            assert answer.json() == {"revision": row["revision"], "replayed": False}
        user["revision"] = row["revision"]
        user["facts"] = row["expected"]
        for person in sessions:
            with sessions[person][0]() as other_client:
                current = people[person]
                view(
                    other_client.get(current["path"]),
                    current["revision"],
                    current["release"],
                    current["facts"],
                    definitions,
                )
                if who != person:
                    denied = other_client.get(path)
                    assert denied.status_code == 404 and "facts" not in denied.json()
        with database() as db:
            record = db.execute(
                "SELECT event_id,previous_id,op,code FROM app.context_event "
                "WHERE session_id=%s AND revision=%s",
                (sid, row["revision"]),
            ).fetchone()
            assert record[1:] == (
                events.get(row["previous"]),
                row["op"],
                None if row["op"] == "RETRACT" else changed,
            )
            events[row["id"]] = record[0]
            assert db.execute(
                "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
            ).fetchone() == ("0.4",)
            assert db.execute(
                "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s",
                (aid,),
            ).fetchone() == (0,)
    child = subprocess.run(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--read-only"],
        text=True,
        input=json.dumps({"database": name, "people": people}),
        capture_output=True,
        check=False,
        timeout=90,
    )
    assert child.returncode == 0 and child.stdout.strip() == "two isolated owners"


def test_other_user_cannot_read_mutate_replay_or_delete_context(database, scenario):
    make, path, sid, aid, owner, release = scenario
    with database() as db:
        install(db, release)
    other = fixtures["scenario"].__wrapped__(database)
    assert other[4] != owner
    with make() as c, other[0]() as peer:
        receipt = post(c, path, 0, "PAID_PARTIAL")
        for before in (True, False):
            for method, suffix, body in (
                ("GET", "", None),
                (
                    "POST",
                    "/proposals",
                    {
                        "topic": "HISTORY",
                        "object_key": "A",
                        "code": "PAID_NOT_DONE",
                        "revision": int(not before),
                    },
                ),
                ("POST", "/confirm", receipt),
                ("DELETE", "", {"revision": int(not before)}),
            ):
                denied = peer.request(
                    method, path + suffix, **({"json": body} if body else {})
                )
                assert denied.status_code == 404
                assert denied.json() == {"detail": "unavailable"}
                assert denied.headers["cache-control"] == "no-store"
            if before:
                assert c.post(path + "/confirm", json=receipt).status_code == 200
        view(c.get(path), 1, release, {"PAID": "PARTIAL"}, mapping())
        assert c.request("DELETE", path, json={"revision": 1}).status_code == 200
        for client in (c, peer):
            assert client.get(path).status_code == 404
            assert client.post(path + "/confirm", json=receipt).status_code == 404
    with database() as db:
        for table in (
            "context_head",
            "context_proposal",
            "context_event",
            "context_receipt",
        ):
            assert db.execute(
                pg.sql.SQL("SELECT count(*) FROM app.{} WHERE session_id=%s").format(
                    pg.sql.Identifier(table)
                ),
                (sid,),
            ).fetchone() == (0,)
        assert db.execute(
            "SELECT revision,kind FROM app.context_outbox WHERE session_id=%s", (sid,)
        ).fetchall() == [(2, "PURGE")]
        assert db.execute(
            "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
        ).fetchone() == ("0.4",)


def test_two_tabs_same_head_outbox_rollback_then_once(database, scenario):
    make, path, sid, aid, _, release = scenario
    with database() as db:
        install(db, release)
    with make() as c:
        receipt = post(c, path, 0, "PAID_PARTIAL")
        assert c.post(path + "/confirm", json=receipt).status_code == 200
        current = post(c, path, 1, "PAID_NOT_DONE")
        with database() as db:
            db.execute(
                "INSERT INTO app.context_outbox(event_id,session_id,revision,kind) VALUES (%s,%s,2,'INVALIDATE')",
                (uuid4(), sid),
            )
        failure = c.post(path + "/confirm", json=current)
        assert failure.status_code == 503 and failure.json() == {
            "detail": "context_unavailable"
        }
        view(c.get(path), 1, release, {"PAID": "PARTIAL"}, mapping())
        with database() as db:
            assert db.execute(
                "SELECT count(*) FROM app.context_receipt WHERE session_id=%s", (sid,)
            ).fetchone() == (1,)
            assert (
                db.execute(
                    "DELETE FROM app.context_outbox WHERE session_id=%s AND revision=2",
                    (sid,),
                ).rowcount
                == 1
            )
    barrier = Barrier(2)

    def confirm(item):
        with make() as tab:
            barrier.wait(timeout=30)
            return tab.post(path + "/confirm", json=item)

    attempts = [current, {**current, "request_id": str(uuid4())}]
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(confirm, attempts))
    assert sorted(r.status_code for r in responses) == [200, 409]
    winner = next(i for i, r in enumerate(responses) if r.status_code == 200)
    assert responses[winner].json() == {"revision": 2, "replayed": False}
    with make() as c:
        assert c.post(path + "/confirm", json=attempts[winner]).json() == {
            "revision": 2,
            "replayed": True,
        }
        view(c.get(path), 2, release, {"PAID": "NOT_DONE"}, mapping())
    with database() as db:
        assert db.execute(
            "SELECT revision,op FROM app.context_event WHERE session_id=%s ORDER BY revision",
            (sid,),
        ).fetchall() == [(1, "SET"), (2, "REPLACE")]
        assert db.execute(
            "SELECT revision,kind FROM app.context_outbox WHERE session_id=%s ORDER BY revision",
            (sid,),
        ).fetchall() == [(1, "INVALIDATE"), (2, "INVALIDATE")]
        assert db.execute(
            "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
        ).fetchone() == ("0.4",)
        assert db.execute(
            "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s", (aid,)
        ).fetchone() == (0,)


if __name__ == "__main__" and sys.argv[1:] == ["--read-only"]:
    reload_heads()
