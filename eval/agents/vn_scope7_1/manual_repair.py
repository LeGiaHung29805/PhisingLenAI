"""Post hoc recovery with one explicit owner-selected field, never automatic.

Only the owner simulator and the scorer see labels. Do not call this result NLP
accuracy. The renderer receives only current, re-read codes for a single case.
"""

import argparse
import json
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = runpy.run_path(str(HERE / "proposals.py"))
M = LAB["M"]
V4 = M["V4"]
E = V4["helpers"]()["E"]
KB = M["load"](V4["KB"] / "dialogue-kb.json")
ACTIONS = runpy.run_path(str(M["M"]["BASE"] / "actions.py"))["score"]
AGENT = runpy.run_path(str(HERE / "agent.py"))
BANK = M["load"](V4["KB"] / "scope7_1/manual-fields.vi.json")
FIELDS = BANK["fields"]
SCHEMA = LAB["SCHEMA"]
check = M["check"]
TARGET = HERE / "manual-repair.json"


def validate():
    check(
        BANK["state"] == "DRAFT_LOCAL" and BANK["edition"] == "VN71-MANUAL-1",
        "manual edition",
    )
    check(set(FIELDS) == {"INVEST", "JOB", "RECOVERY"}, "unexpected topic")
    for topic, rows in FIELDS.items():
        check(
            len(rows) == 2
            and all(
                r["title"] and len(r["options"]) == len(set(r["options"].values())) == 2
                for r in rows
            ),
            "manual forms",
        )
        check(
            {code: i for i, row in enumerate(rows) for code in row["options"]}
            == SCHEMA[topic],
            "manual chip drift",
        )


def owner_choice(dialog):
    """Script one intentional change from the declared *difference*, not the whole target."""
    prior, gold = dialog[1]["gold"], dialog[-2]["gold"]
    topic = prior["topic"]
    check(topic == gold["topic"] and len(prior["facts"]) == 2, "not a two-slot event")
    left = LAB["fields"](topic, prior["facts"])
    right = LAB["fields"](topic, gold["facts"])
    changed = [key for key in left if left[key] != right.get(key)]
    check(len(changed) == 1, "need one explicitly changed slot")
    field = changed[0]
    check((field not in right) == (gold["mode"] == "RETRACT"), "bad operation")
    return topic, field[1], right.get(field)


def inspect_state(topic, state):
    check(topic in FIELDS and isinstance(state, dict), "out of scope")
    check(
        all(
            isinstance(k, tuple)
            and len(k) == 2
            and k[0] == topic
            and type(k[1]) is int
            and k[1] in (0, 1)
            and isinstance(code, str)
            and code in FIELDS[topic][k[1]]["options"]
            for k, code in state.items()
        ),
        "mixed or invalid state",
    )


def preview(
    state, choice, *, revision, seen, authorized=False, current=False, confirmed=False
):
    """None value means an explicit retract. Uncertainty is NOT a None value."""
    check(
        authorized is True and current is True and confirmed is True,
        "no authorization or confirmation",
    )
    check(
        type(revision) is int
        and revision >= 0
        and type(seen) is int
        and seen == revision,
        "stale read",
    )
    topic, slot, value = choice
    inspect_state(topic, state)
    check(type(slot) is int and slot in (0, 1), "bad field")
    check(
        value is None
        or isinstance(value, str)
        and value in FIELDS[topic][slot]["options"],
        "wrong option",
    )
    old = state.get((topic, slot))
    if old == value:
        return "UNCHANGED", None
    op = "RETRACT" if value is None else "SET" if old is None else "REPLACE"
    return op, {
        "revision": revision,
        "object_key": "A",
        "topic": topic,
        "code": old if value is None else value,
        "retract": value is None,
    }


def render(topic, readback, *, authorized=False, current=False, pending=True):
    if authorized is not True or current is not True or pending is not False:
        return None
    inspect_state(topic, readback)
    bot = AGENT["Agent"]("hybrid")
    event = (topic, "A")
    if not readback:
        return bot.ask("unresolved_recap", event)
    codes = tuple(readback[key] for key in sorted(readback))
    patch = AGENT["M"]["Patch"](event, 0, write=codes)
    result = bot.remember(patch, "", "api_readback")
    check(
        result["mode"] == "ANSWER" and set(result["facts"]) == set(codes),
        "readback lost context",
    )
    return bot.recall(event, True)


def check_reply(gold, actual):
    return not (
        E["match"](gold, actual, KB)
        or ACTIONS(gold, actual)
        or V4["obligations"]["score"](gold, actual["reply"])
    )


def report():
    validate()
    totals = {t: Counter() for t in ("ALL", *FIELDS)}
    misses = []
    results = {}
    for dialog in LAB["dialogs"]():
        stats, plan = LAB["scenario"](dialog, "VN71", "verify_each")
        topic, slot, new = choice = owner_choice(dialog)
        state = plan[-1][1]
        revision = stats["confirmations"]
        op, payload = preview(
            state,
            choice,
            revision=revision,
            seen=revision,
            authorized=True,
            current=True,
            confirmed=True,
        )
        latest = dict(state)
        if payload:
            if payload["retract"]:
                check(latest.pop((topic, slot)) == payload["code"], "incorrect removal")
            else:
                latest[topic, slot] = payload["code"]
        check(
            latest.get((topic, 1 - slot)) == state.get((topic, 1 - slot)),
            "unrelated overwrite",
        )
        check(latest.get((topic, slot)) == new, "manual correction failed")
        out = render(topic, latest, authorized=True, current=True, pending=False)
        final = dialog[-1]
        ok = check_reply(final["gold"], out)
        key = final["pair"]
        results.setdefault(key, []).append(ok)
        before = stats["final_match"]
        for label in ("ALL", topic):
            tally = totals[label]
            tally["readbacks"] += 1
            tally[op] += 1
            tally["initial_state_matches"] += before
            tally["final_state_matches"] += int(
                set(latest.values()) == set(final["gold"]["facts"])
            )
            tally["final_reply_matches"] += int(ok)
            tally["lost"] += int(before and not ok)
            tally["recovered"] += int(not before and ok)
            tally["wrong_or_extra"] += int(
                bool(set(out["facts"]) - set(final["gold"]["facts"]))
            )
            tally["empty_state"] += int(not latest)
        if not ok:
            misses.append(
                {
                    "pair": key,
                    "side": final["side"],
                    "field": slot,
                    "operation": op,
                    "missing": sorted(set(final["gold"]["facts"]) - set(out["facts"])),
                    "mode": out["mode"],
                }
            )
    check(
        len(results) == 240 and all(len(row) == 2 for row in results.values()),
        "pair coverage",
    )
    return {
        "scope": "POST_HOC_OWNER_SELECTED_SINGLE_FIELD",
        "nlp_score": False,
        "published": False,
        "both_final_replies": sum(map(all, results.values())),
        "results": totals,
        "remaining": misses,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report_data = report()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(report_data, indent=2, sort_keys=True) + "\n")
    check(M["load"](TARGET) == report_data, "manual check drift")
    print(report_data["results"])
