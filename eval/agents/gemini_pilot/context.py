"""Post-hoc replay. VN4 sees only one synthetic user utterance per fresh session."""
from collections import Counter
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
VN4 = HERE.parent / "vn_scope4"
BENCH = runpy.run_path(str(VN4 / "compare.py"))
REPORT = runpy.run_path(str(HERE / "report.py"))
DATA = REPORT["RUN"]["data"]
TOPICS = BENCH["obligations"]["TOPICS"]
DOMAIN = {code: topic for topic, slots in TOPICS.items() for slot in slots for code in slot}


def replay(questions):
    payload = "".join("null\n" + json.dumps(text) + "\n" for text in questions)
    result = subprocess.run([sys.executable, "-I", "-B", str(VN4 / "agent.py")],
                            input=payload, text=True, encoding="utf8", timeout=60,
                            stdout=subprocess.PIPE, check=True)
    return [json.loads(line) for line in result.stdout.splitlines()]


def compatible(answer, hits):
    """Reject absent, contradictory or multi-fact context. Never infer a fact from a vector."""
    if answer["mode"] != "ANSWER" or len(answer["facts"]) != 1:
        return None
    fact = answer["facts"][0]
    if fact not in DOMAIN or DOMAIN[fact] != answer["topic"] or fact not in hits:
        return None
    return fact


def analyze():
    BENCH["verify"]("freeze.json")
    evidence = REPORT["read"](HERE / "evidence.json")
    if REPORT["analyze"](evidence) != REPORT["read"](HERE / "results.json"):
        raise ValueError("reference drift")
    queries = [q for row in DATA["ROWS"] for q in row[2:]] + list(DATA["NEGATIVES"])
    answers = replay(queries)
    gold = [r[0] for r in DATA["ROWS"] for _ in r[2:]] + [None]*len(DATA["NEGATIVES"])
    modes = Counter()
    cases = []
    for answer, rank, expected in zip(answers, evidence["ranks"], gold, strict=True):
        modes[answer["mode"]] += 1
        local = compatible(answer, DOMAIN)
        supported = compatible(answer, rank["threshold"])
        action_ok = None
        if expected:
            target = dict(topic=DOMAIN[expected], mode="ANSWER", facts=[expected])
            action_ok = local == expected and not BENCH["obligations"]["score"](target, answer["reply"])
        cases.append(dict(index=rank["index"], expected=expected, mode=answer["mode"],
                          topic=answer["topic"], facts=answer["facts"], in_scope_local=local,
                          in_top5=supported, agrees_top1=compatible(answer, rank["threshold"][:1]),
                          local_context_and_action_ok=action_ok))
    positives = [r for r in cases if r["expected"]]
    negatives = [r for r in cases if not r["expected"]]

    def stats(method):
        return dict(correct=sum(r[method] == r["expected"] for r in positives),
                    wrong=sum(bool(r[method]) and r[method] != r["expected"] for r in positives),
                    withheld=sum(not r[method] for r in positives),
                    context_and_action_ok=sum(bool(r[method]) and r["local_context_and_action_ok"]
                                              for r in positives),
                    outside_hits=sum(bool(r[method]) for r in negatives))

    return dict(status="EXPLORATORY_ONLY", positive=len(positives), negative=len(negatives),
                modes=dict(modes), any_answer_on_negative=sum(r["mode"] == "ANSWER" for r in negatives),
                local=stats("in_scope_local"), intersection=stats("in_top5"),
                agreement=stats("agrees_top1"), cases=cases)


if __name__ == "__main__":
    output = analyze()
    if output != REPORT["read"](HERE / "context.json"):
        raise SystemExit("Replay drift")
    print("PASS: isolated VN-SCOPE-4 context replay, 36 fresh sessions.")
