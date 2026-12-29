"""Offline cross-check of the frozen comparison and a retrospective routing experiment."""

from collections import Counter, defaultdict
import json
import math
from run import BASE, FIELDS, digest, read, validate


def audit():
    assert all(digest(f) == h for f, h in read("lock.json").items())
    rows = read("input.json")
    expected = read("labels.json")
    base = read("local.json")
    log = [json.loads(line) for line in (BASE / "calls.jsonl").read_text(encoding="utf8").splitlines()]
    stats = read("metrics.json")
    calls = {c["id"]: c for c in log}
    ids = {r["id"] for r in rows}
    assert set(base) == set(expected) == set(calls) == ids
    assert len(rows) == len(ids) == len(calls) == len(log) == stats["attempts"] == 480
    assert sum(c.get("tokens") or 0 for c in log) == stats["tokens"]
    assert Counter(c["status"] for c in log) == stats["statuses"]
    groups = defaultdict(dict)
    by_arm = defaultdict(Counter)
    pairs = defaultdict(lambda: defaultdict(list))
    failed = Counter()
    local_valid = 0
    for r in rows:
        rid = r["id"]
        truth = expected[rid]
        topic = truth["topic"]
        branch = truth["branch"]
        group = truth["family"]
        groups[group][branch] = r
        old = truth["old"]
        keep = truth["keep"]
        options = FIELDS[topic]
        assert options.index(old) // 2 != options.index(keep) // 2
        assert sorted(truth["facts"]) == sorted(
            [keep] + ([options[options.index(old) ^ 1]] if branch == "edit" else [])
        )
        rec = calls[rid]
        assert rec["ms"] > 0 and rec["status"] in {"OK", "INVALID"}
        assert set(rec) <= {"id", "ms", "status", "result", "tokens"}
        live = rec.get("result")
        if rec["status"] == "OK":
            assert validate(live) == live
        else:
            assert live is None
            failed[topic] += 1
        local = base[rid]
        route = local["mode"] != "ANSWER" or not local["facts"]
        for arm, pred, send in (
            ("offline", local, False),
            ("lite", live, True),
            ("fallback", live or local, True),
            ("route", live if route and live else local, route),
        ):
            facts = set(pred["facts"]) if pred else set()
            hit = bool(
                pred
                and pred.get("mode", "ANSWER") == "ANSWER"
                and pred["topic"] == topic
                and facts == set(truth["facts"])
            )
            if live and arm == "offline":
                local_valid += int(hit)
            by_arm[arm].update(
                hit=int(hit),
                stale=int(old in facts),
                calls=int(send),
                tokens=(rec.get("tokens") or 0) if send else 0,
                invalid=int(send and not live),
                **{branch: int(hit)},
            )
            pairs[arm][group].append(hit)
    assert len(groups) == 240 and Counter(g.split("-")[0] for g in groups) == {t: 80 for t in FIELDS}
    for forks in groups.values():
        a, b = forks["edit"], forks["withdraw"]
        assert a["turns"][:-2] == b["turns"][:-2] and a["turns"][-1] == b["turns"][-1]
        assert a["turns"][-2] != b["turns"][-2]
        assert all(
            expected[a["id"]][k] == expected[b["id"]][k]
            for k in ("old", "keep", "topic", "style", "noise")
        )
    for name, summary in by_arm.items():
        summary["both"] = sum(all(x) for x in pairs[name].values())
        if name != "route":
            for key in ("hit", "both", "stale"):
                assert summary[key] == stats["all"][name][key]
    duration = sorted(c["ms"] for c in log)
    return dict(
        arms=dict(by_arm),
        local_on_valid=local_valid,
        invalid_by_topic=failed,
        turns=sum(len(r["turns"]) for r in rows),
        http_ms_all={f"p{p}": duration[math.ceil(len(log) * p / 100) - 1] for p in (50, 95, 99)},
    )


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
