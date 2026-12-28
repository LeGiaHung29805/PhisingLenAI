"""Real browser, TLS, authorization code + PKCE, two API workers and a disposable PostgreSQL.

Run explicitly after npm ci and browser installation. Only this test edge has a fake issuer,
scenario controls, synthetic users and adapters. Nothing here is imported by the application.
"""
from base64 import urlsafe_b64encode
from contextlib import contextmanager, redirect_stdout
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from ipaddress import ip_address
import json
from multiprocessing import get_context
import os
from pathlib import Path
import secrets
from socket import socket
import subprocess
from threading import Thread
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlencode
from uuid import uuid4

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.rsa import generate_private_key
import httpx
from starlette.applications import Starlette
from starlette.responses import JSONResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
import uvicorn

from phisinglenai.api.main import create_app
from phisinglenai.persistence import Database
from tests.integration.conftest import access_db
from tests.integration.test_access import identity
from tests.integration.test_orchestrator import Stub, case

FRONTEND = Path(__file__).resolve().parents[1]


def tls(path):
    key = generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "localhost")])
    now = datetime.now(UTC)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=1)).not_valid_after(now + timedelta(hours=1))
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip_address("127.0.0.1"))]), False)
            .sign(key, hashes.SHA256()))
    (path / "cert.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (path / "key.pem").write_bytes(key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return {"ssl_certfile": str(path / "cert.pem"), "ssl_keyfile": str(path / "key.pem")}


@contextmanager
def serve(app, sock, **options):
    server = uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="critical", timeout_keep_alive=1,
                                          timeout_graceful_shutdown=2, **options))
    worker = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    worker.start()
    try:
        deadline = time.monotonic() + 12
        while not server.started and worker.is_alive() and time.monotonic() < deadline:
            time.sleep(.02)
        assert server.started
        yield
    finally:
        server.should_exit = True
        worker.join(10)
        assert not worker.is_alive()


class Issuer:
    def __init__(self, origin, bearer, accounts):
        self.origin = origin
        self.url = origin + "/oidc"
        self.bearer = bearer
        self.accounts = accounts
        self.codes = {}
        self.exchanges = 0

    async def discovery(self, _):
        return JSONResponse({"issuer": self.url, "authorization_endpoint": self.url + "/authorize",
                             "token_endpoint": self.url + "/token"})

    async def authorize(self, request):
        params = request.query_params
        assert params["response_type"] == "code" and params["client_id"] == "client"
        assert params["code_challenge_method"] == "S256" and params["code_challenge"]
        assert params["scope"] == "openid" and params["redirect_uri"] == self.origin + "/"
        assert params["nonce"] and params["state"] and params["prompt"] in ("login", "none")
        actor = self.accounts.get(request.cookies.get("fixture"))
        if not actor:
            return Response(status_code=401)
        code = secrets.token_urlsafe(32)
        self.codes[code] = (actor, params["nonce"], params["code_challenge"])
        return RedirectResponse(self.origin + "/?" + urlencode({"code": code, "state": params["state"]}))

    async def token(self, request):
        params = parse_qs((await request.body()).decode())
        assert params["grant_type"] == ["authorization_code"] and params["client_id"] == ["client"]
        assert params["redirect_uri"] == [self.origin + "/"] and "client_secret" not in params
        actor, nonce, challenge = self.codes.pop(params["code"][0])
        actual = urlsafe_b64encode(sha256(params["code_verifier"][0].encode()).digest()).decode().rstrip("=")
        assert secrets.compare_digest(actual, challenge)
        self.exchanges += 1
        access = self.bearer(actor, iss=self.url)
        identity_token = self.bearer(actor, iss=self.url, aud="client", nonce=nonce, headers={"typ": "JWT"})
        return JSONResponse({
            "access_token": access["Authorization"].split()[1], "token_type": "Bearer",
            "id_token": identity_token["Authorization"].split()[1], "expires_in": 300,
        }, headers={"Cache-Control": "no-store"})


def run_worker(sock, dsn, settings, store, controls, ready, stop, log_path, receiver):
    # Independent OS process, runtime login and predictor instance per worker.
    class BrowserStub(Stub):
        def predict(self, item):
            self.score = controls.score.value
            return super().predict(item)

        def observe(self, item, prediction):
            return () if controls.empty.is_set() else super().observe(item, prediction)

    pool = Database(dsn)
    try:
        stub = None if settings.model_root else BrowserStub()
        from phisinglenai.agents.provider import Gateway

        app = create_app(settings, database=pool, predictor=stub, evidence=stub, store=store,
                         explainer=Gateway("stub", receiver) if receiver else None)
        save = app.state.telemetry._save

        def collect(events, **kwargs):
            if not controls.missing.is_set():
                return save(events, **kwargs)

        app.state.telemetry._save = collect
        with log_path.open("w", encoding="utf8") as log, redirect_stdout(log), serve(app, sock):
            ready.set()
            stop.wait(320)
    finally:
        pool.close()


@contextmanager
def workers(sample, settings, sockets, tmp_path, *, receiver=None):
    ctx = get_context("spawn")
    controls = SimpleNamespace(missing=ctx.Event(), empty=ctx.Event(), score=ctx.Value("d", 0.51))
    stop = ctx.Event()
    jobs = []
    try:
        for index, sock in enumerate(sockets):
            log = tmp_path / f"worker-{index}.log"
            ready = ctx.Event()
            job = ctx.Process(target=run_worker, args=(
                sock, sample.db.runtime_dsn, settings, sample.store, controls, ready, stop, log, receiver,
            ))
            job.start()
            jobs.append((job, ready, log))
        for job, ready, _ in jobs:
            assert ready.wait(40) and job.is_alive()
        yield controls
    finally:
        stop.set()
        for job, _, _ in jobs:
            job.join(15)
            if job.is_alive():
                job.terminate()
                job.join(5)
        for job, _, log in jobs:
            assert job.exitcode == 0
            logs = log.read_text(encoding="utf8")
            assert "request_finished" in logs
            assert not any(value in logs for value in ("secret-marker", "parcel.example", "Bearer ", "code_verifier"))


class Edge:
    def __init__(self, sample, controls, ports):
        self.case = sample
        self.controls = controls
        self.urls = [f"http://127.0.0.1:{port}" for port in ports]
        self.attempts = {}

    async def proxy(self, request):
        path = request.url.path
        # Alternate successive requests to each operation, including retries.
        index = self.attempts.get(path, 0) % 2
        self.attempts[path] = index + 1
        headers = {k: v for k, v in request.headers.items() if k in ("content-type", "authorization", "idempotency-key", "x-ticket-ref", "x-access-purpose")}
        if path.endswith(("/health", "/ready")):
            assert "authorization" not in headers
        async with httpx.AsyncClient(trust_env=False, timeout=15) as client:
            response = await client.request(request.method, self.urls[index] + path, headers=headers,
                                            params=request.query_params, content=await request.body())
        safe = {k: v for k, v in response.headers.items()
                if k in ("content-type", "retry-after", "cache-control", "x-trace-id", "x-audit-result")}
        return Response(response.content, response.status_code, {**safe, "x-test-worker": str(index)})

    async def control(self, request):
        scenario = request.path_params["scenario"]
        if scenario in ("full", "url", "off"):
            with self.case.db.owner.connect() as db:
                db.execute("DELETE FROM app.deployment WHERE scope IN ('MODEL_B1','MODEL_B3')")
                modes = {"full": ("B1", "B3"), "url": ("B1",), "off": ()}
                for mode in modes[scenario]:
                    db.execute("INSERT INTO app.deployment(scope,bundle_id) VALUES (%s,%s)",
                               ("MODEL_" + mode, mode))
        elif scenario in ("collector-off", "collector-on"):
            if scenario == "collector-off":
                self.controls.missing.set()
            else:
                self.controls.missing.clear()
        elif scenario in ("no-evidence", "evidence"):
            if scenario == "no-evidence":
                self.controls.empty.set()
            else:
                self.controls.empty.clear()
        elif scenario == "history":
            self.controls.score.value = .51
            with self.case.db.owner.connect() as db:
                release = str(uuid4())
                owner = self.case.owner
                reviewer = db.execute("SELECT id FROM app.principal WHERE id<>%s", (owner,)).fetchone()[0]
                db.execute("""INSERT INTO app.knowledge_release VALUES
                           (%s,'Q2',repeat('b',64),'PUBLISHED',%s,%s,now()+interval '1 day')""",
                           (release, owner, reviewer))
                db.execute("""INSERT INTO app.knowledge_item VALUES
                           (%s,'guide','https://synthetic.example/item',repeat('c',64),now(),
                            now()+interval '1 day','Kiểm tra qua kênh độc lập.',NULL)""", (release,))
                for num, prompt, why in (
                    (1, "Người gửi có thúc giục bạn làm ngay không?", "Yêu cầu gấp có thể khiến bạn bỏ qua bước kiểm tra."),
                    (2, "Bạn có đang chờ tin nhắn này không?", "Tin nhắn bất ngờ cần được kiểm tra kỹ hơn."),
                ):
                    db.execute("INSERT INTO app.question VALUES (%s,%s,%s,%s,%s,0,false,%s)",
                               (release, f"q{num}", f"CTX_R0{num}", prompt, why, num))
                assert db.execute("SELECT 1 FROM app.live_knowledge WHERE id=%s", (release,)).fetchone()
                db.execute("UPDATE app.deployment SET release_id=%s WHERE scope='KNOWLEDGE'", (release,))
        elif scenario == "sweep":
            from phisinglenai.persistence.history import sweep_history
            with self.case.db.owner.connect() as db:
                assert not sweep_history(db, self.case.store)["object_errors"]
        elif scenario.startswith("score-"):
            self.controls.score.value = float(scenario.removeprefix("score-"))
        else:
            return Response(status_code=400)
        return Response(status_code=204)

    async def counts(self, _):
        with self.case.db.owner.connect() as db:
            counts = db.execute("""
                SELECT (SELECT count(*) FROM app.assessment),
                       (SELECT count(*) FROM app.snapshot),
                       (SELECT count(*) FROM app.evidence),
                       (SELECT count(*) FROM app.audit_event WHERE action='TRACE_READ'),
                       (SELECT count(DISTINCT owner_id) FROM app.assessment),
                       (SELECT count(*) FROM app.verification_session)
            """).fetchone()
            return JSONResponse(dict(zip(("assessments", "snapshots", "evidence", "audits",
                                          "owners", "sessions"), counts)))


def test_assessment_browser(case, identity, tmp_path):
    run_browser(case, identity, tmp_path)


def run_browser(case, identity, tmp_path, *, admin=False):
    with socket() as frontend, socket() as first, socket() as second:
        for sock in (frontend, first, second):
            sock.bind(("127.0.0.1", 0))
        origin = f"https://127.0.0.1:{frontend.getsockname()[1]}"
        support = uuid4()
        with case.db.owner.connect() as db:
            other = db.execute(
                "SELECT p.id FROM app.principal p JOIN app.role_grant g ON g.principal_id=p.id "
                "WHERE g.role='USER' AND p.id<>%s", (case.owner,),
            ).fetchone()[0]
            db.execute("INSERT INTO app.principal (id,subject) VALUES (%s,%s)", (support, str(support)))
            db.execute("INSERT INTO app.role_grant VALUES (%s,'SUPPORT')", (support,))
            accounts = {"a": case.owner, "b": other, "support": support}
            for name in ("desktop", "mobile"):
                accounts[name] = uid = uuid4()
                db.execute("INSERT INTO app.principal (id,subject) VALUES (%s,%s)", (uid, str(uid)))
                db.execute("INSERT INTO app.role_grant VALUES (%s,'USER')", (uid,))
        from phisinglenai.observability.audit import issue_ticket
        with case.db.owner.engine.begin() as conn:
            staff_ticket = issue_ticket(conn, actor=support, role="SUPPORT", env="test",
                                        purpose="INCIDENT", minutes=20)
        browser_env = {"M11_TEST_TICKET": str(staff_ticket)}
        if admin:
            browser_env.update(admin(case, accounts))
        provider = Issuer(origin, identity[1], accounts)
        dist = tmp_path / "app"
        subprocess.run(
            ["node", "node_modules/vite/bin/vite.js", "build", "--outDir", str(dist), "--logLevel", "error"],
            check=True, cwd=FRONTEND, timeout=100, env={
                **os.environ, "VITE_OIDC_AUTHORITY": provider.url, "VITE_OIDC_CLIENT_ID": "client",
                "VITE_OIDC_SCOPE": "openid",
            },
        )
        assert sorted(p.name for p in dist.iterdir()) == ["assets", "index.html"]
        for path in dist.rglob("*"):
            if path.suffix in {".html", ".js", ".css"}:
                content = path.read_text(encoding="utf8")
                for marker in ("Workbench_Demo", "fixture-b1", "parcel.example", "secret-marker", "/_lab/"):
                    assert marker not in content
        settings = replace(case.settings, issuer=provider.url, requests_per_minute=300)
        replay = os.environ.get("M5_REPLAY_ROOT")
        fixtures = os.getenv("M6_TEST_MODELS") == "1"
        if fixtures:
            assert not replay
            from tests.integration.test_model_replay import register
            from tests.model_factory import make

            root = tmp_path / "models"
            settings = replace(settings, env="replay", model_root=str(root))
            with case.db.owner.connect() as db:
                for mode in ("B1", "B3"):
                    register(db, make(root, mode))
        elif replay:
            from phisinglenai.inference.bundle import Manifest, digest
            from tests.integration.test_model_replay import register
            from scripts.pack_m5_016 import WEIGHTS

            settings = replace(settings, env="replay", model_root=replay)
            with case.db.owner.connect() as db:
                for mode in ("B1", "B3"):
                    raw = (Path(replay) / f"run016-{mode}" / "manifest.json").read_bytes()
                    manifest = Manifest.model_validate_json(raw)
                    assert manifest.weights_sha256 == WEIGHTS[mode] and manifest.status == "RESEARCH_ONLY"
                    register(db, manifest.identity(digest(raw)))
        if not settings.model_root:
            with case.db.owner.connect() as db:
                db.execute("INSERT INTO app.context_code VALUES (%s,'CHAT','PENDING',1,'example')",
                           (case.release,))
        with workers(case, settings, [first, second], tmp_path) as controls:
            edge = Edge(case, controls, [first.getsockname()[1], second.getsockname()[1]])
            app = Starlette(routes=[
                Route("/oidc/.well-known/openid-configuration", provider.discovery),
                Route("/oidc/authorize", provider.authorize),
                Route("/oidc/token", provider.token, methods=["POST"]),
                Route("/api/{path:path}", edge.proxy, methods=["GET", "POST", "PATCH", "PUT", "DELETE"]),
                Route("/_lab/counts", edge.counts),
                Route("/_lab/{scenario}", edge.control, methods=["POST"]),
                Mount("/", StaticFiles(directory=dist, html=True)),
            ])
            output = Path(os.getenv("M4_EVIDENCE_DIR", tmp_path / "evidence")).resolve()
            if admin:
                output = output / "admin"
            output.mkdir(parents=True, exist_ok=True)
            with serve(app, frontend, **tls(tmp_path)):
                process = subprocess.run(
                    ["node", "tests/browser.mjs", origin, str(output)], cwd=FRONTEND, timeout=240,
                    env={**os.environ, **browser_env},
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf8", errors="replace",
                )
            if process.returncode != 0:
                raise AssertionError(process.stdout[-2600:])
            assert provider.exchanges >= (2 if settings.model_root or admin else 5) and not provider.codes
        if admin:
            return
        if settings.model_root:
            check_replay(case, output, fixtures)
        else:
            check_database(case, output, support)


def check_replay(sample, output, fixtures):
    results = json.loads((output / "browser.json").read_bytes())
    records = results["records"]
    measured = not fixtures and os.getenv("M6_TIMING") == "1"
    assert len(results["timings"]) == (40 if measured else 0)
    for row in results["timings"]:
        assert row["mode"] in ("B1", "B3") and row["width"] in (1440, 390) and row["ms"] > 0
    assert len(records) == 8 and {r["worker"] for r in records} == {"0", "1"}
    assert sample.counts() == (4 + len(results["timings"]),) * 3
    with sample.db.owner.connect() as db:
        for record in records:
            row = db.execute("""
                SELECT a.bundle_id, a.p1, m.status, m.versions->>'bundle',
                       (SELECT count(*) FROM app.trace_event t
                         WHERE t.trace_id=a.trace_id AND t.stage='assessment_committed'),
                       m.xai, a.snapshot_id::text
                  FROM app.assessment a JOIN app.assessment_manifest m ON m.assessment_id=a.id
                 WHERE a.id=%s
            """, (record["assessment"],)).fetchone()
            prefix = ("fixture-" if fixtures else "run016-") + record["mode"]
            assert row[0] == row[3] and row[0].startswith(prefix)
            assert row[2] == "OK" and row[4] == 1
            assert row[5]["xai"]["snapshot_id"] == record["snapshot"] == row[6]
            linked = [t["evidence_id"] for t in row[5]["attribution"] if t["evidence_id"]]
            assert linked == record["evidence"][:len(linked)]
            assert bool(set(record["evidence"]) - set(linked)) == (record["mode"] == "B3")
            assert abs(float(row[1]) - record["p1"]["score"]) < 1e-6


def check_database(sample, output, staff):
    evidence = json.loads((output / "browser.json").read_text(encoding="utf8"))
    events = evidence["records"]
    by_name = {r["action"]: r for r in events}
    first = by_name["A_LOST"]
    assert first["worker"] != by_name["A_RETRY"]["worker"]
    for action in ("A_LOST", "A_CONFLICT", "A_RETRY", "A_RELOAD", "B_DENIED"):
        assert by_name[action]["counts"] == dict(assessments=1, snapshots=1, evidence=2,
                                                 audits=0, owners=1, sessions=0)
    for action in ("A_RETRY", "A_RELOAD"):
        result = by_name[action]
        assert all(result[key] == first[key] for key in ("assessment", "root", "snapshot", "p1", "evidence"))
    assert by_name["B_OWN"]["counts"]["owners"] == 2
    assert by_name["B_OWN"]["snapshot"] != first["snapshot"]
    assert by_name["A_FALLBACK"]["counts"]["assessments"] == 3
    for action in ("A_UNAVAILABLE", "A_NO_COLLECTOR"):
        for key in ("assessments", "snapshots", "evidence"):
            assert by_name[action]["counts"][key] == by_name["A_FALLBACK"]["counts"][key]
    with sample.db.owner.connect() as db:
        for event in events:
            rows = db.execute("""
                SELECT stage, status, data_redacted->>'operation' FROM app.trace_event
                WHERE trace_id=%s AND env='test' ORDER BY seq
            """, (event["trace"],)).fetchall()
            if event["action"] == "A_NO_COLLECTOR":
                assert not rows
            else:
                assert rows[0][0] == "request_received" and rows[-1][0] == "request_finished"
                assert rows[0][2] in ("analyze", "analyze_batch", "read_assessment", "read_trace")
            event["events"] = rows
        assert db.execute("""
            SELECT actor_id, resource, trace_id::text, result FROM app.audit_event
            WHERE action='TRACE_READ' ORDER BY id
        """).fetchall() == [
            (staff, by_name["A_UNAVAILABLE"]["trace"], by_name["SUPPORT_READ"]["trace"], "OK"),
            (staff, by_name["A_NO_COLLECTOR"]["trace"], by_name["SUPPORT_MISSING"]["trace"], "MISSING"),
        ]
        assert db.execute("""
            SELECT a.owner_id, a.trace_id::text, e.snapshot_id::text, array_agg(e.id ORDER BY e.id)
            FROM app.assessment a JOIN app.evidence e ON (a.id,a.snapshot_id)=(e.assessment_id,e.snapshot_id)
            WHERE a.id=%s GROUP BY a.owner_id, a.trace_id, e.snapshot_id
        """, (first["assessment"],)).fetchone() == (sample.owner, first["trace"], first["snapshot"], ["E01", "E02"])
        assert db.execute("""SELECT state,revision,p2_shadow FROM app.verification_session"""
                          ).fetchall() == [("EXPIRED", 3, None)]
        assert db.execute("SELECT count(*) FROM app.context_outbox WHERE kind='PURGE'").fetchone() == (5,)
        assert db.execute("SELECT count(*) FROM app.llm_reservation").fetchone() == (0,)
        assert db.execute("SELECT count(*) FROM app.answer_revision").fetchone() == (0,)
        assert db.execute("""SELECT count(*) FROM app.feedback WHERE owner_id IS NULL
                          AND assessment_id IS NULL AND target='EVIDENCE'""").fetchone() == (2,)
        assert db.execute("SELECT count(*) FROM app.deletion_job WHERE state='COMPLETE'").fetchone() == (2,)
        assert not db.execute("SELECT 1 FROM app.object_purge").fetchone()
    evidence["sources"] = ["React (HTTPS)", "Uvicorn workers 0/1", "app.trace_event", "app.audit_event",
                           "app.assessment", "app.snapshot", "app.evidence"]
    (output / "browser.json").write_text(json.dumps(evidence, indent=2), encoding="utf8")
