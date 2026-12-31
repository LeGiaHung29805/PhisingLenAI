"""Generate a human-readable trace review from sealed outputs. No network."""

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "vn_scope8"
REASONS = {
    "SCOPED_EVIDENCE": "Tách tín hiệu giá trị theo trường",
    "DISCOURSE": "Loại ý dẫn hoặc nhận diện câu chốt",
    "CLAUSE_BOUNDARY": "Tách mệnh đề trước khi tìm thao tác",
    "QUOTED": "Tách lời trích",
    "FIELD_RETRACTION": "Xác định đối tượng rút",
}


def read(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf8"))


def anchors(path):
    return {
        x.split('"')[3]: i
        for i, x in enumerate((path / "input.json").read_text(encoding="utf8").splitlines(), 1)
        if x.startswith('  "id":')
    }


def label(x):
    return x.get("family", x.get("case")) + " · " + ("sửa" if x["branch"] == "edit" else "rút")


def codes(x):
    return ", ".join(x) or "∅"


def old_cases():
    cases = read("development")["cases"]
    refs = anchors(PRIOR)
    counts = Counter()
    lines = [
        "# 65 hội thoại từng phải hỏi lại trong VN8",
        "",
        "Tập phát triển. Mỗi dòng chỉ ra lượt đầu tiên mà thao tác thay đổi khi phát lại, có thể còn nguyên nhân khác cùng xuất hiện. Mở liên kết để xem lời người dùng. [Mọi thay đổi từng lượt](development.json).",
        "",
        "| Cặp cũ | Nhóm thay đổi đầu tiên | Lượt và thao tác | Cần có | Kết quả cả hai mốc |",
        "|---|---|---|---|---|",
    ]
    for case in cases:
        op = case["changes"][0]
        why = REASONS[op.split("(")[-1][:-1]]
        counts[why] += 1
        link = f"[{label(case)}](../vn_scope8/input.json#L{refs[case['id']]})"
        status = "Đạt" if case["passed"] else "Trượt"
        lines.append(f"| {link} | {why} | {op.split(' (')[0]} | {codes(case['required'])} | {status} |")
    lines.extend(["", "## Phân bố theo thay đổi đầu tiên", ""])
    lines.extend(f"- {n} nhánh · {tag}" for tag, n in counts.most_common())
    return "\n".join(lines) + "\n"


def new_cases():
    info = read("after_review")
    earlier = read("selective")
    diagnostics = {a["id"]: a for a in read("diagnostics")}
    refs = anchors(HERE)
    records = sorted(info["cases"], key=label)
    lines = [
        "# Rà soát đề VN8.1 sau khi chấm",
        "",
        "Cột bản khóa ghi trạng thái ở câu chốt khi cho phép gọi Gemini. Có thể chỉ có mã nội bộ trong trường hợp hỏi lại. Cột sau sửa ghi kết quả hồi quy cục bộ. Không gộp hai phép đo. Mục đầu ưu tiên những câu còn mã cũ ở bản khóa.",
        "",
        "Mỗi nhánh được xếp một nhóm chẩn đoán ưu tiên. Xem [trạng thái và diễn biến](after_review.json), [chấm từng câu](diagnostics.json) và [mã phân loại](diagnose.py) để đối soát các lỗi cùng xuất hiện.",
        "",
    ]
    groups = [
        ("Còn mã cũ ở câu chốt", [r for r in records if r["had_old"]]),
        (
            "Các câu chốt khác còn sai ở bản khóa",
            [r for r in records if not r["had_old"] and r["stage"]["selective"] != "pass"],
        ),
        (
            "Đúng ở câu chốt chọn lọc nhưng còn khác biệt ở mốc hoặc cấu hình khác",
            [r for r in records if r["stage"]["selective"] == "pass"],
        ),
    ]
    for heading, items in groups:
        lines.extend(
            [
                f"## {heading} ({len(items)})",
                "",
                "| Cặp | Gọi | Thao tác nhận được | Mã cần có | Câu chốt bản khóa | Dấu hiệu chính | Sau sửa |",
                "|---|---|---|---|---|---|---|",
            ]
        )
        for r in items:
            uid = r["id"]
            link = f"[{label(r)}](input.json#L{refs[uid]})"
            tag = info["definitions"].get(r["stage"]["selective"], "Đạt ở câu chốt")
            after = (
                "Đúng"
                if r["after_correct"]
                else "Hỏi lại"
                if r["after_mode"] == "CLARIFY"
                else "Sai · " + codes(r["after"])
            )
            choice = "Có" if r["called"] else "Không"
            out = earlier["replies"][earlier["turns"][uid]["outputs"][1]]
            assert out["facts"] == r["selective"] and diagnostics[uid]["called"] == r["called"]
            lines.append(
                f"| {link} | {choice} | {r['operation']} | {codes(r['wanted'])} | {out['mode']} · {codes(r['selective'])} | {tag} | {after} |"
            )
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    for name, content in [("prior-cases", old_cases()), ("review", new_cases())]:
        (HERE / (name + ".md")).write_text(content, encoding="utf8", newline="\n")
