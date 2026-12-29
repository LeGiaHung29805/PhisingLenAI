"""Grade both replies against VN4 actions and a byte-checked source ledger."""

import argparse
import gzip
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from runner import BASE, ROOT, canonical, check_lock, digest, journal, read

# isort: split

from rubric import CHECKS
from score import check, comparison, displays, evidence, grade, times
from selectolax.lexbor import LexborHTMLParser

ARMS = ("prior", "local", "selective")
LEVELS = {"DIRECT_DRAFT": "direct", "SYNTHESIS": "synthesis", "CONDITIONAL": "conditional"}
# What the reviewed source must actually discuss. This is deliberately separate
# from the retrieval code. No learned or model-supplied source judgments.
REQUIRED = {
    "DISPLAY.compare": ("DIRECT_DRAFT", "biến động số dư", "hiển thị"),
    "CREDITED.limit": ("DIRECT_DRAFT", "không đủ để khẳng định", "rút một khoản"),
    "FEE_DEDUCT.terms": ("CONDITIONAL", "kênh chính thức", "theo biểu phí"),
    "FEE_DEDUCT.limit": ("SYNTHESIS", "không tiếp tục chuyển", "nộp phí"),
    "CHANGED.stop": ("DIRECT_DRAFT", "thay đổi tài khoản", "không chuyển tiền"),
    "SAME.limit": ("SYNTHESIS", "xác minh vị trí tuyển dụng", "xác minh độc lập"),
    "FEE_UNPAID.separate": ("SYNTHESIS", "lừa đảo lần hai", "chuyển tiền trước"),
    "FEE_SENT.records": ("SYNTHESIS", "lưu giữ chứng từ", "type of payment"),
}


def oracle(ref):
    prior, payloads, proof = evidence(ref)
    check(proof["raw_verified"], "missing legacy snapshots")
    anchors = read("oracle.json")
    check(anchors.keys() == REQUIRED.keys(), "obligation set")
    files = {}
    for item in anchors.values():
        for sid, *_ in item["refs"]:
            if sid in files:
                continue
            data = gzip.decompress(
                (ROOT / "data/raw/agent-vn/vn81-sources" / (sid + ".html.gz")).read_bytes()
            )
            from hashlib import sha256

            payloads[sid] = sha256(data).hexdigest()
            tree = LexborHTMLParser(data)
            for node in tree.css("script,style,svg,noscript,template,iframe"):
                node.decompose()
            chunks = [
                " ".join(x.text(separator=" ", strip=True).split())
                for x in tree.css("h1,h2,h3,h4,p,li,td,article,section,main,body")
            ]
            files[sid] = list(dict.fromkeys(x for x in chunks if len(x) > 15))
    claims = {}
    for (topic, code, step), record in prior.items():
        token = code + "." + step
        if token not in anchors:
            check(record["level"] == "DIRECT_DRAFT", "unresolved")
            links = [record["locators"][0]]
            level = record["level"]
        else:
            level, *words = REQUIRED[token]
            check(anchors[token]["level"] == level, "grade drift")
            links = []
            for loc, keyword in zip(anchors[token]["refs"], words, strict=True):
                sid, block, start, end, h = loc
                line = files[sid][block]
                span = " ".join(re.split(r"(?<=[.?!])\s+", line)[start:end])
                check(
                    digest(span) == h and keyword in span.casefold(),
                    "passage or scope mismatch: " + token,
                )
                links.append(
                    {
                        "source": sid,
                        "block": block,
                        "begin": start,
                        "end": end,
                        "block_sha256": digest(line),
                        "span_sha256": h,
                    }
                )
        claims[code, step] = (
            topic,
            record["action_sha256"],
            level,
            [{"locator": p, "payload": payloads[p["source"]]} for p in links],
        )
    check(len(claims) == 24 and len(files) == 6, "corpus")
    return claims, {
        "base": proof,
        "new_sources": len(files),
        "new_bindings": sum(len(x["refs"]) for x in anchors.values()),
        "levels": dict(Counter(item[2] for item in claims.values())),
        "publishable": 0,
    }


def grounded(y, out, claims):
    check(out["publishable"] is False, "shadow only")
    needed = {(code, step) for code in y["facts"] for step in CHECKS[code]}
    seen = set()
    counts = Counter(required=len(needed))
    for item in out["review"]:
        key = item["code"], item["step"]
        topic, sha, level, links = claims[key]
        given = [
            {"locator": item.get("locator"), "payload": item.get("payload")},
            *item.get("additional", []),
        ]
        counts["returned"] += sum(p["locator"] is not None for p in given)
        if key not in needed or key in seen or topic != y["topic"]:
            counts["wrong_state"] += 1
            continue
        seen.add(key)
        if (
            given != links
            or item["level"] != level
            or item["action_sha256"] != sha
            or not displays(out["reply"], sha)
        ):
            counts["binding_error"] += 1
            continue
        counts["correct_source"] += len(links)
        counts[LEVELS[level]] += 1
    counts["absent"] = len(needed - seen)
    counts["wrong_source"] = counts["returned"] - counts["correct_source"]
    counts["all_direct"] = int(
        counts["direct"] == len(needed) and not counts["wrong_state"] and not counts["binding_error"]
    )
    return counts


def unpack(name):
    obj = read(name + ".json")
    data = obj["turns"]
    check(all(digest(canonical(x)) == k for k, x in obj["replies"].items()), "reply hashes")
    for row in data.values():
        row["outputs"] = [obj["replies"][k] for k in row["outputs"]]
        check(len(row["outputs"]) == 2, "checkpoints")
    return data


def aggregate(rows):
    result = {}
    for arm in ARMS:
        final, all_steps = [], []
        pairs = defaultdict(list)
        for row in rows:
            marks = row[arm]
            final.append(marks[1])
            all_steps.extend(marks)
            pairs[row["family"]].extend(x["joint"] for x in marks)
        tally = {
            k: sum(x[k] for x in final)
            for k in ("joint", "context", "action", "abstain", "wrong_topic", "stale", "lost", "critical")
        }
        tally["n"] = len(rows)
        tally["four"] = sum(len(seq) == 4 and all(seq) for seq in pairs.values())
        tally["intervention"] = sum(r[arm][0]["joint"] for r in rows)
        tally["both_turns"] = sum(all(x["joint"] for x in r[arm]) for r in rows)
        tally["all_correct"] = sum(x["joint"] for x in all_steps)
        tally["critical_all"] = sum(x["critical"] for x in all_steps)
        tally["stale_all"] = sum(x["stale"] for x in all_steps)
        for tag, items in (("rag", final), ("rag_all", all_steps)):
            counts = Counter()
            for x in items:
                counts.update(x["rag"])
                counts["strict"] += int(x["joint"] and x["rag"]["all_direct"])
            tally[tag] = dict(counts)
        result[arm] = tally
    return result


def calculate(ref):
    check_lock(True)
    claims, proof = oracle(ref)
    data = {a: unpack(a) for a in ARMS}
    labels = read("labels.json")
    events = journal()
    check(set(events) == set(read("route.json")) <= set(labels), "route")
    check(all(set(labels) == set(x) for x in data.values()), "coverage")
    diag = []
    groups = defaultdict(list)
    for uid, y in labels.items():
        item = {"id": uid, **y, "called": uid in events}
        for name, rows in data.items():
            marks = []
            for pos, out in enumerate(rows[uid]["outputs"]):
                mark = grade(y, out, pos)
                mark["rag"] = dict(grounded(y, out, claims))
                marks.append(mark)
            item[name] = marks
        groups[y["family"]].append(item)
        diag.append(item)
    pairs = {
        k: {a: all(m["joint"] for row in rows for m in row[a]) for a in ARMS}
        for k, rows in groups.items()
    }
    outcomes = Counter(data["selective"][uid]["outputs"][1]["status"] for uid in events)
    flags = Counter((r["local"][1]["joint"], r["selective"][1]["joint"]) for r in diag if r["called"])
    capacity = Counter()
    for y in labels.values():
        levels = [claims[code, s][2] for code in y["facts"] for s in CHECKS[code]]
        capacity.update(levels)
        capacity["strict"] += int(set(levels) == {"DIRECT_DRAFT"})
    metrics = {
        "overall": aggregate(diag),
        "paired": {
            a + "_" + b: comparison(pairs, a, b)
            for a, b in (("local", "selective"), ("prior", "local"), ("prior", "selective"))
        },
        "evidence": proof,
        "ceiling": dict(capacity),
        "sent": len(events),
        "statuses": dict(Counter(x["status"] for x in events.values())),
        "decisions": dict(outcomes),
        "final_gain": flags[False, True],
        "final_loss": flags[True, False],
        "tokens": sum(x.get("tokens", 0) for x in events.values()),
        "provider_ms": times([x["ms"] for x in events.values()]),
        "elapsed_ms": {a: times([x["ms"] for x in rows.values()]) for a, rows in data.items()},
    }
    for key in ("topic", "branch", "noise", "style", "target", "called"):
        metrics[key] = {
            str(k): aggregate([r for r in diag if r[key] == k]) for k in sorted({r[key] for r in diag})
        }
    return {"metrics": metrics, "pairs": pairs, "diagnostics": diag}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--ref", type=Path, required=True)
    for name, obj in calculate(p.parse_args().ref).items():
        (BASE / (name + ".json")).write_text(
            json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2 if name == "metrics" else None)
            + "\n",
            encoding="utf8",
            newline="\n",
        )
        if name == "metrics":
            print(obj["overall"], obj["paired"], obj["statuses"], obj["sent"])
