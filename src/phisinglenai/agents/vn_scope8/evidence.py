"""Reader for the quarantined VN5 evidence edition. No live URLs or publishing."""

import gzip
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "46ab2e36d0e874badadf821593ce1f389a9813851d8335877a6889a126861969"
GUIDES = json.loads((HERE / "guides.vi.json").read_text(encoding="utf8"))
SLOTS = {
    name: tuple(tuple(c for c, row in group["states"].items() if row["slot"] == i) for i in (0, 1))
    for name, group in GUIDES.items()
}


def digest(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def _read(row, folder):
    from selectolax.lexbor import LexborHTMLParser

    with gzip.open(Path(folder) / (row["id"] + ".html.gz"), "rb") as stream:
        data = stream.read(3_000_001)
    if not len(data) == row["size"] <= 3_000_000 or digest(data) != row["payload_sha256"]:
        raise ValueError("snapshot drift")
    tree = LexborHTMLParser(data)
    for node in tree.css("script,style,svg,noscript,template,iframe"):
        node.decompose()
    lines = (
        " ".join(node.text(separator=" ", strip=True).split())
        for node in tree.css("h1,h2,h3,h4,p,li,td,article,section,main,body")
    )
    blocks = list(dict.fromkeys(t for t in lines if len(t) > 15))
    if len(blocks) != row["blocks"]:
        raise ValueError("block count")
    return blocks


class ReviewIndex:
    """Retrieve by exact topic, active code and action digest. Feedback cannot enter the index."""

    def __init__(self, folder=None):
        raw = (HERE / "sources.json").read_text(encoding="utf8")
        if digest(raw) != PIN:
            raise ValueError("evidence index drift")
        doc = json.loads(raw)
        self.sources = {row["id"]: row for row in doc["sources"]}
        self.revoked = set()
        self.epoch = 0
        self.claims = {}
        self.verified = set()
        self.active = True
        for row in doc["claims"]:
            topic, code = row["topic"], row["code"]
            if digest(GUIDES[topic]["states"][code]["action"]) != row["action_sha256"]:
                raise ValueError("guide changed")
            self.claims.setdefault((topic, code), []).append(row)
        if folder is not None:
            blocks = {sid: _read(source, folder) for sid, source in self.sources.items()}
            for loc in [p for row in doc["claims"] for p in row["locators"]] + doc[
                "context_only_exclusions"
            ]:
                line = blocks[loc["source"]][loc["block"]]
                parts = re.split(r"(?<=[.?!])\s+", line)
                i, j = loc["begin"], loc["end"]
                if (
                    not 0 <= i < j <= len(parts)
                    or digest(line) != loc["block_sha256"]
                    or digest(" ".join(parts[i:j])) != loc["span_sha256"]
                ):
                    raise ValueError("evidence span drift")
            self.verified.update(blocks)

    def revoke(self, sid):
        if sid not in self.sources:
            raise KeyError(sid)
        self.revoked.add(sid)
        self.epoch += 1

    def retrieve(self, topic, code):
        if not self.active or (topic, code) not in self.claims:
            return None
        card = GUIDES[topic]["states"][code]
        bindings = []
        for claim in self.claims[topic, code]:
            if digest(card["action"]) != claim["action_sha256"]:
                return None
            locations = claim["locators"]
            binding = {
                "code": code,
                "step": claim["step"],
                "level": "GAP",
                "action_sha256": claim["action_sha256"],
            }
            if locations:
                # A secondary passage may apply under narrower conditions.
                pos = locations[0]
                sid = pos["source"]
                if sid in self.revoked:
                    return None
                if sid in self.verified:
                    binding.update(
                        level=claim["level"],
                        locator=pos.copy(),
                        payload=self.sources[sid]["payload_sha256"],
                    )
            bindings.append(binding)
        return card["ack"] + " " + card["action"], bindings
