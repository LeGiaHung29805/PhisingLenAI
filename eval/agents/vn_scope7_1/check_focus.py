"""Check every configured speaker on balanced, generated first-person contrasts."""

import argparse
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = runpy.run_path(str(HERE / "check_event_review.py"))
C = V["C"]
TARGET = HERE / "event-focus.json"


def generated():
    config = V["read"](C["KB"] / "scope7_1/event-guard.vi.json")
    subjects = config["speaker"]
    prefixes = ["còn", "còn riêng", "riêng", "phần", "về phần"]
    cases = [
        ("đã trả đủ", "Q13_DONE"),
        ("đã gửi mã xác nhận", "Q14_DONE"),
        ("đã cài ứng dụng", "Q15_DONE"),
        ("đang chờ đơn", "Q17_PENDING"),
        ("tự gọi tổng đài", "Q05_YES"),
    ]
    rows = []
    for subject in subjects:
        for prefix in prefixes:
            for phrase, code in cases:
                for template, expected in [
                    ("Tin mẫu ghi họ đòi mật khẩu, nhưng {claim}.", [code]),
                    ("Đoạn trích ghi rằng {claim}.", []),
                    ("Tin mẫu ghi “{claim}”.", []),
                    ("Đồng nghiệp nói {claim}.", []),
                ]:
                    text = template.format(claim=f"{prefix} {subject} {phrase}")
                    rows.append(
                        {
                            "id": f"C{len(rows) + 1}",
                            "input": {"text": text, "origin": "USER_SUPPLEMENT"},
                            "expected": {"proposals": expected},
                        }
                    )
    if len({r["input"]["text"] for r in rows}) != 900:
        raise ValueError("generated panel size")
    return rows


def run():
    V["verify"]()
    rows, options = V["cohort"]()
    contrasts = generated()
    dev = C["run"](review="focus")
    dev["extra_48"] = C["score"](rows, options, review="focus")
    data = {
        "scope": "DEVELOPMENT_ONLY",
        "independent": False,
        "regression": dev,
        "synthetic": {},
    }
    for name, engine in (("first", False), ("review", True), ("development", "focus")):
        result = C["score"](contrasts, options, review=engine)
        misses = result.pop("misses")
        result["first_misses"] = misses[:6]
        data["synthetic"][name] = result
    V["verify"]()
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    board = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(board, indent=2) + "\n")
    if V["read"](TARGET) != board:
        raise ValueError("development results changed")
    print(board["regression"]["extra_48"])
    for model, metrics in board["synthetic"].items():
        print(model, metrics["exact"], metrics["n"], metrics["fp"], metrics["fn"])
