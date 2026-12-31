"""Offline checks for authoring records only. Never promote sources or contact a provider."""
from collections import Counter
from copy import deepcopy
from datetime import date, datetime
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "01-sources"
CLAIM = ROOT / "02-claims"


def read(file):
    return file.read_text(encoding="utf-8")


def require(test, why):
    if not test:
        raise ValueError(why)


def unique(rows):
    table = {r["id"]: r for r in rows}
    require(len(table) == len(rows), "duplicate ID")
    return table


def sections(path):
    parts = re.split(r"^## ([SGVK]\d+)\n", read(path), flags=re.M)
    require(len(set(parts[1::2])) == len(parts[1::2]), "duplicate heading")
    return dict(zip(parts[1::2], parts[2::2]))


def validate(sources, excluded, cards):
    src, deny, claims = map(unique, (sources, excluded, cards))
    require(not src.keys() & deny.keys(), "conflicting decisions")
    require(len(src) == 33 and len(deny) == 7, "source count")
    require(len({r["family"] for r in sources}) == 16, "origin family count")
    require(len({r["url"] for r in sources + excluded}) == 40, "duplicate URL")
    registry = sections(SRC / "review.md")
    decisions = sections(CLAIM / "review.md")
    require(registry.keys() == src.keys() and decisions.keys() == claims.keys(), "review headings")
    for r in excluded:
        require(r["decision"] in ("HOLD", "REJECT") and r["reason"], r["id"])
        require(all(r[k] in read(SRC / "review.md") for k in ("url", "reason")), r["id"])
    counts = Counter()
    for k, r in src.items():
        url = urlsplit(r["url"])
        require(url.scheme == "https" and url.hostname and not url.username
                and not url.password and not url.fragment, k)
        require(not url.query or (k in ("G12", "G13") and url.query == "hl=vi"), k)
        require(r["http"] == 200 and r["publication"] == "NOT_REQUESTED"
                and r["provider_allowed"] is False, k)
        require(r["decision"] == {"VN": "ACCEPT_REFERENCE", "PRODUCT": "LIMIT_PRODUCT",
                                  "SG": "LIMIT_PATTERN", "US": "LIMIT_PATTERN",
                                  "AU": "LIMIT_PATTERN"}[r["region"]], k)
        counts[r["decision"]] += 1
        when = datetime.fromisoformat(r["observed_at"])
        require(when.tzinfo and when.date() < date.fromisoformat(r["review_by"]), k)
        require(all(re.fullmatch("[0-9a-f]{64}", r[name])
                    for name in ("body_sha256", "selection_sha256")), k)
        ix = r["block_indexes"]
        require(ix and ix == sorted(set(ix)) and all(type(i) is int and i >= 0 for i in ix), k)
        for field in ("url", "publisher", "family", "scope", "excluded", "locator", "decision"):
            require(r[field] and r[field] in registry[k], (k, field))
    require(counts == {"ACCEPT_REFERENCE": 17, "LIMIT_PRODUCT": 4, "LIMIT_PATTERN": 12},
            "scope totals")
    require(src["G02"]["family"] == src["G04"]["family"], "IC3 duplicate family")
    raw = [line.strip("|").split("|") for line in read(CLAIM / "cards.md").splitlines()
           if re.match(r"^\| K\d\d ", line)]
    rows = {row[0].strip(): [v.strip() for v in row[1:5]] for row in raw}
    require(len(rows) == 40 and rows.keys() == claims.keys(), "card coverage")
    seen = set()
    for k, c in claims.items():
        require(c["state"] == "DRAFT_ONLY", k)
        require(rows[k] == [c[f] for f in ("domain", "requires", "negative", "exception")], k)
        require(c["requires"] != c["negative"], k)
        require(c["support"] in {"DIRECT", "PARTIAL", "GAP"}
                and (c["support"] == "GAP") == (not c["sources"]), k)
        require(c["phase"] in {"REQUEST", "AFTER", "VERIFIED", "REPEAT"}, k)
        both = c["sources"] + c["leads"]
        require(len(both) == len(set(both)) and set(both) <= src.keys(), k)
        require(all(c[f] and c[f] in decisions[k] for f in
                    ("claim", "gap", "support", "requires", "negative", "exception")), k)
        for labels, side in (("sources", "Nguồn cho phần có căn cứ"), ("leads", "Đầu mối chưa đủ")):
            line = next(t for t in decisions[k].splitlines() if t.startswith(side))
            require(re.findall(r"\[([SGV]\d+)\]", line) == c[labels], k)
            for sid in c[labels]:
                body = registry[sid].split("Hỗ trợ ý hẹp ở ", 1)[1].split(" · Chỉ là đầu mối ở ")
                if labels == "leads":
                    require(len(body) == 2, (sid, k))
                part = body[0] if labels == "sources" else body[-1]
                require(f"[{k}]" in part, (sid, k))
        seen.update(both)
    for sid, section in registry.items():
        actual = re.findall(r"\[(K\d+)\]", section)
        expected = [k for k, c in claims.items() if sid in c["sources"] + c["leads"]]
        require(sorted(actual) == sorted(expected), f"reverse lookup {sid}")
    require(seen == src.keys(), "unlinked sources")
    require(Counter(c["support"] for c in cards) == {"DIRECT": 4, "PARTIAL": 29, "GAP": 7},
            "claim totals")


def main():
    sources = sum((json.loads(read(SRC / f"{name}.json"))
                   for name in ["vietnam", "international"]), [])
    excluded = json.loads(read(SRC / "excluded.json"))
    cards = sum((json.loads(read(CLAIM / f"{name}.json"))
                 for name in ["base", "money", "sites"]), [])
    validate(sources, excluded, cards)
    bad_edits = [
        ("S2", "provider_allowed", True), ("S3", "publication", "PUBLISHED"),
        ("S4", "body_sha256", "broken"), ("S5", "review_by", "2000-01-01"),
        ("G04", "family", "OTHER"), ("V01", "url", "http://invalid.example/"),
        ("K07", "state", "PUBLISHED"), ("K18", "sources", ["S1"]),
        ("K20", "support", "DIRECT"), ("K24", "negative", "Q42.ASKED"),
        ("K02", "sources", ["G12"]), ("K25", "requires", "Q43.FULL"),
    ]
    for key, field, value in bad_edits:
        bad = deepcopy((sources, excluded, cards))
        unique(sum(bad, []))[key][field] = value
        try:
            validate(*bad)
        except ValueError:
            continue
        raise ValueError(f"unsafe edit accepted: {key} {field}")
    print(f"OK: {len(sources)} scoped references, {len(excluded)} held/excluded, "
          f"{len(cards)} drafts, {len(bad_edits)} invalid edits rejected. No publication.")


if __name__ == "__main__":
    main()
