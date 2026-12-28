"""Opt-in synthetic M12 transport test. Never enabled by normal CI or app configuration."""

import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from eval.agents.gemini_handover import CHAT, EMBED, embedding_smoke, transport
from phisinglenai.agents.provider import Gateway
from phisinglenai.api.main import create_app
from tests.integration.test_access import identity
from tests.integration.test_advice import (
    ANSWER,
    READ,
    begin,
    consent,
    finish,
    ledger,
    submit,
    valid,
)
from tests.integration.test_knowledge import admin, deploy, key
from tests.integration.test_operations import ADMIN, ok, window
from tests.integration.test_orchestrator import case
from tests.integration.test_trace_detail import grant
from tests.integration.test_verification import START

if os.getenv("M12_LIVE_SYNTHETIC") == "1":

    def test_one_synthetic_explanation_and_batch(case, admin, identity):
        import getpass

        secret = os.environ.pop("M12_TEST_KEY", None) or getpass.getpass("Gemini key (hidden)> ")
        deploy(admin)
        _, headers = grant(case, identity, "SUPPORT")
        chat, emb = {"requested": CHAT}, {"requested": EMBED}
        gateway = Gateway(CHAT, transport(secret, chat), timeout_ms=5000)
        app = create_app(
            case.settings,
            database=case.db.runtime,
            store=case.store,
            predictor=case.stub,
            evidence=case.stub,
            explainer=gateway,
        )
        with TestClient(app, headers=case.auth) as api:
            consent(api, True)
            original, first = begin(api)
            second = finish(api, first, "YES")
            body = submit(second, answer="NO")
            result = valid(api.post(ANSWER, json=body))
            aid = original["assessment_id"]
            assert valid(api.post(ANSWER, json=body)) == result
            assert valid(api.post(START, json=dict(assessment_id=aid, idempotency_key=key()))) == result
            assert api.get(READ + aid).json() == dict(original, session=result)
            status, sends, tokens, cost = ledger(case, aid)
            chat.update(
                ledger=status,
                committed=sends,
                tokens=tokens,
                mode=result["advice_mode"],
                fallback=result.get("fallback_reason"),
            )
            try:
                embedding_smoke(secret, emb)
            except Exception as exc:
                emb["failure"] = type(exc).__name__
            ops = ok(api.get(ADMIN + "/llmops", params=window(), headers=headers))
            chat["ops"] = {
                k: ops[k]
                for k in (
                    "reserved",
                    "committed",
                    "sent",
                    "unknown",
                    "success",
                    "tokens",
                    "cost",
                    "late_discarded",
                )
            }
            out = Path(os.getenv("M12_EVIDENCE_DIR", "artifacts/runs/m12"))
            out.mkdir(parents=True, exist_ok=True)
            (out / "gemini.json").write_text(
                json.dumps(dict(chat=chat, embedding=emb), indent=2) + "\n", encoding="utf8"
            )
            assert sends == chat["calls"] == ops["reserved"] == ops["committed"] == 1
            assert status == "SUCCESS" and ops["sent"] == ops["success"] == 1
            assert result["advice_mode"] == "EXPLAIN" and result["citations"] == [
                r["id"] for r in original["evidence"]
            ]
            assert cost is ops["cost"] is None and tokens == ops["tokens"]
            assert emb.get("vectors") == 6 and emb["calls"] == 1
            assert chat.get("exact_model"), (
                "provider version differs from requested Gemini 3.5 Flash-Lite"
            )


def test_reject_substituted_model_and_unsafe_request(monkeypatch):
    import pytest

    from eval.agents import gemini_handover as probe

    calls = []

    def fake(*args):
        calls.append(1)
        return {"modelVersion": "other"}

    monkeypatch.setattr(probe, "post", fake)
    send = transport("test", {})
    pin = dict(facts=["CTX_R01"], action="PAUSE", evidence=["E01"], model=CHAT)
    with pytest.raises(ValueError, match="fixture"):
        send(json.dumps(dict(pin, action="OTHER")), 1)
    assert not calls
    with pytest.raises(ValueError, match="model mismatch"):
        send(json.dumps(pin), 1)
    assert calls == [1]


def test_reject_bad_embedding(monkeypatch):
    import pytest

    from eval.agents import gemini_handover as probe

    for vector in ([], [0] * probe.DIM, [float("nan")] * probe.DIM):
        monkeypatch.setattr(probe, "post", lambda *args: {"embeddings": [{"values": vector}] * 6})
        with pytest.raises(ValueError, match="vector"):
            embedding_smoke("test", {})
