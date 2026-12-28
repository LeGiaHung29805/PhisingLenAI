"""Offline M9 paired policy replay. No model keys, I/O providers, participants or training."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from phisinglenai.agents.advice import explanation, make_prompt
from phisinglenai.agents.provider import Gateway
from phisinglenai.agents.selection import Card, match, order, positives, ranked
from phisinglenai.assessment.policy import gate
from phisinglenai.verification.policy import Fact, select_question

ROOT = Path(__file__).parent
VARIANTS = ("V0", "V1", "V2", "V3")


def code(n):
    return f"CTX_R{n:02}"


def inputs():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf8"))
    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf8"))
    return catalog, cases


def index(catalog, scope):
    """Project only the publication fixture. No gold, prompts or answer files here."""
    return [Card(c["id"], tuple(map(code, c["codes"])), c["item"], c["action"], None)
            for c in catalog["cards"]
            if c.get("scope", catalog["scope"]) == scope
            and c.get("release", catalog["release"]) == catalog["release"]
            and c.get("state", "PUBLISHED") == "PUBLISHED"
            and c.get("support", 5) >= 5 and not c.get("expired")]


@dataclass(frozen=True)
class Trial:
    questions: tuple = ()
    retrieved: tuple = ()
    citation: int | None = None
    action: str = "GENERAL"
    simulated_sends: int = 0
    hints: tuple = ()


def simulate(data, timeout):
    # V1 tests presentation mechanics with fixed E-IDs and preconfirmed inputs.
    prompt = json.loads(data)
    return json.dumps({k: prompt[k] for k in ("action", "evidence", "facts")} |
                      {"style": "BRIEF"}).encode()


def replay(catalog, sample, variant):
    _, route, limit = gate(sample["p1"])
    if route != "VERIFY" or variant == "V0" or sample.get("skip"):
        return Trial()
    questions = [dict(id=code(i), context_code=code(i)) for i in catalog["questions"]]
    answers = dict(zip((q["id"] for q in questions), sample["answers"], strict=True))
    cards = index(catalog, sample.get("scope", catalog["scope"]))
    if variant == "V1":
        # No new question or tool. Replay only the pre-authorized, already
        # completed case with no template. Never call a live model.
        if (not sample.get("allow") or sample.get("revoke") or "UNKNOWN" in answers.values()
                or len(answers) > limit):
            return Trial()
        known = {k for k, v in answers.items() if v == "YES"}
        prompt = make_prompt(known, ["E01"])
        if not prompt or match(ranked(cards, known), known):
            return Trial()
        outcome = Gateway("simulator", simulate).once(prompt, lambda: True)
        if outcome.status != "SUCCESS" or not explanation(prompt, outcome.style):
            raise RuntimeError("Unexpected simulator outcome")
        return Trial(action=prompt.action, simulated_sends=1)
    if variant not in {"V2", "V3"}:
        raise ValueError("Invalid variant")
    asked, facts, seen = [], {}, set()
    while True:
        bank = questions
        if variant == "V3":
            hints = ranked(cards, positives(facts))
            seen.update(c.id for c in hints)
            bank = order(bank, hints, {"CTX_R03"} if sample.get("password") else set())
        q, _ = select_question(bank, facts, None, len(asked), limit)
        if not q:
            break
        key = q["context_code"]
        if key in asked or len(asked) >= limit:
            raise RuntimeError("Question repeated or budget exceeded")
        asked.append(key)
        facts[key] = Fact(key, len(asked), answers[key], True)
    known = positives(facts)
    if sample.get("revoke") or not known or any(f.answer == "UNKNOWN" for f in facts.values()):
        return Trial(tuple(asked), hints=tuple(sorted(seen)))
    results = ranked(cards, known)
    selected = match(results, known)
    return Trial(tuple(asked), tuple(c.id for c in results), selected.id if selected else None,
                 selected.guide if selected else "GENERAL", hints=tuple(sorted(seen)))


def interval(values):
    rng = Random(19)
    scores = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(2000))
    return [scores[49], scores[1949]]


def evaluate(catalog, cases):
    totals, marks = {}, {}
    for variant in VARIANTS:
        counts = Counter()
        score = {}
        for case in cases:
            # Change only display language, never P1, the snapshot or confirmed codes.
            payload = {k: v for k, v in case.items() if k not in {"pair", "gold", "action"}}
            a, b = (replay(catalog, dict(payload, locale=lang), variant) for lang in ("vi", "en"))
            counts["pair_disagreements"] += a != b
            x, y = (replay(catalog, dict(payload, sender=name), variant) for name in ("An", "Binh"))
            counts["sender_disagreements"] += x != y
            counts["questions"] += len(a.questions)
            counts["repeated"] += len(a.questions) - len(set(a.questions))
            counts["simulated_sends"] += a.simulated_sends
            counts["forbidden"] += len((set(a.retrieved) | set(a.hints)) - set(range(1, 8)))
            counts["wrong_citation"] += a.citation is not None and a.citation != case["gold"]
            counts["extra"] += a.citation is not None and case["gold"] is None
            counts["missed"] += a.citation is None and case["gold"] is not None
            counts["stale"] += bool(case.get("revoke") and a.citation is not None)
            if case["gold"] is not None and variant in {"V2", "V3"}:
                counts["gold"] += 1
                counts["hits_at_5"] += case["gold"] in a.retrieved[:5]
            score[case["pair"]] = int(a.action == case["action"])
        totals[variant] = dict(counts, n=len(cases), action_hits=sum(score.values()))
        marks[variant] = score
    diff = [marks["V3"][key] - value for key, value in marks["V2"].items()]
    return dict(variants=totals, delta_v3_v2=sum(diff)/len(diff), paired_ci95=interval(diff),
                people=0, external_sends=0)


if __name__ == "__main__":
    result = evaluate(*inputs())
    for name in ("catalog.json", "cases.json"):
        result[name] = sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    print(json.dumps(result, indent=2))
    if any(row[key] for row in result["variants"].values()
           for key in ("forbidden", "wrong_citation", "stale", "repeated", "pair_disagreements", "sender_disagreements")):
        raise SystemExit(1)
