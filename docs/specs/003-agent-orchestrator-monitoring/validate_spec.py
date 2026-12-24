"""Offline consistency checks for the 003 design examples, not a product replay."""

import json
import re
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPECS = HERE.parent


def read(path):
    return path.read_text(encoding="utf-8-sig")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_modules(docs, weights):
    folders = sorted(p for p in HERE.iterdir() if re.fullmatch(r"0[1-8]-.+", p.name))
    check(len(folders) == 8, "eight module folders")
    cases = []
    for i, folder in enumerate(folders, 1):
        check(folder.name.startswith(f"{i:02d}-"), folder)
        for name in ("spec.md", "plan.md", "tasks.md"):
            check(folder / name in docs, folder / name)
        items = json.loads(read(folder / "cases.json"))
        check(bool(items), folder)
        for index, item in enumerate(items, 1):
            check(item["id"] == f"{i:02d}-{index}", item)
            check(item["input"] and item["expected"], item)
        cases.append(items)
    matrix = docs[folders[7] / "spec.md"]
    for folder in folders[:7]:
        rows = re.findall(r"^\| [A-Z]-\d\d .*$", docs[folder / "tasks.md"], re.M)
        check(rows, folder)
        for row in rows:
            check(row.replace("](spec.md)", "](../04-llm-guardrails/spec.md)") in matrix, row)

    policy = json.loads(read(folders[1] / "policy.json"))
    check(policy["p2_mode"] == "SHADOW" and policy["state"] == "DRAFT", "policy mode")
    check({k: Decimal(v) for k, v in policy["weights"].items()} == weights, "delta drift")
    rules = policy["rules"]
    catalog = re.findall(r"^\| (A\d\d) \| ([^|]+) \| (\w+) \|",
                          docs[folders[1] / "rule-base.md"], re.M)
    check([(r["id"], ", ".join(r["all"]) or "∅", r["action"]) for r in rules] == catalog,
          "rule table differs from policy")
    flags = ["SECRET", "INSTALL", "URGENT", "PAY", "HIGH", "STRANGER", "CLAIM", "LIMITED"]

    def decide(active):
        return next(r for r in rules if set(r["all"]) <= active)

    winners = set()
    for mask in range(256):
        active = {flag for bit, flag in enumerate(flags) if mask & (1 << bit)}
        expected = ("PROTECT" if "SECRET" in active else
                    "STOP_INSTALL" if "INSTALL" in active else
                    "VERIFY_CHANNEL" if active.intersection(flags[2:7]) else
                    "LIMITED" if "LIMITED" in active else "REVIEW")
        rule = decide(active)
        check(rule["action"] == expected, f"policy mismatch at {mask}")
        winners.add(rule["id"])
    check(len(winners) == len(rules) == 11, "duplicate or unreachable rule")

    for case in cases[1]:
        given, result = case["input"], case["expected"]
        if "flags" in given:
            rule = decide(set(given["flags"]))
            check((rule["id"], rule["action"]) == (result["winner"], result["action"]), case)
            check(result["safety"] == [f for f in flags[:2] if f in given["flags"]], case)
        else:
            delta = sum(weights[k] for k in set(given["new_yes"]))
            value = min(Decimal(1), Decimal(given["p1"]) + delta) if given["confirmed"] else None
            check((str(value) if value is not None else None) == result["p2"], case)

    for case in cases[2]:
        given = case["input"]
        if given.get("dependency_revoked"):
            lookup = "REVOKED"
        else:
            y, card = set(given["yes"]), set(given["card"])
            lookup = ("MISS" if not y & card or card.intersection(given.get("no", [])) else
                      "MATCH" if y == card and given["state"] == "COMPLETED" else "HINT")
        check(lookup == case["expected"]["lookup"], case)
    for case in cases[4]:
        given = case["input"]
        if "assessments" in given:
            n, sent = given["assessments"], given["confirmed"]
            for key, extra in [("per_1000", 0), ("upper_per_1000", given["unknown"])]:
                check((1000 * (sent + extra) / n if n else None) == case["expected"][key], case)

    packet, answer = [json.loads(block) for block in re.findall(
        r"```json\n(.*?)```", docs[folders[3] / "spec.md"], re.S)]
    schema = json.loads(read(folders[3] / "request.schema.json"))
    check(set(packet) == set(schema["required"]), "LLM packet keys")
    claims = {c["id"] for c in packet["allowed_claims"]}
    check(set(packet["required_claims"]) <= set(answer["claim_ids"]) <= claims, "claims")
    check(packet["action_id"] == answer["action_id"], "action drift")
    check(answer["style"] in packet["styles"] and packet["limits"] == answer["limit_ids"],
          "style or limit drift")
    print(f"OK: 8 modules, {sum(map(len, cases))} fixture records, 256 flag sets, 11 winners.")


def main():
    docs = {p: read(p) for p in HERE.rglob("*.md")}
    links = 0
    for path, body in docs.items():
        check("NEEDS CLARIFICATION" not in body, path.name)
        for link in re.findall(r"\]\(([^)]+)\)", body):
            if not link.startswith("https://"):
                check((path.parent / link.split("#")[0]).exists(), link)
                links += 1
        for block in re.findall(r"```json\n(.*?)```", body, re.S):
            json.loads(block)
        width = None
        for line in body.splitlines():
            if not line.startswith("|"):
                width = None
                continue
            count = len(re.findall(r"(?<!\\)\|", re.sub(r"`[^`]*`", "", line)))
            check(width is None or width == count, f"{path.name}: {line}")
            width = count

    cases = re.findall(r"^\| ([A-Z]-\d\d) \|", docs[HERE / "08-acceptance/spec.md"], re.M)
    groups = {"O": 8, "Q": 5, "R": 5, "L": 4, "I": 1, "M": 4, "A": 4, "E": 2}
    expected_ids = [f"{group}-{number:02d}" for group, size in groups.items()
                    for number in range(1, size + 1)]
    check(sorted(cases) == sorted(expected_ids), "missing or duplicate acceptance ids")
    injections = re.findall(r"^\| (I\d\d) \|", docs[HERE / "04-llm-guardrails/spec.md"], re.M)
    check(injections == [f"I{i:02d}" for i in range(1, 11)], "injection cases")
    data = json.loads(read(HERE / "08-acceptance/examples.json"), parse_float=Decimal)
    seed = read(SPECS / "002-hax-postgresql-handover/database/002_seed.sql")
    scores = [str(row["score"]) for row in data["boundaries"]]
    check(scores == ["0.3499", "0.35", "0.6499", "0.65", "0.8499", "0.85"], "scores")
    for row in data["boundaries"]:
        score = str(row["score"])
        lines = [line for line in seed.splitlines() if f"'boundary-{score}'" in line]
        check(len(lines) == 1, score)
        check(f",{score},'{row['route']}'," in lines[0], score)
        check(f'"automatic_turns":{row["automatic_turns"]}' in lines[0], score)

    weights = {
        code: Decimal(weight.replace(",", "."))
        for code, weight in re.findall(
            r"^\| (CTX_R0[1-7]) \|.*\| ([\d,]+) \|$", docs[HERE / "02-agent-rules-risk/spec.md"], re.M
        )
    }
    deltas = (".12", ".10", ".18", "0", "0", ".15", ".10")
    check(weights == {f"CTX_R{i:02d}": Decimal(delta)
                      for i, delta in enumerate(deltas, 1)}, "question weights")
    check_modules(docs, weights)
    effective = {}
    for code, answer, new_event, expected in data["shadow"]["history"]:
        effective[code] = weights[code] if new_event and answer == "YES" else 0
        check(min(1, data["shadow"]["p1"] + sum(effective.values())) == expected, code)

    retrieval = data["retrieval"]
    queries = retrieval["queries"]
    scores = []
    for query in queries:
        gold, top = set(query["gold"]), query["top5"]
        check(gold and len(set(top)) == len(top) <= 5, "retrieval ids")
        rank = next((i for i, item in enumerate(top, 1) if item in gold), None)
        scores.append((len(gold.intersection(top)) / len(gold), bool(rank),
                       1 / rank if rank else 0, rank == 1))
    for field, values in zip(("recall_at_5", "hit_at_5", "mrr", "precision_at_1"),
                             zip(*scores), strict=True):
        check(Decimal(str(sum(values) / len(values))) == retrieval[field], field)

    counts = data["llm"]
    sent = counts["confirmed_sent"]
    check(sent + counts["cancelled_unsent"] + counts["unknown"] == counts["reserved"],
          "reservation accounting")
    check([counts["known_cost"], sent] == counts["coverage_fraction"], "cost coverage")
    for item in data["alerts"]:
        state = "LOW_VOLUME" if item["total"] < 100 else (
            "ALERT" if item["errors"] * 100 > item["total"] else "OK")
        check(item["expected"] == state, "5xx boundary")

    api = json.loads(read(SPECS / "v4.1/ENG02_OpenAPI_v4.1.json"))
    schemas = api["components"]["schemas"]
    for model, field in [("Answer", "replaces_turn_id"), ("Start", "deep_check"),
                         ("Start", "resume_session_id"), ("Trace", "llm_calls")]:
        check(field in schemas[model]["properties"], f"{model}.{field}")
    trace = data["trace_v41"]
    schema = schemas["Trace"]
    check(set(schema["required"]) <= trace.keys(), "trace fields")
    stages = schema["properties"]["stages"]["items"]
    for stage in trace["stages"]:
        check(set(stages["required"]) <= stage.keys(), "stage fields")
        check(stage["duration_ms"] >= 0, "duration")
    check(trace["lookup"] in schema["properties"]["lookup"]["enum"], "lookup")
    check(len(trace["llm_calls"]) <= schema["properties"]["llm_calls"]["maxItems"], "calls")
    print(f"OK: {len(docs)} Markdown files, {links} local links, {len(cases)} case IDs, "
          "10 injection cases, 6 seed boundaries, 7 questions, example metrics "
          "and selected OpenAPI fields.")


if __name__ == "__main__":
    main()
