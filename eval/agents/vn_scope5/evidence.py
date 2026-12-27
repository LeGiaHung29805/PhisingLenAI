"""Verify quarantined article and per-action sentence locators. No publication path."""

import argparse
import gzip
import hashlib
import json
import re
import runpy
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOC = ROOT / "docs/specs/003-agent-orchestrator-monitoring"
KB = DOC / "03-knowledge-rag"
SOURCE = KB / "scope5/evidence.json"
RAW = ROOT / "data/raw/agent-vn/vn5-sources"
EXTRACT = DOC / "05-evaluation/check_guides.py"
PIN = "46ab2e36d0e874badadf821593ce1f389a9813851d8335877a6889a126861969"
EXTRACT_PIN = "5e45307279aaaee77a8860c78e2179a8e268896519b9e1374f293b9e2954f047"
RUBRIC = runpy.run_path(str(HERE.parent / "vn_scope4/obligations.py"))
EXPECTED = {
    (topic, code, step)
    for topic, slots in RUBRIC["TOPICS"].items()
    for slot in slots
    for code in slot
    for step in RUBRIC["CHECKS"][code]
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(
        value.encode("utf8") if isinstance(value, str) else value
    ).hexdigest()


def read(path):
    return path.read_text(encoding="utf-8-sig")


def payloads(records, folder):
    check(digest(read(EXTRACT)) == EXTRACT_PIN, "extractor drift")
    extract = runpy.run_path(str(EXTRACT))["blocks_from_html"]
    corpus = {}
    for record in records:
        sid = record["id"]
        path = folder / (sid + ".html.gz")
        with gzip.open(path, "rb") as src:
            raw = src.read(3_000_001)
        check(
            len(raw) == record["size"] <= 3_000_000
            and digest(raw) == record["payload_sha256"],
            "payload drift " + sid,
        )
        lines = extract(raw)
        check(len(lines) == record["blocks"], "block count " + sid)
        corpus[sid] = lines
    return corpus


def check_position(where, blocks):
    block = where["block"]
    check(0 <= block < len(blocks), "bad locator")
    sentence = blocks[block]
    check(digest(sentence) == where["block_sha256"], "block drift")
    parts = re.split(r"(?<=[.?!])\s+", sentence)
    first, last = where["begin"], where["end"]
    check(0 <= first < last <= len(parts), "bad span")
    check(digest(" ".join(parts[first:last])) == where["span_sha256"], "span drift")


class Review:
    """Bind an existing action to potential evidence. No user text or raw HTML in output."""

    def __init__(self, *, raw=False, source=SOURCE, folder=RAW):
        self.raw = False
        text = read(source)
        check(digest(text) == PIN, "manifest drift")
        data = json.loads(text)
        check(
            data["status"] == "QUARANTINE" and data["rights"] == "UNREVIEWED",
            "not a review fixture",
        )
        records = data["sources"]
        ids = {s["id"] for s in records}
        check(len(records) == len(ids) == 16, "sources")
        for item in records:
            url = urlsplit(item["url"])
            check(
                url.scheme == "https"
                and not url.username
                and not url.password
                and item["status"] == 200,
                "unverified address",
            )
        corpus = payloads(records, folder) if raw else {}
        cards = json.loads(read(KB / "dialogue-kb.json"))["groups"]
        claims = data["claims"]
        self.claims = {}
        spans = set()
        self.epoch = 0
        self.revoked = set()
        self.ids = ids
        for item in claims:
            topic, code, step = item["topic"], item["code"], item["step"]
            key = (topic, code, step)
            check(key in EXPECTED and key not in self.claims, "rubric mismatch")
            check(item["level"] in {"DIRECT_DRAFT", "CONTEXT", "GAP"}, "level")
            text = cards[topic]["states"][code]["action"]
            check(digest(text) == item["action_sha256"], "unreviewed action")
            check(bool(item["locators"]) == (item["level"] != "GAP"), "missing source")
            self.claims[key] = item
        check(self.claims.keys() == EXPECTED, "incomplete action review")
        for loc in [where for c in claims for where in c["locators"]] + data[
            "context_only_exclusions"
        ]:
            sid = loc["source"]
            check(sid in ids, "unknown source")
            if raw:
                check_position(loc, corpus[sid])
            spans.add((sid, loc["block"], loc["begin"], loc["end"]))
        check({pos[0] for pos in spans} == ids, "unused source")
        self.counts = {
            "raw_verified": raw,
            "sources": len(records),
            "spans": len(spans),
            "steps": len(claims),
            "levels": dict(Counter(c["level"] for c in claims)),
            "publishable": 0,
        }
        self.raw = raw is True

    def revoke(self, sid):
        if sid in self.ids and sid not in self.revoked:
            self.revoked.add(sid)
            self.epoch += 1

    def lookup(self, topic, code, action, *, reviewer=False, current=False):
        denied = {"status": "ABSTAIN", "publishable": False}
        if not (
            self.raw
            and reviewer is True
            and current is True
            and isinstance(action, str)
        ):
            return denied
        matched = [
            value for key, value in self.claims.items() if key[:2] == (topic, code)
        ]
        if not matched or any(
            item["action_sha256"] != digest(action) for item in matched
        ):
            return denied
        steps = []
        for c in matched:
            # A secondary reference may be narrower than the designated first source.
            # Do not promote it automatically when the designated source is gone.
            loc = c["locators"]
            live = bool(loc) and loc[0]["source"] not in self.revoked
            steps.append(
                {
                    "step": c["step"],
                    "level": c["level"] if live else "GAP",
                    "locators": [
                        {k: item[k] for k in ("source", "block", "begin", "end")}
                        for item in loc
                        if item["source"] not in self.revoked
                    ]
                    if live
                    else [],
                }
            )
        return {
            "status": "REVIEW_ONLY",
            "publishable": False,
            "topic": topic,
            "code": code,
            "epoch": self.epoch,
            "steps": steps,
            "action_sha256": digest(action),
        }

    def confirm(self, proposal, topic, code, action, *, reviewer=False, current=False):
        fresh = self.lookup(topic, code, action, reviewer=reviewer, current=current)
        if fresh != proposal or fresh["status"] != "REVIEW_ONLY":
            return {"status": "ABSTAIN", "publishable": False}
        return fresh


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", action="store_true")
    print(json.dumps(Review(raw=parser.parse_args().raw).counts, sort_keys=True))
