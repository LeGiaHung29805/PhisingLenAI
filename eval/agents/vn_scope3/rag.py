"""Offline exact retrieval. Fixtures can never become production citations."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import runpy
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
DOC = HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring"
KB = DOC / "03-knowledge-rag"
PINS = {
    "sources.json": "c5d898054c985ba32b56b557e857acd6220d4bdb00323909fff9fc44bb9cb645",
    "snapshot-index.json": "e9c93ea132fea49716cc30e077bd259aff23b7cdc92436c57a16ba095754f5c9",
    "dialogue-kb.json": "d261ed39afda45321bffa1053877cc1b546ade2a4ac230586166a9e5b15679e6",
    "grounded-guides.json": "4645f41562a9ab80b620b44224a2264b9d75a6e6fc932a8ba82f59331dc8a895",
}
AS_OF = datetime(2026, 12, 26, 14, tzinfo=timezone.utc)
END = datetime(2026, 12, 27, tzinfo=timezone.utc)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path):
    raw = path.read_text(encoding="utf-8")
    require(digest(raw) == PINS[path.name], "manifest mismatch")
    return json.loads(raw)


def denied(reason):
    return dict(status="ABSTAIN", source=None, locator=None, reason=reason,
                action_supported=False, publishable=False)


class Index:
    """The demo policy and clock are service-side constants, never user fields."""
    def __init__(self, *, fixture=False, raw=None):
        manifest = pinned(HERE / "sources.json")
        snapshots = pinned(KB / "snapshot-index.json")
        dialogue = pinned(KB / "dialogue-kb.json")
        guides = pinned(KB / "grounded-guides.json")
        require(manifest["batch"] == snapshots["batch"] == guides["batch"]
                and manifest["scope"] == "OFFLINE_ONLY" and snapshots["scope"] == "QUARANTINE"
                and manifest["license"] == "UNREVIEWED"
                and manifest["review"] == dialogue["state"] == guides["state"] == "DRAFT_ONLY",
                "release drift")
        blocks = None
        if raw is not None:
            check = runpy.run_path(str(DOC / "05-evaluation/check_guides.py"))
            entries, blocks = check["verify_index"](snapshots, Path(raw))
            for card in guides["items"]:
                for loc in card["locators"]:
                    require(digest(blocks[card["source"]][loc["index"]]) == loc["sha256"], card["id"])
        else:
            entries = {e["id"]:e for e in snapshots["entries"]}
        self.raw_verified = blocks is not None
        self._fixture = fixture is True
        self._revoked = set()
        self._records = {}
        self._epoch = 0
        for row in manifest["records"]:
            key = row["topic"], row["code"]
            fact = dialogue["groups"][row["topic"]]["states"][row["code"]]
            source, pos = row["source"], row["locator"]
            entry = entries[source]
            url = urlsplit(entry["url"])
            require(key not in self._records and fact["reference"] == f"{source}:{pos}"
                    and digest(fact["action"]) == row["action_hash"]
                    and entry["status"] == "TEXT_CANDIDATE"
                    and url.scheme == "https" and url.netloc == entry["host"] == url.hostname
                    and 0 <= pos < entry["snapshot"]["blocks"]
                    and row["payload_hash"] == entry["snapshot"]["sha256"], key)
            if blocks is not None:
                require(digest(blocks[source][pos]) == row["block_hash"], key)
            self._records[key] = dict(row, url=entry["url"],
                                      acquired=datetime.fromisoformat(entry["attempts"][-1]["finished"]))

    def revoke(self, source):
        self._revoked.add(source)
        self._epoch += 1

    def lookup(self, topic, code, *, action=None, at=AS_OF, confirmed=True,
               same_event=True, visibility="PUBLIC", release="VN-20261226"):
        if not self._fixture:
            return denied("UNPUBLISHED")
        if confirmed is not True or same_event is not True or visibility != "PUBLIC":
            return denied("SCOPE")
        if release != "VN-20261226":
            return denied("RELEASE")
        item = self._records.get((topic,code)) if isinstance(topic,str) and isinstance(code,str) else None
        if not item:
            return denied("NO_LOCATOR")
        if item["source"] in self._revoked:
            return denied("REVOKED")
        if not isinstance(at, datetime) or not at.tzinfo or not item["acquired"] <= at < END:
            return denied("STALE")
        if action is not None and (not isinstance(action,str) or digest(action) != item["action_hash"]):
            return denied("ACTION_MISMATCH")
        return dict(status="FIXTURE_HIT", reason=item["scope"], source=item["source"],
                    locator=item["locator"], url=item["url"], block_hash=item["block_hash"],
                    payload_hash=item["payload_hash"], claim=item["claim"], epoch=self._epoch,
                    action_supported=item["scope"] == "ACTION_CANDIDATE",
                    publishable=False, raw_verified=self.raw_verified)

    def check_before_display(self, previous, topic, code, **kwargs):
        fresh = self.lookup(topic, code, **kwargs)
        if fresh["status"] == "ABSTAIN":
            return fresh
        return fresh if previous == fresh else denied("STALE_RESULT")


def benchmark(raw=None):
    idx, live = Index(fixture=True,raw=raw), Index()
    groups = pinned(KB/"dialogue-kb.json")["groups"]
    references = {k:v["reference"] for g in groups.values() for k,v in g["states"].items()}
    totals = Counter()
    coverage = {}
    for topic,group in groups.items():
        summary = Counter(dict(located=0, direct=0, no_locator=0, contrast=0))
        for code,state in group["states"].items():
            result = idx.lookup(topic,code,action=state["action"])
            require(live.lookup(topic,code)["status"] == "ABSTAIN", "draft leaked")
            totals["production_denials"] += 1
            if ":" not in references[code]:
                require(result["reason"] == "NO_LOCATOR", "unsupported reference")
                summary["no_locator"] += 1
                continue
            expected = f"{result['source']}:{result['locator']}"
            require(result["status"]=="FIXTURE_HIT" and expected==references[code], expected)
            summary["located"] += 1
            summary["direct"] += int(result["action_supported"])
            summary["contrast"] += int(result["reason"]=="CONTRAST_ONLY")
            for options in (dict(at=END),dict(visibility="PRIVATE"),dict(release="other"),
                            dict(action="different action"),dict(same_event=False),dict(confirmed=False)):
                require(idx.lookup(topic,code,**options)["status"]=="ABSTAIN","gate")
                totals["negative_denials"] += 1
            wrong = next(other for other in groups if other!=topic)
            require(idx.lookup(wrong,code)["status"]=="ABSTAIN","topic")
            totals["negative_denials"] += 1
        coverage[topic] = dict(summary)
        totals.update(summary)
    hits = [(g,c,idx.lookup(g,c)) for g,c in idx._records]
    for _,_,result in hits:
        idx.revoke(result["source"])
    for g,c,result in hits:
        require(idx.check_before_display(result,g,c)["reason"]=="REVOKED","late revocation")
        totals["late_denials"] += 1
    return dict(raw_verified=idx.raw_verified,totals=dict(totals),coverage=coverage)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--raw",action="store_true")
    args=parser.parse_args()
    print(json.dumps(benchmark(HERE.parents[2]/"data/raw/agent-vn/20261226" if args.raw else None)))
