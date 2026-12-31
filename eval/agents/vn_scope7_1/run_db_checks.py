"""Local integration runner for pinned backend and isolated PostgreSQL test DBs.

Example from the docs worktree:
  python eval/agents/vn_scope7_1/run_db_checks.py --backend ../PhisingLenAI-context-p0 \
      --pg-bin <postgresql_bin> --suite replay

Only a fresh loopback cluster is used. No environment DSN is inherited. Do not
use this test utility with a production installation's data directory.
"""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BACKEND = "89f426eedfdd1af17953e1c5edc568017363af8c"
WINDOWS = os.name == "nt"
SUFFIX = ".exe" if WINDOWS else ""
FLAGS = subprocess.CREATE_NO_WINDOW if WINDOWS else 0
KEEP = frozenset(
    [
        "PATH",
        "SYSTEMROOT",
        "TEMP",
        "TMP",
        "USERPROFILE",
        "HOME",
        "APPDATA",
        "LOCALAPPDATA",
        "HOMEDRIVE",
        "HOMEPATH",
        "COMSPEC",
        "USERNAME",
        "PROGRAMFILES",
        "PROGRAMDATA",
        "PATHEXT",
    ]
)


def cases(suite):
    if suite in {"predictions", "repair"}:
        return [str(HERE / "test_suggested_context.py")]
    if suite == "bridges":
        return [
            "tests/api/test_context.py",
            "tests/api/test_health.py",
            *(
                str(HERE.parent / p / "test_api_bridge.py")
                for p in ("vn_scope2", "vn_scope3", "vn_scope4", "vn_scope7_1")
            ),
        ]
    paths = [str(HERE / "test_context_replay.py")]
    if suite == "dispatch":
        return [str(HERE / "test_dispatch_lab.py")]
    if suite == "history":
        return [str(HERE / "test_context_history.py")]
    if suite == "outage":
        return [str(HERE / "test_context_outage.py")]
    if suite == "probe":
        paths += ["-k", "VD15B1ED5"]
    if suite == "smoke":
        labels = json.loads((HERE / "oracle.json").read_text(encoding="utf8"))
        paths += [
            "-k",
            " or ".join(labels[i]["id"] for i in (0, 1, 160, 161, 320, 321)),
        ]
    return paths


def run(backend, pg, suite):
    backend, pg = backend.resolve(strict=True), pg.resolve(strict=True)
    python = backend / (".venv/Scripts/python.exe" if WINDOWS else ".venv/bin/python")
    if not python.is_file() or not (backend / "tests/api/test_context.py").is_file():
        raise ValueError("backend test environment missing")
    env = {k: v for k, v in os.environ.items() if k.upper() in KEEP}
    env.update(
        PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", NO_PROXY="127.0.0.1,localhost"
    )

    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=backend, env=env, text=True
        ).strip()

    if git("rev-parse", "HEAD") != BACKEND or git("status", "--porcelain"):
        raise ValueError("expected a clean, pinned context backend")

    def postgres(name, *args):
        subprocess.run(
            [str(pg / (name + SUFFIX)), *map(str, args)],
            env=env,
            cwd=backend,
            timeout=90,
            check=True,
            creationflags=FLAGS,
        )

    postgres("initdb", "--version")
    paths = cases(suite)
    if suite == "dispatch":
        env["VN71_DISPATCH_LAB"] = "disposable"
    if suite == "repair":
        env["VN71_MANUAL_LAB"] = "disposable"
    if suite in {"replay", "predictions", "repair"}:
        env["VN71_DB_CONNECTIONS"] = "pair"
    with tempfile.TemporaryDirectory(prefix="vn71-ephemeral-") as directory:
        box = Path(directory).resolve(strict=True)
        if box.parent != Path(tempfile.gettempdir()).resolve():
            raise RuntimeError("unexpected temp location")
        data, pwd = box / "pgdata", box / "bootstrap"
        key = secrets.token_urlsafe(32)
        with pwd.open("x", encoding="ascii") as handle:
            handle.write(key + "\n")
        postgres(
            "initdb",
            "--locale=C",
            "-E",
            "UTF8",
            "-D",
            data,
            "-U",
            "stage_test",
            "--auth=scram-sha-256",
            "--pwfile",
            pwd,
            "--no-sync",
        )
        pwd.unlink()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        options = f"-F -p {port} -h 127.0.0.1 -c jit=off -c log_statement=none"
        if not WINDOWS:
            options += " -c unix_socket_directories=''"
        postgres(
            "pg_ctl", "-D", data, "-o", options, "-w", "-l", box / "pg.log", "start"
        )
        try:
            dsn = f"host=127.0.0.1 port={port} user=stage_test password={key} dbname=postgres connect_timeout=4"
            result = subprocess.run(
                [
                    str(python),
                    "-X",
                    "utf8",
                    "-m",
                    "pytest",
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    *([] if suite == "fresh" else ["--maxfail=1"]),
                    "--import-mode=importlib",
                    "--tb=short",
                    *([] if suite == "probe" else ["--disable-warnings"]),
                    *paths,
                ],
                cwd=backend,
                env=dict(env, CONTEXT_TEST_DSN=dsn),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=7200,
            )
            output = result.stdout.decode("utf-8", errors="replace").replace(
                key, "[filtered]"
            )
            print(output, flush=True)
            if result.returncode:
                return result.returncode
            total = {
                "predictions": 960,
                "repair": 480,
                "dispatch": 33,
                "history": 3,
                "fresh": 480,
                "outage": 3,
                "probe": 1,
                "smoke": 6,
                "bridges": 28,
                "replay": 480,
            }[suite]
            lines = output.strip().splitlines()
            if (
                not lines
                or not lines[-1].startswith(f"{total} passed")
                or "skipped" in lines[-1]
            ):
                raise RuntimeError("expected full suite with no skipped tests")
            return 0
        finally:
            postgres("pg_ctl", "-D", data, "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pg-bin", type=Path, required=True)
    parser.add_argument("--backend", type=Path, required=True)
    parser.add_argument(
        "--suite",
        choices=(
            "dispatch",
            "predictions",
            "repair",
            "history",
            "fresh",
            "outage",
            "probe",
            "smoke",
            "bridges",
            "replay",
        ),
        required=True,
    )
    opts = parser.parse_args()
    sys.exit(run(opts.backend, opts.pg_bin, opts.suite))
