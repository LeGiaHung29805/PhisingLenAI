"""Independent, delayed, aggregate-only reports. Never open the ML test split here."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

import pytest
from sqlalchemy import text

from phisinglenai.observability.audit import digest
from phisinglenai.observability.reports import quality, stability
from tests.integration.test_access import error, identity
from tests.integration.test_operations import ADMIN, MON, command, ok
from tests.integration.test_orchestrator import case
from tests.integration.test_trace_detail import grant, ticket


def test_calibration_average_precision_ties_and_reproducible_group_sampling():
    y = [(0.1, False, str(i)) for i in range(10)] + [(0.9, True, str(i)) for i in range(10)]
    values = quality(y, 0.5)
    assert values["recall"] == values["pr_auc"] == values["macro_f1"] == 1
    assert (
        values["fpr"] == 0
        and values["brier"] == pytest.approx(0.01)
        and values["ece"] == pytest.approx(0.1)
    )
    assert (
        values["ci95"]["recall"] == [1, 1] and quality(list(reversed(y)), 0.5)["ci95"] == values["ci95"]
    )
    assert quality([(0.5, True, "1"), (0.5, False, "2")], 0.6)["pr_auc"] == 0.5
    assert quality([(0.98, True, "1")], None)["recall"] is None
    assert quality([(0.98, True, "1")], 0.5)["fpr"] is None
    assert stability([0.01 + i * 0.1 for i in range(10)], [1] * 10) == pytest.approx(0)
    assert stability([1.0] * 100, [10] * 10) > 0
    assert stability([], [0] * 10) is None


def seed(case, day, auditor, verifier, start, count):
    with case.db.owner.connect() as db:
        for i in range(start, start + count):
            uid = uuid4()
            snap = uuid4()
            aid = uuid4()
            db.execute("INSERT INTO app.principal(id,subject) VALUES (%s,%s)", (uid, str(uid)))
            db.execute(
                """INSERT INTO app.snapshot VALUES
                (%s,%s,'https://synthetic.example','synthetic.example',repeat('a',64),null,null,
                %s,now()+interval '1 day','{"dom":false}','v1')""",
                (snap, uid, day),
            )
            db.execute(
                """INSERT INTO app.assessment VALUES
                (%s,%s,%s,gen_random_uuid(),'B1',%s,'v1',%s,'B1','VERIFY',2,%s)""",
                (aid, uid, snap, case.release, 0.9 if i % 2 else 0.1, day),
            )
            db.execute(
                """INSERT INTO app.reviewed_outcome VALUES
                (%s,%s,%s,'INDEPENDENT_REVIEW',%s,%s,%s)""",
                (aid, bool(i % 2), day + timedelta(hours=1), f"{i:064x}", auditor, verifier),
            )


def test_small_cells_and_one_use_verified_export(case, identity):
    owner, auditor = grant(case, identity, "AUDITOR")
    verifier, ml = grant(case, identity, "ML_ENGINEER")
    _, support = grant(case, identity, "SUPPORT")
    _, other = grant(case, identity, "AUDITOR")
    today = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    day = today - timedelta(days=1)
    params = {"from": day.isoformat(), "to": today.isoformat()}
    body = command(reason="QUALITY_AUDIT", start=params["from"], end=params["to"])
    with case.db.owner.connect() as db:
        db.execute(
            """INSERT INTO app.drift_reference VALUES
          ('B1','reference-v1',%s,.5,.2,%s)""",
            ([1] * 10, day - timedelta(days=1)),
        )
        db.execute("""INSERT INTO app.run_card(run_id,bundle_id,data_card,recall)
          VALUES ('M11-synthetic','B1',repeat('a',64),.81)""")
    seed(case, day, owner, verifier, 0, 9)
    with case.client() as api:
        assert ok(api.get(ADMIN + "/ml/runs", headers=ml))["items"][0]["metrics"]["recall"] == 0.81
        error(api.get(ADMIN + "/ml/runs", headers=support), 403)
        error(api.get(MON + "/quality", params=params, headers=support), 403)
        # No sliding cutoffs that could be subtracted from a whole day.
        for field in ("from", "to"):
            params_changed = {**params, field: (day + timedelta(hours=1)).isoformat()}
            error(api.get(MON + "/quality", params=params_changed, headers=auditor), 422)
        error(
            api.post(
                MON + "/exports",
                headers=auditor,
                json={**body, "start": (day + timedelta(hours=1)).isoformat()},
            ),
            422,
        )
        result = ok(api.get(MON + "/quality", params=params, headers=ml))
        assert result["suppressed"] and result["items"] == []
        path = MON + "/exports"
        error(api.post(path, headers=auditor, json=body), 409)
        seed(case, day, owner, verifier, 9, 1)
        result = ok(api.get(MON + "/quality", params=params, headers=auditor))
        row = result["items"][0]
        assert row["labelled"] == row["n"] == row["groups"] == 10
        assert row["fpr"] == 0 and row["recall"] == row["coverage"] == 1
        assert row["psi"] is not None and row["dom_delta"] == pytest.approx(-0.2)
        error(api.post(path, headers=ml, json=body), 403)
        export = ok(api.post(path, headers=auditor, json=body), 202)
        assert ok(api.post(path, headers=auditor, json=body), 202) == export
        url = path + "/" + export["export_id"] + "/download"
        assert ok(api.get(path + "/" + export["export_id"], headers=auditor)) == export
        error(api.get(url, headers=other), 404)
        invalid = {**auditor, **ticket(case, owner, "AUDITOR")}
        error(api.get(url, headers=invalid), 404)
        response = api.get(url, headers=auditor)
        payload = ok(response)
        assert sha256(response.content).hexdigest() == export["sha256"]
        assert response.headers["content-disposition"].startswith("attachment;")
        assert "no-store" in response.headers["cache-control"]
        assert digest(payload) == export["sha256"]
        for private in (
            "trace_id",
            "owner_id",
            "assessment_id",
            "group_digest",
            "synthetic.example",
            str(owner),
        ):
            assert private not in str(payload)
        error(api.get(url, headers=auditor), 410)
        b = ok(api.post(path, headers=auditor, json={**body, "idempotency_key": str(uuid4())}), 202)
        url = path + "/" + b["export_id"] + "/download"
        with case.db.owner.engine.begin() as conn:
            conn.execute(
                text("UPDATE app.ops_export SET expires_at=now()-interval '1 second' WHERE id=:id"),
                {"id": b["export_id"]},
            )
        error(api.get(url, headers=auditor), 410)
        trial = ok(api.post(path, headers=auditor, json={**body, "idempotency_key": str(uuid4())}), 202)
        url = path + "/" + trial["export_id"] + "/download"
        with case.db.owner.connect() as db:
            db.execute("""ALTER TABLE app.audit_event ADD CONSTRAINT reject_download
                          CHECK (action <> 'EXPORT_DOWNLOAD') NOT VALID""")
        try:
            error(api.get(url, headers=auditor), 503)
        finally:
            with case.db.owner.connect() as db:
                db.execute("ALTER TABLE app.audit_event DROP CONSTRAINT reject_download")
        # The audit outage neither discloses nor consumes the payload. Exactly one concurrent retry wins.
        with ThreadPoolExecutor(max_workers=2) as pool:
            replies = list(pool.map(lambda _: api.get(url, headers=auditor), range(2)))
        assert sorted(r.status_code for r in replies) == [200, 410]
        assert (
            sha256(next(r.content for r in replies if r.status_code == 200)).hexdigest()
            == trial["sha256"]
        )
        with case.db.owner.connect() as db:
            assert db.execute(
                "SELECT payload,downloaded_at IS NOT NULL FROM app.ops_export WHERE id=%s",
                (trial["export_id"],),
            ).fetchone() == ("", True)
        c = ok(api.post(path, headers=auditor, json={**body, "idempotency_key": str(uuid4())}), 202)
        with case.db.owner.engine.begin() as conn:
            conn.execute(text("DELETE FROM app.role_grant WHERE principal_id=:id"), {"id": owner})
        error(api.get(path + "/" + c["export_id"] + "/download", headers=auditor), 403)


def test_quality_import_is_idempotent_independent_and_atomic(case, identity):
    import json

    from pydantic import ValidationError

    from scripts.publish_ops_quality import Publication, publish
    from tests.integration.test_orchestrator import ANALYZE, request

    auditor, _ = grant(case, identity, "AUDITOR")
    verifier, _ = grant(case, identity, "ML_ENGINEER")
    with case.client() as api:
        aid = ok(api.post(ANALYZE, json=request()))["assessment_id"]
    now = datetime.now(UTC)
    doc = dict(
        env=case.settings.env,
        reviewer_id=str(auditor),
        verifier_id=str(verifier),
        labels=[
            dict(
                assessment_id=aid,
                is_phishing=True,
                adjudicated_at=now.isoformat(),
                source="INDEPENDENT_REVIEW",
                group_digest="3" * 64,
            )
        ],
        runs=[
            dict(
                bundle_id="B3",
                run_id="ops-test",
                data_card="4" * 64,
                recall=0.82,
                fpr=0.01,
                coverage=0.95,
            )
        ],
        references=[
            dict(
                bundle_id="B3",
                reference_version="frozen",
                bins=[1] * 10,
                dom_share=0.9,
                frozen_at=(now - timedelta(days=2)).isoformat(),
                threshold=0.65,
            )
        ],
    )

    def parse(**changes):
        return Publication.model_validate_json(json.dumps({**doc, **changes}))

    with pytest.raises(ValidationError):
        parse(reviewer_id=str(verifier))
    with pytest.raises(ValidationError):
        parse(labels=[dict(doc["labels"][0], source="FEEDBACK")])
    with pytest.raises(ValidationError):
        parse(notes="No unstructured content")
    with pytest.raises(ValidationError):
        parse(references=[dict(doc["references"][0], bins=[0] * 10)])
    with pytest.raises(ValueError), case.db.owner.engine.begin() as db:
        publish(db, parse(), env="demo")
    with pytest.raises(ValueError), case.db.owner.engine.begin() as db:
        publish(
            db,
            parse(labels=[*doc["labels"], dict(doc["labels"][0], assessment_id=str(uuid4()))]),
            env="test",
        )
    with case.db.owner.engine.begin() as db:
        assert not db.scalar(
            text("SELECT 1 FROM app.reviewed_outcome WHERE assessment_id=:aid"), {"aid": aid}
        )
        receipt = publish(db, parse(), env="test")
        assert len(receipt) == 64 and receipt == publish(db, parse(), env="test")
        assert (
            db.scalar(
                text(
                    "SELECT row_count FROM app.audit_event WHERE action='QUALITY_PUBLISHED' AND after_version=:hash"
                ),
                {"hash": receipt},
            )
            == 3
        )
    with case.db.runtime.engine.connect() as db:
        assert not db.scalar(text("SELECT has_table_privilege('app.reviewed_outcome','INSERT')"))
        assert not db.scalar(text("SELECT has_table_privilege('app.ops_publication','SELECT')"))


def test_gap_review_requires_distinct_owners_no_replays_or_free_text(case, identity, monkeypatch):
    from phisinglenai.observability.service import Telemetry

    reviewer, _ = grant(case, identity, "AUDITOR")
    verifier, ml = grant(case, identity, "ML_ENGINEER")
    _, editor = grant(case, identity, "KB_EDITOR")
    _, support = grant(case, identity, "SUPPORT")
    day = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
    seed(case, day, reviewer, verifier, 20, 6)
    telemetry = Telemetry(case.db.runtime.engine, env=case.settings.env)
    monkeypatch.setattr(telemetry, "_log", lambda _: None)
    with case.db.owner.connect() as db:
        roots = [
            r[0]
            for r in db.execute(
                "SELECT trace_id FROM app.assessment WHERE release_id=%s", (case.release,)
            )
        ]
    path = ADMIN + "/knowledge/gaps"

    def log(root, code="MISS", replayed=False):
        trace = telemetry.start("verify_answer")
        trace.link_root(root)
        if replayed:
            trace.idempotency("REPLAY")
        trace.agent("kb_lookup", code)
        trace.finish(200, persist=False)
        for event in trace._events:
            event["occurred_at"] = day + timedelta(seconds=event["seq"])
        assert telemetry._save(trace._events)

    with case.client() as api:
        for root in roots[:4]:
            log(root)
        log(roots[0])
        log(roots[4], replayed=True)
        error(api.get(path, headers=ml), 403)
        error(api.get(path, headers=support), 403)
        assert ok(api.get(path, headers=editor))["items"] == []
        log(roots[4])
        log(roots[5], "REVOKED")
        data = ok(api.get(path, headers=editor))
        assert data["items"] == [
            dict(day=day.date().isoformat(), release=case.release, reason="MISS", minimum=5)
        ]
        assert not any(str(root) in str(data) for root in roots)
        error(api.get(path, headers=editor, params={"owner_id": str(reviewer)}), 422)
