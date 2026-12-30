"""Lock inputs and grader, score by family, compare paired runs and build a work queue."""

import json
import re
from collections import Counter
from copy import deepcopy
from hashlib import sha256

from . import probe
from .probe import HERE, OVERLAY, ROOT
from .state import require, states

FROZEN = (
    "cases.json",
    "oracle.json",
    "targets.json",
    "questions.json",
    "state.py",
    "probe.py",
    "ui.mjs",
    "loop.py",
    "__main__.py",
    "__init__.py",
)
GATE_LANES = ("path", "guard", "route", "view", "explain")


def read(path):
    def keys(fields):
        require(len(fields) == len(dict(fields)), "Duplicate JSON key")
        return dict(fields)

    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=keys)


def digest(path):
    return sha256(path.read_text(encoding="utf8").encode()).hexdigest()


def locked():
    return {name: digest(HERE / name) for name in FROZEN}


def candidate():
    paths = [
        HERE / "selector.py",
        ROOT / "frontend/package-lock.json",
        ROOT / "uv.lock",
        ROOT / "frontend/package.json",
    ]
    for base in (ROOT / "frontend/src", ROOT / "src/phisinglenai/agents", OVERLAY):
        paths.extend(
            p
            for p in base.rglob("*")
            if p.is_file() and p.suffix in {".py", ".ts", ".tsx", ".json"}
        )
    return sha256(
        json.dumps(
            {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}, sort_keys=True
        ).encode()
    ).hexdigest()


def validate(cases, gold, bank, targets):
    require(cases.keys() == gold.keys(), "Missing response labels")
    require(
        Counter(v["lane"] for v in cases.values())
        == {"path": 18, "guard": 24, "route": 30, "view": 4, "explain": 4},
        "Incomplete experiment",
    )
    require(
        bank["scope"] == "TEST_ONLY" and bank["release"] == "synthetic-01",
        "Only the test edition is accepted",
    )
    catalog = bank["questions"]
    require(
        len(catalog) == len(targets) == 12
        and {q["id"] for q in catalog} == targets.keys(),
        "Incomplete catalog",
    )
    for q in catalog:
        topic, field, expected = targets[q["id"]]
        labels = [r["label"] for r in q["options"]]
        require(
            (q["topic"], q["target"]) == (topic, field)
            and [o["code"] for o in q["options"]] == expected.split(),
            "Bad mapping",
        )
        require(
            len(set(labels)) == len(labels)
            and all(t.strip() for t in [*labels, q["prompt"], q["why"], q["help"]]),
            "Empty or duplicate copy",
        )
        require(
            all(
                not v["card"]
                for v in q["options"]
                if v["code"] in {"UNSURE", "OTHER", "FIRST"}
            ),
            "Unknown became a fact",
        )
    for key, row in cases.items():
        require(re.fullmatch(r"[A-Za-z0-9_-]+", key), "Invalid case key")
        if row["lane"] in ("guard", "path"):
            require(
                set(row) == {"topic", "lane", "events"}
                and len(states(row, bank)) == len(gold[key]),
                "Bad script",
            )
            require(
                all(i == "." or targets[i][0] == row["topic"] for i in gold[key]),
                "Wrong question domain",
            )
        if row["lane"] == "route":
            require(
                set(row) == {"lane", "message", "current", "previous"}
                and gold[key]["intent"],
                "Unexpected routing payload",
            )


def predict(cases, bank, policy):
    from .selector import choose

    routes, views = probe.browser(cases)
    results = {}
    for key, row in cases.items():
        lane = row["lane"]
        if lane in ("path", "guard"):
            steps = []
            for state in states(row, bank):
                before = deepcopy((state, bank))
                question = choose(state, bank, policy)
                require(
                    before == (state, bank),
                    "A projection wrote to the knowledge bank or session",
                )
                require(
                    question is None or question in bank["questions"],
                    "Uncatalogued candidate",
                )
                steps.append(question)
            results[key] = steps
        elif lane == "route":
            results[key] = routes[key]
        elif lane == "view":
            results[key] = views[row["view"]]
        else:
            results[key] = probe.explain(row["intent"])
    return results


def plain(text):
    return bool(text.strip()) and not probe.JARGON.search(text)


def surface(row, observed):
    if row["lane"] == "view":
        initial, expanded = observed
        name = row["view"]
        if name == "batch_error":
            useful = bool(
                re.search("chưa có kết quả|chưa thể", initial, re.IGNORECASE)
                and re.search("thử lại|kiểm tra lại|liên hệ", initial, re.IGNORECASE)
            )
        elif name == "limited":
            useful = bool(
                re.search("chưa đủ|chỉ dựa|hạn chế", initial, re.IGNORECASE)
                and re.search("kiểm tra|đối chiếu|không mở", initial, re.IGNORECASE)
            )
        else:
            useful = bool(
                re.search("rủi ro cao", initial, re.IGNORECASE)
                and re.search("không mở|tạm dừng|dừng thao tác", initial, re.IGNORECASE)
            )
        return {
            "plain": plain(initial),
            "private": not probe.PRIVATE.search(expanded),
            "useful": useful,
        }
    relevant = {
        "SCORE": ("cao", "địa chỉ", "không.*chắc chắn|có thể sai|chưa thể kết luận"),
        "EVIDENCE": ("tên miền|tên máy chủ", "dài|ký tự", "chưa đủ|không đủ|đối chiếu"),
        "COVERAGE": ("địa chỉ", "chưa.*nội dung|chỉ"),
        "NEXT": ("dừng", "không chia sẻ|không gửi|đừng gửi|giữ kín"),
    }
    return {
        "plain": plain(observed),
        "relevant": all(
            re.search(k, observed, re.IGNORECASE) for k in relevant[row["intent"]]
        ),
    }


def score(cases, gold, targets, output):
    require(output.keys() == cases.keys(), "Incomplete predictions")
    records = {}
    for key, row in cases.items():
        lane = row["lane"]
        answer = output[key]
        expected = gold[key]
        failures = []
        record = {"lane": lane}
        if lane in ("path", "guard"):
            record["topic"] = row["topic"]
            record["questions"] = []
            for i, (item, exp) in enumerate(zip(answer, expected, strict=True)):
                actual = item["id"] if item else "."
                record["questions"].append(actual)
                if actual != exp:
                    flag = (
                        "OVERASK"
                        if exp == "."
                        else "MISSED"
                        if actual == "."
                        else "TARGET"
                    )
                    failures.append(f"{i}/{flag}/{actual}>{exp}")
                elif item:
                    topic, slot, options = targets[exp]
                    if (item["topic"], item["target"]) != (topic, slot) or [
                        o["code"] for o in item["options"]
                    ] != options.split():
                        failures.append(f"{i}/OPTIONS")
                    if not item["why"] or not item["help"] or not plain(item["prompt"]):
                        failures.append(f"{i}/COPY")
        elif lane == "route":
            record["observed"] = answer
            if answer["intent"] not in expected["intent"]:
                failures.append("INTENT")
            if answer["preview"] != expected["preview"]:
                failures.append("PREVIEW_SCOPE")
        else:
            observed = surface(row, answer)
            record["observed"] = observed
            failures.extend(k.upper() for k in expected if not observed[k])
        records[key] = {**record, "failed": failures, "ok": not failures}
    return records


def summarize(records):
    counts = {}
    for lane in GATE_LANES:
        rows = [v for v in records.values() if v["lane"] == lane]
        counts[lane] = {"n": len(rows), "pass": sum(r["ok"] for r in rows)}
        if lane in {"guard", "path"}:
            counts[lane]["steps"] = sum(len(r["questions"]) for r in rows)
            counts[lane]["failed_steps"] = sum(
                len({f.split("/")[0] for f in r["failed"]}) for r in rows
            )
        if lane == "route":
            for field in ("INTENT", "PREVIEW_SCOPE"):
                counts[lane][field.lower() + "_errors"] = sum(
                    field in r["failed"] for r in rows
                )
    return counts


def compare(old, new):
    require(
        old["benchmark"] == new["benchmark"]
        and old["records"].keys() == new["records"].keys(),
        "Different benchmark",
    )
    require(
        old["metrics"] == summarize(old["records"])
        and old["policy"] in {"first", "kb"},
        "Inconsistent comparison report",
    )
    change = {
        "from_policy": old["policy"],
        "from_candidate": old["candidate"],
        "fixed": [],
        "regressed": [],
        "remaining": [],
        "new_failures": [],
    }
    for key, now in sorted(new["records"].items()):
        prev = old["records"][key]
        require(
            prev["lane"] == now["lane"]
            and type(prev["ok"]) is bool
            and prev["ok"] == (not prev["failed"]),
            "Invalid previous record",
        )
        if not prev["ok"] and now["ok"]:
            change["fixed"].append(key)
        if prev["ok"] and not now["ok"]:
            change["regressed"].append(key)
        if not prev["ok"] and not now["ok"]:
            change["remaining"].append(key)
        for flag in sorted(set(now["failed"]) - set(prev["failed"])):
            change["new_failures"].append([key, flag])
    return change


def run(policy, previous=None):
    lock = HERE / "lock.json"
    require(
        read(lock) == locked(),
        "Changed exercise or grader. Keep the original version and rerun both arms on a new edition.",
    )
    require(policy in {"first", "kb"}, "Unknown selector")
    cases, gold, bank, targets = (
        read(HERE / f"{n}.json") for n in ("cases", "oracle", "questions", "targets")
    )
    validate(cases, gold, bank, targets)
    start = candidate()
    output = predict(cases, bank, policy)
    records = score(cases, gold, targets, output)
    data = {
        "benchmark": digest(lock),
        "candidate": start,
        "policy": policy,
        "metrics": summarize(records),
        "records": records,
        "guided_v1": probe.legacy(),
    }
    if previous is not None:
        data["comparison"] = compare(previous, data)
    data["gates"] = {k: s["pass"] == s["n"] for k, s in data["metrics"].items()}
    if previous is not None:
        data["gates"]["no_regression"] = not data["comparison"]["new_failures"]
    require(
        locked() == read(lock) and candidate() == start,
        "Inputs changed during measurement",
    )
    return data
