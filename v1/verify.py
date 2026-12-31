"""Run isolated V1 validation on Windows using installed PostgreSQL binaries."""

import argparse
import hashlib
import json
import os
import secrets
import socket
import subprocess
import tempfile
from pathlib import Path

from assemble import DEST, ROOT, assemble


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "stage",
        choices=[
            "api",
            "browser",
            "xai",
            "focus",
            "clock",
            "burst",
            "account",
            "steady",
            "trace",
            "restart",
        ],
    )
    parser.add_argument("--pg-bin", type=Path, required=True)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--evidence-dir", type=Path)
    args = parser.parse_args()
    if (
        args.stage in {"xai", "api", "focus", "burst", "steady", "account"}
        and not args.replay
    ):
        parser.error("--replay is required for the real research models")
    if args.replay and not (args.replay / "reference.json").is_file():
        parser.error("expected local replay root, no model download")
    pg = args.pg_bin.resolve()
    if not all(
        (pg / (file + ".exe")).is_file() for file in ["postgres", "pg_ctl", "initdb"]
    ):
        parser.error("missing PostgreSQL server binaries")
    assemble()
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(
            (
                "PG",
                "PLA_TRACE_SPOOL",
                "PLA_ACCOUNT_DIAG",
                "PLA_STUDY_",
                "POSTGRES",
                "GEMINI",
                "OIDC",
                "DATABASE",
                "CONTEXT_TEST_DSN",
                "GOOGLE_API",
                "M4_",
                "M5_",
                "M6_",
                "M11_",
                "M12_",
                "VITE_",
                "APP_ENV",
                "PYTEST_",
            )
        )
    }
    env.update(
        PYTHONPATH=str(DEST / "src"), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"
    )
    # Match stack.env on a single host. Spawning a BLAS thread pool per API
    # process consumes the Windows commit budget even on the native score path.
    if args.stage in {"steady", "restart", "account"}:
        env["PYTHONPATH"] += os.pathsep + str(Path(__file__).resolve().parent)
    env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    python = DEST / ".venv/Scripts/python.exe"
    if not python.is_file():
        subprocess.run(
            ["uv", "sync", "--locked", "--group", "ml"], cwd=DEST, env=env, check=True
        )
    out = (
        args.evidence_dir.resolve()
        if args.evidence_dir
        else ROOT / "artifacts/runs/checks"
    )
    out.mkdir(exist_ok=True, parents=True)
    run = Path(tempfile.mkdtemp(prefix=args.stage + "-", dir=out))

    def build_meta():
        return {
            "build": hashlib.sha256((DEST / ".v1-files.json").read_bytes()).hexdigest(),
            "edge": hashlib.sha256(
                (ROOT / "v1/runtime/edge.mjs").read_bytes()
            ).hexdigest(),
            "db": "pg"
            + subprocess.check_output([pg / "postgres.exe", "--version"], text=True)
            .split()[-1]
            .split(".")[0],
        }

    metadata = build_meta()
    (run / "build.json").write_text(json.dumps(metadata), encoding="ascii")
    print("Evidence", run, flush=True)
    for key in ("M4_EVIDENCE_DIR", "M11_EVIDENCE_DIR", "M12_EVIDENCE_DIR"):
        env[key] = str(run)
    if args.stage in {"xai", "api", "focus", "burst", "steady", "account"}:
        env["M5_REPLAY_ROOT"] = str(args.replay.resolve())
    if args.stage == "api":
        env.update(M12_BURST="1", M12_REVOKE_DRILL="1")
    if args.stage == "burst":
        env["M12_BURST"] = "1"
    targets = {
        "account": [str(Path(__file__).with_name("account_study.py").resolve())],
        "steady": [str(Path(__file__).with_name("steady.py").resolve())],
        "restart": [str(Path(__file__).with_name("restart_check.py").resolve())],
        "trace": [
            "tests/integration/test_v1_trace.py",
            "tests/integration/test_v1_journal.py",
        ],
        "burst": ["tests/integration/test_replay_burst.py"],
        "api": ["tests"],
        "browser": [
            "frontend/tests/test_assessment_browser.py",
            "frontend/tests/test_admin_browser.py",
        ],
        "xai": ["frontend/tests/test_assessment_browser.py"],
        "focus": [
            "tests/integration/test_v1_connected.py",
            "tests/integration/test_v1_model.py",
        ],
        "clock": [
            "tests/integration/test_agentops.py::test_proposal_cohort_expiry_replacement_and_missing_receipt"
        ],
    }
    clients = pg if (pg / "pg_dump.exe").exists() else pg.parent / "clients"
    if (clients / "pg_dump.exe").exists():
        env["PG_TEST_BIN"] = str(clients)
    with tempfile.TemporaryDirectory(prefix="pla-private-") as folder:
        path = Path(folder)
        secret = secrets.token_hex(30)
        password = path / "password"
        password.write_text(secret + "\n", encoding="ascii")
        database = path / "data"

        def server(program, *options):
            subprocess.run(
                [pg / (program + ".exe"), "-D", database, *options],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
                check=True,
            )

        server(
            "initdb",
            "--no-sync",
            "--locale=C",
            "-E",
            "UTF8",
            "-U",
            "postgres",
            "-A",
            "scram-sha-256",
            "--pwfile=" + str(password),
        )
        password.unlink()
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        durable = args.stage in {"restart", "account"} or (
            args.stage == "steady" and env.get("PLA_STEADY_TLS") == "1"
        )
        server(
            "pg_ctl",
            "-l",
            path / "server.log",
            "-w",
            "-o",
            ("" if durable else "-F ")
            + f"-h 127.0.0.1 -p {port} -c timezone=UTC -c jit=off"
            + (" -c track_wal_io_timing=on" if args.stage == "account" else ""),
            "start",
        )
        try:
            env["CONTEXT_TEST_DSN"] = (
                f"postgresql://postgres:{secret}@127.0.0.1:{port}/postgres"
            )

            def run_command(command, log):
                proc = subprocess.run(
                    [python, "-X", "utf8", "-m", *command],
                    cwd=DEST,
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    check=False,
                )
                result = proc.stdout.decode("utf8", errors="replace").replace(
                    secret, "***"
                )
                (run / log).write_text(result, encoding="utf8")
                print(result[-1600:], flush=True)
                if proc.returncode:
                    raise SystemExit(proc.returncode)

            run_command(
                [
                    "pytest",
                    "-q",
                    "--tb=short",
                    "--show-capture=no",
                    "-p",
                    "no:cacheprovider",
                    *(
                        [
                            "--import-mode=importlib",
                            "--rootdir=.",
                            "-c",
                            "pyproject.toml",
                        ]
                        if args.stage in {"steady", "restart", "account"}
                        else []
                    ),
                    *targets[args.stage],
                ],
                "test.log",
            )
            if args.stage == "api":
                run_command(["scripts.verify_handover", str(run)], "coverage.log")
            if metadata != build_meta():
                raise RuntimeError("Build changed during validation")
            (run / "suite.json").write_text(
                json.dumps({"stage": args.stage, "passed": True}), encoding="utf8"
            )
        finally:
            server("pg_ctl", "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    main()
