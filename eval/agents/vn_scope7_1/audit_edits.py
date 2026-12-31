"""Explain every failed focused edit pair without changing predictions or labels."""

import argparse
import json
import runpy
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE / "compare.py"))
MODELS = M["MODELS"]
load, check = M["load"], M["check"]


def good(row, key):
    return not any(
        row[key][field] for field in ("errors", "advice_errors", "obligation_errors")
    )


def side_key(history):
    return "withdraw" if history[-2]["gold"]["mode"] == "RETRACT" else "correct"


def audit():
    for f in ("freeze.json", "data.lock.json"):
        M["SEAL"]["verify"](f)
    result = load(HERE / "results.json")
    cards = load(M["V4"]["KB"] / "dialogue-kb.json")["groups"]
    cases = defaultdict(lambda: defaultdict(list))
    for row in M["replay"]():
        cases[row["pair"]][row["side"]].append(row)
    report = {}
    for version in MODELS:
        metrics = defaultdict(lambda: [0, 0])
        failed = {}
        stale = {}
        where = Counter()
        wrong_speaker = defaultdict(list)

        def add(name, passed, metrics=metrics):
            metrics[name][0] += int(passed)
            metrics[name][1] += 1

        for family, group in cases.items():
            first = group["A"][0]
            topic = first["gold"]["topic"]
            init = group["A"][:-2]
            previous = next(
                set(r["gold"]["facts"])
                for r in init[::-1]
                if r["gold"]["mode"] == "ANSWER"
            )
            remaining = next(
                x[-2]["gold"]["facts"]
                for x in group.values()
                if side_key(x) == "withdraw"
            )
            (old,) = previous - set(remaining)
            (keep,) = remaining
            ok = all(good(r, version) for seq in group.values() for r in seq[-2:])
            complete = all(good(r, version) for seq in group.values() for r in seq)
            prefix_ok = all(good(r, version) for r in init)
            modes = {r["gold"]["mode"] for r in init}
            context = (
                "outsider"
                if "OTHER" in modes
                else "uncertain"
                if "CLARIFY" in modes
                else "confirmed"
            )
            for tag in (
                "overall",
                "style/" + first["style"],
                "length/" + str(len(init) + 2),
                "context/" + context,
                "topic/" + topic,
                "replace/" + old,
                "keep/" + keep,
                "prefix/" + ("passed" if prefix_ok else "failed"),
            ):
                add(tag, ok)
            add("every_turn", complete)
            if complete:
                continue
            item = {
                "style": first["style"],
                "context": context,
                "passed": ok,
                "old": old,
                "keep": keep,
                "branches": {},
            }
            for side, history in group.items():
                which = side_key(history)
                pos = family + side
                for r in history:
                    if r["gold"]["mode"] in {"CLARIFY", "OTHER"} and (
                        r[version]["facts"]
                        or r[version]["mode"] in {"ANSWER", "RETRACT"}
                    ):
                        wrong_speaker[r["gold"]["mode"]].append(f"{pos}.{r['turn']}")
                bad = [r for r in history if not good(r, version)]
                if not bad:
                    continue
                anchor = history[-2]
                target = anchor["gold"]["facts"]
                action = cards[topic]["states"][old]["action"]
                stale_turns = [
                    r["turn"] for r in history[-2:] if action in r[version]["reply"]
                ]
                missing = any(keep not in r[version]["facts"] for r in history[-2:])
                if stale_turns:
                    stale[pos] = {"type": which, "old": old, "turns": stale_turns}
                first_bad = bad[0]
                phase = (
                    "prefix"
                    if first_bad["turn"] < anchor["turn"]
                    else "recap"
                    if first_bad is history[-1]
                    else which
                )
                where[phase] += 1
                item["branches"][side] = {
                    "type": which,
                    "first_error": first_bad["turn"],
                    "phase": phase,
                    "goal": target,
                    "stale_turns": stale_turns,
                    "lost_kept": missing,
                    "edit": {key: anchor[version][key] for key in ("mode", "facts")},
                    "recap": {
                        key: history[-1][version][key] for key in ("mode", "facts")
                    },
                    "missing_steps": sorted(
                        {
                            issue.removeprefix("missing:")
                            for r in history[-2:]
                            for issue in r[version]["obligation_errors"]
                            if issue.startswith("missing:")
                        }
                    ),
                }
            failed[family] = item
        main = result["revisions"][version]
        check(metrics["overall"] == main["all/both_branches"], "joint score drift")
        for tag in ("correct", "withdraw"):
            check(
                sum(e["type"] == tag for e in stale.values())
                == main[f"all/{tag}_stale_advice"][0],
                "stale drift",
            )
        check(
            sum(map(len, wrong_speaker.values()))
            == result["metrics"][version]["false_attribution"][0],
            "owner drift",
        )
        report[version] = {
            "metrics": dict(sorted(metrics.items())),
            "first_failure": dict(where),
            "stale": stale,
            "attribution": dict(wrong_speaker),
            "review": failed,
        }
    return report


def label(out):
    return out["mode"] + " " + "+".join(out["facts"]) if out["facts"] else out["mode"]


def render(data):
    errors = data["VN71"]["review"]
    paired = load(HERE / "results.json")["paired"]
    groups = defaultdict(list)
    for k, row in errors.items():
        risks = []
        details = []
        for side, b in row["branches"].items():
            flags = []
            if b["stale_turns"]:
                flags.append("lời cũ ở " + ", ".join(map(str, b["stale_turns"])))
            if b["lost_kept"]:
                flags.append("mất " + row["keep"])
            if flags:
                risks.append(side + " " + " / ".join(flags))
            transition = "rút" if b["type"] == "withdraw" else "sửa"
            details.append(
                f"{side}.{b['first_error']} · {transition} · {'+'.join(b['goal'])} → {label(b['edit'])} → {label(b['recap'])}"
            )
        regression = [base for base, p in paired.items() if k in p["losses"]]
        if regression:
            risks.append(
                "Thua " + ", ".join({"VN7": "7", "VN51": "5.1"}[b] for b in regression)
            )
        has_old = any(b["stale_turns"] for b in row["branches"].values())
        code = 0 if has_old else 1 if regression else 2 if not row["passed"] else 3
        groups[code].append(
            f"| {k} · {row['style']} | {'Đạt' if row['passed'] else 'Trượt'} | {'<br>'.join(details)} | {'<br>'.join(risks) or '—'} |"
        )
    lines = [
        "# Các cặp cần duyệt trong VN-SCOPE-7.1",
        "",
        "Tra mã trong [trang so sánh ngoại tuyến](README.md) để xem nguyên văn. [Chi tiết theo mã](edits-audit.json) ghi thời điểm còn lời cũ, các bước thiếu và lần đầu sai ở từng nhánh. Toàn bộ dữ liệu là mô phỏng.",
        "",
        "A.3 nghĩa là nhánh A bắt đầu sai ở lượt 3, có thể sớm hơn lượt sửa. Ba cột thông tin sau chữ sửa hoặc rút lần lượt là dữ kiện cần có → kết quả ngay lúc đổi → kết quả nhắc lại. Nhãn Đạt chỉ xét bốn lượt chính. Các cặp đạt nhưng vẫn có sai ở tiền tố cũng được liệt kê.",
        "",
    ]
    for ix, title in enumerate(
        (
            "Có lời khuyên theo dữ kiện cũ",
            "Các cặp còn lại giảm so với ít nhất một bản đối chiếu",
            "Các cặp còn lại không đạt",
            "Đạt bốn lượt chính nhưng sai trước đó",
        )
    ):
        if not groups[ix]:
            continue
        lines.extend(
            (
                f"## {title} · {len(groups[ix])} cặp",
                "",
                "| Gốc, lối nói | Kết quả | Từng nhánh có lỗi | Cờ |",
                "|---|---|---|---|",
                *sorted(groups[ix]),
                "",
            )
        )
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = audit()
    for file, text in (
        ("edits-audit.json", json.dumps(data, indent=2, ensure_ascii=False) + "\n"),
        ("review-queue.md", render(data)),
    ):
        p = HERE / file
        if args.write:
            with p.open("x", encoding="utf-8", newline="\n") as f:
                f.write(text)
        check(text == M["read"](p), file + " drift")
    print("Verified", len(data["VN71"]["review"]), "pairs with errors")
