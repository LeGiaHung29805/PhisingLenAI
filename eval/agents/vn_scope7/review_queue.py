"""Build the reviewer queue only from the sealed data and saved offline replay."""

import argparse
import runpy
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = runpy.run_path(str(HERE / "compare.py"))
S = runpy.run_path(str(HERE / "slices.py"))
KEY = "VN7"
TARGET = HERE / "review-queue.md"


def tag(v):
    route = v["mode"]
    return (
        (v["topic"] or "∅") + "/" + route + " " + "+".join(sorted(v["facts"]))
        if v["facts"]
        else (v["topic"] or "∅") + "/" + route
    )


def audit():
    data = S["audit"]()[KEY]
    summary = C["load"](HERE / "results.json")
    kb = C["load"](C["V4"]["KB"] / "dialogue-kb.json")["groups"]
    groups = defaultdict(lambda: defaultdict(list))
    for r in C["replay"]():
        groups[r["pair"]][r["side"]].append(r)
    faults = []
    for pair, branches in groups.items():
        opener = branches["A"][0]
        topic = opener["gold"]["topic"]
        details = []
        stale = []
        obligations = set()
        bad = []
        for side, turns in branches.items():
            if opener["kind"] == "edit":
                past = next(
                    set(r["gold"]["facts"])
                    for r in reversed(turns[:-2])
                    if r["gold"]["mode"] == "ANSWER"
                )
                removed = past - set(turns[-2]["gold"]["facts"])
                for fact in sorted(removed):
                    action = kb[topic]["states"][fact]["action"]
                    if any(action in r[KEY]["reply"] for r in turns[-2:]):
                        stale.append(side + " " + fact)
            errors = [r for r in turns if S["failure"](r[KEY])]
            if not errors:
                continue
            bad.append(side)
            first = errors[0]
            details.append(
                f"{side}.{first['turn']} {tag(first['gold'])} → {tag(first[KEY])}"
            )
            for r in errors:
                for issue in r[KEY]["obligation_errors"]:
                    if issue.startswith("missing:"):
                        obligations.add(issue.split(":")[1])
        if not details:
            continue
        failed = pair in data["failed_pairs"]
        regression = [
            title
            for model, title in (("VN51", "5.1"), ("VN61", "6.1"))
            if pair in summary["paired"][model]["losses"]
        ]
        risks = []
        if stale:
            risks.append("Lời cũ " + " / ".join(stale))
        if regression:
            risks.append("Thua " + ", ".join(regression))
        if topic not in C["TOPICS"] and opener["retrieval"]["grounded"]:
            risks.append("Thẻ lạc miền")
        if any(i.startswith(pair) for i in data["attribution"]):
            risks.append("Gán nhầm")
        if obligations:
            risks.append("Thiếu " + ", ".join(sorted(obligations)))
        if "A" in bad and "B" in bad and details[0][1:] == details[1][1:]:
            details = ["A/B" + details[0][1:]]
        category = (
            0
            if stale
            else 1
            if regression
            else 2
            if topic in C["TOPICS"]
            else 3
            if failed
            else 4
        )
        faults.append(
            (category, pair, opener["kind"], opener["style"], failed, details, risks)
        )
    C["check"](
        sum(row[4] for row in faults) == len(data["failed_pairs"]),
        "failed pairs missing",
    )
    C["check"](
        len(faults) == 240 - data["counts"]["overall/strict"][0], "lost earlier errors"
    )
    return sorted(faults)


def render():
    rows = audit()
    lines = [
        "# Danh sách duyệt VN-SCOPE-7",
        "",
        "Mỗi dòng là một gốc hội thoại. Có **78 cặp trượt ở câu chốt** và **10 cặp đạt câu chốt nhưng sai ở giữa**. Các cặp có lời khuyên cũ hoặc giảm điểm được đưa lên trước. Tra mã cặp trong trang xem lại tạo theo [hướng dẫn](README.md) hoặc tra [bản ghi từng lượt](replay.jsonl) và [từ điển câu trả lời](replies.json).",
        "",
        "Cột đầu tiên sai ghi nhánh và số lượt, nhãn mong đợi → đầu ra. A/B nghĩa là cả hai nhánh cùng sai lần đầu ở lượt đó với cùng loại sai. Nhãn gồm chủ đề, chế độ và các dữ kiện. Cờ thiếu ghi mã dữ kiện có ít nhất một bước tư vấn bị thiếu trong cả hội thoại. Xem [chi tiết từng bước](breakdown.json). Hai nhãn giống nhau vẫn có thể sai ở lời khuyên. Trạng thái chốt chỉ xét chỉ số chính đã khóa.",
        "",
        "Đây là phân tích sau khi chấm. Không đưa mã, nhãn hay kết quả vào tiến trình dự đoán. Chỉ dùng cho lô mô phỏng. Không sao chép câu người dùng thật vào trace quản trị.",
        "",
    ]
    titles = [
        "Cần loại bỏ lời khuyên cũ",
        "Cặp giảm so với ít nhất một bản đối chiếu",
        "Các lỗi khác ở ba chủ đề ưu tiên",
        "Các cặp còn trượt ở câu chốt",
        "Đúng ở cuối nhưng còn lỗi giữa hội thoại",
    ]
    for idx, title in enumerate(titles):
        batch = [row for row in rows if row[0] == idx]
        lines.extend(
            [
                f"## {title} · {len(batch)}",
                "",
                "| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |",
                "|---|---|---|---|---|",
            ]
        )
        for _, pair, kind, style, failed, details, risks in batch:
            lines.append(
                f"| {pair} | {kind} · {style} | {'Trượt' if failed else 'Đạt'} | {'<br>'.join(details)} | {'<br>'.join(risks) or '—'} |"
            )
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    content = render()
    if args.write:
        with TARGET.open("x", encoding="utf-8", newline="\n") as out:
            out.write(content)
    C["check"](content == C["read"](TARGET), "queue drift")
    print("Review queue matches stored predictions.")
