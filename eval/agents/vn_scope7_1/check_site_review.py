"""Re-run the public suite and 48 additional SITE-VI-3 contrast messages."""

import argparse
import hashlib
import json
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK = runpy.run_path(str(HERE / "check_sites.py"))
LAB = CHECK["LAB"]
require = CHECK["check"]
PLUS = HERE / "site-followup.vi"
PIN = "54ec43e0e25175c354865577cb31cb56178fb40fda097e3dda4bcb8f9d69b87d"
RESULT = HERE / "site-review.json"


def verify():
    CHECK["verify"]()
    pins = LAB["read"](HERE / "site-review.lock.json")
    require(
        {CHECK["ROOT"] / x for x in pins}
        == {
            HERE / "site_review.py",
            HERE / "site-lab.lock.json",
            LAB["KB"] / "scope7_1/site-revisions.json",
        },
        "review inputs",
    )
    for p, digest in [(CHECK["ROOT"] / path, h) for path, h in pins.items()] + [
        (PLUS, PIN)
    ]:
        require(
            hashlib.sha256(p.read_text(encoding="utf8").encode()).hexdigest() == digest,
            "review files changed",
        )


def extra(bank):
    mapping = {}
    data = []
    gs = bank[0]
    signs = Counter()
    for line in PLUS.read_text(encoding="utf8").splitlines():
        target, text = line.split("|")
        if target in gs:
            group = target
            scene = text
        else:
            uid = f"F{len(data) + 1:02d}"
            proposal = [] if target == "-" else [target]
            frame = LAB["render"](bank, group, proposal, **CHECK["PERMIT"])
            require(len(frame) == len(proposal), "unsupported label")
            category = "POSITIVE" if proposal else "NEGATIVE"
            signs[group, category] += 1
            data.append({"id": uid, "group": group, "scene": scene, "text": text})
            mapping[uid] = {
                "propose": proposal,
                "after_confirm": [k for k, _ in frame],
                "type": category,
                "group": group,
            }
    require(
        len(data) == 48 and len(signs) == 24 and set(signs.values()) == {2},
        "panel balance",
    )
    old = {
        LAB["normalize"](x["text"])
        for x in LAB["read"](CHECK["EVAL"] / "vi-site-inputs.json")["items"]
    }
    recent = {LAB["normalize"](x["text"]) for x in data}
    require(len(recent) == 48 and not recent & old, "repeated fixture")
    return data, mapping


def run():
    verify()
    bank = LAB["compile_bank"]()
    data, truth = extra(bank)
    prompts = [{"scene": r["scene"], "text": r["text"]} for r in data]
    result = CHECK["run"](review=True)
    result["scope"] = "PUBLIC_REGRESSION_AFTER_REVIEW"
    result["fresh_48"] = {}
    for name in ("lexicon", "expanded", "review"):
        answers = CHECK["predict"](prompts, name)
        result["fresh_48"][name] = CHECK["score"](
            data, truth, answers, bank, LAB["render"]
        )
    verify()
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    data = run()
    if args.write:
        with RESULT.open("x", encoding="utf8", newline="\n") as out:
            out.write(json.dumps(data, indent=2) + "\n")
    require(data == LAB["read"](RESULT), "site revision drift")
    for board in ("tests", "fresh_48"):
        for kind, stats in data[board].items():
            item = stats["metrics"]["ALL"]
            print(
                board,
                kind,
                [
                    item[x]
                    for x in (
                        "n",
                        "topic",
                        "exact",
                        "exact_with_topic",
                        "tp",
                        "fp",
                        "fn",
                        "negative_with_offer",
                    )
                ],
            )
    print(data["edits"])
