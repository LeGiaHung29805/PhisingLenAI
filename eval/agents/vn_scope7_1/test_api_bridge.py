"""Opt-in API tests. Run from a clean backend worktree on a disposable cluster."""

import json
import runpy
from pathlib import Path
from uuid import uuid4

import pytest

HERE = Path(__file__).resolve().parent
BACKEND = Path.cwd() / "tests/api/test_context.py"
if not BACKEND.is_file():
    pytest.skip(
        "requires the context backend worktree and test database",
        allow_module_level=True,
    )

bridge = runpy.run_path(str(HERE.parent / "vn_scope2/test_api_bridge.py"))
database = bridge["database"]
scenario = bridge["scenario"]
agent = runpy.run_path(str(HERE / "agent.py"))
known = json.loads((HERE / "pending-dev.json").read_text(encoding="utf8"))


def test_local_http_twelve_topics(database, scenario, monkeypatch):
    """Uvicorn, owner mapping and PostgreSQL, with no external connector."""
    exercise = bridge["test_http_db_context_bridge"]
    monkeypatch.setitem(exercise.__globals__, "engine", agent)
    exercise(database, scenario)


@pytest.mark.parametrize("topic", ["INVEST", "JOB", "RECOVERY"])
def test_confirm_amend_retract_across_clients(database, scenario, topic):
    """A test harness plays the owner, explicitly confirming one proposal at a time."""
    idx = ["INVEST", "JOB", "RECOVERY"].index(topic)
    flow = known["contexts"][idx]
    first, last = (
        (("DISPLAY", "FEE_DEDUCT"), ("CREDITED", "FEE_EXTRA")),
        (("UNPAID", "SAME"), ("PART_PAID", "CHANGED")),
        (("FEE_UNPAID", "ACCESS_DENIED"), ("FEE_UNPAID", "ACCESS_GIVEN")),
    )[idx]
    make, path, sid, aid, _, release = scenario
    roles = agent["schema"][topic]
    with database() as db:
        for code, slot in roles.items():
            db.execute(
                "INSERT INTO app.context_code VALUES (%s,%s,%s,%s,'sample')",
                (release, topic, code, slot),
            )
    revision = 0
    active = {}
    traces = set()

    def read():
        with make() as c:
            response = c.get(path)
            response.raise_for_status()
            assert response.headers["cache-control"] == "no-store"
            rid = response.headers["x-trace-id"]
            assert rid not in traces
            traces.add(rid)
            saved = response.json()
            assert saved["revision"] == revision
            assert all(
                r["topic"] == topic and r["object_key"] == "A" for r in saved["facts"]
            )
            assert {r["code"] for r in saved["facts"]} == set(active.values())
            assert len(saved["facts"]) == len(active)
            assert (
                c.get(path, headers={"Authorization": "Bearer fake-admin"}).status_code
                == 404
            )

    def confirm(code, *, remove=False):
        nonlocal revision
        with make() as c:
            payload = {
                "topic": topic,
                "object_key": "A",
                "revision": revision,
                "code": code,
                "retract": remove,
            }
            res = c.post(path + "/proposals", json=payload)
            assert res.status_code == 201
            proposal = res.json()["proposal_id"]
        read()
        receipt = {
            "proposal_id": proposal,
            "request_id": str(uuid4()),
            "revision": revision,
        }
        with make() as c:
            attempt = c.post(path + "/confirm", json=receipt)
            attempt.raise_for_status()
            revision += 1
            assert attempt.json()["revision"] == revision
            assert c.post(path + "/confirm", json=receipt).json() == {
                "revision": revision,
                "replayed": True,
            }
        if remove:
            assert active.pop(roles[code]) == code
        else:
            active[roles[code]] = code
        read()

    bot = agent["Agent"]("hybrid")
    for t, code in zip(flow[:2], first, strict=True):
        proposed = bot.step(t)
        assert code in proposed["facts"]
        confirm(code)
    if topic != "RECOVERY":
        for t in flow[2:-2]:
            output = bot.step(t)
            assert output["mode"] == "CLARIFY" and not output["facts"]
            read()
        assert revision == 2 and bot.holds
    amended = bot.step(flow[-2])
    assert set(amended["facts"]) == set(last) and not bot.holds
    read()
    for i, code in enumerate(last):
        if first[i] != code:
            confirm(code)
    assert set(bot.step(flow[-1])["facts"]) == set(active.values())
    clarify = known["confirm"][idx][0]
    before = bot.revisions.copy()
    assert bot.step(clarify)["mode"] == "CLARIFY"
    assert bot.revisions == before
    drop = (
        "Tôi xin rút ý về phí.",
        "Tôi xin rút ý về tiền ứng.",
        "Tôi xin rút ý về quyền điều khiển máy.",
    )[idx]
    cleared = bot.step(drop)
    assert cleared["mode"] == "RETRACT"
    (removed,) = set(last) - set(cleared["facts"])
    assert roles[removed] == (0 if topic == "JOB" else 1)
    confirm(removed, remove=True)
    assert set(cleared["facts"]) == set(active.values()) and len(active) == 1
    with database() as db:
        assert db.execute(
            "SELECT count(*) FROM app.context_event WHERE session_id=%s", (sid,)
        ).fetchone() == (revision,)
        assert db.execute(
            "SELECT count(*) FROM app.context_outbox WHERE session_id=%s", (sid,)
        ).fetchone() == (revision,)
        assert db.execute(
            "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
        ).fetchone() == ("0.4",)
        assert db.execute(
            "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s", (aid,)
        ).fetchone() == (0,)
        assert db.execute(
            "SELECT count(*) FROM app.context_trace WHERE trace_id=ANY(%s::uuid[]) AND reservations_before=0 AND reservations_after=0",
            (list(traces),),
        ).fetchone() == (len(traces),)
