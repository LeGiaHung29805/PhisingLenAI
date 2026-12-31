"""Offline validation. Input balance, duplicate checks, held-out scoring and replay invariants."""

import argparse
import itertools
import re
import unicodedata
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

from rubric import TOPICS
from run import (
    ReviewIndex,
    check_lock,
    gemini,
    journal,
    predict,
    read,
)
from score import check, evidence, grade, grounded, unpack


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
        check(5 <= len(turns) <= 7 and all(12 <= len(t) <= 500 for t in turns), "turns")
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


def results(ref):
    stats = read("metrics.json")
    labels = read("labels.json")
    rows = read("input.json")
    calls = journal()
    check(
        stats["sent"] == stats["attempts"] == len(calls) and set(calls) == set(read("route.json")),
        "incomplete real requests",
    )
    check(
        all(c.get("version") == gemini.MODEL for c in calls.values() if c["status"] == "OK"),
        "provider changed",
    )
    idx = ReviewIndex(ref / "data/raw/agent-vn/vn5-sources")
    claims, sources, proof = evidence(ref)
    check(proof["raw_verified"] and len(idx.verified) == proof["sources"], "raw sources")
    offline, selective = unpack("local"), unpack("selective")
    for arm, data in [("local", offline), ("selective", selective)]:
        hits = Counter()
        groups = defaultdict(list)
        for row in rows:
            uid = row["id"]
            y = labels[uid]
            answer = data[uid]["outputs"]
            if arm == "local" or uid not in calls:
                check(answer == predict(row["turns"], idx)["outputs"], "unrouted mismatch")
            for i, out in enumerate(answer):
                hit = grade(y, out, i)
                groups[y["family"]].append(hit["joint"])
                if i == 1:
                    hits.update(
                        {k: int(hit[k]) for k in ("joint", "context", "action", "stale", "lost")}
                    )
        hits["four"] = sum(all(x) and len(x) == 4 for x in groups.values())
        check(all(stats["overall"][arm][k] == v for k, v in hits.items()), "metrics")
    # Negative controls on real rendered rows. The grader must catch both a wrong
    # passage and a missing action, even when the declared slot codes are correct.
    for uid, data in selective.items():
        y = labels[uid]
        reply = data["outputs"][1]
        if not grade(y, reply, 1)["joint"] or not any("locator" in i for i in reply["review"]):
            continue
        fake = deepcopy(reply)
        next(i for i in fake["review"] if "locator" in i)["locator"]["block"] += 1
        check(grounded(y, fake, claims, sources)["wrong_source"] > 0, "mutated span accepted")
        check(
            not grade(y, dict(reply, reply="Mình đã ghi nhận thông tin."), 1)["action"],
            "empty advice accepted",
        )
        break
    else:
        raise ValueError("no reference")
    print("Verified replay, budgets, checkpoints and negative controls")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", type=Path)
    args = parser.parse_args()
    suite()
    if args.ref:
        results(args.ref)
