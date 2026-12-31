"""Draft-only SITE-VI-3 probes. No fixture labels or example text are read here."""

import json
import re
import sys
import unicodedata
from pathlib import Path

KB = (
    Path(__file__).resolve().parents[3]
    / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag"
)
BLOCK = r"(?:vi du|trich|loi ke|bai bao|tin mau|phong su|ban tin|gia su|neu|hoi ho|nghe ke|toi doc|chi doc|mau tin|chua ro|khong ro|chua chac|khong chac|khong nho|khong biet|chua biet|hinh nhu|co le|hieu nham|khong xac dinh|chua xac dinh|nguoi khac|(?:anh|chi|me|ban|ba|bo|em|vo|chong|dong nghiep) (?:toi|tui|minh|em))"
NEGATIVE = r"(?:khong|chua|chang|dung|khong phai|dau co|chua tung|khong he)(?: (?:thay|duoc|he|co|ai|phai|xac nhan|noi))?$"


def normalize(text):
    decomposed = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return " ".join(
        re.findall(
            "[a-z]+", "".join(c for c in decomposed if not unicodedata.combining(c))
        )
    )


def contains(expression, value):
    return re.search(r"(?<!\w)(?:" + expression + r")(?!\w)", value)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def compile_bank():
    cards = read(KB / "site-cards.json")
    phrases = read(KB / "scope7_1/site-phrases.json")
    lex = read(KB / "context-lexicon.json")
    if (cards["edition"], cards["state"], phrases["scope"], lex["state"]) != (
        "SITE-VI-3",
        "DRAFT_ONLY",
        "DRAFT_LOCAL",
        "DRAFT_ONLY",
    ):
        raise ValueError("unexpected sources")
    groups = {r["group"]: r for r in cards["groups"]}
    rules = {}
    for name, group in groups.items():
        for q in group["questions"]:
            for opt in q["options"]:
                code = opt["code"]
                if opt["template_id"] is None:
                    continue
                tokens = [*opt["cues"], *lex["cues"].get(name, {}).get(code, [])]
                rules[code] = (
                    [re.escape(normalize(t)) for t in tokens],
                    phrases["patterns"][code],
                )
    if (
        groups.keys() != phrases["domains"].keys()
        or rules.keys() != phrases["patterns"].keys()
    ):
        raise ValueError("scope mismatch")
    domains = {
        name: tuple(normalize(t) for t in words)
        for name, words in phrases["domains"].items()
    }
    return groups, domains, rules


def detect(record, bank, expanded):
    groups, domains, rules = bank
    known = set(record) == {"scene", "text", "group", "gates"}
    if not known and set(record) != {"scene", "text"}:
        raise ValueError("unexpected inputs")
    if known:
        topic = record["group"]
        gates = set(record["gates"])
        if topic not in groups or not gates <= {
            q["gate"] for q in groups[topic]["questions"]
        }:
            raise ValueError("invalid scope")
    else:
        scene = normalize(record["scene"])
        possible = [
            g
            for g, terms in domains.items()
            if any(contains(re.escape(t), scene) for t in terms)
        ]
        topic = possible[0] if len(possible) == 1 else None
        gates = None
    text = record["text"]
    folded = normalize(text)
    if (
        not topic
        or not text
        or len(text) > 500
        or re.search(r'[\d?@/<>:“”"\u200b-\u200f]', text)
        or contains(BLOCK, folded)
    ):
        return {"topic": topic, "propose": []}
    found = []
    for q in groups[topic]["questions"]:
        if (gates is not None and q["gate"] not in gates) or contains(
            re.escape(normalize(q["exclude_when"])), folded
        ):
            continue
        hits = set()
        for opt in q["options"]:
            code = opt["code"]
            if code not in rules:
                continue
            phrases, patterns = rules[code]
            for expr in phrases + (patterns if expanded else []):
                match = contains(expr, folded)
                if match and not contains(NEGATIVE, folded[: match.start()].strip()):
                    hits.add(code)
                    break
        if len(hits) == 1:
            found.extend(hits)
    return {"topic": topic, "propose": sorted(found)}


def render(
    bank, topic, codes, *, relation=None, allowed=False, current=False, pending=True
):
    if allowed is not True or current is not True or pending is not False or not codes:
        return []
    group = bank[0].get(topic)
    if not group:
        return []
    combo = group["combination"]
    if len(codes) > 1:
        if (
            len(codes) == 2
            and sorted(codes) == sorted(combo["requires"])
            and relation == combo["relation"]
        ):
            return [(combo["template_id"], combo["reply"])]
        return []
    for q in group["questions"]:
        for opt in q["options"]:
            if codes[0] == opt["code"] and opt["template_id"]:
                return [(opt["template_id"], opt["reply"])]
    return []


def boundary(event, _args):
    if event == "open" or event.startswith(
        ("socket.", "subprocess.", "ctypes.", "os.system")
    ):
        raise PermissionError("offline SITE probe")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"lexicon", "expanded"}:
        raise ValueError("specify spelling variant")
    bank = compile_bank()
    sys.addaudithook(boundary)
    for line in sys.stdin.buffer:
        print(json.dumps(detect(json.loads(line), bank, sys.argv[1] == "expanded")))
