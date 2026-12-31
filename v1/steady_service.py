"""Launch the actual replay application outside the timed HTTP section."""

import json
import os
import re
from contextlib import contextmanager, redirect_stdout
from multiprocessing import get_context
from pathlib import Path
from threading import Thread
from time import monotonic, sleep

import uvicorn
from sqlalchemy import event

from phisinglenai.api.main import create_app
from phisinglenai.persistence import Database


def inspect_errors(engine):
    # Only for this short-lived worker. Do not log SQL, exception messages,
    # paths, trace IDs, connection strings or request parameters.
    report = Path(os.environ["M12_EVIDENCE_DIR"]) / f"db-errors-{os.getpid()}.jsonl"

    @event.listens_for(engine, "handle_error")
    def on_error(ctx):
        state = getattr(ctx.original_exception, "sqlstate", None)
        category = next(
            (name for name in ("trace_event", "ops_ingress") if name in (ctx.statement or "")), "other"
        )
        item = {
            "table": category,
            "disconnect": bool(ctx.is_disconnect),
            "state": state if re.fullmatch(r"[0-9A-Z]{5}", state or "") else "unknown",
        }
        try:
            with report.open("a", encoding="ascii") as out:
                out.write(json.dumps(item) + "\n")
        except OSError:
            pass


def watch_collections():
    import gc
    from time import perf_counter

    start = {}
    pauses = {i: [] for i in range(3)}

    def observe(phase, info):
        generation = info["generation"]
        if phase == "start":
            start[generation] = perf_counter()
        elif generation in start:
            pauses[generation].append(round(1000 * (perf_counter() - start[generation]), 2))

    gc.callbacks.append(observe)

    def stop():
        gc.callbacks.remove(observe)
        path = Path(os.environ["M12_EVIDENCE_DIR"]) / f"gc-{os.getpid()}.json"
        path.write_text(json.dumps(pauses), encoding="ascii")

    return stop


def serve(sock, dsn, settings, store, ready, stop, output, width, arm=None):
    assert settings.env == "replay" and settings.model_root
    if os.getenv("PLA_STEADY_GENERIC") == "1":
        # Disposable workers only. The migration role and persistent replay
        # server keep PostgreSQL's automatic plan selection.
        os.environ["PGOPTIONS"] = "-c plan_cache_mode=force_generic_plan"
    pool = Database(dsn, pool_size=width)
    try:
        if os.getenv("PLA_STEADY_GENERIC") == "1":
            with pool.engine.connect() as conn:
                assert conn.exec_driver_sql("SHOW plan_cache_mode").scalar_one() == "force_generic_plan"
        inspect_errors(pool.engine)
        os.environ["PLA_TRACE_SPOOL"] = str(output.with_suffix(".sqlite3").resolve())
        app = create_app(settings, database=pool, store=store)
        with output.open("w", encoding="utf8") as log, redirect_stdout(log):
            server = uvicorn.Server(
                uvicorn.Config(
                    app,
                    access_log=False,
                    log_level="critical",
                    timeout_keep_alive=5,
                    timeout_graceful_shutdown=2,
                )
            )
            thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            thread.start()
            try:
                while not server.started:
                    if not thread.is_alive() or stop.is_set():
                        raise RuntimeError("API startup failed")
                    sleep(0.05)
                assert app.state.telemetry.durable and app.state.telemetry._wire
                if os.getenv("PLA_DIAG_GC") == "1":
                    end_gc = watch_collections()
                if os.getenv("PLA_DIAG_QUEUE") == "1":
                    from queue_probe import cost_probe, install

                    save_timings = install(app)
                    save_cpu = cost_probe()
                if os.getenv("PLA_ACCOUNT_DIAG") == "1":
                    from account_meter import install as measure_account

                    save_account = measure_account(app, output.parent, arm)
                ready.set()
                while not stop.wait(1):
                    if not thread.is_alive():
                        raise RuntimeError("Stopped before end of load")
            finally:
                if "end_gc" in locals():
                    end_gc()
                server.should_exit = True
                thread.join(10)
                assert not thread.is_alive()
                if "save_account" in locals():
                    save_account()
                if "save_timings" in locals():
                    save_timings()
                    save_cpu()
    finally:
        pool.close()


@contextmanager
def listener(sample, settings, sock, folder, width, *, arm=None):
    ctx = get_context("spawn")
    ready, stop = ctx.Event(), ctx.Event()
    output = folder / "worker.log"
    proc = ctx.Process(
        target=serve,
        args=(sock, sample.db.runtime_dsn, settings, sample.store, ready, stop, output, width, arm),
        daemon=True,
    )
    start = monotonic()
    proc.start()
    try:
        while not ready.wait(0.2):
            if not proc.is_alive() or monotonic() - start > 90:
                raise RuntimeError("API startup failed")
        yield round(monotonic() - start, 2)
    finally:
        stop.set()
        proc.join(20)
        if proc.is_alive():
            proc.terminate()
            proc.join(5)
    assert proc.exitcode == 0
    assert "request_finished" in output.read_text(encoding="utf8")


@contextmanager
def https_gateway(ports, *, certificate=None):
    """Use the same HTTPS reverse proxy with an ephemeral local certificate."""
    import ssl
    import subprocess
    from socket import socket
    from tempfile import TemporaryDirectory

    from runtime.stack import certificates

    host = "127.0.0.1"
    with TemporaryDirectory(prefix="pla-test-edge-") as temp:
        home = Path(temp)
        certificates(home)
        if certificate is not None:
            certificate.write_bytes((home / "server.pem").read_bytes())
        with socket() as probe:
            probe.bind((host, 0))
            port = probe.getsockname()[1]
        origin = f"https://{host}:{port}"
        public = {"origin": origin, "issuer": origin, "ports": ports}
        (home / "public.json").write_text(json.dumps(public), encoding="ascii")
        verify = ssl.create_default_context(cafile=str(home / "server.pem"))
        environment = {
            k: v
            for k, v in os.environ.items()
            if k.upper() in {"SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP"}
        }
        edge = Path(__file__).with_name("runtime") / "edge.mjs"
        args = ["node"]
        if os.getenv("PLA_ACCOUNT_DIAG") == "1":
            args.extend(["--import", Path(__file__).with_name("account_edge.mjs").as_uri()])
            for name in ("PLA_STUDY_SALT", "PLA_STUDY_EDGE"):
                environment[name] = os.environ[name]
        proc = subprocess.Popen(
            [*args, edge],
            env={**environment, "PLA_HOME": temp},
            creationflags=subprocess.CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL,
        )
        try:
            for _ in range(100):
                if proc.poll() is not None:
                    raise RuntimeError("Test gateway stopped")
                with socket() as check:
                    check.settimeout(0.2)
                    if check.connect_ex((host, port)) == 0:
                        break
                sleep(0.05)
            else:
                raise RuntimeError("Test gateway unavailable")
            yield port, verify
            assert proc.poll() is None
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=10)
