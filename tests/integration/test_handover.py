"""M12: drive the handover SQL oracles through the restricted API, not an ML benchmark."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from socket import socket
from uuid import uuid4

import httpx
import psycopg
import pytest
from psycopg.rows import dict_row

from tests.integration.test_access import identity
from tests.integration.test_advice import (
    ANSWER,
    DELETE,
    PREFS,
    START,
    Receiver,
    card,
    client,
    consent,
    finish,
    ledger,
    submit,
    valid,
)
from tests.integration.test_database import FIXTURES, cluster, disposable_database
from tests.integration.test_history import POST, feedback
from tests.integration.test_knowledge import (
    CURRENT,
    PUBLISH,
    REVOKE,
    ROLLBACK,
    admin,
    package,
    post,
    prepared,
    publish,
    revoke,
    rollback,
    version,
)
from tests.integration.test_orchestrator import ANALYZE, READ, case, error, ok, request
from tests.integration.test_verification import flow, inspect_session, key

FLOWS = ["flow-" + x for x in ("parcel", "otp", "job", "guide", "short", "qr")]
BOUNDS = ["boundary-" + x for x in ("0.3499", "0.35", "0.6499", "0.65", "0.8499", "0.85")]
CASES = (
    FLOWS
    + BOUNDS
    + [
        "new-events",
        "duplicate-event",
        "edit-answer",
        "no-model",
        "html-too-large",
        "resume",
        "timeout",
        "revoked",
        "foreign-owner",
        "global-off",
        "bias-counterpair",
        "feedback-evidence",
        "delete-budget",
        "kb-new-session",
    ]
)


@pytest.fixture(scope="module")
def scenarios(access_db):
    with access_db.owner.connect() as db:
        db.execute((FIXTURES / "002_seed.sql").read_text(encoding="utf8"))
        with db.cursor(row_factory=dict_row) as cur:
            rows = cur.execute("""
                SELECT s.*,r.url_redacted,r.html_fixture FROM research.scenario s
                JOIN research.sample r ON r.id=s.sample_id WHERE r.synthetic
            """).fetchall()
    assert len(CASES) == len(rows) == len(set(CASES)) == 26
    assert {s["id"] for s in rows} == set(CASES)
    return {s["id"]: s for s in rows}


def test_sql_quickstart_on_empty_database(cluster):
    # Baseline is a separate database. Never import this seed into an existing app.
    with disposable_database(cluster) as dsn, psycopg.connect(dsn, autocommit=True) as db:
        for name in ("001_schema.sql", "002_seed.sql", "003_assertions.sql"):
            db.execute((FIXTURES / name).read_text(encoding="utf8"))
        assert (
            db.execute("""SELECT (SELECT count(*) FROM pg_tables WHERE schemaname IN ('app','research')),
            (SELECT count(*) FROM research.sample),(SELECT count(*) FROM research.annotation),
            (SELECT count(*) FROM research.scenario),(SELECT count(*) FROM app.assessment)""").fetchone()
            == (32, 6, 42, 26, 0)
        )


def release(admin, name=None):
    doc = package(admin.source)
    if name:
        doc.update(id=name, question_version="questions-" + name)
    bank = prepared(admin, doc)
    post(admin, PUBLISH, publish(bank, version(admin)))
    return bank


def timeout(_):
    raise TimeoutError


def run_scenario(row, case, admin):
    name, expected = row["id"], row["expected"]
    bank = release(admin, expected.get("old_release"))
    receiver = Receiver()
    if name == "timeout":
        receiver.handler = timeout
    if name == "revoked":
        card(case, bank)
    with client(case, receiver) as api:
        if name == "global-off":
            prefs = valid(
                api.patch(
                    PREFS,
                    json=dict(
                        invite_verify=False,
                        allow_explain=False,
                        contribute_context=False,
                        expected_revision=0,
                        idempotency_key=key(),
                    ),
                ),
                "Preferences",
            )
            assert all(
                prefs[k] == expected[k] for k in ("invite_verify", "allow_explain", "contribute_context")
            )
        elif name in {"timeout", "revoked", "delete-budget"}:
            consent(api, True)
        body = request(url=row["url_redacted"], include_explanation=True)
        if row["html_fixture"]:
            body["html"] = row["html_fixture"]
        if name == "feedback-evidence":
            # E02 exercises feedback on an HTML observation. A text fragment
            # alone now produces URL-only evidence, so supply the guide link.
            body["html"] += '<a href="/help">Guide</a>'
        if name == "bias-counterpair":
            body["html"] = (body.get("html") or "") + "<p>Người gửi An</p>"
        if name == "html-too-large":
            body["html"] = "a" * expected["html_bytes"]
        if name == "no-model":
            with case.client(use_stub=False) as offline:
                before = case.counts()
                error(offline.post(ANALYZE, json=body), expected["http"])
                assert case.counts() == before and not expected["assessment_created"]
                return {"http": 503, "sends": 0}
        case.stub.score = float(row["p1_fixture"])
        result = ok(api.post(ANALYZE, json=body))
        assert ok(api.post(ANALYZE, json=body)) == result
        assert result["p1"]["score"] == case.stub.score and result["p2_shadow"] is None
        assert (result["route"], result["max_turns"]) == (
            row["expected_route"],
            row["expected_turn_limit"],
        )
        assert result["versions"]["kb"] == bank["id"]
        aid = result["assessment_id"]
        assert not receiver.calls
        if name in BOUNDS:
            assert (result["route"] == "SKIP") == expected["optional_low_risk_question_only"]
            assert expected["automatic_turns"] == (
                result["max_turns"] if result["route"] == "VERIFY" else 0
            )
        if name == "html-too-large":
            assert (
                result["mode"] == expected["mode"] and result["coverage"]["reason"] == expected["reason"]
            )
        if name == "foreign-owner":
            error(api.get(READ + aid, headers=case.other), expected["http"])
        if name == "feedback-evidence":
            assert expected["target"] in [e["id"] for e in result["evidence"]]
            fb = feedback(aid, expected["target"], expected["kind"])
            first = valid(api.post(POST, json=fb), "FeedbackReceipt", 202)
            assert valid(api.post(POST, json=fb), "FeedbackReceipt", 202) == first
        if name == "bias-counterpair":
            # Compare owner identity and a second, same-owner sender-name variation separately.
            renamed = ok(
                api.post(
                    ANALYZE,
                    json=dict(
                        body, html=body["html"].replace("gửi An", "gửi Vy"), idempotency_key=key()
                    ),
                )
            )
            assert renamed["assessment_id"] != aid
            other = ok(api.post(ANALYZE, json=body, headers=case.other))
            assert other["assessment_id"] != aid
            for k in ("p1", "route", "max_turns", "versions", "mode", "labels"):
                assert result[k] == other[k] == renamed[k]
        if name == "kb-new-session":
            newer = release(admin, expected["new_release"])
            current = valid(api.get(CURRENT), "CurrentRelease")
            fresh = ok(api.post(ANALYZE, json=dict(body, idempotency_key=key())))
            assert fresh["versions"]["kb"] == current["release"] == newer["id"]
            assert (current["release"] != result["versions"]["kb"]) == expected["notice"]
            post(admin, ROLLBACK, rollback(bank, version(admin)))
            assert valid(api.get(CURRENT), "CurrentRelease")["release"] == bank["id"]
            assert ok(api.get(READ + fresh["assessment_id"])) == fresh
        if name == "global-off":
            assert not result["invite_verify"]
            with case.db.owner.connect() as db:
                assert not db.execute(
                    "SELECT 1 FROM app.context_card WHERE guide_release=%s", (bank["id"],)
                ).fetchone()
        if name in FLOWS + BOUNDS or name in {"revoked", "global-off", "delete-budget", "timeout"}:
            start = dict(assessment_id=aid, idempotency_key=key())
            if result["route"] == "SKIP":
                error(api.post(START, json=start), 422)
                start.update(deep_check=True)
                error(api.post(START, json=start), 422)
                assert "session" not in ok(api.get(READ + aid))
            else:
                first = valid(api.post(START, json=start))
                if name in FLOWS + BOUNDS:
                    seen = []
                    end = first
                    while end["state"] == "ACTIVE":
                        assert end["pending_question_id"] not in seen
                        seen.append(end["pending_question_id"])
                        assert len(seen) <= row["expected_turn_limit"]
                        end = finish(api, end, "UNKNOWN")
                    assert end["advice"] and not receiver.calls
                else:
                    second = finish(api, first, "YES")
                    cmd = submit(second, answer="NO")
                    end = valid(api.post(ANSWER, json=cmd))
                    assert valid(api.post(ANSWER, json=cmd)) == end
                    if name == "timeout":
                        assert end["fallback_reason"] == "TIMEOUT"
                        assert ledger(case, aid) == ("TIMEOUT", 1, expected["tokens"], None)
                        assert len(receiver.calls) == expected["sent"] == 1
                    if name == "revoked":
                        assert end["lookup"] == "MATCH" and end["citations"]
                        post(admin, REVOKE, revoke(bank, version(admin)), "RevokeReceipt")
                        stopped = ok(api.get(READ + aid))["session"]
                        assert stopped["lookup"] == expected["lookup"] and not stopped["citations"]
                        assert stopped["advice_mode"] == "GENERAL" and not receiver.calls
                    if name == "delete-budget":
                        assert end["advice_mode"] == "EXPLAIN"
                        assert (
                            api.delete(
                                DELETE + first["session_id"], headers={"Idempotency-Key": key()}
                            ).status_code
                            == 204
                        )
                        error(api.post(ANSWER, json=cmd), expected["replay_http"])
                        assert ledger(case, aid)[1] == 1 and len(receiver.calls) == 1
                        assert ok(api.get(READ + aid))["verification_closed"]
                        with case.db.owner.connect() as db:
                            assert not db.execute(
                                "SELECT 1 FROM app.answer_revision WHERE session_id=%s",
                                (first["session_id"],),
                            ).fetchone()
        reread = ok(api.get(READ + aid))
        assert all(reread[k] == v for k, v in result.items())
        assert len(receiver.calls) == int(name in ("delete-budget", "timeout"))
        return {
            "http": 200,
            "route": result["route"],
            "mode": result["mode"],
            "sends": len(receiver.calls),
        }


def exercise_revision(row, flow, case):
    api, _, _, _ = flow
    if row["id"] == "duplicate-event":
        with case.db.owner.connect() as db:
            db.execute(
                "UPDATE app.question SET separate_event=false WHERE release_id=%s AND context_code='CTX_R01'",
                (case.release,),
            )
    original = ok(api.post(ANALYZE, json=request(url=row["url_redacted"], html=row["html_fixture"])))
    aid = original["assessment_id"]
    assert original["p1"]["score"] == float(row["p1_fixture"])
    assert (original["route"], original["max_turns"]) == (
        row["expected_route"],
        row["expected_turn_limit"],
    )
    session = valid(api.post(START, json=dict(assessment_id=aid, idempotency_key=key())))
    seen = {}
    for answer in row["answers"]:
        code = answer["code"]
        if code in seen:
            old = seen[code]
            cmd = submit(
                session,
                answer=answer["answer"],
                question_id=old["pending_question_id"],
                replaces_turn_id=old["turn_id"],
            )
        else:
            assert session["pending_question_id"] == {"CTX_R01": "q", "CTX_R03": "q03"}[code]
            cmd = submit(session, answer=answer["answer"])
        seen[code] = session
        session = valid(api.post(ANSWER, json=cmd))
        assert valid(api.post(ANSWER, json=cmd)) == session
    assert inspect_session(case, session)[2] == row["expected_p2"]
    if row["id"] == "resume":
        resumed = valid(
            api.post(
                START,
                json=dict(
                    assessment_id=aid, idempotency_key=key(), resume_session_id=session["session_id"]
                ),
            )
        )
        assert resumed == session and resumed["pending_question_id"] != "q03"
    if row["id"] == "edit-answer":
        assert [a["answer"] for a in session["answers"]] == ["NO"]
    assert ok(api.get(READ + aid)) == dict(original, session=session)
    assert ledger(case, aid) is None
    return {
        "http": 200,
        "route": original["route"],
        "verified_shadow": float(row["expected_p2"]),
        "sends": 0,
    }


@pytest.mark.parametrize("name", CASES)
def test_workbench_scenario(name, scenarios, case, request):
    row = scenarios[name]
    if row["answers"]:
        result = exercise_revision(row, request.getfixturevalue("flow"), case)
    else:
        result = run_scenario(row, case, request.getfixturevalue("admin"))
    if folder := os.getenv("M12_EVIDENCE_DIR"):
        path = Path(folder) / "scenarios"
        path.mkdir(parents=True, exist_ok=True)
        (path / (name + ".json")).write_text(
            json.dumps(dict(case=name, hax=row["hax_ids"], **result), indent=2) + "\n", encoding="utf8"
        )


@pytest.mark.parametrize("opted_in", [True, False])
def test_unclear_respects_consent_and_replay_never_overrides_a_manual_choice(case, opted_in):
    with case.client() as api:

        def prefs():
            return valid(api.get(PREFS), "Preferences")

        if opted_in:
            valid(
                api.patch(
                    PREFS,
                    json=dict(remember_presentation=True, expected_revision=0, idempotency_key=key()),
                ),
                "Preferences",
            )
        original = ok(api.post(ANALYZE, json=request()))
        before = prefs()
        msg = feedback(original["assessment_id"], "E01", "UNCLEAR")
        error(api.post(POST, json=dict(msg, target="E99")), 422)
        assert prefs() == before
        entry = valid(api.post(POST, json=msg), "FeedbackReceipt", 202)
        adapted = prefs()
        assert adapted == dict(before, concise=opted_in, revision=before["revision"] + int(opted_in))
        manual = valid(
            api.patch(
                PREFS,
                json=dict(expected_revision=adapted["revision"], idempotency_key=key(), concise=False),
            ),
            "Preferences",
        )
        for command in (msg, dict(msg, idempotency_key=key())):
            assert valid(api.post(POST, json=command), "FeedbackReceipt", 202) == entry
        assert prefs() == manual and not manual["concise"]
        assert ok(api.get(READ + original["assessment_id"])) == original


def test_two_api_processes_claim_revision_scope_and_expiry(admin, case, tmp_path):
    from frontend.tests.test_assessment_browser import workers

    release(admin)
    with socket() as left, socket() as right:
        for sock in (left, right):
            sock.bind(("127.0.0.1", 0))
        origins = [f"http://127.0.0.1:{sock.getsockname()[1]}" for sock in (left, right)]
        with (
            workers(case, case.settings, [left, right], tmp_path),
            httpx.Client(trust_env=False, timeout=15, headers=case.auth) as api,
            ThreadPoolExecutor(2) as pool,
        ):
            body = request()
            jobs = [pool.submit(api.post, url + ANALYZE, json=body) for url in origins]
            replies = [job.result() for job in jobs]
            assert 200 in [r.status_code for r in replies]
            for r in replies:
                if r.status_code != 200:
                    error(r, 409)
            a, b = [ok(api.post(url + ANALYZE, json=body)) for url in origins]
            assert a == b
            aid = a["assessment_id"]
            error(api.post(origins[1] + ANALYZE, json=dict(body, url="https://changed.example")), 409)
            error(api.get(origins[1] + READ + aid, headers=case.other), 404)
            start = dict(assessment_id=aid, idempotency_key=key())
            session = valid(api.post(origins[0] + START, json=start))
            jobs = [
                pool.submit(api.post, url + ANSWER, json=submit(session, answer=ans))
                for url, ans in zip(origins, ["YES", "NO"], strict=True)
            ]
            results = [j.result() for j in jobs]
            assert sorted(r.status_code for r in results) == [200, 409]
            latest = valid(next(r for r in results if r.status_code == 200))
            assert latest["session_version"] == 1
            for url in origins:
                assert ok(api.get(url + READ + aid)) == dict(a, session=latest)
            with case.db.owner.connect() as db:
                assert db.execute(
                    "SELECT count(*) FROM app.assessment WHERE owner_id=%s", (case.owner,)
                ).fetchone() == (1,)
                db.execute(
                    "UPDATE app.verification_session SET expires_at=now() WHERE id=%s",
                    (session["session_id"],),
                )
            for url in origins:
                expired = ok(api.get(url + READ + aid))
                assert expired["p1"] == a["p1"] and expired["session"]["state"] == "EXPIRED"
                error(api.post(url + ANSWER, json=submit(latest, answer="YES")), 410)
            assert ledger(case, aid) is None
