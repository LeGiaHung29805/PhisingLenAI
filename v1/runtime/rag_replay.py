"""Offline regression. A frozen question set, a frozen grader and an independent locator ledger."""

import hashlib
import json
import runpy
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import stack
from phisinglenai.agents.reference_review import review
from phisinglenai.agents.vn_scope81.evidence import Index
from phisinglenai.agents.vn_scope82 import Agent
from rag_check import ARCHIVE, bindings

DATA = "32b8faa59da048ebacffa666d399790c35f1a0cf"
OLD = "23dcd5a71ec0c7dac19531d7ca630dfa03164b1b"
DIR = "eval/agents/vn_scope82/"


def source(path, pin, revision=DATA):
    raw = subprocess.check_output(["git", "show", revision + ":" + path], cwd=stack.ROOT)
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("Unexpected frozen input " + path)
    return raw


def locator(ref):
    return tuple(ref[k] for k in ("source", "block", "begin", "end", "span_sha256"))


def evaluate(items):
    x = json.loads(
        source(DIR + "input.json", "f13e854d799af2ecd8d79f2c66d8a19c648042b9707a00ee4fdf862944db51c8")
    )
    labels = json.loads(
        source(DIR + "labels.json", "a868aceb70f7afa68f696fc106164d6b9e3012b2ad8f816f1f141431b3ac11c9")
    )
    anchors = json.loads(
        source(DIR + "oracle.json", "bfd8a6f51b4f7cd2bb2f4eb3f86760ceeae607e0846a9503097e2c0b86e2377d")
    )
    old = json.loads(
        source(
            "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/evidence.json",
            "46ab2e36d0e874badadf821593ce1f389a9813851d8335877a6889a126861969",
            OLD,
        )
    )
    with TemporaryDirectory(dir=stack.HOME) as tmp:
        rubric = Path(tmp) / "rubric.py"
        rubric.write_bytes(
            source(
                "eval/agents/vn_scope8/rubric.py",
                "732e5c691b97cb00c01e29f604a29815b265cbce7f51c71dc48276c3b729f1ad",
            )
        )
        judge = runpy.run_path(str(rubric))
    gold = {}
    for step in old["claims"]:
        key = step["code"] + "." + step["step"]
        record = anchors.get(key)
        gold[key] = (
            {tuple(v) for v in record["refs"]} if record else {locator(step["locators"][0])},
            record["level"] if record else step["level"],
            step["action_sha256"],
        )
    table = {(r["topic"], r["code"], s["step"]): s for r in items for s in r["steps"]}
    if len(x) != 480 or len(labels) != 480 or len(gold) != 24 or len(table) != 24:
        raise ValueError("Unexpected sample")
    # Complete predictions before matching labels. One agent per synthetic conversation.
    index = Index(ARCHIVE, ARCHIVE)
    predictions = {}
    for sample in x:
        agent = Agent(index, enabled=False, consent=False, synthetic=True)
        for i, line in enumerate(sample["turns"]):
            agent.ingest(line)
            if i >= len(sample["turns"]) - 2:
                result = agent.respond(None)
                if result["calls"] or result["publishable"]:
                    raise ValueError("Not an offline regression")
        predictions[sample["id"]] = result
    if labels.keys() != predictions.keys():
        raise ValueError("Mismatch in frozen questions")
    by_topic = defaultdict(Counter)
    for uid, y in labels.items():
        tally = by_topic[y["topic"]]
        out = predictions[uid]
        correct = (
            out["mode"] == "ANSWER"
            and out["topic"] == y["topic"]
            and set(out["facts"]) == set(y["facts"])
        )
        action = not judge["score"]({**y, "mode": "ANSWER"}, out["reply"])
        tally.update(
            samples=1,
            context=int(correct),
            action=int(action),
            both=int(correct and action),
            clarify=int(out["mode"] == "CLARIFY"),
        )
        direct = True
        for code in y["facts"]:
            for name in judge["CHECKS"][code]:
                step = table[y["topic"], code, name]
                required, level, digest = gold[code + "." + name]
                if not required or (
                    step.get("prior_level", step["level"]),
                    step.get("prior_sha256", step["sha256"]),
                ) != (level, digest):
                    raise ValueError("Action or scope mismatch")
                matched = required & {locator(p) for p in step["refs"][:5]}
                present = code in out["facts"] and out["topic"] == y["topic"] and out["mode"] == "ANSWER"
                tally.update(
                    steps=1,
                    expected=len(required),
                    with_confirmed_code=len(matched),
                    with_local_prediction=len(matched) if present else 0,
                )
                direct &= level == "DIRECT_DRAFT" and matched == required
        tally["both_and_direct"] += int(correct and action and direct)
    return {
        "data": DATA,
        "families": len({r["family"] for r in labels.values()}),
        "arm": "offline / final reply / archived 8.2 labels / per-step top 5 exact spans",
        "by_topic": dict(by_topic),
        "total": dict(sum(by_topic.values(), Counter())),
    }


if __name__ == "__main__":
    with stack.psycopg.connect(stack.dsn("postgres")) as conn:
        rows = bindings(conn)
    result = evaluate(review(ARCHIVE, rows)["items"])
    stack.write("rag-replay.json", result)
    print(result)
