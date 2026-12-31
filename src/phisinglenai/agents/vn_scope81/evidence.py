"""Versioned additions to the VN5 corpus. Verify every required passage, including joins."""

import json
import re
from copy import deepcopy
from pathlib import Path

from ..vn_scope8.evidence import GUIDES, ReviewIndex, _read, digest

HERE = Path(__file__).parent
PIN = "5e9f747b6e7bf0d35d455543bfacbe7fb9de2fd511a51ed30f7e679bb7edeada"


class Index(ReviewIndex):
    def __init__(self, legacy=None, supplement=None):
        if (legacy is None) != (supplement is None):
            raise ValueError("both snapshot directories required")
        super().__init__(legacy)
        raw = (HERE / "additions.json").read_text(encoding="utf8")
        if digest(raw) != PIN:
            raise ValueError("changed evidence edition")
        doc = json.loads(raw)
        sources = {x["id"]: x for x in doc["sources"]}
        if self.sources.keys() & sources.keys():
            raise ValueError("conflicting source")
        additions = {}
        blocks = {i: _read(s, supplement) for i, s in sources.items()} if supplement else {}
        for row in doc["claims"]:
            topic, code = row["topic"], row["code"]
            if row["action_sha256"] != digest(GUIDES[topic]["states"][code]["action"]):
                raise ValueError("action drift")
            for loc in row["locators"]:
                if not supplement:
                    continue
                block = blocks[loc["source"]][loc["block"]]
                sentences = re.split(r"(?<=[.?!])\s+", block)
                i, j = loc["begin"], loc["end"]
                if (
                    not 0 <= i < j <= len(sentences)
                    or digest(block) != loc["block_sha256"]
                    or digest(" ".join(sentences[i:j])) != loc["span_sha256"]
                ):
                    raise ValueError("incorrect source span")
            key = topic, code, row["step"]
            if key in additions:
                raise ValueError("duplicated step")
            additions[key] = row
        self.sources.update(sources)
        self.verified.update(blocks)
        self.replaced = set(additions)
        for (topic, code), rows in self.claims.items():
            for i, row in enumerate(rows):
                if row["level"] != "DIRECT_DRAFT":
                    rows[i] = additions.pop((topic, code, row["step"]))
        if additions:
            raise ValueError("unexpected claim")

    def retrieve(self, topic, code):
        result = super().retrieve(topic, code)
        if result is None:
            return None
        text, bindings = result
        for claim, item in zip(self.claims[topic, code], bindings, strict=True):
            if (topic, code, claim["step"]) not in self.replaced:
                continue
            if not self.verified:
                continue
            links = claim["locators"]
            if any(p["source"] not in self.verified or p["source"] in self.revoked for p in links):
                return None
            item["additional"] = [
                {"locator": deepcopy(p), "payload": self.sources[p["source"]]["payload_sha256"]}
                for p in links[1:]
            ]
            item["scope"] = claim["note"]
        return text, bindings
