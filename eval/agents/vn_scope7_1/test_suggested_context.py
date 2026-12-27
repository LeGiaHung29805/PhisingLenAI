"""Opt-in prediction -> synthetic owner -> API -> PostgreSQL projection check.

No hidden label is used to fill a missing field. All suggestions are determined
from a frozen prediction and the visible state. Refusals mean no confirm call.
"""

import os
import runpy
from pathlib import Path
from uuid import uuid4

import pytest

HERE = Path(__file__).resolve().parent
if not (Path.cwd() / "tests/api/test_context.py").is_file():
    pytest.skip(
        "requires context backend and dedicated cluster", allow_module_level=True
    )
fixture = runpy.run_path(str(HERE / "test_context_replay.py"))
scenario = fixture["scenario"]
database = fixture["database"]
cluster = fixture["cluster"]
lab = runpy.run_path(str(HERE / "proposals.py"))
schema = lab["SCHEMA"]
dialogs = lab["dialogs"]()
repair = os.environ.get("VN71_MANUAL_LAB") == "disposable"
manual = runpy.run_path(str(HERE / "manual_repair.py")) if repair else None
policies = ("verify_each",) if repair else lab["POLICIES"]


@pytest.fixture(scope="module")
def verified():
    """Recompute from text in the isolated child, including retrieval traces."""
    batch = [
        {"id": str(i), "turns": [r["text"] for r in seq]}
        for i, seq in enumerate(dialogs)
    ]
    outputs, traces = lab["M"]["predict"](batch, "hybrid")
    for i, seq in enumerate(dialogs):
        for row, answer, trace in zip(
            seq, outputs[str(i)], traces[str(i)], strict=True
        ):
            assert {
                key: row["VN71"][key] for key in ("topic", "mode", "facts", "reply")
            } == answer
            assert row["retrieval"] == trace
    assert lab["report"]() == lab["M"]["load"](lab["TARGET"])
    if manual:
        assert manual["report"]() == lab["M"]["load"](manual["TARGET"])
    return True


@pytest.mark.parametrize("policy", policies)
@pytest.mark.parametrize(
    "dialogue", dialogs, ids=[seq[0]["pair"] + "-" + seq[0]["side"] for seq in dialogs]
)
def test_projection_from_real_predictions(
    database, scenario, dialogue, policy, verified
):
    assert verified
    stats, plan = lab["scenario"](dialogue, "VN71", policy)
    make, path, sid, aid, _, release = scenario
    # Only install the test codes for subjects with a generated offer.
    topics = {p[0] for changes, _ in plan for p in changes}
    if manual:
        topics.add(manual["owner_choice"](dialogue)[0])
    with database() as db:
        for topic in sorted(topics):
            for code, slot in schema[topic].items():
                db.execute(
                    "INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'sample') ON CONFLICT DO NOTHING",
                    (release, topic, code, slot),
                )
    traces = set()
    history = []
    active = {}

    def checked(resp, status=200):
        assert resp.status_code == status
        assert resp.headers["cache-control"] == "no-store"
        rid = resp.headers["x-trace-id"]
        assert rid not in traces
        traces.add(rid)
        return resp.json()

    def read(client):
        view = checked(client.get(path))
        assert view["revision"] == len(history) and view["release"] == release
        assert len(view["facts"]) == len(active)
        assert sorted(
            (f["topic"], f["object_key"], f["code"]) for f in view["facts"]
        ) == sorted((topic, "A", code) for (topic, _), code in active.items())

        return view

    with make() as client:
        for changes, projection in plan:
            for topic, code, retract, prior, approved in changes:
                revision = len(history)
                key = (topic, schema[topic][code])
                assert active.get(key) == prior
                body = {
                    "topic": topic,
                    "object_key": "A",
                    "code": code,
                    "revision": revision,
                    "retract": retract,
                }
                receipt = checked(client.post(path + "/proposals", json=body), 201)
                assert receipt["replaces"] == prior and receipt["revision"] == revision
                read(client)
                if not approved:
                    continue
                confirm = {
                    "request_id": str(uuid4()),
                    "revision": revision,
                    "proposal_id": receipt["proposal_id"],
                }
                for replayed in (False, True):
                    assert checked(client.post(path + "/confirm", json=confirm)) == {
                        "revision": revision + 1,
                        "replayed": replayed,
                    }
                if retract:
                    assert active.pop(key) == code
                else:
                    active[key] = code
                op = "RETRACT" if retract else "REPLACE" if prior else "SET"
                history.append(
                    (revision + 1, topic, key[1], None if retract else code, op)
                )
            assert active == projection
            read(client)
    with make() as fresh:
        view = read(fresh)
    assert len(history) == stats["confirmations"]
    assert len(traces) == len(dialogue) + 1 + 2 * stats["proposals"] + 2 * len(history)
    if manual:
        # An explicit owner action after the original end point. Only re-read
        # committed codes are available to a new Agent for this recap.
        def extract(body):
            return {
                (r["topic"], schema[r["topic"]][r["code"]]): r["code"]
                for r in body["facts"]
            }

        choice = manual["owner_choice"](dialogue)
        topic, field, _ = choice
        key = (topic, field)
        op, payload = manual["preview"](
            extract(view),
            choice,
            revision=len(history),
            seen=view["revision"],
            authorized=True,
            current=True,
            confirmed=True,
        )
        if payload is not None:
            with make() as control:
                receipt = checked(control.post(path + "/proposals", json=payload), 201)
                assert active.get(key) == receipt["replaces"]
                read(control)
                revision = len(history)
                confirm = {
                    "revision": revision,
                    "request_id": str(uuid4()),
                    "proposal_id": receipt["proposal_id"],
                }
                for duplicate in (False, True):
                    assert checked(control.post(path + "/confirm", json=confirm)) == {
                        "revision": revision + 1,
                        "replayed": duplicate,
                    }
                if op == "RETRACT":
                    assert active.pop(key) == payload["code"]
                else:
                    active[key] = payload["code"]
                history.append((revision + 1, topic, field, active.get(key), op))
        with make() as other:
            final = read(other)
        outcome = manual["render"](
            topic, extract(final), authorized=True, current=True, pending=False
        )
        assert set(outcome["facts"]) == set(active.values())
        row = dialogue[-1]
        failed = not manual["check_reply"](row["gold"], outcome)
        remaining = lab["M"]["load"](manual["TARGET"])["remaining"]
        assert failed == any(
            r["pair"] == row["pair"] and r["side"] == row["side"] for r in remaining
        )
        assert len(history) == stats["confirmations"] + int(payload is not None)
        assert len(traces) == len(dialogue) + 2 + 2 * stats["proposals"] + 2 * stats[
            "confirmations"
        ] + 4 * int(payload is not None)
    with database() as db:
        assert (
            db.execute(
                "SELECT revision,topic,slot,code,op FROM app.context_event WHERE session_id=%s ORDER BY revision",
                (sid,),
            ).fetchall()
            == history
        )
        for table in ("context_outbox", "context_receipt"):
            assert db.execute(
                f"SELECT revision FROM app.{table} WHERE session_id=%s ORDER BY revision",
                (sid,),
            ).fetchall() == [(r[0],) for r in history]
        assert db.execute(
            "SELECT count(*) FROM app.context_trace WHERE trace_id=ANY(%s::uuid[]) AND route='LOCAL_ONLY' AND reservations_before=0 AND reservations_after=0",
            (list(traces),),
        ).fetchone() == (len(traces),)
        assert db.execute(
            "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
        ).fetchone() == ("0.4",)
        assert db.execute(
            "SELECT id FROM app.evidence WHERE assessment_id=%s", (aid,)
        ).fetchall() == [("E1",)]
        assert db.execute(
            "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s", (aid,)
        ).fetchone() == (0,)
