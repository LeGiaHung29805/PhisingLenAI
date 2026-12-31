"""Cross-process M11/M12 withdrawal drill on published synthetic releases."""

import json
import os
from pathlib import Path
from socket import socket
from time import perf_counter

import httpx

from tests.integration.test_advice import ANSWER, START, card, ledger, submit, valid
from tests.integration.test_knowledge import REVOKE, admin, deploy, revoke, version
from tests.integration.test_orchestrator import (
    ANALYZE,
    READ,
    case,
    identity,
    ok,
    request,
)
from tests.integration.test_verification import key

if os.getenv("M12_REVOKE_DRILL") == "1":

    def test_twenty_revocations_between_processes(admin, case, tmp_path):
        from dataclasses import replace

        from frontend.tests.test_assessment_browser import workers

        elapsed = []
        with socket() as left, socket() as right:
            for sock in (left, right):
                sock.bind(("127.0.0.1", 0))
            urls = [f"http://127.0.0.1:{sock.getsockname()[1]}" for sock in (left, right)]
            settings = replace(case.settings, requests_per_minute=1000)
            with (
                workers(case, settings, [left, right], tmp_path),
                httpx.Client(trust_env=False, timeout=15) as api,
            ):
                for i in range(20):
                    bank = deploy(admin)
                    card(case, bank)
                    publisher, reader = urls[i % 2], urls[1 - i % 2]
                    original = ok(api.post(reader + ANALYZE, json=request(), headers=case.auth))
                    aid = original["assessment_id"]
                    session = valid(
                        api.post(
                            reader + START,
                            json=dict(assessment_id=aid, idempotency_key=key()),
                            headers=case.auth,
                        )
                    )
                    for answer in ("YES", "NO"):
                        session = valid(
                            api.post(
                                reader + ANSWER, json=submit(session, answer=answer), headers=case.auth
                            )
                        )
                    assert session["lookup"] == "MATCH" and session["citations"]
                    cached = ok(api.get(reader + READ + aid, headers=case.auth))["session"]
                    assert cached["citations"] == session["citations"]
                    receipt = api.post(
                        publisher + REVOKE, json=revoke(bank, version(admin)), headers=admin.release
                    )
                    begin = perf_counter()
                    first = api.get(reader + READ + aid, headers=case.auth)
                    duration = perf_counter() - begin
                    valid(receipt, "RevokeReceipt")
                    updated = ok(first)
                    stopped = updated.pop("session")
                    assert updated == original and stopped["stop_reason"] == "SOURCE_UNAVAILABLE"
                    assert stopped["lookup"] == "REVOKED" and not stopped["citations"]
                    assert ledger(case, aid) is None
                    elapsed.append(duration * 1000)
        path = Path(os.environ["M12_EVIDENCE_DIR"]) / "revocation.json"
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(
            json.dumps(
                dict(
                    n=len(elapsed),
                    first_read_blocked=len(elapsed),
                    sends=0,
                    after_ack_get_ms=dict(
                        p50=round(sorted(elapsed)[9], 2),
                        p95=round(sorted(elapsed)[18], 2),
                        maximum=round(max(elapsed), 2),
                    ),
                )
            ),
            encoding="utf8",
        )
