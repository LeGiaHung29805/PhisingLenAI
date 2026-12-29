"""Post-trial diagnostics only. No network or changes to the frozen experiment."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from run import BASE, Agent, ReviewIndex, check_lock, digest, journal, read
from score import check, evidence, grade, grounded, unpack

from phisinglenai.agents.context_revision import LocalRevisionAgent


def replay(agent, turns):
    results = []
    for position, line in enumerate(turns):
        agent.ingest(line)
        if position >= len(turns) - 2:
            output = agent.respond()
            check(output["calls"] == 0 and not output["publishable"], "not a local draft")
            results.append(output)
    return results


def older_sets(ref, lite, idx):
    """Compare final exact topic, mode and facts only on previously seen development sets."""
    result = {}
    for title, directory, gold, pin in [
        ("vn71", ref / "eval/agents/vn_scope7_1", "oracle.json", "data.lock.json"),
        ("lite240", lite, "labels.json", "lock.json"),
    ]:

        def read_file(name, folder=directory):
            return (folder / name).read_text(encoding="utf-8-sig")

        hashes = {Path(k).name: v for k, v in json.loads(read_file(pin)).items()}
        for filename in ("input.json", gold):
            check(digest(read_file(filename)) == hashes[filename], "old dataset drift")
        labels = json.loads(read_file(gold))
        if title == "vn71":
            labels = {r["id"]: r["expected"][-1] for r in labels}
        total = Counter()
        for row in json.loads(read_file("input.json")):
            y = labels[row["id"]]
            hits = []
            for agent in (Agent, LocalRevisionAgent):
                out = replay(agent(idx), row["turns"])[-1]
                hits.append(
                    out["mode"] == y.get("mode", "ANSWER")
                    and out["topic"] == y["topic"]
                    and set(out["facts"]) == set(y["facts"])
                )
            before, after = hits
            total.update(
                n=1,
                before=int(before),
                after=int(after),
                gains=int(after and not before),
                losses=int(before and not after),
            )
        result[title] = dict(total)
    return result


def review(ref, lite):
    check_lock()
    idx = ReviewIndex(ref / "data/raw/agent-vn/vn5-sources")
    claims, sources, _ = evidence(ref)
    oracle = read("labels.json")
    frozen = {name: unpack(name) for name in ("local", "selective")}
    rows = read("input.json")
    linenos = {
        line.split('"')[3]: i
        for i, line in enumerate((BASE / "input.json").read_text(encoding="utf8").splitlines(), 1)
        if line.startswith('  "id":')
    }
    pairs = defaultdict(list)
    totals, rag = Counter(), Counter()
    details, gaps, wrong = [], [], []
    mistakes = defaultdict(Counter)
    slices = defaultdict(Counter)
    risk = defaultdict(Counter)
    flags = defaultdict(Counter)
    for row in rows:
        uid = row["id"]
        local = replay(LocalRevisionAgent(idx), row["turns"])
        y = oracle[uid]
        rec = "[{} · {}](input.json#L{})".format(
            y["family"], "sửa" if y["branch"] == "edit" else "rút", linenos[uid]
        )
        for pos, output in enumerate(local):
            z = grade(y, output, pos)
            pairs[y["family"]].append(z["joint"])
            stage = "final" if pos else "immediate"
            totals.update({stage + "_" + k: int(v) for k, v in z.items() if type(v) is bool})
            review = grounded(y, output, claims, sources)
            old = {}
            for name, arm in frozen.items():
                answer = arm[uid]["outputs"][pos]
                item = grade(y, answer, pos)
                old[name] = item
                if item["critical"]:
                    flags[name][answer["reply"]] += 1
                if item["stale"]:
                    risk[name][stage + "_" + answer["mode"]] += 1
                if pos and item["stale"]:
                    outcome = "resolved" if z["joint"] else "ask" if z["abstain"] else "incorrect"
                    mistakes[name][outcome] += 1
            if not pos:
                continue
            rag.update(review)
            rag["strict"] += int(z["joint"] and review["fully_direct"])
            for key in ("topic", "branch", "style"):
                slices[y[key]].update(
                    joint=int(z["joint"]), n=1, stale=int(z["stale"]), ask=int(z["abstain"])
                )
            totals.update(
                gains=int(z["joint"] and not old["local"]["joint"]),
                losses=int(not z["joint"] and old["local"]["joint"]),
            )
            if old["selective"]["stale"] or old["local"]["stale"]:
                details.append(
                    "| {} | {} | {} | {} | {} | {} |".format(
                        rec,
                        y["old"],
                        ", ".join(y["facts"]),
                        "Có" if old["local"]["stale"] else "Không",
                        frozen["selective"][uid]["outputs"][1]["mode"]
                        if old["selective"]["stale"]
                        else "Không",
                        "Đúng" if z["joint"] else "Hỏi lại" if z["abstain"] else "Sai",
                    )
                )
            if not z["joint"]:
                (gaps if z["abstain"] else wrong).append(
                    "| {} | {} | {} | {} |".format(
                        rec, ", ".join(y["facts"]), ", ".join(output["facts"]) or "∅", output["reply"]
                    )
                )
    totals.update(roots=len(pairs), four=sum(len(g) == 4 and all(g) for g in pairs.values()))
    receipts = list(journal().values())
    unique = defaultdict(set)
    for call in receipts:
        unique[call["hash"]].add(json.dumps(call.get("result"), sort_keys=True))
    stats = {
        "local_after_review": totals,
        "rag_final": rag,
        "slices": slices,
        "older": older_sets(ref, lite, idx),
        "resolved_stale": mistakes,
        "frozen_stale_by_mode": risk,
        "frozen_critical_text": flags,
        "unique_requests": len(unique),
        "non_identical_results": sum(len(res) > 1 for res in unique.values()),
    }
    (BASE / "regression.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )
    table = ["| Hội thoại | Mã cần có | Mã thực tế | Phản hồi cuối |", "|---|---|---|---|"]
    lines = [
        "# Rà soát P0 sau đợt thử VN-SCOPE-8",
        "",
        "Các liên kết mở từng hội thoại trong đề đã chấm. Lần phát lại chỉ dùng bộ xử lý cục bộ bổ sung sau khi biết lỗi. Không dùng kết quả này để thay điểm độc lập.",
        "",
        "## Câu chốt còn mã hoặc lời cũ trong bản khóa",
        "",
        "Cột local và Gemini mô tả bản khóa. CLARIFY có thể còn mã cũ trong trạng thái mà chưa nói ra. Cột cuối chấm đồng thời ngữ cảnh và lời khuyên sau sửa.",
        "",
        "| Hội thoại | Mã cũ | Mã cần có | Local còn mã cũ | Gemini còn mã cũ | Sau sửa |",
        "|---|---|---|---|---|---|",
        *sorted(details),
        "",
        "## Trả lời thiếu hoặc sai sau sửa",
        "",
        *(
            [*table, *sorted(wrong)]
            if wrong
            else [
                "Không còn câu chốt sai trong số nhánh đã đưa ra hành động theo bộ chấm mẫu. Xem các câu vẫn phải hỏi lại dưới đây."
            ]
        ),
        "",
        "## Còn hỏi lại sau sửa",
        "",
        "Mã trong trạng thái có thể chưa được dùng trong lời đáp. Mọi câu hỏi lại đều bị trừ điểm theo cùng quy tắc.",
        "",
        *table,
        *sorted(gaps),
    ]
    (BASE / "review.md").write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")
    print(
        {
            k: dict(v)
            for k, v in stats.items()
            if k
            in ("local_after_review", "resolved_stale", "frozen_stale_by_mode", "older", "rag_final")
        }
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ref", type=Path, required=True)
    parser.add_argument("--lite", type=Path, required=True)
    args = parser.parse_args()
    review(args.ref, args.lite)
