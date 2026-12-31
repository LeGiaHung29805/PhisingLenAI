"""Offline consistency checks for Spec 005. No application dependencies."""

import json
import re
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(condition, diagnosis):
    if not condition:
        raise ValueError(diagnosis)


def series(prefix, n):
    return [f"{prefix}{i:02}" for i in range(1, n + 1)]


docs = {f.relative_to(ROOT).as_posix(): f.read_text(encoding="utf-8") for f in ROOT.rglob("*.md")}
data = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
check(data["state"] == "DRAFT_ONLY", "Unexpected publication status")
questions = {q["id"]: q for q in data["items"]}
check(len(data["items"]) == 49 and list(questions) == series("Q", 49), "Question IDs")
check(len({q["field"] for q in questions.values()}) == 49, "Duplicate field")
domains = {q["domain"] for q in questions.values()} - {"BASE"}
check(len(domains) == 12, "Domains")
catalog = docs["04-questions/spec.md"]
valid = set()
for i, (qid, q) in enumerate(questions.items(), 1):
    block = catalog.split(f"## {qid}\n", 1)[1].split("\n## ", 1)[0]
    for key in ("field", "when", "prompt", "why", "domain"):
        check(q[key] and q[key] in block, f"{qid} {key}")
    codes = [o["code"] for o in q["options"]]
    check(3 <= len(set(codes)) == len(codes) <= 6, qid)
    check("UNKNOWN" in codes and not {"NO_FIT", "SKIP", "STOP"}.intersection(codes), qid)
    check(q["min"] == 1 and q["max"] == (4 if qid == "Q49" else 1), qid)
    check(set(q["exclusive"]) == ({"NONE", "UNKNOWN"} if i == 49 else {"UNKNOWN"}), qid)
    if i <= 7:
        check(q["field"] == f"CTX_R{i:02}", qid)
    expected = []
    for option in q["options"]:
        code, label, value = (option[k] for k in ("code", "label", "projection"))
        check(value in ({"YES", "NO", "UNKNOWN"} if i <= 7 else {None}), qid)
        check(code != "UNKNOWN" or value in ("UNKNOWN", None), qid)
        expected.append(f"| {code} | {label} | {value or '—'} |")
        valid.add(f"{qid}.{code}")
    check(block.strip().splitlines()[-len(codes):] == expected, f"{qid} labels")
check(len(valid) == 194, "Answer count")
multi = questions["Q49"]
choices = [o["code"] for o in multi["options"]]
sets = [s for n in range(len(choices) + 1) for s in combinations(choices, n)]
check(len(sets) == 64 and sum(
    multi["min"] <= len(s) <= multi["max"] and
    (len(s) == 1 or not set(s).intersection(multi["exclusive"])) for s in sets
) == 17, "Multi-select")

cards = [list(map(str.strip, row.strip("|").split("|")))
         for row in docs["05-knowledge/02-claims/cards.md"].splitlines() if re.match(r"\| K\d\d ", row)]
check([r[0] for r in cards] == series("K", 40), "Card IDs")
for card, domain, yes, no, exclusion, advice, source in cards:
    check(yes in valid and no in valid and yes[:3] == no[:3] and yes != no, card)
    check(questions[yes[:3]]["domain"] == domain and exclusion and advice, card)
    check(re.fullmatch("S[1-6]", source), card)
check(all(sum(r[1] == d for r in cards) >= 2 for d in domains), "Domain coverage")

for filename, prefix, n in [("spec.md", "FR", 12), ("07-evaluation/spec.md", "A", 24),
                            ("06-experience/spec.md", "H", 18), ("03-rules/spec.md", "L", 14)]:
    ids = re.findall(r"^\| (" + prefix + r"\d\d) \|", docs[filename], re.M)
    check(ids == series(prefix, n), filename)
mapped = set()
for line in docs["spec.md"].splitlines():
    if line.startswith("| FR"):
        refs = re.findall(r"A(\d\d)(?:–A(\d\d))?", line.split("|")[-2])
        check(refs, line)
        for first, last in refs:
            mapped.update(range(int(first), int(last or first) + 1))
check(mapped == set(range(1, 25)), "Acceptance coverage")
check(docs["checklists/requirements.md"].count("- [x]") == 16, "Checklist")
question, answer = map(json.loads, re.findall(r"\x60{3}json\n(.*?)\n\x60{3}", docs["contracts.md"], re.S))
sample = question["question"]
original = questions[sample["id"]]
for key, value in sample.items():
    expected = original[key]
    if key == "options":
        expected = [{k: o[k] for k in ("code", "label")} for o in expected]
    check(value == expected, key)
check(question["edition"] == answer["edition"] == data["edition"], "Edition")
check(answer["question_id"] == sample["id"] and
      all(sample["id"] + "." + code in valid for code in answer["codes"]), "Command")

links = 0
for file in [*ROOT.rglob("*.md"), *(ROOT.parent / "006-mira-kb-hax").rglob("*.md")]:
    body = file.read_text(encoding="utf-8")
    check("[NEEDS CLARIFICATION" not in body and "TODO" not in body, file)
    for code in re.findall(r"\bQ\d\d\.[A-Z][A-Z_]+\b", body):
        check(code in valid, code)
    for link in re.findall(r"\]\(([^)]+)\)", body):
        if link.startswith("https://"):
            continue
        path, _, anchor = link.partition("#")
        target = file.parent / path if path else file
        check(target.is_file(), f"{file.name} -> {link}")
        if anchor:
            headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            check(anchor in {h.lower() for h in headings} or
                  f'<a id="{anchor}"></a>' in target.read_text(encoding="utf-8"), link)
        links += 1
print(f"OK: {links} local links, 49 questions, 194 options, 17/64 Q49 sets, 40 cards")
print("OK: 12 domains, 14 rules, 18 HAX, 12 requirements, 24 case groups, 16 checklist items")
