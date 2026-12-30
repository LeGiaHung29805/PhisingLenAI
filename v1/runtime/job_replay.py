"""Measure a V1 edit after two manual confirmations, with the archived 8.2 pairs.

Both arms get the same two old facts and only the changed sentence. The
target, branch, style and retained fact are never sent to the reader. The
expected state is used by the scorer after prediction. No provider or embedding.
"""

import json
from collections import Counter, defaultdict

import stack
from job_eval import baseline
from rag_replay import DATA, DIR, source

from phisinglenai.agents import guided, local_input

BASE = "e60e5109eb3e"
PIN = "48f5eaf3f05abfab2ee7a8452d4cfd9cfe1b02d479bb4d9f34a9522158f52aae"


def record(topic, code):
    slot = next(i for i, opts in enumerate(guided.SLOTS[topic]) if code in opts)
    return {
        "topic": topic,
        "code": code,
        "slot": slot,
        "object_key": "A",
        "id": f"context-{topic}-{code}",
        "source_hash": guided.SOURCE,
        "independent": True,
        "guide": guided.guide(topic, code),
    }


def evaluate(missed=None):
    rows = json.loads(
        source(DIR + "input.json", "f13e854d799af2ecd8d79f2c66d8a19c648042b9707a00ee4fdf862944db51c8")
    )
    labels = json.loads(
        source(DIR + "labels.json", "a868aceb70f7afa68f696fc106164d6b9e3012b2ad8f816f1f141431b3ac11c9")
    )
    pairs = defaultdict(list)
    for sample in rows:
        pairs[labels[sample["id"]]["family"]].append(sample)
    if len(pairs) != 240 or len(rows) != 480 or {r["id"] for r in rows} != labels.keys():
        raise ValueError("Wrong archive")
    old = baseline(PIN, BASE)
    scores = {k: defaultdict(Counter) for k in ["previous", "current"]}
    for pair in pairs.values():
        left, right = pair
        a, b = left["turns"], right["turns"]
        if len(a) != len(b) or [
            i - len(a) for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y
        ] != [-2]:
            raise ValueError("Unpaired edit")
        inputs = []
        for sample in pair:
            y = labels[sample["id"]]
            topic = y["topic"]
            state = sorted((record(topic, c) for c in (y["old"], y["keep"])), key=lambda r: r["slot"])
            inputs.append(state)
        if inputs[0] != inputs[1] or [r["slot"] for r in state] != [0, 1]:
            raise ValueError("Different initial states")
        plan = guided.select(state)
        assert plan and not plan["options"]
        for sample in pair:
            sentence = sample["turns"][-2]
            before = old(sentence, topic, state, plan["question"])
            current = local_input.interpret(sentence, topic, state, plan["question"])["changes"]
            y = labels[sample["id"]]
            if missed is not None and before is None:
                missed.append(
                    {
                        "topic": topic,
                        "initial": [r["code"] for r in state],
                        "line": sentence,
                        "branch": y["branch"],
                        "expected": y["facts"],
                    }
                )
            for name, edits in [("previous", [before] if before else []), ("current", current)]:
                tally = scores[name][topic]
                tally["n"] += 1
                if not edits:
                    tally["no_proposal"] += 1
                    continue
                after = list(state)
                if len(edits) == 1:
                    change = edits[0]
                    new = record(change["topic"], change["code"])
                    slot = new["slot"]
                    if change["retract"]:
                        new = {**new, "code": None}
                    if change["previous"] == state[slot]["code"] and change["topic"] == topic:
                        after[slot] = new
                if {r["code"] for r in after if r["code"]} != set(y["facts"]):
                    tally["wrong"] += 1
                    continue
                tally["correct"] += 1
                tally[y["branch"] + "_correct"] += 1
                decision = guided.select(after)
                if decision and not decision["options"] and set(decision["confirmed"]) == set(y["facts"]):
                    tally["no_repeat_on_accept"] += 1
    return {
        "archive": DATA,
        "previous": BASE,
        "groups": len(pairs),
        "turn": "single edit after two confirmed facts",
        "scores": {
            key: dict(values, total=sum(values.values(), Counter())) for key, values in scores.items()
        },
    }


if __name__ == "__main__":
    result = evaluate()
    stack.write("job-replay.json", result)
    print(result)
