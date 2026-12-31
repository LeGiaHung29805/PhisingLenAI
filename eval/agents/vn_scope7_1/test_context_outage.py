"""Exercise uncertain HTTP outcomes with real transactions and a synthetic owner.

This is an independent fault drill after a 503 was observed in an unpooled run.
It does not establish the cause of that observation.
"""

import runpy
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

import pytest

BACKEND = Path.cwd() / "tests/api/test_context.py"
if not BACKEND.is_file():
    pytest.skip("requires the pinned context backend", allow_module_level=True)
fixtures = runpy.run_path(str(BACKEND))
database = fixtures["database"]
scenario = fixtures["scenario"]
api = fixtures["create_context_app"]
client = fixtures["TestClient"]
pg = fixtures["psycopg"]


@pytest.mark.parametrize("point", ["before_connect", "before_commit", "after_commit"])
def test_ambiguous_confirmation_is_reconciled_only_by_original_receipt(
    database, scenario, point
):
    make, path, sid, aid, owner, release = scenario
    with database() as db:
        for code, slot in [("FEE_DEDUCT", 1), ("CREDITED", 0), ("DISPLAY", 0)]:
            db.execute(
                "INSERT INTO app.context_code VALUES (%s,'INVEST',%s,%s,'sample')",
                (release, code, slot),
            )

    def submit(c, revision, code):
        payload = {
            "revision": revision,
            "topic": "INVEST",
            "object_key": "A",
            "code": code,
        }
        proposal = c.post(path + "/proposals", json=payload)
        assert proposal.status_code == 201
        return {
            "request_id": str(uuid4()),
            "revision": revision,
            "proposal_id": proposal.json()["proposal_id"],
        }

    def check_saved(revision, facts):
        with make() as c:
            response = c.get(path)
            assert response.status_code == 200
            assert response.json()["revision"] == revision
            assert {f["code"] for f in response.json()["facts"]} == facts
        with database() as db:
            for table in ("context_event", "context_receipt", "context_outbox"):
                count = db.execute(
                    pg.sql.SQL(
                        "SELECT count(*) FROM app.{} WHERE session_id=%s"
                    ).format(pg.sql.Identifier(table)),
                    (sid,),
                ).fetchone()
                assert count == (revision,)
            assert db.execute(
                "SELECT p1::text FROM app.assessment WHERE id=%s", (aid,)
            ).fetchone() == ("0.4",)
            assert db.execute(
                "SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s",
                (aid,),
            ).fetchone() == (0,)

    with make() as normal:
        for rev, code in enumerate(["FEE_DEDUCT", "CREDITED"]):
            saved = normal.post(path + "/confirm", json=submit(normal, rev, code))
            assert saved.json() == {"revision": rev + 1, "replayed": False}
        receipt = submit(normal, 2, "DISPLAY")
    check_saved(2, {"FEE_DEDUCT", "CREDITED"})
    attempts = []

    @contextmanager
    def broken():
        attempts.append(point)
        if point == "before_connect":
            raise pg.OperationalError("simulated outage")
        with database() as db, db.transaction():
            yield db
            if point == "before_commit":
                raise pg.OperationalError("simulated outage")
        raise pg.OperationalError("simulated lost acknowledgement")

    app = api(broken, lambda token: owner if token == "fixture" else None)
    with client(app, headers={"Authorization": "Bearer fixture"}) as faulty:
        result = faulty.post(path + "/confirm", json=receipt)
        assert result.status_code == 503
        assert result.json() == {"detail": "context_unavailable"}
        assert result.headers["cache-control"] == "no-store"
        assert result.headers["x-trace-id"]
        assert attempts == [point]
    committed = point == "after_commit"
    check_saved(
        3 if committed else 2, {"FEE_DEDUCT", "DISPLAY" if committed else "CREDITED"}
    )
    with make() as resumed:
        again = resumed.post(path + "/confirm", json=receipt)
        assert again.status_code == 200
        assert again.json() == {"revision": 3, "replayed": committed}
        assert again.headers["x-trace-id"] != result.headers["x-trace-id"]
        duplicate = resumed.post(path + "/confirm", json=receipt)
        assert duplicate.json() == {"revision": 3, "replayed": True}
        conflict = resumed.post(
            path + "/confirm", json={**receipt, "proposal_id": str(uuid4())}
        )
        assert conflict.status_code == 409
    check_saved(3, {"FEE_DEDUCT", "DISPLAY"})
