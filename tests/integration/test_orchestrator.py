"""M3 uses local, deterministic adapters. No production app imports this module."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from hashlib import sha256
from threading import Event
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import psycopg
import pytest

from phisinglenai.api.main import BASE, create_app
from phisinglenai.api.settings import Settings
from phisinglenai.evidence.service import Observation
from phisinglenai.features.schema import A, NAMES
from phisinglenai.inference.registry import LabelScore, Prediction
from phisinglenai.snapshots.storage import PrivateStore
from tests.api.test_integration_contract import schema_for
from tests.integration.test_access import identity

ANALYZE = BASE + "/analyze"
READ = BASE + "/assessments/"
URL = "https://SAMPLE.example/test?token=secret-marker#discarded"
HTML = '<form><input type="password"><p>secret-marker</p></form>'


def request(**fields):
    return dict({"url": URL, "idempotency_key": str(uuid4())}, **fields)


class Stub:
    def __init__(self):
        self.score = 0.51
        self.calls = []
        self.unavailable = set()
        self.hook = None
        self.bad_evidence = None

    def ready(self, bundle, artifact_hash, schema, extractor, calibration):
        return (bundle not in self.unavailable and artifact_hash == "a" * 64
                and (schema, extractor, calibration) == ("schema", "extractor", "calibration"))

    def predict(self, item):
        mode = item.deployment.mode
        self.calls.append(mode)
        assert tuple(item.features) == (NAMES if mode == "B3" else A)
        assert item.missing == (False,) * 28 + (mode == "B1",) * 34
        if self.hook:
            self.hook(item)
        return Prediction(item.snapshot_id, item.deployment.bundle, self.score, (
            LabelScore("T01", "test-label", 0.7, 0.5, ("hostname_length",)),
            LabelScore("T02", "test-label", 0.2, 0.5, ("hostname_length",)),
            LabelScore("T03", "test-label", 0.9, 0.5, ("dot_count",)),
        ))

    def observe(self, item, prediction):
        sid = item.snapshot_id
        first = Observation(sid, "hostname_length", item.features["hostname_length"])
        if self.bad_evidence == "snapshot":
            first = replace(first, snapshot_id=uuid4())
        if self.bad_evidence == "value":
            first = replace(first, value=-1)
        if self.bad_evidence == "absent":
            return ()
        observations = [first, Observation(sid, "dot_count", item.features["dot_count"])]
        if item.deployment.mode == "B3":
            observations.append(Observation(sid, "html_byte_size", item.features["html_byte_size"]))
        return tuple(observations)


@dataclass
class Case:
    db: object
    settings: Settings
    owner: UUID
    release: str
    auth: dict
    other: dict
    stub: Stub
    store: PrivateStore

    def client(self, *, use_stub=True, **settings):
        return TestClient(create_app(
            replace(self.settings, **settings), database=self.db.runtime, store=self.store,
            predictor=self.stub if use_stub else None, evidence=self.stub if use_stub else None,
        ), headers=self.auth)

    def counts(self):
        with self.db.owner.connect() as db:
            return db.execute("""
                SELECT (SELECT count(*) FROM app.snapshot WHERE owner_id=%s),
                       (SELECT count(*) FROM app.assessment WHERE owner_id=%s),
                       (SELECT count(*) FROM app.idempotency WHERE owner_id=%s AND status='COMPLETE')
            """, (self.owner,) * 3).fetchone()


@pytest.fixture
def case(access_db, identity, tmp_path):
    owner, other = uuid4(), uuid4()
    release = str(uuid4())
    with access_db.owner.connect() as db:
        for actor in (owner, other):
            db.execute("INSERT INTO app.principal (id,subject) VALUES (%s,%s)", (actor, str(actor)))
            db.execute("INSERT INTO app.role_grant VALUES (%s,'USER')", (actor,))
        for mode in ("B1", "B3"):
            db.execute("""
                INSERT INTO app.model_bundle VALUES (%s,%s,'schema','extractor','calibration',
                    'test',repeat('a',64),'APPROVED','{}')
                ON CONFLICT (id) DO UPDATE SET state='APPROVED', artifact_hash=repeat('a',64)
            """, (mode, mode))
            db.execute("""
                INSERT INTO app.deployment(scope,bundle_id) VALUES (%s,%s)
                ON CONFLICT (scope) DO UPDATE SET bundle_id=excluded.bundle_id
            """, ("MODEL_" + mode, mode))
        db.execute("""INSERT INTO app.knowledge_release VALUES
                   (%s,'Q1',repeat('b',64),'PUBLISHED',%s,%s,now()+interval '1 day')""",
                   (release, owner, other))
        db.execute("""INSERT INTO app.knowledge_item VALUES
                   (%s,'example','https://synthetic.example/item',repeat('c',64),now(),now()+interval '1 day','guide',NULL)""",
                   (release,))
        db.execute("INSERT INTO app.question VALUES (%s,'q','CTX_R01','prompt','why',0.5)", (release,))
        db.execute("""INSERT INTO app.deployment(scope,release_id) VALUES ('KNOWLEDGE',%s)
                   ON CONFLICT (scope) DO UPDATE SET release_id=excluded.release_id""", (release,))
    settings, bearer = identity
    return Case(access_db, replace(settings, max_request_bytes=4194304), owner, release,
                bearer(owner), bearer(other), Stub(), PrivateStore(tmp_path / "private"))


def ok(reply):
    assert reply.status_code == 200, reply.text
    result = reply.json()
    schema_for("Assessment").validate(result)
    return result


def error(reply, status):
    assert reply.status_code == status, reply.text
    schema_for("Error").validate(reply.json())
    assert reply.json()["trace_id"] == reply.headers["x-trace-id"]
    assert "secret-marker" not in reply.text


@pytest.mark.parametrize("score,level,route,turns", [
    (0.3499, "LOW", "SKIP", 1), (0.35, "MEDIUM", "VERIFY", 3),
    (0.6499, "MEDIUM", "VERIFY", 3), (0.65, "HIGH", "VERIFY", 2),
    (0.8499, "HIGH", "VERIFY", 2), (0.85, "CRITICAL", "EXPLAIN_ONLY", 0),
])
def test_gate_uses_unrounded_score(case, score, level, route, turns):
    case.stub.score = score
    with case.client() as client:
        result = ok(client.post(ANALYZE, json=request()))
        assert result["p1"] == {"score": score, "level": level}
        assert (result["route"], result["max_turns"]) == (route, turns)
        assert result["coverage"]["reason"] == "URL_ONLY"
        assert result["p2_shadow"] is None and case.stub.calls == ["B1"]


def test_html_commit_get_and_replay_after_disconnect(case, capsys):
    body = request(html=HTML, include_explanation=True)
    with case.client() as client:
        original = client.post(ANALYZE, json=body)
        result = ok(original)
        assert result["mode"] == "B3" and result["status"] == "OK"
        assert result["versions"]["kb"] == case.release and result["versions"]["questions"] == "Q1"
        assert "PASSWORD_FIELD" in result["rule_hits"] and result["coverage"]["dom"]
        assert [e["id"] for e in result["evidence"]] == ["E01", "E02"]
        assert [label["state"] for label in result["labels"]] == [
            "SUSPECTED", "BELOW_THRESHOLD", *(["ABSTAIN"] * 5)]
        assert result["labels"][0]["evidence_ids"] == ["E01"]
        assert result["labels"][2]["score"] is None
        assert "secret-marker" not in original.text
        root = result["trace_id"]
        assert root == original.headers["x-trace-id"]
        events = client.app.state.telemetry.lookup(UUID(root))
        stages = [event["stage"] for event in events]
        assert stages.count("assessment_committed") == 1
        assert stages[-1] == "request_finished"
        assert stages.index("snapshot_checked") < stages.index("evidence_checked") < stages.index(
            "assessment_committed")
        with case.db.owner.connect() as db:
            row = db.execute("""SELECT s.id, s.display_url, s.object_uri, s.html_hash, m.reasons
                              FROM app.snapshot s JOIN app.assessment a ON a.snapshot_id=s.id
                              JOIN app.assessment_manifest m ON a.id=m.assessment_id
                              WHERE a.owner_id=%s""", (case.owner,)).fetchone()
            assert row[1] == "https://sample.example"
            assert {e["snapshot_id"] for e in result["evidence"]} == {str(row[0])}
            assert row[3] == sha256(HTML.encode()).hexdigest()
            assert case.store.read(row[2], row[3]) == HTML.encode()
            assert "LOCATOR_UNAVAILABLE" in row[4]
            assert db.execute("""SELECT count(*) FROM app.llm_reservation WHERE assessment_id=%s""",
                              (result["assessment_id"],)).fetchone() == (0,)
            with pytest.raises(psycopg.errors.RaiseException), db.transaction():
                db.execute("UPDATE app.assessment SET p1=0 WHERE owner_id=%s", (case.owner,))
            db.execute("UPDATE app.model_bundle SET state='REVOKED'")
    # New process without inference. No second score, new request ID and original root.
    case.db.runtime.engine.dispose()
    with case.client(use_stub=False) as restarted:
        path = READ + result["assessment_id"]
        assert ok(restarted.get(path)) == result
        replay = restarted.post(ANALYZE, json={**body, "url": URL.replace("SAMPLE", "sample")})
        assert ok(replay) == result
        assert replay.headers["x-trace-id"] != root
        error(restarted.get(path, headers=case.other), 404)
        error(restarted.post(ANALYZE, json={**body, "include_explanation": False}), 409)
        assert case.counts() == (1, 1, 1)
    assert "secret-marker" not in capsys.readouterr().out


@pytest.mark.parametrize("kind,reason", [
    ("fragment", "HTML_INSUFFICIENT"), ("empty", "HTML_EMPTY"), ("oversize", "HTML_TOO_LARGE"),
    ("unavailable", "B3_UNAVAILABLE"), ("timeout", "B3_TIMEOUT"),
    ("bad_hash", "B3_FAILED"),
])
def test_gate_one_fallback(case, kind, reason):
    html = HTML
    if kind == "fragment":
        html = "<p>Thông tin chung</p>"
    if kind == "empty":
        html = " "
    if kind == "oversize":
        html = "x" * (2097152 + 1)
    if kind == "unavailable":
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id='B3'")
    if kind == "bad_hash":
        with case.db.owner.connect() as db:
            db.execute("UPDATE app.model_bundle SET artifact_hash=repeat('f',64) WHERE id='B3'")
    if kind == "timeout":
        def unavailable(item):
            if item.deployment.mode == "B3":
                raise TimeoutError()
        case.stub.hook = unavailable
    with case.client() as client:
        result = ok(client.post(ANALYZE, json=request(html=html)))
        assert result["mode"] == "B1" and result["status"] == "DEGRADED"
        assert result["coverage"]["reason"] == reason
        assert result["versions"]["bundle"] == "B1"
        assert case.stub.calls == (["B3", "B1"] if kind == "timeout" else ["B1"])
        assert all(e["source"] == "URL" for e in result["evidence"])


@pytest.mark.parametrize("kind", [
    "missing-model", "bad-score", "bad-evidence", "wrong-snapshot",
    "revoked", "stale-deployment", "expired-kb", "revoked-owner", "missing-store",
])
def test_never_commits_partial_result(case, kind):
    if kind == "missing-model":
        case.stub.unavailable.update(["B1", "B3"])
    elif kind == "bad-score":
        case.stub.score = float("nan")
    elif kind in ("bad-evidence", "wrong-snapshot"):
        case.stub.bad_evidence = "snapshot" if kind == "wrong-snapshot" else "value"
    elif kind == "missing-store":
        case.store = None
    else:
        def revoke(item):
            with case.db.owner.connect() as db:
                if kind == "revoked":
                    db.execute("UPDATE app.model_bundle SET state='REVOKED' WHERE id='B3'")
                elif kind == "stale-deployment":
                    db.execute("UPDATE app.deployment SET revision=revision+1 WHERE scope='MODEL_B3'")
                elif kind == "expired-kb":
                    db.execute("UPDATE app.knowledge_release SET valid_until=now() WHERE id=%s",
                               (case.release,))
                elif kind == "revoked-owner":
                    db.execute("UPDATE app.principal SET state='DISABLED' WHERE id=%s", (case.owner,))
        case.stub.hook = revoke
    with case.client() as client:
        failure = client.post(ANALYZE, json=request(html=HTML))
        error(failure, 403 if kind == "revoked-owner" else 503)
        events = client.app.state.telemetry.lookup(UUID(failure.headers["x-trace-id"]))
        assert all(event["stage"] != "assessment_committed" for event in events)
        assert events[-1]["stage"] == "request_finished"
        assert case.counts() == (0, 0, 0)


def test_owner_bound_snapshot_and_hash(case):
    with case.client() as client:
        result = ok(client.post(ANALYZE, json=request(html=HTML)))
        snapshot_id = result["evidence"][0]["snapshot_id"]
        ref = request(snapshot_ref=snapshot_id)
        error(client.post(ANALYZE, json=ref, headers=case.other), 404)
        error(client.post(ANALYZE, json={**ref, "url": "https://other.example"}), 404)
        linked = ok(client.post(ANALYZE, json=request(snapshot_ref=snapshot_id)))
        assert linked["coverage"]["source"] == "SNAPSHOT_REF"
        assert linked["evidence"][0]["snapshot_id"] != snapshot_id
        with case.db.owner.connect() as db:
            assert db.execute("SELECT count(DISTINCT expires_at) FROM app.snapshot WHERE owner_id=%s",
                              (case.owner,)).fetchone() == (1,)
        (case.store.root / case.store.ref_for(UUID(snapshot_id))).write_bytes(b"corrupt")
        error(client.post(ANALYZE, json=request(snapshot_ref=snapshot_id)), 503)
        assert case.counts() == (2, 2, 2)


def test_two_workers_one_claim_and_one_score(case):
    started, release = Event(), Event()

    def hold(item):
        started.set()
        assert release.wait(timeout=8)

    case.stub.hook = hold
    body = request()
    with case.client() as first, case.client() as second, ThreadPoolExecutor(max_workers=1) as worker:
        pending = worker.submit(first.post, ANALYZE, json=body)
        try:
            assert started.wait(timeout=5)
            competing = second.post(ANALYZE, json=body)
            error(competing, 409)
            assert int(competing.headers["retry-after"]) > 0
            assert competing.json()["code"] == "REQUEST_IN_PROGRESS"
            assert case.counts() == (0, 0, 0)
        finally:
            release.set()
        result = ok(pending.result(timeout=6))
        assert ok(second.post(ANALYZE, json=body)) == result
        assert case.counts() == (1, 1, 1) and case.stub.calls == ["B1"]


def test_late_worker_cannot_publish_after_lease_takeover(case):
    started, release = Event(), Event()

    def hold_first(item):
        if not started.is_set():
            started.set()
            assert release.wait(timeout=8)

    body = request()
    case.stub.hook = hold_first
    with case.client() as first, case.client() as second, ThreadPoolExecutor(max_workers=1) as worker:
        pending = worker.submit(first.post, ANALYZE, json=body)
        try:
            assert started.wait(timeout=5)
            with case.db.owner.connect() as db:
                assert db.execute("""UPDATE app.idempotency SET lease_until=now()-interval '1 second'
                                    WHERE owner_id=%s AND status='PENDING'""", (case.owner,)).rowcount == 1
            won = ok(second.post(ANALYZE, json=body))
        finally:
            release.set()
        lost = pending.result(timeout=6)
        error(lost, 409)
        assert won["trace_id"] != lost.headers["x-trace-id"]
        assert case.counts() == (1, 1, 1)
        assert ok(first.post(ANALYZE, json=body)) == won


def test_batch_isolation_and_own_traces(case):
    first = request()
    items = [first, request(owner_id=str(case.owner)), request(html=HTML), first,
             {**first, "url": "https://different.example"}]
    with case.client() as client:
        response = client.post(ANALYZE + "/batch", json={"items": items})
        assert response.status_code == 200
        schema_for("Results").validate(response.json())
        rows = response.json()["results"]
        assert [entry["index"] for entry in rows] == list(range(5))
        assert rows[0]["result"] == rows[3]["result"]
        assert rows[1]["error"]["code"] == "INVALID_REQUEST"
        assert rows[4]["error"]["code"] == "CONFLICT"
        assert rows[2]["result"]["mode"] == "B3"
        assert case.counts() == (2, 2, 2)
        with case.db.owner.connect() as db:
            assert db.execute("""SELECT count(DISTINCT trace_id) FROM app.trace_event
                              WHERE data_redacted->>'batch_trace_id'=%s""",
                              (response.headers["x-trace-id"],)).fetchone() == (5,)


def test_no_adapter_or_fake_labels_in_real_service(case):
    with pytest.raises(ValueError):
        case.client(env="production")
    with case.client(use_stub=False, env="production") as public:
        error(public.get(BASE + "/ready"), 503)
        error(public.post(ANALYZE, json=request()), 503)
        assert case.counts() == (0, 0, 0)
    case.stub.bad_evidence = "absent"
    with case.client() as client:
        degraded = ok(client.post(ANALYZE, json=request()))
        assert degraded["status"] == "DEGRADED" and degraded["evidence"] == []
        assert all(label["state"] == "ABSTAIN" and label["score"] is None
                   for label in degraded["labels"])


def test_deadline_and_recovery_without_late_write(case):
    started, release = Event(), Event()

    def hold(item):
        started.set()
        release.wait(timeout=5)

    body = request()
    case.stub.hook = hold
    try:
        with case.client(assessment_timeout_ms=500) as client:
            error(client.post(ANALYZE, json=body), 503)
            assert started.is_set() and case.counts() == (0, 0, 0)
    finally:
        release.set()
    case.stub.hook = None
    with case.client() as retry:
        ok(retry.post(ANALYZE, json=body))
        assert case.counts() == (1, 1, 1)


def test_worker_loss_during_and_after_commit(case, monkeypatch):
    from phisinglenai.orchestrator import service
    from sqlalchemy.exc import OperationalError

    save, body = service.save_assessment, request(html=HTML)
    with case.client() as client:
        def disconnect(conn, **kwargs):
            save(conn, **kwargs)
            conn.invalidate()
            raise OperationalError(None, None, ConnectionError("secret-marker"))

        monkeypatch.setattr(service, "save_assessment", disconnect)
        first = client.post(ANALYZE, json=body)
        error(first, 503)
        assert case.counts() == (0, 0, 0)
        assert all(event["stage"] != "assessment_committed" for event in
                   client.app.state.telemetry.lookup(UUID(first.headers["x-trace-id"])))
        monkeypatch.setattr(service, "save_assessment", save)

        def disconnected_read(*args, **kwargs):
            raise OperationalError(None, None, ConnectionError("secret-marker"))

        monkeypatch.setattr(client.app.state.assessments, "get", disconnected_read)
        second = client.post(ANALYZE, json=body)
        error(second, 503)
        assert case.counts() == (1, 1, 1)
    case.db.runtime.engine.dispose()
    with case.client() as restarted:
        recovered = ok(restarted.post(ANALYZE, json=body))
        assert recovered["trace_id"] == second.headers["x-trace-id"]
        assert case.counts() == (1, 1, 1) and case.stub.calls == ["B3", "B3"]
        with case.db.owner.connect() as db:
            assert db.execute("""SELECT count(*) FROM app.trace_event
                WHERE stage='assessment_committed' AND assessment_id=%s""",
                (recovered["assessment_id"],)).fetchone() == (1,)


def test_recheck_source_during_inference(case):
    with case.client() as client:
        result = ok(client.post(ANALYZE, json=request(html=HTML)))
        sid = result["evidence"][0]["snapshot_id"]

        def remove_source(item):
            with case.db.owner.connect() as db:
                db.execute("DELETE FROM app.assessment WHERE snapshot_id=%s", (sid,))
                db.execute("DELETE FROM app.snapshot WHERE id=%s", (sid,))

        case.stub.hook = remove_source
        error(client.post(ANALYZE, json=request(snapshot_ref=sid)), 404)
        assert case.counts()[:2] == (0, 0)


@pytest.mark.parametrize("html", [
    "<p>Thông tin chung</p>",
    '<html><head><title>Example</title></head><body><main><p>News</p><a href="/">Home</a></main><footer>Example</footer></body></html>',
])
def test_sparse_snapshot_is_preserved_and_rerouted_on_reuse(case, html):
    with case.client() as client:
        body = request(html=html)
        result = ok(client.post(ANALYZE, json=body))
        assert ok(client.post(ANALYZE, json=body)) == result
        sid = result["evidence"][0]["snapshot_id"]
        linked = ok(client.post(ANALYZE, json=request(snapshot_ref=sid)))
        assert linked["coverage"] == dict(result["coverage"], source="SNAPSHOT_REF")
        assert linked["coverage"]["reason"] == "HTML_INSUFFICIENT"
        assert linked["status"] == "DEGRADED" and linked["mode"] == "B1"
        assert case.stub.calls == ["B1", "B1"]


def test_request_and_html_byte_boundaries(case):
    with case.client() as client:
        prefix = "<form><input><p>ê</p></form>"
        html = prefix + " " * (2097152 - len(prefix.encode()))
        result = ok(client.post(ANALYZE, json=request(html=html)))
        assert result["mode"] == "B3"
        oversized = ok(client.post(ANALYZE, json=request(html=html + " ")))
        assert oversized["coverage"]["reason"] == "HTML_TOO_LARGE" and oversized["mode"] == "B1"
        error(client.post(ANALYZE, content=b"x" * (4194304 + 1)), 413)
        assert case.counts() == (2, 2, 2)


@pytest.mark.parametrize("values", [
    {"SNAPSHOT_ROOT": "static"}, {"HTML_RETENTION_DAYS": "8"},
    {"ASSESSMENT_TIMEOUT_MS": "0"}, {"HTML_RETENTION_DAYS": "0"},
])
def test_configuration_rejects_unsafe_values(values):
    with pytest.raises(ValueError):
        Settings.load(values)
