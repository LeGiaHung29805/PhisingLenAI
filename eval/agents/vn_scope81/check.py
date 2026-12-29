"""Offline checks. Recompute every response, negative controls and paired metrics."""

import argparse
import itertools
import re
import unicodedata
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

from runner import check_lock, index, journal, predict, read, simulate

# isort: split

from measure import calculate, grounded, oracle, unpack
from rubric import TOPICS
from score import check, grade


def fold(text):
    s = unicodedata.normalize("NFD", text.lower().replace("đ", "d")).encode("ascii", "ignore").decode()
    return " ".join(re.findall("[a-z0-9]+", s))


def suite():
    check_lock()
    labels = read("labels.json")
    rows = read("input.json")
    check(len(rows) == len(labels) == 480 and set(labels) == {row["id"] for row in rows}, "rows")
    groups = defaultdict(dict)
    cases = set()
    for row in rows:
        uid = row["id"]
        y = labels[uid]
        turns = row["turns"]
        check(set(row) == {"id", "turns"} and re.fullmatch("V[0-9a-f]{16}", uid), "blind input")
        check(5 <= len(turns) <= 8 and all(12 <= len(t) <= 500 for t in turns), "turns")
        groups[y["family"]][y["branch"]] = (turns, y)
    used = set()
    for pair in groups.values():
        edit, change = pair["edit"]
        drop, remove = pair["withdraw"]
        check(edit[:-2] == drop[:-2] and edit[-1] == drop[-1] and edit[-2] != drop[-2], "minimal pair")
        check(
            {k: v for k, v in change.items() if k not in ("branch", "facts")}
            == {k: v for k, v in remove.items() if k not in ("branch", "facts")},
            "gold drift",
        )
        topic = change["topic"]
        one, two, order, target = change["x"], change["y"], change["order"], change["target"]
        slots = TOPICS[topic]
        bits = (one, two)
        check(
            change["old"] == slots[target][bits[target]]
            and change["keep"] == slots[1 - target][bits[1 - target]],
            "roles",
        )
        check(
            remove["facts"] == [change["keep"]]
            and set(change["facts"]) == {change["keep"], slots[target][1 - bits[target]]},
            "edits",
        )
        cases.add((topic, change["style"], one, two, order, target))
        unique = edit + [drop[-2]]
        for sentence in unique:
            text = fold(sentence)
            check(text and text not in used, "reused wording")
            used.add(text)
    check(
        cases == set(itertools.product(TOPICS, "NCSPT", range(2), range(2), range(2), range(2))),
        "unbalanced",
    )
    overlap = read("overlap.json")
    check(overlap["duplicates"] == 0 and len(used) == overlap["distinct"], "prior overlap")
    print(
        "Roots",
        len(groups),
        "branches",
        len(rows),
        "turns",
        sum(len(x["turns"]) for x in rows),
        "distinct",
        len(used),
    )


def validate(ref):
    check_lock(True)
    idx = index(ref)
    claims, _ = oracle(ref)
    route = read("route.json")
    calls = journal()
    labels = read("labels.json")
    data = {k: unpack(k) for k in ("prior", "local", "selective")}
    check(len(idx.verified) == 22 and set(route) == set(calls), "snapshots or calls")
    for row in read("input.json"):
        uid = row["id"]
        for name in data:
            expected = (
                simulate(row, idx, route, calls)
                if name == "selective"
                else predict(row["turns"], idx, prior=name == "prior")
            )
            actual = data[name][uid]
            check(all(expected[k] == actual[k] for k in ("ops", "outputs", "reasons")), "replay mismatch")
            if name == "selective" and uid not in route:
                check(actual["outputs"] == data["local"][uid]["outputs"], "leak between arms")
    for name, stats in calculate(ref).items():
        check(stats == read(name + ".json"), "changed report " + name)

    # Force a changed secondary passage, falsified confidence, missing advice and a revoked source.
    for uid, sample in data["selective"].items():
        y = labels[uid]
        out = sample["outputs"][1]
        if not grade(y, out, 1)["joint"] or not any(x.get("additional") for x in out["review"]):
            continue
        check(not grade(y, {**out, "reply": "Đã ghi nhận."}, 1)["action"], "no action")
        fake = deepcopy(out)
        refrow = next(a for a in fake["review"] if a.get("additional"))
        refrow["additional"][0]["locator"]["block"] += 1
        check(grounded(y, fake, claims)["binding_error"] > 0, "wrong secondary")
        refrow["additional"] = []
        check(grounded(y, fake, claims)["binding_error"] > 0, "missing secondary")
        refrow = next(a for a in out["review"] if a.get("additional"))
        sid = refrow["additional"][0]["locator"]["source"]
        idx.revoke(sid)
        check(idx.retrieve(y["topic"], refrow["code"]) is None, "revoked secondary")
        break
    else:
        raise ValueError("no secondary source")
    for uid, sample in data["local"].items():
        fake = deepcopy(sample["outputs"][1])
        item = next((z for z in fake["review"] if z["level"] != "DIRECT_DRAFT"), None)
        if item and grade(labels[uid], fake, 1)["joint"]:
            item["level"] = "DIRECT_DRAFT"
            check(grounded(labels[uid], fake, claims)["binding_error"] > 0, "false direct")
            break
    else:
        raise ValueError("no conditional or synthesized row")
    print("Recomputed both checkpoints, every arm, schedule, all metrics and rejection controls")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ref", type=Path)
    args = p.parse_args()
    suite()
    if args.ref:
        validate(args.ref)
