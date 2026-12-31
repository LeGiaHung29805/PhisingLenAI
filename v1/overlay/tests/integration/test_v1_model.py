"""Full scoring and KB lifecycle against non-production snapshots only."""

import json
import os
from pathlib import Path
from uuid import uuid4

from phisinglenai.agents.context_bridge import Conversation
from phisinglenai.agents.vn_scope81.evidence import Index

from phisinglenai.inference.bundle import Manifest, digest
from tests.integration.test_knowledge import (  # noqa: F401
    PUBLISH,
    admin,
    package,
    post,
    prepared,
    publish,
    version,
)
from tests.integration.test_model_replay import register
from tests.integration.test_orchestrator import ANALYZE, case, identity, ok, request  # noqa: F401
from tests.integration.test_verification import READ, START, valid

if os.getenv("M5_REPLAY_ROOT"):

    def test_research_score_to_agent_to_managed_guide(case, admin):
        root = Path(os.environ["M5_REPLAY_ROOT"])
        bank = package(admin.source)
        bank["questions"] = bank["questions"][:1]
        bank["questions"][0]["prompt"] = "Bạn đã gửi một phần tiền giữ việc chưa?"
        bank["codes"][0].update(topic="JOB", code="PART_PAID")
        kb = prepared(admin, bank)
        post(admin, PUBLISH, publish(kb, version(admin)))
        with case.db.owner.connect() as db:
            for model in ("B1", "B3"):
                raw = (root / f"run016-{model}" / "manifest.json").read_bytes()
                manifest = Manifest.model_validate_json(raw)
                assert manifest.status == "RESEARCH_ONLY"
                register(db, manifest.identity(digest(raw)))
        count = {"B1": 0, "B3": 0}
        with case.client(
            use_stub=False, env="replay", model_root=str(root), requests_per_minute=300
        ) as client:
            for mode in ("B1", "B3"):
                for ref in json.loads((root / "reference.json").read_bytes()):
                    body = request(url=ref["url"])
                    if mode == "B3":
                        body["html"] = ref["html"]
                    first = ok(client.post(ANALYZE, json=body))
                    actual = "B1" if mode == "B3" and ref["html"].startswith(("<p>", "<title>")) else mode
                    assert first["mode"] == actual and abs(first["p1"]["score"] - ref[actual.lower()]) <= 1e-6
                    if actual != mode:
                        assert first["coverage"]["reason"] == "HTML_INSUFFICIENT"
                    if first["route"] != "VERIFY":
                        continue
                    aid = first["assessment_id"]
                    session = valid(
                        client.post(START, json={"assessment_id": aid, "idempotency_key": str(uuid4())})
                    )
                    conversation = Conversation(client, aid, session["session_id"], Index())
                    p = conversation.consider("Tôi tìm việc kho, tôi đã chuyển một nửa tiền cọc.")
                    assert p and p.topic == "JOB" and p.code == "PART_PAID"
                    assert valid(client.get(conversation.path), "ContextSnapshot")["facts"] == []
                    conversation.confirm(p, approved=True)
                    latest = ok(client.get(READ + aid))
                    complete = latest.pop("session")
                    assert latest == first
                    assert complete["advice_mode"] == "TEMPLATE" and complete["lookup"] == "MATCH"
                    assert complete["citations"] == ["ITEM:" + kb["id"] + ":guard"]
                    assert complete["p2_shadow"] is None
                    count[actual] += 1
        assert count == {"B1": 6, "B3": 2}
        with case.db.owner.connect() as db:
            assert not db.execute("SELECT 1 FROM app.llm_reservation").fetchone()
