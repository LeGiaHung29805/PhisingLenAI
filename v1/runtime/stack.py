"""Dedicated Windows workstation stack. No inherited DB, IdP, provider or production config."""

import argparse
import base64
import hashlib
import ipaddress
import json
import os
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import time
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

import jwt
import psycopg
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from psycopg import sql

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / "artifacts/runs/app"
ISOLATED = os.getenv("PLA_V1_JOB_STACK") == "1"
MIRA = os.getenv("PLA_MIRA_STACK") == "1"
if MIRA and ISOLATED:
    raise SystemExit("Choose a single local stack")
HOME = Path(os.environ["LOCALAPPDATA"]) / "PhisingLenAI" / (
    "mira-chat" if MIRA else "v1-job" if ISOLATED else "v1-stack"
)
PG = Path(os.environ["ProgramFiles"]) / "PostgreSQL/15/bin"
PY = APP / ".venv/Scripts/python.exe"
HOST = "127.0.0.1"
PUBLIC = {
    "origin": "https://127.0.0.1:18443",
    "issuer": "https://127.0.0.1:18444",
    "client": "pla-web",
    "audience": "https://127.0.0.1:18443/api",
    "ports": [18445, 18446],
    "pg": 18447,
}
PORTS = [18445, 18446, 18448, 18449, 18450, 18451]
if ISOLATED:
    PORTS = [port + 1000 for port in PORTS]
    PUBLIC.update(
        origin="https://127.0.0.1:19443",
        issuer="https://127.0.0.1:19444",
        audience="https://127.0.0.1:19443/api",
        ports=PORTS[:2],
        pg=19447,
    )
if MIRA:
    PORTS = [port + 2000 for port in PORTS]
    PUBLIC.update(
        origin="https://127.0.0.1:20443",
        issuer="https://127.0.0.1:20444",
        audience="https://127.0.0.1:20443/api",
        ports=PORTS[:2],
        pg=20447,
    )
if (HOME / "public.json").is_file():
    current = json.loads((HOME / "public.json").read_bytes())["ports"]
    if current not in (PORTS[:2], PORTS[:4], PORTS):
        raise SystemExit("Invalid local port set")
    PUBLIC["ports"] = current

ROLES = {
    "member": "USER",
    "second": "USER",
    "support": "SUPPORT",
    "editor": "KB_EDITOR",
    "review": "KB_REVIEWER",
    "release": "RELEASER",
    "audit": "AUDITOR",
}
sys.path[:0] = [str(APP / "src"), str(APP)]


def write(name, value):
    (HOME / name).write_text(json.dumps(value, indent=2), encoding="utf8")


def read(name):
    return json.loads((HOME / name).read_bytes())


def env(**values):
    return {
        **{
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {
                "SYSTEMROOT",
                "PATH",
                "PATHEXT",
                "PROGRAMFILES",
                "USERPROFILE",
                "LOCALAPPDATA",
                "TEMP",
                "TMP",
                "APPDATA",
                "WINDIR",
                "COMSPEC",
                "SYSTEMDRIVE",
                "HOMEDRIVE",
                "HOMEPATH",
                "NUMBER_OF_PROCESSORS",
            }
        },
        "PYTHONUTF8": "1",
        "PYTHONPATH": str(APP / "src"),
        "PLA_HOME": str(HOME),
        "PLA_V1_JOB_STACK": str(int(ISOLATED)),
        "PLA_MIRA_STACK": str(int(MIRA)),
        "PYTHONDONTWRITEBYTECODE": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        **values,
    }


def certificates(folder=HOME):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "PhisingLenAI loopback")])
    now = datetime.now(UTC)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=60))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(HOST))]), critical=False
        )
        .sign(key, hashes.SHA256())
    )
    (folder / "server.pem").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (folder / "server.key").write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )
    )
    pin = key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return base64.b64encode(hashlib.sha256(pin).digest()).decode()


def signing_key():
    signing = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pair = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(signing))
    pair.pop("key_ops", None)
    pair.update(kid=str(uuid4()), use="sig", alg="RS256")
    write("jwks.json", {"keys": [{k: pair[k] for k in ("kty", "n", "e", "kid", "alg", "use")}]})
    return pair


def provision(model_dir):
    if HOME.exists():
        raise SystemExit("Existing V1 data. Use start or status.")
    from phisinglenai.inference.bundle import WEIGHT_FILE, Manifest, digest
    from scripts.pack_m5_016 import WEIGHTS

    for mode in ("B1", "B3"):
        folder = model_dir / f"run016-{mode}"
        manifest = Manifest.model_validate_json((folder / "manifest.json").read_bytes())
        if (
            manifest.status != "RESEARCH_ONLY"
            or manifest.weights_sha256 != WEIGHTS[mode]
            or digest((folder / WEIGHT_FILE[mode]).read_bytes()) != WEIGHTS[mode]
        ):
            raise ValueError("Unexpected research bundle")
    for port in [PUBLIC["pg"] - 4, PUBLIC["pg"] - 3, *PORTS, PUBLIC["pg"]]:
        with socket.socket() as sock:
            sock.bind((HOST, port))
    HOME.mkdir(parents=True)
    identity = (
        subprocess.check_output(["whoami.exe", "/user", "/fo", "csv", "/nh"], text=True)
        .strip()
        .split(",")[-1]
        .strip('"')
    )
    subprocess.run(
        ["icacls.exe", HOME, "/inheritance:r", "/grant:r", f"*{identity}:(OI)(CI)F"],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    write("public.json", {**PUBLIC, "pin": certificates()})
    pair = signing_key()
    people = {}
    passwords = {}
    for name in ROLES:
        password = secrets.token_urlsafe(23)
        salt = secrets.token_hex(16)
        passwords[name] = password
        people[name] = {
            "salt": salt,
            "sub": str(uuid4()),
            "hash": hashlib.scrypt(
                password.encode(), salt=salt.encode(), n=2**14, r=8, p=1, dklen=64
            ).hex(),
        }
    write("issuer.json", {"jwks": {"keys": [pair]}, "cookies": [secrets.token_hex(48)], "people": people})
    write("logins.json", passwords)
    write(
        "db.json",
        {
            key: secrets.token_hex(30)
            for key in ["postgres", "webapp", "observer", "cleaner", "editorial"]
        },
    )
    (HOME / "snapshots").mkdir()
    for mode in ("B1", "B3"):
        shutil.copytree(model_dir / f"run016-{mode}", HOME / "models" / f"run016-{mode}")
    for name in ("reference.json", "calibration.json"):
        shutil.copyfile(model_dir / name, HOME / "models" / name)
    secret = HOME / "init-secret"
    secret.write_text(read("db.json")["postgres"] + "\n", encoding="ascii")
    try:
        pg(
            "initdb",
            "--locale=C",
            "-E",
            "UTF8",
            "-U",
            "postgres",
            "-A",
            "scram-sha-256",
            "--pwfile=" + str(secret),
        )
    finally:
        secret.unlink()
    with (HOME / "pg/postgresql.conf").open("a", encoding="utf8") as out:
        out.write(
            f"\nlisten_addresses='127.0.0.1'\nport={PUBLIC['pg']}\njit=off\ntimezone='UTC'\nlog_min_error_statement=panic\nlog_parameter_max_length_on_error=0\n"
        )
    start_pg()
    database()
    grant_archiver()


def pg(command, *args, check=True):
    return subprocess.run(
        [PG / (command + ".exe"), "-D", HOME / "pg", *args],
        env=env(),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=check,
    )


def dsn(name, db="postgres"):
    return f"postgresql://{name}:{read('db.json')[name]}@{HOST}:{PUBLIC['pg']}/{db}"


def start_pg():
    if pg("pg_ctl", "status", check=False).returncode:
        pg("pg_ctl", "-l", HOME / "postgres.log", "-w", "start")
    with psycopg.connect(dsn("postgres")) as conn:
        if Path(conn.execute("SHOW data_directory").fetchone()[0]).resolve() != (HOME / "pg").resolve():
            raise ValueError("Unexpected database")


def database():
    from phisinglenai.inference.bundle import Manifest, digest
    from phisinglenai.persistence.grants import (
        grant_cleanup,
        grant_collection,
        grant_observer,
        grant_runtime,
    )

    subprocess.run(
        [PY, "-m", "alembic", "upgrade", "head"],
        cwd=APP,
        env=env(MIGRATION_DATABASE_URL=dsn("postgres")),
        check=True,
    )
    with psycopg.connect(dsn("postgres")) as conn:
        for name, grant in [
            ("webapp", grant_runtime),
            ("observer", grant_observer),
            ("cleaner", grant_cleanup),
            ("editorial", grant_collection),
        ]:
            if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (name,)).fetchone():
                conn.execute(
                    sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                        sql.Identifier(name), sql.Literal(read("db.json")[name])
                    )
                )
            grant(conn, name)
        for name, person in read("issuer.json")["people"].items():
            uid = person["sub"]
            conn.execute(
                "INSERT INTO app.principal(id,subject) VALUES (%s,%s) ON CONFLICT DO NOTHING", (uid, uid)
            )
            conn.execute(
                "INSERT INTO app.role_grant VALUES (%s,%s) ON CONFLICT DO NOTHING", (uid, ROLES[name])
            )
        for mode in ("B1", "B3"):
            data = (HOME / "models" / f"run016-{mode}" / "manifest.json").read_bytes()
            manifest = Manifest.model_validate_json(data)
            item = manifest.identity(digest(data))
            manifest.check(item, "replay")
            conn.execute(
                """INSERT INTO app.model_bundle VALUES (%s,%s,%s,%s,%s,%s,%s,'APPROVED','{}')
                            ON CONFLICT DO NOTHING""",
                (
                    item.bundle,
                    item.mode,
                    item.schema,
                    item.extractor,
                    item.calibration,
                    item.artifact_uri,
                    item.artifact_hash,
                ),
            )
            conn.execute(
                "INSERT INTO app.deployment(scope,bundle_id) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                ("MODEL_" + mode, item.bundle),
            )
        print("Schema", conn.execute("SELECT version_num FROM alembic_version").fetchone()[0])


def build():
    ui = HOME / "ui"
    front = APP / "frontend"
    subprocess.run(
        ["node", front / "node_modules/vite/bin/vite.js", "build", "--outDir", ui],
        cwd=front,
        env=env(
            VITE_OIDC_AUTHORITY=PUBLIC["issuer"],
            VITE_OIDC_CLIENT_ID=PUBLIC["client"],
            VITE_OIDC_SCOPE="openid assessment",
            VITE_LOCAL_AGENT="1",
        ),
        check=True,
    )
    dest = ui / "local-agent"
    dest.mkdir(exist_ok=True)
    for file in (
        "pyodide.mjs",
        "pyodide.asm.mjs",
        "pyodide.asm.wasm",
        "python_stdlib.zip",
        "pyodide-lock.json",
    ):
        shutil.copyfile(HERE / "node_modules/pyodide" / file, dest / file)
    shutil.copyfile(HERE / "worker.mjs", dest / "worker.mjs")
    agents = APP / "src/phisinglenai/agents"
    paths = [agents / name for name in ("context_revision.py", "revision_scope.py", "local_input.py")]
    for directory in ["vn_scope8", "vn_scope81", "vn_scope82"]:
        paths.extend(
            p
            for p in (agents / directory).iterdir()
            if (p.suffix == ".py" and p.name != "gemini.py")
            or p.name in {"guides.vi.json", "vocabulary.json"}
        )
    write(
        "ui/local-agent/engine.json",
        {p.relative_to(agents).as_posix(): p.read_text(encoding="utf8") for p in paths},
    )

    write("built.json", {"manifest": build_id(), "entry": hashlib.sha256((ui / "index.html").read_bytes()).hexdigest()})


def ui_matches():
    entry = HOME / "ui/index.html"
    if not entry.is_file() or not (HOME / "built.json").is_file():
        return False
    built = read("built.json")
    return (built.get("manifest") == build_id()
            and built.get("entry") == hashlib.sha256(entry.read_bytes()).hexdigest())


def build_id():
    return hashlib.sha256(
        (APP / ".v1-files.json").read_bytes() + (HERE / "worker.mjs").read_bytes()
    ).hexdigest()


def process_info(pid, stamp=None):
    # Guard against recycled PIDs before touching a service owned by this launcher.
    script = """
    $p=Get-Process -Id ([int]$env:MANAGED_PID) -ErrorAction SilentlyContinue
    if($p){
      $null=$p.Handle
      $tick=$p.StartTime.ToUniversalTime().Ticks.ToString()
      if ($env:EXPECTED_TICK -and $env:EXPECTED_TICK -eq $tick){
        Get-CimInstance Win32_Process -Filter "ParentProcessId=$($p.Id) AND Name='python.exe'" | ForEach-Object {
          if ($_.CreationDate -ge $p.StartTime.AddSeconds(-1)) {
            Stop-Process -Id $_.ProcessId -ErrorAction SilentlyContinue
          }
        }
        if(!$p.HasExited){ Stop-Process -InputObject $p -ErrorAction SilentlyContinue }
        $null=$p.WaitForExit(5000)
      }
      $tick
    }
    exit 0"""
    return subprocess.check_output(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        creationflags=subprocess.CREATE_NO_WINDOW,
        env=env(MANAGED_PID=str(int(pid)), EXPECTED_TICK=stamp or ""),
        text=True,
    ).strip()


def managed():
    return read("process.json") if (HOME / "process.json").exists() else {}


def service(name, args, **settings):
    records = managed()
    if name in records and process_info(records[name][0]) == records[name][1]:
        return
    with (HOME / (name + ".log")).open("ab") as f:
        proc = subprocess.Popen(
            args,
            cwd=APP,
            env=env(**settings),
            stdout=f,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    stamp = process_info(proc.pid)
    if not stamp or proc.poll() is not None:
        raise RuntimeError(name + " failed to launch. See private log.")
    records[name] = [proc.pid, stamp]
    write("process.json", records)


def native():
    if not (HOME / "native.json").is_file():
        return {}
    stamp = read("native.json")
    path = HOME / "trees.dll"
    if (
        stamp["source"] != hashlib.sha256((HERE / "trees.c").read_bytes()).hexdigest()
        or stamp["module"] != hashlib.sha256(path.read_bytes()).hexdigest()
    ):
        raise SystemExit("Native replay module changed. Stop and recompile.")
    return {"PLA_REPLAY_TREES": str(path), "PLA_REPLAY_SHA256": stamp["module"]}


def compile_module():
    compiler = ROOT / "artifacts/runs/p0/compiler/ziglang/zig.exe"
    if subprocess.check_output([compiler, "version"], text=True).strip() != "0.13.0":
        raise ValueError("Use pinned compiler")
    path = HOME / "trees.dll"
    subprocess.run(
        [compiler, "cc", "-O3", "-ffp-contract=off", "-shared", HERE / "trees.c", "-o", path], check=True
    )
    write(
        "native.json",
        {
            "source": hashlib.sha256((HERE / "trees.c").read_bytes()).hexdigest(),
            "module": hashlib.sha256(path.read_bytes()).hexdigest(),
        },
    )
    print("Replay trees", native()["PLA_REPLAY_SHA256"])


def maintenance():
    tasks = [
        (
            "verification",
            ["phisinglenai.verification.cleanup"],
            {"CLEANUP_DATABASE_URL": dsn("cleaner"), "SNAPSHOT_ROOT": str(HOME / "snapshots")},
        ),
        (
            "snapshots",
            ["phisinglenai.snapshots.cleanup"],
            {"SNAPSHOT_CLEANUP_DATABASE_URL": dsn("archiver"), "SNAPSHOT_ROOT": str(HOME / "snapshots")},
        ),
        *[
            (
                mode,
                ["phisinglenai.knowledge.collection", mode, "--env", "replay"],
                {"COLLECTION_DATABASE_URL": dsn("editorial"), "COLLECTION_ALLOWLIST_JSON": "[]"},
            )
            for mode in ("cards", "jobs")
        ],
    ]
    report = {}
    for name, task, settings in tasks:
        proc = subprocess.run(
            [PY, "-m", *task],
            cwd=APP,
            env=env(**settings),
            capture_output=True,
            check=False,
            timeout=90,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        report[name] = proc.returncode
        if not proc.returncode and name in {"verification", "cards"}:
            report[name + "_counters"] = json.loads(proc.stdout)
    report["ok"] = all(report[k] == 0 for k, _, _ in tasks)
    report["at"] = time.time()
    tmp = HOME / "work.tmp"
    tmp.write_text(json.dumps(report), encoding="utf8")
    tmp.replace(HOME / "work.json")
    print(json.dumps(report), flush=True)
    return report["ok"]


def background():
    while True:
        try:
            success = maintenance()
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as exc:
            success = False
            print("Maintenance failed", type(exc).__name__, flush=True)
        time.sleep(900 if success else 60)


def grant_archiver():
    credentials = read("db.json")
    if "archiver" not in credentials:
        credentials["archiver"] = secrets.token_hex(30)
        write("db.json", credentials)
    with psycopg.connect(dsn("postgres")) as conn:
        if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname='archiver'").fetchone():
            conn.execute(
                sql.SQL("CREATE ROLE archiver LOGIN PASSWORD {}").format(
                    sql.Literal(credentials["archiver"])
                )
            )
        conn.execute("GRANT USAGE ON SCHEMA app TO archiver")
        conn.execute(
            "GRANT SELECT(id,expires_at,object_uri),UPDATE(object_uri) ON app.snapshot TO archiver"
        )


def gemini_active():
    return (
        (HOME / "api-profile.json").is_file()
        and read("api-profile.json")["gemini"]
        and any(name.startswith("api") for name in managed())
    )


def review_archive():
    shared = HOME / "review-sources"
    return shared if shared.exists() else ROOT / "data/raw/agent-vn/v1-sources"


def verify_archive(folder):
    from phisinglenai.agents.reference_review import GUIDES, SOURCE, Index, guide, review

    rows = [
        dict(topic=topic, code=code, id=f"context-{topic}-{code}",
             slot=GUIDES[topic]["states"][code]["slot"], source_hash=SOURCE, guide=guide(topic, code))
        for topic, code in Index().claims
    ]
    dossier = review(folder, rows)
    if (dossier["verified_files"], len(dossier["items"]),
            sum(len(item["steps"]) for item in dossier["items"])) != (29, 12, 24):
        raise ValueError("Incomplete local review archive")


def install_review(source):
    """Keep a verified copy outside disposable checkouts and the public UI."""
    import tempfile

    if not (HOME / "public.json").is_file():
        raise SystemExit("Initialize the local V1 stack first.")
    dest = HOME / "review-sources"
    if dest.exists():
        verify_archive(dest)
        print("Existing review archive verified. No files replaced.")
        return
    with tempfile.TemporaryDirectory(dir=HOME) as work:
        stage = Path(work) / "archive"
        stage.mkdir()
        files = list(source.glob("*.html.gz"))
        if len(files) != 29 or any(f.is_symlink() or not f.is_file() for f in files):
            raise ValueError("Expected exactly 29 local review documents")
        for file in files:
            shutil.copyfile(file, stage / file.name)
        verify_archive(stage)
        stage.rename(dest)
    print("Verified 29 documents, 12 items and 24 steps. Restart existing API workers to apply.")


def start(explain_key=None):
    records = managed()
    active = any(name.startswith("api") for name in records)
    if not active:
        write("api-profile.json", {"gemini": bool(explain_key), "build": build_id()})
    elif gemini_active() and not explain_key:
        for port in PUBLIC["ports"]:
            pid, tick = records.get("api" + str(port), (None, None))
            if not pid or process_info(pid) != tick:
                raise SystemExit(
                    "Use stop then start-gemini to replace a worker with the configured provider."
                )
    start_pg()
    if not active:
        # Older disposable workstation profiles already have models and accounts.
        # Upgrade their schema without re-running the initialization fixtures.
        subprocess.run(
            [PY, "-m", "alembic", "upgrade", "head"], cwd=APP,
            env=env(MIGRATION_DATABASE_URL=dsn("postgres")), check=True,
        )
    if not ui_matches():
        build()
    service("issuer", ["node", HERE / "identity.mjs"])
    for port in PUBLIC["ports"]:
        service(
            "api" + str(port),
            [
                PY,
                "-m",
                "uvicorn",
                "phisinglenai.api.main:app",
                "--host",
                HOST,
                "--port",
                str(port),
                "--no-access-log",
            ],
            APP_ENV="replay",
            DATABASE_URL=dsn("webapp"),
            OIDC_ISSUER=PUBLIC["issuer"],
            OIDC_AUDIENCE=PUBLIC["audience"],
            OIDC_JWKS_FILE=str(HOME / "jwks.json"),
            MODEL_BUNDLE_ROOT=str(HOME / "models"),
            SNAPSHOT_ROOT=str(HOME / "snapshots"),
            **({"GEMINI_API_KEY": explain_key, "PLA_GEMINI_EXPLAIN": "1"} if explain_key else {}),
            PLA_REVIEW_ARCHIVE=str(review_archive()),
            PLA_TRACE_SPOOL=str(HOME / "trace-journal" / "events.sqlite3"),
            PLA_PREFILL="1",
            PLA_REPLAY_POOL="1",
            DB_POOL_SIZE="8",
            REQUESTS_PER_MINUTE="1200",
            **native(),
        )
    service(
        "observer",
        [
            PY,
            "-u",
            "-m",
            "phisinglenai.observability.worker",
            "--env",
            "replay",
            "--cycles",
            "0",
            "--interval-seconds",
            "30",
        ],
        OBSERVER_DATABASE_URL=dsn("observer"),
    )
    for port in PUBLIC["ports"]:
        for _ in range(60):
            try:
                with socket.create_connection((HOST, port), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.5)
        else:
            raise SystemExit("API did not bind")
    service("edge", ["node", HERE / "edge.mjs"])
    service(
        "queue",
        [PY, HERE / "outbox.py"],
        CLEANUP_DATABASE_URL=dsn("cleaner"),
        SNAPSHOT_ROOT=str(HOME / "snapshots"),
    )
    service("maintenance", [PY, HERE / "stack.py", "background"])
    for _ in range(25):
        if status(False, ready=False):
            break
        time.sleep(1)
    if not status(ready=False):
        raise SystemExit("Some services are not ready.")


def capacity_delay(used, remaining, warm_sockets):
    # 2 x (12 references + 3 x 60 analyses), optional health handshakes
    # and headroom for the web login. Never bypass the runtime quota.
    needed = 384 + 16 + (82 if warm_sockets else 0)
    return min(61, max(0, float(remaining) + 0.1)) if used + needed > 1200 else 0


def wait_for_capacity(warm_sockets):
    for cycle in range(2):
        with psycopg.connect(dsn("postgres")) as db:
            quota = db.execute(
                """
              SELECT q.used,extract(epoch FROM q.window_start+interval '1 minute'-clock_timestamp())
                FROM app.request_quota q JOIN app.principal p ON p.id=q.principal_id
               WHERE p.subject=%s AND q.window_start>=date_trunc('minute',clock_timestamp())
            """,
                (read("issuer.json")["people"]["member"]["sub"],),
            ).fetchone()
        pause = capacity_delay(*quota, warm_sockets) if quota else 0
        if not pause:
            return
        if cycle:
            raise SystemExit("Test member is in use. No requests sent.")
        print("Waiting for the test account quota before measurement", flush=True)
        time.sleep(pause)


def capacity(warm_sockets=False):
    wait_for_capacity(warm_sockets)
    # HTTPS timings include network, queuing and JSON. Stage durations below
    # describe server-side work only and never include a URL, token or trace id.
    before = ledger()
    with psycopg.connect(dsn("postgres")) as db:
        since = db.execute("SELECT clock_timestamp()").fetchone()[0]
    subprocess.run(
        ["node", HERE / "probe.mjs"],
        env=env(PLA_LOAD="1", PLA_WARM_SOCKETS=str(int(warm_sockets))),
        check=True,
    )
    if ledger() != before:
        raise ValueError("Unexpected dispatch during load")
    name = f"capacity-{len(PUBLIC['ports'])}.json"
    run = read(name)
    with psycopg.connect(dsn("postgres")) as db:
        rows = db.execute(
            """
           WITH stages AS (
            SELECT t.stage,t.duration_ms,t.occurred_at,
                   lag(t.occurred_at) OVER (PARTITION BY t.attempt_id ORDER BY t.seq) AS earlier
            FROM app.trace_event t JOIN app.assessment a ON a.trace_id=t.trace_id
            WHERE t.env='replay' AND t.occurred_at >= %s AND a.mode='B1'
           )
           SELECT stage,count(*),round(avg(duration_ms),2),
                  round(avg(extract(epoch FROM occurred_at-earlier)*1000),2)
           FROM stages GROUP BY stage ORDER BY stage
        """,
            (since,),
        ).fetchall()
    stages = {
        k: {
            "n": n,
            "mean_duration_ms": float(d) if d is not None else None,
            "mean_delta_ms": float(delta) if delta is not None else None,
        }
        for k, n, d, delta in rows
    }
    for stage in (
        "request_received",
        "access_checked",
        "bundle_selected",
        "inference_finished",
        "evidence_checked",
        "assessment_committed",
        "request_finished",
    ):
        if stages.get(stage, {}).get("n") != 192:
            raise ValueError("Incomplete B1 telemetry or concurrent traffic")
    run.update(b1_stages=stages, extra_sends=0)
    if ISOLATED:
        run["build"] = read("api-profile.json").get("build")
    write(name, run)


def scale(workers):
    if workers not in (2, 4, 6):
        raise SystemExit("Specify --workers 2, 4 or 6")
    if gemini_active() and workers != len(PUBLIC["ports"]):
        raise SystemExit(
            "Use stop then start-gemini --workers N to configure the same provider on every API."
        )
    config = read("public.json")
    previous = config["ports"]
    ports = PORTS[:workers]
    for port in set(ports) - set(previous):
        with socket.socket() as sock:
            sock.bind((HOST, port))
    if previous == ports:
        start()
        return
    # Do not route any requests to a new API until it has loaded the active bundles.
    records = managed()
    process_info(*records.pop("edge"))
    for port in set(previous) - set(ports):
        process_info(*records.pop("api" + str(port)))
    write("process.json", records)
    PUBLIC["ports"] = ports
    write("public.json", {**config, "ports": ports})
    start()
    if not status():
        raise SystemExit("Stack not ready. Check the local logs before testing.")


def stop():
    for name, (pid, stamp) in reversed(list(managed().items())):
        if stamp and process_info(pid, stamp) == stamp:
            print("Stopped", name)
    write("process.json", {})
    if not pg("pg_ctl", "status", check=False).returncode:
        pg("pg_ctl", "-m", "fast", "-w", "stop")


def journal_counts():
    """Read aggregates only. Missing or unreadable storage is not an empty queue."""
    import sqlite3
    from contextlib import closing

    path = HOME / "trace-journal" / "events.sqlite3"
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            count, blocked, retries, created = db.execute("""
                SELECT count(*),coalesce(sum(blocked),0),coalesce(sum(tries),0),min(created)
                FROM pending
            """).fetchone()
        return {
            "pending": count - blocked, "blocked": blocked, "retries": retries,
            "oldest_seconds": max(0, int(time.time() - created)) if count else 0,
        }
    except (sqlite3.Error, OSError):
        return None


def status(verbose=True, ready=True):
    check = "ready" if ready else "health"
    ctx = ssl.create_default_context(cafile=str(HOME / "server.pem"))
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=ctx)
    )
    services = {
        "oidc": PUBLIC["issuer"] + "/.well-known/openid-configuration",
        "ui": PUBLIC["origin"] + "/",
        **{f"api{p}": f"http://{HOST}:{p}/api/v1/phishing/{check}" for p in PUBLIC["ports"]},
    }
    checks = {}
    for name, url in services.items():
        try:
            with opener.open(url, timeout=3) as response:
                checks[name] = response.status == 200 and (
                    name != "oidc" or json.load(response)["issuer"] == PUBLIC["issuer"]
                )
        except OSError:
            checks[name] = False
    try:
        with psycopg.connect(dsn("postgres"), connect_timeout=2) as conn:
            checks["database"] = (
                conn.execute("SELECT version_num FROM alembic_version").fetchone()[0] == "0013"
            )
            checks["observer"] = bool(
                conn.execute(
                    "SELECT 1 FROM app.ops_heartbeat WHERE env='replay' AND completed_at > now()-interval '90s'"
                ).fetchone()
            )
    except psycopg.Error:
        checks["database"] = False
    if ready:
        try:
            verify_archive(review_archive())
            checks["review_archive"] = True
        except (OSError, KeyError, IndexError, ValueError, EOFError):
            checks["review_archive"] = False
        checks["ui_matches"] = ui_matches()
        job = read("work.json") if (HOME / "work.json").exists() else {}
        queue = read("queue.json") if (HOME / "queue.json").is_file() else {}
        checks["queue"] = bool(queue.get("ok") and time.time() - queue["at"] < 90)
        journal = journal_counts()
        checks["trace_journal"] = bool(journal and not journal["blocked"] and journal["oldest_seconds"] < 90)
        checks["maintenance"] = bool(job.get("ok") and time.time() - job["at"] < 1000)
    if verbose:
        print(json.dumps(checks))
    return all(checks.values())


def ledger():
    with psycopg.connect(dsn("postgres")) as db:
        return db.execute(
            "SELECT count(*),coalesce(sum(sent_count),0) FROM app.llm_reservation"
        ).fetchone()


def gemini_load(parallel=None):
    from collections import Counter
    from math import ceil

    if not gemini_active() or not status():
        raise SystemExit("Start the dedicated Gemini stack first")
    before = ledger()
    with psycopg.connect(dsn("postgres")) as db:
        since = db.execute("SELECT clock_timestamp()").fetchone()[0]
    if parallel not in (None, 10, 30):
        raise ValueError("Unknown load")
    subprocess.run(
        ["node", HERE / "probe.mjs"],
        env=env(PLA_GEMINI_LOAD="1", PLA_GEMINI_WAVE=str(parallel or 0)),
        check=True,
    )
    result = read("gemini-load.json")
    with psycopg.connect(dsn("postgres")) as db:
        rows = db.execute(
            """
            SELECT status,sent_count,tokens,elapsed_ms,validated,late,model_version FROM app.llm_reservation
            LEFT JOIN app.ops_delivery USING(assessment_id)
            WHERE purpose='EXPLAIN' AND reserved_at>=%s ORDER BY reserved_at
        """,
            (since,),
        ).fetchall()
    sends = sum(x[1] for x in rows)
    ok = sum(v["mode"] == "EXPLAIN" for wave in result["waves"] for v in wave["rows"])
    count = sum(w["size"] for w in result["waves"])
    if (
        not 0 < count <= (parallel or 14)
        or (parallel is not None and [w["size"] for w in result["waves"]] != [parallel])
        or len(rows) != count
        or ledger() != (before[0] + count, before[1] + sends)
        or result["networkLeaks"]
        or not result["restored"]
        or ok != sum(r[0] == "SUCCESS" for r in rows)
        or any(
            r[1] > 1
            or r[6] != "gemini-3.5-flash-lite"
            or (r[0] == "SUCCESS" and not (r[1] == 1 and r[4] and not r[5]))
            for r in rows
        )
    ):
        raise ValueError("Unreconciled provider run")

    def stats(samples):
        values = sorted(samples)
        return {
            "n": len(values),
            **{
                f"p{n}_ms": values[ceil(n * len(values) / 100) - 1] if values else None
                for n in (50, 95, 99)
            },
        }

    result.update(
        model="gemini-3.5-flash-lite",
        sent=sends,
        success=ok,
        tokens=sum(x[2] or 0 for x in rows),
        missing_tokens=sum(x[1] == 1 and x[2] is None for x in rows),
        unsent=count - sends,
        statuses=dict(Counter(x[0] for x in rows)),
        gateway=stats(x[3] for x in rows if x[3] is not None),
        client={
            str(k): stats(r["ms"] for w in result["waves"] if w["size"] == k for r in w["rows"])
            for k in sorted({w["size"] for w in result["waves"]})
        },
    )
    result["workers"] = len(PUBLIC["ports"])
    result["manifest"] = build_id()
    write("gemini-load.json", result)
    print(json.dumps(result))


def gemini_probe():
    # Compare ledger deltas, never assume the database is empty between runs.
    before = ledger()
    with psycopg.connect(dsn("postgres")) as db:
        cutoff = db.execute("SELECT clock_timestamp()").fetchone()[0]
    subprocess.run(["node", HERE / "probe.mjs"], cwd=HERE, env=env(PLA_GEMINI_TEST="1"), check=True)
    with psycopg.connect(dsn("postgres")) as db:
        rows = db.execute(
            """
            SELECT l.model_version,l.status,l.sent_count,l.tokens,d.validated,d.late,d.elapsed_ms
            FROM app.llm_reservation l LEFT JOIN app.ops_delivery d USING (assessment_id)
            WHERE l.reserved_at >= %s AND l.purpose='EXPLAIN'
        """,
            (cutoff,),
        ).fetchall()
    if len(rows) != 1 or ledger() != (before[0] + 1, before[1] + 1):
        raise ValueError("Unexpected provider ledger change")
    model, state, sends, tokens, valid, late, ms = rows[0]
    if (model, state, sends, valid, late) != ("gemini-3.5-flash-lite", "SUCCESS", 1, True, False):
        raise ValueError("Check delivery status")
    result = read("gemini.json")
    if MIRA and not result.get("mira"):
        raise ValueError("Missing inline Mira confirmation")
    if result["local"] != 3 or not result["react"] or not result["restored"] or result["networkLeaks"]:
        raise ValueError("Check consent and browser egress")
    result.update(
        model=model, status=state, sends=sends, tokens=tokens, validated=valid, late=late, elapsed_ms=ms
    )
    write("gemini.json", result)
    print("Verified one EXPLAIN delivery", model, state, ms, "ms", tokens, "tokens")


def mira_key():
    if not MIRA:
        return None
    from dotenv import dotenv_values

    return os.environ.get("GEMINI_API_KEY") or dotenv_values(
        ROOT / ".env", interpolate=False, encoding="utf-8-sig"
    ).get("GEMINI_API_KEY")


def start_gemini(workers=None):
    import getpass
    import re

    if any(name.startswith("api") for name in managed()):
        raise SystemExit("Stop this dedicated stack before changing provider settings.")
    key = os.environ.get("GEMINI_API_KEY") or mira_key() or getpass.getpass("Gemini key (hidden): ")
    if not re.fullmatch(r"[A-Za-z0-9._~-]{20,256}", key):
        raise SystemExit("Invalid key format")
    if workers:
        PUBLIC["ports"] = PORTS[:workers]
        write("public.json", {**read("public.json"), "ports": PUBLIC["ports"]})
    start(explain_key=key)


def probe():
    from phisinglenai.observability.audit import issue_ticket
    from scripts.ops_access import revoke
    from sqlalchemy import text

    from phisinglenai.persistence import Database

    previous_ledger = ledger()
    db = Database(dsn("postgres"), pool_size=1)
    try:
        with db.engine.begin() as conn:
            actor = UUID(read("issuer.json")["people"]["support"]["sub"])
            ticket = issue_ticket(
                conn, actor=actor, role="SUPPORT", env="replay", purpose="INCIDENT", minutes=5
            )
        try:
            subprocess.run(
                ["node", HERE / "probe.mjs"], cwd=HERE, env=env(PLA_TICKET=str(ticket)), check=True
            )
        finally:
            with db.engine.begin() as conn:
                revoke(conn, "replay", ticket)
        with db.engine.begin() as conn:
            n = conn.scalar(
                text("""SELECT count(*) FROM app.audit_event WHERE ticket_id=:key AND
                    action='TRACE_READ' AND result='OK' AND actor_id=:actor"""),
                {"key": ticket, "actor": actor},
            )
            if not n or ledger() != previous_ledger:
                raise ValueError("Missing trace audit or unexpected dispatch ledger change")
            for table in ("trace_event", "audit_event", "context_event", "context_proposal"):
                if conn.scalar(
                    text(
                        f"SELECT EXISTS(SELECT FROM app.{table} t WHERE strpos(to_json(t)::text,'V1LOCAL')>0)"
                    )
                ):
                    raise ValueError("Raw marker in storage")
        result = read("probe.json")
        result.update(trace_audited=n, revoked_ticket=True, marker_tables=4, dispatch_ledger=0)
        if ISOLATED:
            result["build"] = read("api-profile.json").get("build")
        write("probe.json", result)
        print("Access audited, ticket revoked, marker absent.")
    finally:
        db.close()


def restore():
    """Read the running replay stack. Only the fresh disposable database is written."""
    from tempfile import TemporaryDirectory

    from scripts.ops_access import report_violation
    from scripts.verify_restore import compare
    from sqlalchemy import text

    from phisinglenai.inference.bundle import Manifest, digest, load
    from phisinglenai.persistence import Database
    from phisinglenai.snapshots.storage import PrivateStore

    if not status():
        raise SystemExit("Start the isolated stack first.")
    start_pg()
    if not maintenance():
        raise SystemExit("Incomplete maintenance")
    database_name = "restore_" + uuid4().hex
    dbname = sql.Identifier(database_name)

    def tool(executable, db, *args, archive=None):
        # No DSN, secret or payload in argv or console.
        result = subprocess.run(
            [
                PG / (executable + ".exe"),
                "-h",
                HOST,
                "-p",
                str(PUBLIC["pg"]),
                "-U",
                "postgres",
                "-d",
                db,
                "--no-password",
                *args,
            ],
            env=env(PGPASSWORD=read("db.json")["postgres"]),
            input=archive,
            capture_output=True,
            check=False,
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=120,
        )
        if result.returncode:
            raise RuntimeError(executable + " failed")
        return result.stdout

    def verify_files(conn, path):
        store = PrivateStore(path / "snapshots")
        refs = conn.execute(
            "SELECT id,object_uri,html_hash FROM app.snapshot WHERE object_uri IS NOT NULL"
        ).fetchall()
        if not refs or len(refs) != len(list((path / "snapshots/v1").glob("*"))):
            raise ValueError("Unmatched object count")
        for sid, uri, checksum in refs:
            if uri != store.ref_for(sid):
                raise ValueError("Unmatched object")
            store.read(uri, checksum)
        models = conn.execute("SELECT id,artifact_hash FROM app.model_bundle").fetchall()
        if len(models) != 2:
            raise ValueError("Missing models")
        for bundle, checksum in models:
            if bundle not in ("run016-B1", "run016-B3"):
                raise ValueError("Unexpected bundle")
            data = (path / "models" / bundle / "manifest.json").read_bytes()
            if checksum != digest(data):
                raise ValueError("Manifest drift")
            load(path / "models", Manifest.model_validate_json(data).identity(checksum), "replay")
        sources = conn.execute("SELECT content_hash FROM app.source WHERE state='APPROVED'").fetchall()
        if not sources:
            raise ValueError("Empty source set")
        for (checksum,) in sources:
            if hashlib.sha256((path / f"source-{checksum}.json").read_bytes()).hexdigest() != checksum:
                raise ValueError("Source drift")
        return {"snapshots": len(refs), "models": len(models), "sources": len(sources)}

    started = time.perf_counter()
    archive = tool("pg_dump", "postgres", "--format=custom")
    with (
        TemporaryDirectory(dir=HOME, prefix="drill-") as folder,
        psycopg.connect(dsn("postgres"), autocommit=True) as primary,
    ):
        copy = Path(folder).resolve()
        if copy.parent != HOME.resolve():
            raise ValueError("Unexpected restore path")
        for store in ("snapshots", "models"):
            shutil.copytree(HOME / store, copy / store)
        for file in HOME.glob("source-*.json"):
            shutil.copyfile(file, copy / file.name)
        from rag_check import ARCHIVE, verify

        copies = copy / "research"
        copies.mkdir()
        for file in ARCHIVE.glob("*.html.gz"):
            shutil.copyfile(file, copies / file.name)
        elapsed = time.perf_counter() - started
        primary.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(dbname))
        try:
            started = time.perf_counter()
            tool("pg_restore", database_name, "--exit-on-error", "--single-transaction", archive=archive)
            result = compare(dsn("postgres"), dsn("postgres", database_name))
            if result["result"] != "MATCH":
                raise ValueError(result)
            with psycopg.connect(dsn("postgres", database_name)) as conn:
                result["review_archive"] = verify(conn, copies)
                for name in ("llm_reservation", "ops_delivery"):
                    query = sql.SQL(
                        "SELECT count(*),sha256(convert_to(coalesce(string_agg(to_json(t)::text,',' ORDER BY assessment_id),''),'UTF8')) FROM app.{} t"
                    ).format(sql.Identifier(name))
                    receipt = conn.execute(query).fetchone()
                    if receipt != primary.execute(query).fetchone():
                        raise ValueError("Ledger differs from primary")
                    result[name] = receipt[0]
                result.update(verify_files(conn, copy))
                for table in ("trace_event", "audit_event", "context_event", "advice"):
                    query = sql.SQL("SELECT count(*) FROM app.{}").format(sql.Identifier(table))
                    n = conn.execute(query).fetchone()[0]
                    if n != primary.execute(query).fetchone()[0] or not n:
                        raise ValueError("Concurrent writes or missing rows. Repeat in a quiet window.")
                    result[table] = n
                if conn.execute(
                    "SELECT has_table_privilege('webapp','app.ops_heartbeat','UPDATE')"
                ).fetchone()[0]:
                    raise ValueError("Unexpected privilege")
            result.update(
                backup_seconds=round(elapsed, 3),
                archive_bytes=len(archive),
                restore_and_check_seconds=round(time.perf_counter() - started, 3),
            )
            db = Database(dsn("postgres", database_name), pool_size=1)
            try:
                with db.engine.begin() as conn:
                    one = report_violation(conn, "replay", "P1_CHANGED")
                    two = report_violation(conn, "replay", "P1_CHANGED")
                    if one != two or not conn.scalar(
                        text("""SELECT 1 FROM app.ops_incident WHERE id=:id
                            AND state='OPEN' AND severity='P0' AND owner_role='RELEASER'"""),
                        {"id": one},
                    ):
                        raise ValueError("Incident not opened or duplicate")
                    result["isolated_alert"] = {
                        "reports": 2,
                        "incidents": 1,
                        "severity": "P0",
                        "owner": "RELEASER",
                    }
                    conn.execute(
                        text("INSERT INTO app.collection_digest(content_hash) VALUES(repeat('9',64))")
                    )
            finally:
                db.close()
            altered = compare(dsn("postgres"), dsn("postgres", database_name))
            if altered["result"] != "BLOCKED" or "collected" not in altered["mismatches"]:
                raise ValueError("Unexpected acceptance after drift")
            result["drift"] = altered["result"]
        finally:
            primary.execute(sql.SQL("DROP DATABASE {}").format(dbname))
    write("restore.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "cmd",
        choices=[
            "init",
            "install-review",
            "build",
            "start",
            "journal",
            "status",
            "stop",
            "probe",
            "e2e",
            "restore",
            "start-gemini",
            "start-mira",
            "gemini-load",
            "gemini-probe",
            "bootstrap",
            "maintain",
            "background",
            "compile",
            "scale",
            "capacity",
            "open",
            "admin",
        ],
    )
    parser.add_argument("--models", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--workers", type=int, choices=(2, 4, 6))
    parser.add_argument("--parallel", type=int, choices=(10, 30))
    parser.add_argument("--warm-sockets", action="store_true")
    args = parser.parse_args()
    if args.cmd == "init":
        if not args.models:
            parser.error("--models is required")
        provision(args.models.resolve())
    elif args.cmd == "install-review":
        if not args.archive:
            parser.error("--archive is required")
        install_review(args.archive.resolve(strict=True))
    elif args.cmd == "bootstrap" and gemini_active():
        raise SystemExit("Bootstrap restarts the APIs. Use stop, bootstrap, stop, start-gemini.")
    elif args.cmd == "bootstrap":
        start()
        subprocess.run(["node", HERE / "probe.mjs"], cwd=HERE, env=env(PLA_BOOTSTRAP="1"), check=True)
        # Both registries warm all active model/KB pairs at application startup.
        for port in PUBLIC["ports"]:
            process_info(*managed()["api" + str(port)])
        start()
        if not status():
            raise SystemExit("Warm-up failed")
    elif args.cmd == "scale":
        scale(args.workers)
    elif args.cmd == "capacity":
        capacity(args.warm_sockets)
    elif args.cmd in {"open", "admin"}:
        if not status():
            raise SystemExit("Start the local stack first")
        subprocess.run(
            ["node", HERE / "open.mjs", *(["--admin"] if args.cmd == "admin" else [])],
            env=env(),
            check=True,
        )
    elif args.cmd == "compile":
        compile_module()
    elif args.cmd == "maintain":
        sys.exit(0 if maintenance() else 1)
    elif args.cmd == "background":
        background()
    elif args.cmd == "start-mira":
        if not MIRA:
            raise SystemExit("Requires PLA_MIRA_STACK=1")
        if not any(name.startswith("api") for name in managed()) and mira_key():
            start_gemini()
        else:
            start()
    elif args.cmd == "start-gemini":
        start_gemini(args.workers)
    elif args.cmd == "gemini-load":
        gemini_load(args.parallel)
    elif args.cmd == "gemini-probe":
        gemini_probe()
    elif args.cmd == "e2e":
        if gemini_active() or not status():
            raise SystemExit("Requires a healthy local replay stack with external explanation off.")
        probe()
        subprocess.run(["node", HERE / "mira-check.mjs"], cwd=HERE, env=env(), check=True)
        if MIRA:
            subprocess.run(["node", HERE / "mira-check.mjs", "chat"], cwd=HERE, env=env(), check=True)
        if not status():
            raise SystemExit("Local services changed during the test.")
    elif args.cmd == "probe":
        probe()
    elif args.cmd == "journal":
        stats = journal_counts()
        print(json.dumps(stats))
        sys.exit(0 if stats and not stats["blocked"] and not stats["pending"] else 1)
    elif args.cmd == "status":
        sys.exit(0 if status() else 1)
    elif args.cmd == "restore":
        restore()
    else:
        {"build": build, "start": start, "stop": stop}[args.cmd]()
