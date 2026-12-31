"""Quarantined context probes. The agent and the scoring path never read them."""

import argparse
import json
import runpy
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
E = runpy.run_path(str(HERE.parent / "vn_scope5/evidence.py"))
DOC = E["KB"] / "scope5_1/review-context.json"
RAW = E["RAW"].parent / "vn51-sources"
PIN = "08aa49a2e6c65bf61ba805e704fa93d06d749fc1734ad7746733921c4e33d2e4"
check, read, digest = E["check"], E["read"], E["digest"]
SCOPES = {"UNRESOLVED", "CORROBORATION", "EARLY_WITHDRAWAL_ONLY", "RELATED"}


def audit(raw=False, path=DOC, folder=RAW):
    text = read(path)
    check(digest(text) == PIN, "supplement drift")
    data = json.loads(text)
    check(data["status"] == "QUARANTINE" and data["rights"] == "UNREVIEWED", "rights")
    cards = json.loads(read(E["KB"] / "dialogue-kb.json"))["groups"]
    sources = data["sources"]
    ids = {item["id"] for item in sources}
    check(len(ids) == len(sources) == 5, "source count")
    for source in sources:
        u = urlsplit(source["url"])
        check(
            u.scheme == "https"
            and u.hostname.endswith(".gov.vn")
            and not u.username
            and not u.password
            and source["status"] == 200,
            "source",
        )
    corpus = E["payloads"](sources, folder) if raw else {}
    seen, spans, prompts = set(), set(), set()
    for row in data["review"]:
        t, c = key = row["topic"], row["code"]
        check(key not in seen and (*key, row["step"]) in E["EXPECTED"], "obligation")
        check(
            row["action_sha256"] == digest(cards[t]["states"][c]["action"]),
            "changed action",
        )
        seen.add(key)
        scope, question = row["scope"], row["question"]
        check(
            scope in SCOPES and row["limit"] and question.endswith("?"),
            "unbounded question",
        )
        check(
            question not in prompts
            and "://" not in question
            and question.count("?") == 1,
            "duplicate or unsafe question",
        )
        prompts.add(question)
        check(bool(row["locators"]) == (scope != "UNRESOLVED"), "locator required")
        for loc in row["locators"]:
            sid = loc["source"]
            check(sid in ids, "unknown source")
            if raw:
                E["check_position"](loc, corpus[sid])
            spans.add((sid, loc["block"], loc["begin"], loc["end"]))
    check(seen == {(t, c) for t, c, _ in E["EXPECTED"]}, "incomplete question set")
    check({s for s, *_ in spans} == ids, "unused source")
    return {
        "raw_verified": raw,
        "publishable": 0,
        "sources": len(ids),
        "spans": len(spans),
        "questions": len(prompts),
        "scope": dict(Counter(q["scope"] for q in data["review"])),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", action="store_true")
    print(json.dumps(audit(parser.parse_args().raw), sort_keys=True))
