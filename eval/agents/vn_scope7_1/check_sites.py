"""Measure known vs inferred scene retrieval separately from confirmed rendering."""

import argparse
import hashlib
import json
import os
import runpy
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVAL = ROOT / "docs/specs/003-agent-orchestrator-monitoring/05-evaluation"
TARGET = HERE / "site-lab.json"
LOCK = HERE / "site-lab.lock.json"
LAB = runpy.run_path(str(HERE / "site_lab.py"))
PERMIT = {"allowed": True, "current": True, "pending": False}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify():
    hashes = LAB["read"](LOCK)
    check(len(hashes) == 7, "expected seven inputs")
    for name, h in hashes.items():
        check(
            hashlib.sha256(
                (ROOT / name).read_text(encoding="utf-8-sig").encode()
            ).hexdigest()
            == h,
            "site dependency drift",
        )


def predict(requests, variant):
    script = {
        "lexicon": "site_lab.py",
        "expanded": "site_lab.py",
        "review": "site_review.py",
        "scope": "site_scope.py",
    }[variant]
    check(
        all(
            set(x) in ({"scene", "text"}, {"scene", "text", "group", "gates"})
            for x in requests
        ),
        "unexpected oracle field",
    )
    child = subprocess.run(
        [
            sys.executable,
            "-I",
            "-S",
            "-X",
            "utf8",
            str(HERE / script),
            variant,
        ],
        input="".join(json.dumps(r) + "\n" for r in requests),
        text=True,
        capture_output=True,
        timeout=90,
        check=True,
        env={
            k: v
            for k, v in os.environ.items()
            if k.upper() in {"WINDIR", "PATH", "TEMP", "TMP", "SYSTEMROOT"}
        },
    )
    rows = [json.loads(line) for line in child.stdout.splitlines()]
    check(
        len(rows) == len(requests)
        and all(set(r) == {"topic", "propose"} for r in rows),
        "missing predictions",
    )
    return rows


def score(data, oracle, outputs, bank, renderer):
    metrics = defaultdict(Counter)
    failures = []
    for inp, actual in zip(data, outputs, strict=True):
        gold = oracle[inp["id"]]
        ok_topic = actual["topic"] == gold["group"]
        expected = set(gold["propose"])
        got = set(actual["propose"])
        check(len(got) == len(actual["propose"]), "duplicate offer")
        matched = got == expected
        # The relation is only available *after* explicit synthetic approval.
        relation = inp.get("relation_after_confirmation")

        def template(group, codes, relation=relation):
            return renderer(bank, group, codes, relation=relation, **PERMIT)

        reference = template(gold["group"], gold["propose"])
        check(
            [k for k, _ in reference] == gold["after_confirm"]
            and all(s for _, s in reference),
            "unmapped base template",
        )
        if len(expected) > 1:
            check(
                not renderer(bank, gold["group"], gold["propose"], **PERMIT),
                "missing relationship",
            )
            check(
                not renderer(
                    bank,
                    gold["group"],
                    gold["propose"],
                    relation="DIFFERENT_EVENT",
                    **PERMIT,
                ),
                "unrelated combination",
            )
        approved = [c for c in actual["propose"] if c in expected and ok_topic]
        selected = template(actual["topic"], approved)
        specialized = bool(expected)
        consistent = matched and (ok_topic or not specialized) and reference == selected
        if not matched or not ok_topic:
            failures.append(
                {
                    "id": inp["id"],
                    "expected_group": gold["group"],
                    "predicted_group": actual["topic"],
                    "missing": sorted(expected - got),
                    "extra": sorted(got - expected),
                }
            )
        for key in ("ALL", gold["type"], gold["group"]):
            part = metrics[key]
            part["n"] += 1
            part["topic"] += int(ok_topic)
            part["exact"] += int(matched)
            part["exact_with_topic"] += int(matched and ok_topic)
            part["tp"] += len(got & expected)
            part["fp"] += len(got - expected)
            part["fn"] += len(expected - got)
            part["negative_trials"] += int(not specialized)
            part["negative_with_offer"] += int(not specialized and bool(got))
            part["specialized_expected"] += int(specialized)
            part["specialized_after_accepting_only_valid"] += int(
                specialized and selected == reference
            )
            part["exact_and_correct_templates"] += int(consistent)
    summary = {}
    for key, s in metrics.items():
        hit = s["tp"]
        summary[key] = {
            **s,
            "precision": round(hit / (hit + s["fp"]), 5) if hit + s["fp"] else None,
            "recall": round(hit / (hit + s["fn"]), 5) if hit + s["fn"] else None,
        }
    return {"metrics": summary, "mismatches": failures}


def run(*, review=False, scope=False):
    verify()
    bank = LAB["compile_bank"]()
    renderer = LAB["render"]
    source = LAB["read"](EVAL / "vi-site-inputs.json")["items"]
    corrections = LAB["read"](EVAL / "vi-corrections.json")["items"]
    parent = {
        q["id"]: (g, q["gate"]) for g, row in bank[0].items() for q in row["questions"]
    }
    fixes = []
    for case in corrections:
        group, gate = parent[case["previous"].split("_")[0]]
        fixes.append(
            {"text": case["correction"], "scene": "", "group": group, "gates": [gate]}
        )
    predictions = {}
    variants = (
        ("scope",) if scope else (("review",) if review else ("lexicon", "expanded"))
    )
    for kind in variants:
        for route, keys in (
            ("known", ["scene", "text", "group", "gates"]),
            ("inferred", ["scene", "text"]),
        ):
            requests = [{k: t[k] for k in keys} for t in source]
            predictions[kind + "_" + route] = predict(requests, kind)
    edits = predict(fixes, variants[-1])
    # The oracle content is first parsed after the children exit.
    answers = LAB["read"](EVAL / "vi-site-oracle.json")["items"]
    indexed = {r["id"]: r for r in answers}
    check(
        len(answers)
        == len(indexed)
        == len(source)
        == len({r["id"] for r in source})
        == 156,
        "invalid cohort",
    )
    results = {
        name: score(source, indexed, rows, bank, renderer)
        for name, rows in predictions.items()
    }
    missed = []
    for row, response in zip(corrections, edits, strict=True):
        previous, now = row["previous"], row["confirm"]
        spec = row["expected"]
        topic = row["group"]
        if response["propose"] != [now]:
            missed.append(row["id"])
        check(
            not renderer(bank, topic, [previous], allowed=True, current=True),
            "stale advice",
        )
        visible = renderer(bank, topic, [now], **PERMIT)
        check(
            [q for q, _ in visible] == [spec["use"]]
            and all(
                spec["forbidden_claim"].casefold() not in text.casefold()
                for _, text in visible
            ),
            "incorrect revision",
        )
        snapshot = json.loads(json.dumps([now]))
        check(renderer(bank, topic, snapshot, **PERMIT) == visible, "reopen mismatch")
        check(not renderer(bank, topic, [], **PERMIT), "stale after withdrawal")
        check(
            not renderer(
                bank, topic, [now], allowed=True, current=False, pending=False
            ),
            "stale epoch",
        )
    verify()
    return {
        "scope": "PUBLIC_DEVELOPMENT_SITE_VI_3",
        "question_release": "SITE-VI-3",
        "method": "DRAFT_RULES_NO_PUBLICATION",
        "tests": results,
        "edits": {
            "n": len(corrections),
            "proposal_misses": missed,
            "confirmed_mapping_checks": len(corrections),
        },
        "template_id_and_nonempty_checks": len(source),
        "semantic_review": "NOT_RUN",
        "provider_calls": 0,
        "automatic_writes": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as out:
            out.write(json.dumps(report, indent=2) + "\n")
    check(report == LAB["read"](TARGET), "site results changed")
    for name, item in report["tests"].items():
        print(name, item["metrics"]["ALL"])
    print(report["edits"])
