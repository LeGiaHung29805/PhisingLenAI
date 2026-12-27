"""Render a local synthetic replay against VN5.1 or VN7 using the same UI."""

import argparse
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE / "compare.py"))
tools = runpy.run_path(str(m["V5"] / "inspect_cases.py"))
BASELINES = ("VN51", "VN7")


def render(baseline="VN51"):
    if baseline not in BASELINES:
        raise ValueError("unknown baseline")
    result = m["load"](HERE / "results.json")
    for name in (baseline, "VN71"):
        result["metrics"][name]["priority_pair"] = result["revisions"][name][
            "all/both_branches"
        ]
    return (
        tools["render_report"](
            result, result["paired"][baseline], m["replay"](), baseline, "VN71", "VN7.1"
        )
        .replace("VN-SCOPE-51", "VN-SCOPE-5.1")
        .replace("<label>VN51 ·", "<label>VN5.1 ·")
        .replace("Ba nhóm ưu tiên<strong>", "Đúng sửa, rút và nhắc lại<strong>")
        .replace(
            "Dữ liệu mô phỏng.",
            "Dữ liệu mô phỏng. Nhãn tăng, giảm xét cả bốn phản hồi khi sửa, rút và nhắc lại.",
        )
        .replace('<option value="focus">Ba nhóm ưu tiên</option>', "")
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--baseline", choices=BASELINES, default="VN51")
    args = parser.parse_args()
    args.path.parent.mkdir(exist_ok=True, parents=True)
    args.path.write_text(render(args.baseline), encoding="utf8", newline="\n")
