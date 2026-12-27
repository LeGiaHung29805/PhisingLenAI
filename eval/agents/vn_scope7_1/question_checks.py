"""Executable D03/D07/D08 structural controls for the three draft question banks.

This checks versioned contracts and traces, never authorizes a guide or evaluates
the semantic equivalence of two phrasings on behalf of a reviewer.
"""

import argparse
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring"
AGENT = SPEC / "02-agent-rules-risk"
KNOWLEDGE = SPEC / "03-knowledge-rag"
GUARD = SPEC / "04-llm-guardrails"
TARGET = HERE / "question-checks.json"
EDITION = ("QB-VI-2", "SITE-VI-3", "SITE-VI-3.1")
# Independent contract for the question number -> database field, in order.
KEYS = [f"CTX_R{i:02d}" for i in range(1, 8)] + [
    "ORIGIN",
    "RELATION",
    "EXPECTATION",
    "CHECK_PATH",
    "CHECK_RESULT",
    "PAID",
    "SHARED",
    "INSTALLED",
    "VISIT",
    "ORDER",
    "CHANGE",
    "TX_START",
    "DEVICE_LINK",
    "PARCEL_MATCH",
    "PARCEL_FEE",
    "PUBLIC_FILE",
    "PUBLIC_APP",
    "JOB_FEE",
    "JOB_PAYOUT",
    "SHOP_PATH",
    "SHOP_ROLE",
    "VOTE_AUTH",
    "CONTACT_CHECK",
    "SCHOOL_CHECK",
    "DOC_STAGE",
    "BOOKING_CHECK",
    "DEPOSIT_AGAIN",
    "WITHDRAW_STATUS",
    "UNLOCK_FEE",
    "LOAN_REQUEST",
    "LOAN_RELEASE",
    "ENTRY",
    "GIFT_FEE",
    "RECOVERY_CONTACT",
    "RECOVERY_PREPAY",
]
KEY_BY_ID = {f"Q{i:02d}": key for i, key in enumerate(KEYS, 1)}


def read(file):
    return json.loads(file.read_text(encoding="utf-8-sig"))


def require(valid, why):
    if not valid:
        raise ValueError(why)


def build(edition):
    require(edition in EDITION, "unsupported release")
    base = read(AGENT / "questions.json")
    require(
        base["edition"] == EDITION[0] and base["state"] == "DRAFT", "expected draft"
    )
    bank = {q["id"]: q for q in base["items"]}
    require(len(bank) == len(base["items"]) == 18, "invalid base bank")
    if edition != EDITION[0]:
        site = read(KNOWLEDGE / "site-cards.json")
        require(
            site["edition"] == EDITION[1]
            and site["extends"] == base["edition"]
            and site["state"] == "DRAFT_ONLY",
            "wrong site bank",
        )
        for group in site["groups"]:
            for question in group["questions"]:
                qid = question["id"]
                require(qid not in bank, "duplicate question")
                bank[qid] = question
    if edition == EDITION[2]:
        delta = read(AGENT / "question-delta.json")
        require(
            delta["edition"] == edition
            and delta["extends"] == EDITION[1]
            and delta["state"] == "DRAFT_ONLY",
            "wrong delta",
        )
        for qid, forms in delta["questions"].items():
            bank[qid]["variants"] = forms
        for row in delta["add"]:
            q = bank[row["id"]]
            require(row["kind"] == q["kind"] == "CONTEXT", "unsafe extension")
            q["options"].insert(-2, row)
    return bank


def select_option(bank, qid, variant, code):
    require(qid in bank and variant in ("A", "B"), "missing question or form")
    item = bank[qid]
    require(item["variants"]["AB".index(variant)].strip(), "empty prompt")
    selected = [o for o in item["options"] if o["code"] == code]
    require(len(selected) == 1, "unavailable option")
    opt = selected[0]
    if "write" in opt:
        return opt["write"]
    if opt["value"] is None:
        return None
    return {"kind": item["kind"], "key": item["key"], "value": opt["value"]}


def expected(qid, code):
    prefix, sep, value = code.partition("_")
    require(prefix == qid and sep and value, "invalid option")
    if value == "SKIP":
        return None
    return {
        "key": KEY_BY_ID[qid],
        "kind": "FACT" if int(qid[1:]) <= 7 else "CONTEXT",
        "value": value,
    }


def eligible(
    bank, ordered, *, available=(), issued=(), withdrawn=(), pending=False, related=()
):
    # ordered is provided *after* relevance and policy filters. Each caller must
    # pass the event-specific view. Never feed facts belonging to another case.
    if pending:
        return []
    seen = set(available) | set(withdrawn) | set(related)
    return [
        qid for qid in ordered if bank[qid]["key"] not in seen and qid not in issued
    ]


def local_variant(frame, variant):
    require(variant in ("short", "guided"), "unknown style")
    return {
        "id": frame["id"],
        "text": frame[variant],
        "when": frame.get("when", frame.get("trigger")),
        "kind": frame.get("kind", "AUX"),
    }


def verify():
    weights = read(AGENT / "policy.json")["weights"]
    checked = {}
    previous = {}
    for index, edition in enumerate(EDITION):
        bank = build(edition)
        require(len(bank) == (18, 42, 42)[index], "question count")
        records = {}
        counts = Counter()
        for qid, q in bank.items():
            require(len(set(q["variants"])) == len(q["variants"]) == 2, "bad forms")
            require(q["key"] == KEY_BY_ID[qid], "bad key")
            require(
                [r["code"] for r in q["options"][-2:]]
                == [qid + "_UNKNOWN", qid + "_SKIP"],
                "invalid terminal options",
            )
            for opt in q["options"]:
                code = opt["code"]
                for variant in "AB":
                    entry = select_option(bank, qid, variant, code)
                    require(entry == expected(qid, code), "unexpected mapping")
                    require((code, variant) not in records, "duplicate record")
                    records[code, variant] = entry
                    if entry:
                        counts[entry["kind"]] += 1
                        weight = (
                            Decimal(weights.get(entry["key"], "0"))
                            if entry["value"] == "YES"
                            else Decimal(0)
                        )
                        if entry["kind"] == "CONTEXT":
                            require(
                                entry["key"] not in weights and weight == 0,
                                "context assigned risk",
                            )
                    else:
                        counts["no_write"] += 1
            ids = list(bank)
            for cause in ("available", "related", "withdrawn", "issued"):
                skip = {cause: [qid if cause == "issued" else q["key"]]}
                require(
                    eligible(bank, ids, **skip) == [i for i in ids if i != qid],
                    "question repeated or lost",
                )
                counts["suppressed"] += 1
            require(
                not eligible(bank, ids, pending=True) and eligible(bank, ids) == ids,
                "scope or pending",
            )
        require(
            all(k in records and records[k] == item for k, item in previous.items()),
            "old mapping changed",
        )
        require(len(records) == (168, 360, 384)[index], "mapping count")
        checked[edition] = {
            "questions": len(bank),
            "mappings": len(records),
            "old_mappings_preserved": len(previous),
            **counts,
        }
        previous = records
    frames = (
        read(GUARD / "templates.json")["items"]
        + read(GUARD / "support-templates.json")["items"]
    )
    frames += [
        {**r, "id": r["template_id"], "when": r["code"]}
        for r in read(AGENT / "question-delta.json")["add"]
    ]
    require(len({r["id"] for r in frames}) == len(frames), "frame key collision")
    for row in frames:
        left = local_variant(row, "short")
        right = local_variant(row, "guided")
        a, b = left.pop("text"), right.pop("text")
        require(a and b and a != b and left == right, "style lost binding")
    return {
        "scope": "OFFLINE_CONTRACTS",
        "banks": checked,
        "paired_template_ids": len(frames),
        "semantic_equivalence": "NOT_REVIEWED",
        "runtime_D07_D08": "NOT_RUN",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = verify()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(report, indent=2) + "\n")
    require(read(TARGET) == report, "question checks drift")
    print(report)
