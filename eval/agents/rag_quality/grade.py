"""Labels are read after inference. All denominators include abstentions as specified."""

import math
from collections import Counter, defaultdict

from .search import TOPICS, allowed, read_table

QRELS_PIN = "28d9a70979d93c37b8489bd5093770f00e6b2a04fa12a29daddc7c5a5f793eea"
CHALLENGE_QRELS = "6821e1b77c0c842e43d465988487ff39af1a594390cb037a4fb29e2ef58a86b9"
AUDIT_QRELS = "d7ff9697091284feeabe6e03cb18399b498f3f4d54f10481012c5b677080a485"
DATASETS = {
    "dev": ("qrels.tsv", QRELS_PIN, 72),
    "challenge": ("challenge-qrels.tsv", CHALLENGE_QRELS, 48),
    "audit": ("audit-qrels.tsv", AUDIT_QRELS, 36),
}


def labels(questions, docs, suite="dev"):
    filename, pin, count = DATASETS[suite]
    data = read_table(filename, pin, "id")
    if data.keys() != questions.keys() or len(data) != count:
        raise ValueError("Incomplete judgments")
    gold = {}
    for key, row in data.items():
        items = [] if row["relevant"] == "-" else row["relevant"].split(",")
        q = questions[key]
        if len(set(items)) != len(items) or any(
            p not in docs or not allowed(docs[p], q["topic"], q["product"]) for p in items
        ):
            raise ValueError("Invalid judgment")
        gold[key] = set(items)
    return gold


def ratio(n, d):
    return n / d if d else None


def score(questions, docs, predictions, gold):
    if not isinstance(predictions, dict) or predictions.keys() != questions.keys():
        raise ValueError("Missing or extra prediction")
    if gold.keys() != questions.keys():
        raise ValueError("Incomplete labels")
    for key, order in predictions.items():
        if (not isinstance(order, list) or len(order) > 5
                or any(not isinstance(p, str) or p not in docs for p in order)
                or len(order) != len(set(order))):
            raise ValueError(f"Invalid ranked list: {key}")

    def group(keys):
        pos = neg = returned = first = false_match = complete = hit = 0
        recall = rr = ndcg = 0.0
        leaked = []
        for key in keys:
            target, order, q = gold[key], predictions[key], questions[key]
            if any(not allowed(docs[p], q["topic"], q["product"]) for p in order):
                leaked.append(key)
            returned += bool(order)
            first += bool(order and order[0] in target)
            if not target:
                neg += 1
                false_match += bool(order)
                continue
            pos += 1
            ranks = [i for i, p in enumerate(order, 1) if p in target]
            hit += bool(ranks)
            complete += len(ranks) == len(target)
            recall += len(ranks) / len(target)
            rr += 1 / ranks[0] if ranks else 0.0
            ndcg += sum(1 / math.log2(i + 1) for i in ranks) / sum(
                1 / math.log2(i + 1) for i in range(1, min(len(target), 5) + 1)
            )
        return {
            "positive": pos, "negative": neg, "returned": returned,
            "recall@5": ratio(recall, pos), "hit@5": ratio(hit, pos),
            "all@5": ratio(complete, pos), "mrr@5": ratio(rr, pos),
            "ndcg@5": ratio(ndcg, pos), "p@1": ratio(first, returned),
            "correct_first": first, "wrong_on_negative": false_match,
            "false_match_rate": ratio(false_match, neg), "scope_violations": leaked,
        }

    total = group(questions.keys())
    gates = {k: total[k] is not None and total[k] >= minimum for k, minimum in (
        ("recall@5", .95), ("all@5", .90), ("p@1", .95), ("mrr@5", .85)
    )}
    gates["negative"] = total["negative"] > 0 and total["false_match_rate"] <= .01
    gates["scope"] = not total["scope_violations"]
    return {
        "all": total,
        "by_topic": {t: group([k for k, q in questions.items() if q["topic"] == t])
                     for t in TOPICS},
        "multiple": group([k for k in questions if len(gold[k]) > 1]),
        "gates": gates,
        "missed": {k: sorted(target.difference(predictions[k])) for k, target in gold.items()
                   if not target.issubset(predictions[k])},
        "wrong_first": [k for k, v in predictions.items() if v and v[0] not in gold[k]],
    }


def diagnose(report, anchors):
    """Where did the 480-case agent first diverge? This is not a retrieval metric."""
    result = {}
    for topic in (*TOPICS, "ALL"):
        counts = Counter()
        failures = defaultdict(Counter)
        blockers = defaultdict(Counter)
        for row in report["cases"]["archive"].values():
            if topic != "ALL" and row["topic"] != topic:
                continue
            mark = row["marks"][-1]
            rag = mark["rag"]
            required = {k: a for k, a in anchors.items() if k.split(".")[0] in row["expected"]}
            if not required or len(required) != rag["required"]:
                raise ValueError("Inconsistent EV04 ledger")
            indirect = sorted(k for k, a in required.items() if a["level"] != "DIRECT_DRAFT")
            # A case can need several indirect steps. Count the combination only once.
            if indirect:
                blockers[" + ".join(indirect)].update(cases=1, joint=int(mark["joint"]))
            missing = rag["required"] - rag["linked"]
            if not mark["joint"]:
                failures[mark["mode"]].update(
                    cases=1, missing=missing, invalid=rag["invalid"],
                    required=rag["required"], before_edit=int(row["stage_hint"] == "BEFORE_EDIT"),
                    followup=int("wrong_followup" in mark["action_errors"]),
                )
            counts.update(
                n=1, joint=int(mark["joint"]), required=rag["required"], linked=rag["linked"],
                direct=int(mark["joint"] and rag["direct"]),
                ceiling=int(not indirect),
                invalid=rag["invalid"],
            )
            counts["missing_" + row["stage_hint"]] += missing
        result[topic] = {
            **counts, "failed_by_mode": dict(failures), "indirect_groups": dict(blockers)
        }
    if result["ALL"]["n"] != 480:
        raise ValueError("Incomplete EV04")
    return result
