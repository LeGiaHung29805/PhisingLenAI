"""U04 technical rehearsal only. No human task time or release decision is inferred."""

import json
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from random import Random
from time import perf_counter
from uuid import UUID

from phisinglenai.agents import advice
from tests.integration.test_access import error, identity
from tests.integration.test_advice import (
    ANSWER,
    Receiver,
    begin,
    client,
    consent,
    finish,
    submit,
    valid,
)
from tests.integration.test_knowledge import admin, deploy
from tests.integration.test_operations import LIST, ok
from tests.integration.test_orchestrator import ANALYZE, case, request
from tests.integration.test_trace_detail import grant, ticket


@dataclass(frozen=True)
class Expectation:
    target: str
    root: str
    stage: str
    field: str | None
    version: str | None


def test_twenty_scoped_diagnoses_and_no_reinference(admin, case, identity, monkeypatch):
    """A-04. 5 unpinned, 5 lookup, 5 provider and 5 stale revision requests."""
    bank = deploy(admin)
    actor, support = grant(case, identity, "SUPPORT")
    tasks = []
    with case.client(use_stub=False) as api:
        for _ in range(5):
            response = api.post(ANALYZE, json=request())
            trace = str(error(response, 503))
            tasks.append(Expectation(trace, trace, "bundle_selected", None, None))
    gateway = Receiver()
    gateway.handler = lambda data: b'{"unexpected":"secret-marker"}'
    with client(case, gateway) as api:
        consent(api, True)

        def unavailable(*args):
            raise OSError("synthetic lookup outage")

        for group in ("knowledge", "delivery", "revision"):
            for _ in range(5):
                original, first = begin(api)
                second = finish(api, first, "YES")
                root = original["trace_id"]
                if group == "revision":
                    response = api.post(ANSWER, json=submit(first, answer="NO"))
                    error(response, 409)
                    stage, field, version = "revision_checked", "questions", bank["question_version"]
                elif group == "knowledge":
                    with monkeypatch.context() as patch:
                        patch.setattr(advice, "candidates", unavailable)
                        response = api.post(ANSWER, json=submit(second, answer="NO"))
                    assert valid(response)["fallback_reason"] == "LOOKUP_ERROR"
                    stage, field, version = "kb_lookup", "kb", bank["id"]
                else:
                    response = api.post(ANSWER, json=submit(second, answer="NO"))
                    assert valid(response)["fallback_reason"] == "ERROR"
                    stage, field, version = "llm_finished", "model", api.app.state.explainer.model
                tasks.append(Expectation(response.headers["X-Trace-Id"], root, stage, field, version))
        assert len(tasks) == len({task.target for task in tasks}) == 20
        assert len(gateway.calls) == 5
        Random(11004).shuffle(tasks)
        measured = []
        examined = []
        for i, task in enumerate(tasks):
            scoped = {**support, **ticket(case, actor, "SUPPORT", root=UUID(task.root))}
            started = perf_counter()
            response = api.get(LIST + "/" + task.target, headers=scoped)
            trace = ok(response)
            assert "secret-marker" not in response.text
            assert trace["attempt"]["stage"] == task.stage
            assert trace["attempt"]["root_trace_id"] == task.root
            assert response.headers["X-Audit-Result"] == "OK"
            versions = trace["attempt"]["versions"]
            if task.field is None:
                assert not versions and trace["attempt"]["before_p1"]
            elif task.field == "model":
                assert trace["dispatch"]["model"] == task.version
                assert not trace["dispatch"]["tokens"]
            else:
                assert versions[task.field] == task.version
            measured.append((perf_counter() - started) * 1000)
            rejected = api.get(LIST + "/" + tasks[i - 1].target, headers=scoped)
            error(rejected, 404)
            examined.extend([response.headers["X-Trace-Id"], rejected.headers["X-Trace-Id"]])
        with case.db.owner.connect() as db:
            outcomes = db.execute(
                """
                SELECT result FROM app.audit_event
                 WHERE actor_id=%s AND trace_id=ANY(%s::uuid[]) AND actor_role='SUPPORT'
            """,
                (actor, examined),
            ).fetchall()
            assert Counter(row[0] for row in outcomes) == {"OK": 20, "DENY": 20}
            assert db.execute("SELECT count(*) FROM app.assessment").fetchone()[0] == 15
        assert len(gateway.calls) == 5
        if folder := os.getenv("M12_EVIDENCE_DIR"):
            path = Path(folder) / "triage.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(
                    dict(
                        correct=len(measured),
                        rejected=len(tasks),
                        audited=len(examined),
                        extra_sends=len(gateway.calls) - 5,
                        automated_get_p95_ms=round(sorted(measured)[18], 2),
                    )
                ),
                encoding="utf8",
            )
