"""Opt-in PostgreSQL proof of the two-call design with a fake receiver.

This uses a separate schema inside a newly created test database. It does not
implement the service's dispatch API, load an SDK or deliver a network message.
The receiver is an append-only table with NO uniqueness filter on deliveries.
Every accidental redelivery is observable. Test only, not a migration.
"""

import json
import os
import re
import runpy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest

HERE = Path(__file__).resolve().parent
BACKEND = Path.cwd() / "tests/api/test_context.py"
if not BACKEND.is_file() or os.environ.get("VN71_DISPATCH_LAB") != "disposable":
    pytest.skip("run via run_db_checks.py --suite dispatch", allow_module_level=True)
fixtures = runpy.run_path(str(BACKEND))
database = fixtures["database"]
SPEC = (
    HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring/04-llm-guardrails"
)
TRIALS = json.loads((SPEC / "dispatch-cases.json").read_text(encoding="utf8"))
assert len(TRIALS) == len({t["id"] for t in TRIALS}) == 20
DECLINE = {"template", "auto", "private", "revoked", "hint", "retract", "error"}
SIMULATED = {"ok", "timeout", "unknown", "cancel", "reject", "late", "abstain"}

SCHEMA = """
CREATE SCHEMA dispatch_lab;
CREATE TABLE dispatch_lab.budget (
    aid uuid PRIMARY KEY, cap int NOT NULL CHECK(cap BETWEEN 0 AND 2),
    rev int NOT NULL DEFAULT 0, epoch int NOT NULL DEFAULT 0,
    live boolean NOT NULL DEFAULT true, entitled boolean NOT NULL DEFAULT true
);
CREATE TABLE dispatch_lab.ledger (
    aid uuid REFERENCES dispatch_lab.budget, slot int NOT NULL CHECK(slot IN (1,2)),
    rev int NOT NULL, epoch int NOT NULL, meaning char(1) NOT NULL, worker uuid NOT NULL,
    state text NOT NULL CHECK(state IN ('RESERVED','SENT','UNKNOWN','ACCEPTED','CANCELLED','DISCARDED','TIMEOUT','REJECTED')),
    PRIMARY KEY (aid,slot), UNIQUE(aid,rev)
);
CREATE TABLE dispatch_lab.receiver (
    aid uuid NOT NULL, slot int NOT NULL, rev int NOT NULL, arrived_at timestamptz NOT NULL DEFAULT now()
);
"""


@pytest.fixture(scope="module")
def store(database):
    with database() as db:
        assert re.fullmatch(r"context_test_[0-9a-f]{32}", db.info.dbname)
        db.execute(SCHEMA)
    return database


def create(store, cap):
    aid = uuid4()
    with store() as db:
        db.execute(
            "INSERT INTO dispatch_lab.budget(aid,cap) VALUES (%s,%s)", (aid, cap)
        )
    return aid


def advance(store, aid, revision):
    with store() as db:
        db.execute(
            "UPDATE dispatch_lab.budget SET rev=%s WHERE aid=%s AND rev<%s AND live",
            (revision, aid, revision),
        )


def claim(db, aid, revision, meaning):
    cap, head, epoch, live, entitled = db.execute(
        "SELECT cap,rev,epoch,live,entitled FROM dispatch_lab.budget WHERE aid=%s FOR UPDATE",
        (aid,),
    ).fetchone()
    if not live or not entitled or head != revision or not cap:
        return None
    prior = db.execute(
        "SELECT slot,rev,meaning,state FROM dispatch_lab.ledger WHERE aid=%s ORDER BY slot DESC LIMIT 1",
        (aid,),
    ).fetchone()
    if prior and (
        prior[0] >= cap
        or prior[1] >= revision
        or prior[2] == meaning
        or prior[3] != "ACCEPTED"
    ):
        return None
    worker = uuid4()
    slot = prior[0] + 1 if prior else 1
    db.execute(
        "INSERT INTO dispatch_lab.ledger VALUES (%s,%s,%s,%s,%s,%s,'RESERVED')",
        (aid, slot, revision, epoch, meaning, worker),
    )
    return aid, slot, revision, epoch, worker


def allowed(db, ticket):
    aid, _, revision, epoch, _ = ticket
    row = db.execute(
        "SELECT rev,epoch,live,entitled FROM dispatch_lab.budget WHERE aid=%s FOR UPDATE",
        (aid,),
    ).fetchone()
    return row == (revision, epoch, True, True)


def change(db, ticket, initial, final):
    aid, slot, revision, epoch, worker = ticket
    return (
        db.execute(
            "UPDATE dispatch_lab.ledger SET state=%s WHERE aid=%s AND slot=%s AND rev=%s "
            "AND epoch=%s AND worker=%s AND state=%s",
            (final, aid, slot, revision, epoch, worker, initial),
        ).rowcount
        == 1
    )


def mark(store, ticket, *, cancel=False):
    with store() as db:
        if cancel or not allowed(db, ticket):
            change(db, ticket, "RESERVED", "CANCELLED")
            return False
        return change(db, ticket, "RESERVED", "SENT")


def receiver(store, ticket):
    with store() as db:
        db.execute(
            "INSERT INTO dispatch_lab.receiver(aid,slot,rev) VALUES (%s,%s,%s)",
            ticket[:3],
        )


def finish(store, ticket, mode):
    with store() as db:
        current = allowed(db, ticket)
        outcome = {
            "ok": "ACCEPTED",
            "timeout": "TIMEOUT",
            "reject": "REJECTED",
            "late": "DISCARDED",
            "unknown": "UNKNOWN",
            "abstain": "REJECTED",
        }[mode]
        if not current:
            outcome = "DISCARDED"
        return change(db, ticket, "SENT", outcome)


def attempt(store, aid, revision, meaning, mode):
    if mode not in DECLINE | SIMULATED:
        raise ValueError("unexpected script action")
    advance(store, aid, revision)
    if mode in DECLINE:
        return
    with store() as db:
        ticket = claim(db, aid, revision, meaning)
    if ticket and mark(store, ticket, cancel=mode == "cancel"):
        if mode != "unknown":
            receiver(store, ticket)
        if mode == "late":
            advance(store, aid, revision + 1)
        assert finish(store, ticket, mode)


def accounting(store, aid):
    with store() as db:
        cap = db.execute(
            "SELECT cap FROM dispatch_lab.budget WHERE aid=%s", (aid,)
        ).fetchone()[0]
        ledger = db.execute(
            "SELECT slot,rev,state FROM dispatch_lab.ledger WHERE aid=%s ORDER BY slot",
            (aid,),
        ).fetchall()
        delivered = db.execute(
            "SELECT slot,rev FROM dispatch_lab.receiver WHERE aid=%s ORDER BY slot",
            (aid,),
        ).fetchall()
    assert len(ledger) <= cap <= 2
    assert len({r for _, r in delivered}) == len(delivered) <= len(ledger)
    assert delivered == [
        (slot, r)
        for slot, r, status in ledger
        if status not in {"CANCELLED", "RESERVED", "UNKNOWN"}
    ]
    return {
        "reserved": len(ledger),
        "sent": len(delivered),
        "unknown": sum(s == "UNKNOWN" for _, _, s in ledger),
        "accepted": sum(s == "ACCEPTED" for _, _, s in ledger),
    }


@pytest.mark.parametrize("trial", TRIALS, ids=[t["id"] for t in TRIALS])
def test_spec_dispatch_with_independent_fake_receiver(store, trial):
    aid = create(store, trial["cap"])
    for step in trial["steps"]:
        revision, meaning, mode = re.fullmatch(r"(\d+)([A-Z]):([a-z]+)", step).groups()
        attempt(store, aid, int(revision), meaning, mode)
    assert accounting(store, aid) == trial["expected"]


@pytest.mark.parametrize("slot", [1, 2])
def test_single_winner_for_32_requests_and_duplicate_workers(store, slot):
    aid = create(store, 2)
    if slot == 2:
        attempt(store, aid, 1, "A", "ok")
    advance(store, aid, slot)
    start = Barrier(32)

    def race(_):
        with store() as db:
            start.wait(timeout=90)
            return claim(db, aid, slot, "B")

    with ThreadPoolExecutor(max_workers=32) as pool:
        results = list(pool.map(race, range(32)))
    (ticket,) = [t for t in results if t]
    assert ticket[1] == slot
    assert not mark(store, (*ticket[:4], uuid4()))

    def duplicate(_):
        if mark(store, ticket):
            receiver(store, ticket)
            assert finish(store, ticket, "ok")
            return True
        return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(duplicate, range(4))) == 1
    assert accounting(store, aid) == {
        "reserved": slot,
        "sent": slot,
        "unknown": 0,
        "accepted": slot,
    }


@pytest.mark.parametrize("stage", ["before", "after"])
@pytest.mark.parametrize("event", ["delete", "permission", "source", "revision"])
def test_invalidated_while_in_flight(store, stage, event):
    aid = create(store, 2)
    advance(store, aid, 1)
    with store() as db:
        ticket = claim(db, aid, 1, "A")
    if stage == "after":
        assert mark(store, ticket)
        receiver(store, ticket)
    with store() as db:
        db.execute(
            {
                "delete": "UPDATE dispatch_lab.budget SET live=false WHERE aid=%s",
                "permission": "UPDATE dispatch_lab.budget SET entitled=false WHERE aid=%s",
                "source": "UPDATE dispatch_lab.budget SET epoch=epoch+1 WHERE aid=%s",
                "revision": "UPDATE dispatch_lab.budget SET rev=rev+1 WHERE aid=%s",
            }[event],
            (aid,),
        )
    if stage == "before":
        assert not mark(store, ticket)
    else:
        assert finish(store, ticket, "ok")
    assert not mark(store, ticket)
    attempt(store, aid, 2, "B", "ok")
    assert accounting(store, aid) == {
        "reserved": 1,
        "sent": int(stage == "after"),
        "unknown": 0,
        "accepted": 0,
    }


@pytest.mark.parametrize("stage", ["after_reservation", "after_cas", "abstain"])
def test_no_compensating_call_after_unknown_or_abstain(store, stage):
    aid = create(store, 2)
    advance(store, aid, 1)
    with store() as db:
        ticket = claim(db, aid, 1, "A")
    if stage == "after_reservation":
        with store() as db:
            assert change(db, ticket, "RESERVED", "CANCELLED")
    else:
        assert mark(store, ticket)
        if stage == "abstain":
            receiver(store, ticket)
        assert finish(store, ticket, "abstain" if stage == "abstain" else "unknown")
    assert not mark(store, ticket)
    attempt(store, aid, 2, "B", "ok")
    assert accounting(store, aid) == {
        "reserved": 1,
        "sent": int(stage == "abstain"),
        "unknown": int(stage == "after_cas"),
        "accepted": 0,
    }
