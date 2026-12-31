"""Exercise confirmed codes for every locked VN7.1 conversation on the context API.

This is a storage test. The fixture acts as the owner and selects *gold* actions.
No conversation text or labels are sent to the Agent here. A good database score
cannot compensate for a wrong prediction in the separate, blinded evaluation.
"""

import json
import os
import runpy
from contextlib import contextmanager
from itertools import cycle
from pathlib import Path
from uuid import uuid4

import pytest

HERE = Path(__file__).resolve().parent
BACKEND = Path.cwd() / "tests/api/test_context.py"
if not BACKEND.is_file():
    pytest.skip(
        "requires context worktree and disposable cluster", allow_module_level=True
    )
fixtures = runpy.run_path(str(BACKEND))
cluster = fixtures["database"]
scenario = fixtures["scenario"]
seal = runpy.run_path(str(HERE / "seal.py"))
seal["verify"]("freeze.json")
seal["verify"]("data.lock.json")
slots = runpy.run_path(str(HERE / "agent.py"))["schema"]
labels = json.loads((HERE / "oracle.json").read_text(encoding="utf-8"))
assert len(labels) == 480
assert sum(len(row["expected"]) for row in labels) == 2310


@pytest.fixture(scope="module")
def database(cluster):
    # Each request still commits or rolls back its own transaction. The paired
    # clients alternate between two actual PostgreSQL sessions. No retry here.
    if os.environ.get("VN71_DB_CONNECTIONS") != "pair":
        yield cluster
        return
    with cluster() as left, cluster() as right:
        assert left.info.backend_pid != right.info.backend_pid
        borrow = cycle((left, right))

        @contextmanager
        def connect():
            db = next(borrow)
            assert db.info.transaction_status.name == "IDLE"
            try:
                yield db
                db.commit()
            except BaseException:
                db.rollback()
                raise
            assert db.info.transaction_status.name == "IDLE"

        yield connect


def change(old, new):
    changed = [key for key in old.keys() | new.keys() if old.get(key) != new.get(key)]
    if not changed:
        return None
    (key,) = changed
    return (new.get(key) or old[key], key not in new, old.get(key))


@pytest.mark.parametrize("record", labels, ids=[row["id"] for row in labels])
def test_confirmed_codes_only(database, scenario, record):
    make, path, sid, aid, _, release = scenario
    group = record["group"]
    roles = slots[group]
    with database() as db:
        for code, slot in roles.items():
            db.execute(
                "INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'sample')",
                (release, group, code, slot),
            )
    state = {}
    revision = 0
    traces = set()
    ops = []

    def request(response, status=200):
        assert response.status_code == status
        assert response.headers["cache-control"] == "no-store"
        trace = response.headers["x-trace-id"]
        assert trace not in traces
        traces.add(trace)
        return response.json()

    def read(client):
        response = request(client.get(path))
        assert response["revision"] == revision
        assert response["release"] == release
        facts = response["facts"]
        assert len(facts) == len(state)
        assert all(x["topic"] == group and x["object_key"] == "A" for x in facts)
        assert {x["code"] for x in facts} == set(state.values())

    expected = record["expected"]
    with make() as client:
        for i, turn in enumerate(expected):
            if turn["mode"] in {"CLARIFY", "OTHER"}:
                assert not turn["facts"]
                target = state
            else:
                assert turn["topic"] == group and turn["mode"] in {"ANSWER", "RETRACT"}
                target = {roles[code]: code for code in turn["facts"]}
                assert len(target) == len(turn["facts"])
            delta = change(state, target)
            if delta is not None:
                code, retract, previous = delta
                assert retract == (turn["mode"] == "RETRACT")
                form = {
                    "topic": group,
                    "object_key": "A",
                    "code": code,
                    "revision": revision,
                    "retract": retract,
                }
                proposal = request(client.post(path + "/proposals", json=form), 201)
                assert proposal["revision"] == revision
                assert proposal["replaces"] == previous
                read(client)
                receipt = {
                    "request_id": str(uuid4()),
                    "proposal_id": proposal["proposal_id"],
                    "revision": revision,
                }
                for replayed in (False, True):
                    reply = request(client.post(path + "/confirm", json=receipt))
                    assert reply == {"revision": revision + 1, "replayed": replayed}
                ops.append("RETRACT" if retract else "REPLACE" if previous else "SET")
                state = target
                revision += 1
            if i == len(expected) - 1:
                assert delta is None and turn["mode"] == "ANSWER"
                with make() as fresh:
                    read(fresh)
                    denied = fresh.get(
                        path, headers={"Authorization": "Bearer fake-admin"}
                    )
                    assert denied.status_code == 404 and "facts" not in denied.json()
                    assert denied.headers["x-trace-id"] not in traces
            else:
                read(client)
    assert len(traces) == len(expected) + 12
    assert revision == 3 and ops[:2] == ["SET", "SET"]
    assert ops[2] == ("RETRACT" if len(state) == 1 else "REPLACE")
    with database() as db:
        assert db.execute(
            "SELECT revision,op FROM app.context_event WHERE session_id=%s ORDER BY revision",
            (sid,),
        ).fetchall() == list(enumerate(ops, 1))
        assert db.execute(
            "SELECT revision,kind FROM app.context_outbox WHERE session_id=%s ORDER BY revision",
            (sid,),
        ).fetchall() == [(r, "INVALIDATE") for r in (1, 2, 3)]
        assert db.execute(
            "SELECT count(*) FROM app.context_trace WHERE trace_id=ANY(%s::uuid[]) "
            "AND route='LOCAL_ONLY' AND reservations_before=0 AND reservations_after=0",
            (list(traces),),
        ).fetchone() == (len(traces),)
        assert db.execute(
            "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
        ).fetchone() == ("0.4",)
        assert db.execute(
            "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s", (aid,)
        ).fetchone() == (0,)
