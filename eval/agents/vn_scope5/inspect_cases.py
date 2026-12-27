"""Create a local-only, offline review page from a sealed, synthetic VN5 replay."""

import argparse
import json
from collections import defaultdict
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOCUS = {"INVEST", "JOB", "RECOVERY"}
TAGS = {
    "losses": "VN5 giảm",
    "gains": "VN5 tăng",
    "both_failed": "Cùng trượt",
    "both_passed": "Cùng đạt",
}
KINDS = {
    "language": "Diễn đạt",
    "doubt": "Chưa chắc",
    "actor": "Người kể",
    "edit": "Sửa hoặc rút",
    "scope": "Sự kiện và thời điểm",
}
STYLES = {
    "N": "Bắc",
    "C": "Trung",
    "S": "Nam",
    "P": "Phổ thông",
    "T": "Gõ tắt, thiếu dấu",
}


def brief(row):
    return escape(" · ".join([row["topic"] or "∅", row["mode"], *row["facts"]]))


def cell(p, name):
    errors = []
    for code, label in (
        ("errors", "Ngữ cảnh"),
        ("advice_errors", "Tư vấn"),
        ("obligation_errors", "Hành động"),
    ):
        if p[code]:
            errors.append(
                "<small>" + label + " · " + escape(", ".join(p[code])) + "</small>"
            )
    state = "fail" if errors else "pass"
    return (
        f'<section class="{state}"><label>{name} · {"Cần rà" if errors else "Đạt"}</label>'
        f"<b>{brief(p)}</b><p>{escape(p['reply'])}</p>{''.join(errors)}</section>"
    )


def trace(hint):
    if hint["status"] == "SKIP":
        return "<small>Không truy xuất ở lượt này</small>"
    rows = []
    for k, label in (
        ("sparse", "BM25"),
        ("dense", "Gemini"),
        ("top", "Kết hợp"),
        ("eligible", "Đúng nhóm"),
        ("grounded", "Khớp dữ kiện"),
        ("used", "Hỗ trợ luật yếu"),
    ):
        rows.append(
            f"<small><b>{label}</b> · {escape(' › '.join(hint[k])) or '∅'}</small>"
        )
    return (
        '<div class="trace"><b>Truy xuất · '
        + escape(hint["status"])
        + " · "
        + str(hint["profiles"])
        + " mẫu khớp</b>"
        + "".join(rows)
        + "</div>"
    )


def case(key, rows, outcome, baseline="VN4", candidate="VN5", caption="VN5"):
    result_labels = {k: v.replace("VN5", caption) for k, v in TAGS.items()}
    category = key.split("-")[0]
    kind, style = rows[0]["kind"], rows[0]["style"]
    tags = [outcome]
    if category in FOCUS:
        tags.append("focus")
    if any(t[candidate]["obligation_errors"] for t in rows):
        tags.append("actions")
    if any(
        t["gold"]["mode"] in {"CLARIFY", "OTHER"}
        and (t[candidate]["facts"] or t[candidate]["mode"] in {"ANSWER", "RETRACT"})
        for t in rows
    ):
        tags.append("false")
    if any(t["retrieval"]["used"] for t in rows):
        tags.append("used")
    if rows[len(rows) // 2 - 1][candidate]["reply"] == rows[-1][candidate]["reply"]:
        tags.append("same")
    parts = [
        (
            f'<details id="{escape(key)}" data-tags="{" ".join(tags)}" data-group="{escape(category)}" data-kind="{escape(kind)}" data-style="{escape(style)}">'
            f"<summary><b>{escape(key)}</b> · {KINDS[kind]} · {STYLES[style]} "
            f'<span class="{outcome}">{result_labels[outcome]}</span><p>{escape(rows[0]["text"])}</p></summary>'
        )
    ]
    for t in rows:
        step = escape(t["side"] + str(t["turn"]))
        if t["turn"] == 1:
            parts.append(f"<h3>Nhánh {escape(t['side'])}</h3>")
        flag = (
            " · Lượt thay đổi"
            if t["turn"] == len(rows) // 2 - 1
            else " · Câu chốt"
            if t["turn"] == len(rows) // 2
            else ""
        )
        parts.append(
            f'<div class="turn"><section><label>{step}{flag} · Nhãn kỳ vọng</label>'
            f"<b>{brief(t['gold'])}</b><p>{escape(t['text'])}</p>{trace(t['retrieval'])}</section>"
            + cell(t[baseline], baseline)
            + cell(t[candidate], caption)
            + "</div>"
        )
    return "".join(parts) + "</details>"


def options(items):
    return "".join(
        f'<option value="{escape(key)}">{escape(label)}</option>'
        for key, label in items.items()
    )


def render():
    result = json.loads((HERE / "results.json").read_text(encoding="utf8"))
    lines = (HERE / "replay.jsonl").read_text(encoding="utf8").splitlines()
    return render_report(result, result, map(json.loads, lines), "VN4", "VN5", "VN5")


def render_report(result, paired, records, baseline, candidate, caption):
    cases = defaultdict(list)
    for rec in records:
        cases[rec["pair"]].append(rec)
    names = {k: outcome for outcome in TAGS for k in paired[outcome]}
    if len(cases) != 240 or names.keys() != cases.keys():
        raise ValueError("missing case")
    stats = []
    for name, key in (
        ("Đúng hai câu chốt", "both_final"),
        ("Ba nhóm ưu tiên", "priority_pair"),
        ("Đủ hành động ưu tiên", "joint_action"),
        ("Gán nhầm", "false_attribution"),
    ):
        left, right = [result["metrics"][k][key] for k in (baseline, candidate)]
        stats.append(
            f"<div>{name}<strong>{left[0]} → {right[0]} / {right[1]}</strong></div>"
        )
    groups = sorted({key.split("-")[0] for key in cases})
    output = options(
        {k: v.replace("VN5", caption) for k, v in TAGS.items()}
        | {
            "false": "Gán nhầm",
            "actions": "Sai hành động ưu tiên",
            "same": "Hai câu trả lời y hệt",
            "used": "Có hỗ trợ luật yếu",
        }
    )
    items = sorted(
        cases,
        key=lambda k: (list(TAGS).index(names[k]), k.split("-")[0] not in FOCUS, k),
    )
    html = (HERE / "review.html.in").read_text(encoding="utf8")
    html = html.replace("VN-SCOPE-5", caption.replace("VN", "VN-SCOPE-"))
    html = html.replace("VN-SCOPE-4", baseline.replace("VN", "VN-SCOPE-"))
    html = html.replace("Xem truy xuất VN5", "Xem truy xuất " + caption)
    for key, value in (
        ("stats", "".join(stats)),
        ("output", output),
        ("groups", options({g: g for g in groups})),
        ("kinds", options(KINDS)),
        ("styles", options(STYLES)),
        (
            "cases",
            "".join(
                case(k, cases[k], names[k], baseline, candidate, caption) for k in items
            ),
        ),
    ):
        html = html.replace("{{" + key + "}}", value)
    return html


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    target = parser.parse_args().path
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(render(), encoding="utf8", newline="\n")
