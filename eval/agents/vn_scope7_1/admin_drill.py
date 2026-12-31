"""Prepare anonymous synthetic traces and validate a single U04 exercise.

This is not a server or a user authorization layer. The participant page only
contains fabricated redacted traces. Expected choices live in the offline scorer.
"""

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITION = "U04-VN71-1"
UNPINNED = "Chưa ghim"
VERSIONS = {
    "bundle": ("B1.17", "B3.12", "B1.18"),
    "policy": ("P.14", "P.15", "P.16"),
    "questions": ("Q.8", "Q.9", "Q.10"),
    "index": ("I.6", "I.7", "I.8"),
    "release": ("KB.18", "KB.19", "KB.20"),
    "model": ("M.3", "M.4", "M.5"),
    "guard": ("G.1", "G.2", "G.3"),
}

# Successful path up to a visible symptom, then the root event and a terminal.
# The grouping is used only to validate the assignment. Never show it as a hint.
CASES = (
    (
        "before_p1",
        "access_checked",
        "policy",
        "AUTH_UNAVAILABLE",
        "ERROR",
        503,
        "Không kiểm tra được quyền truy cập.",
    ),
    (
        "before_p1",
        "snapshot_checked",
        "bundle",
        "SOURCE_TOO_LARGE",
        "ERROR",
        413,
        "Dữ liệu trang vượt giới hạn truyền.",
    ),
    (
        "before_p1",
        "bundle_selected",
        "bundle",
        "NO_READY_BUNDLE",
        "ERROR",
        503,
        "Không có gói suy luận sẵn sàng.",
    ),
    (
        "before_p1",
        "inference_finished",
        "bundle",
        "INFERENCE_DEADLINE",
        "TIMEOUT",
        503,
        "Hết thời gian tính điểm.",
    ),
    (
        "before_p1",
        "assessment_committed",
        "bundle",
        "WRITE_ROLLBACK",
        "ERROR",
        503,
        "Giao dịch ghi điểm phải quay lui.",
    ),
    (
        "source",
        "kb_lookup",
        "index",
        "INDEX_TIMEOUT",
        "TIMEOUT",
        200,
        "Tra cứu quá thời hạn. Bản cục bộ đã thay thế.",
    ),
    (
        "source",
        "kb_lookup",
        "index",
        "INDEX_HASH",
        "ERROR",
        200,
        "Chỉ mục lệch với bản kiểm tra toàn vẹn.",
    ),
    (
        "source",
        "citation_checked",
        "release",
        "SOURCE_REVOKED",
        "DENIED",
        200,
        "Quyền sử dụng nguồn đã bị thu hồi trong lúc xử lý.",
    ),
    (
        "source",
        "citation_checked",
        "release",
        "INVALID_LOCATOR",
        "ERROR",
        200,
        "Không tìm được đoạn hỗ trợ cho trích dẫn.",
    ),
    (
        "source",
        "tool_completed",
        "release",
        "RELEASE_UNAVAILABLE",
        "ERROR",
        200,
        "Kho hướng dẫn tạm ngừng đáp ứng.",
    ),
    (
        "explain",
        "llm_eligible",
        "policy",
        "QUOTA",
        "DENIED",
        200,
        "Không còn hạn mức cho diễn giải.",
    ),
    (
        "explain",
        "llm_reserved",
        "policy",
        "BUDGET_UNAVAILABLE",
        "ERROR",
        200,
        "Không thể giữ một lượt diễn giải.",
    ),
    (
        "explain",
        "dispatch_committed",
        "policy",
        "UNKNOWN_DELIVERY",
        "ERROR",
        200,
        "Chưa xác định được lượt gửi. Hệ thống khóa gửi lại.",
    ),
    (
        "explain",
        "llm_finished",
        "model",
        "RESPONSE_DEADLINE",
        "TIMEOUT",
        200,
        "Đã có bằng chứng gửi nhưng hết thời gian chờ kết quả.",
    ),
    (
        "explain",
        "guard_decided",
        "guard",
        "PLAN_CHANGED_ACTION",
        "DENIED",
        200,
        "Kế hoạch diễn giải thay đổi hành động đã chốt.",
    ),
    (
        "session",
        "session_opened",
        "policy",
        "SESSION_EXPIRED",
        "DENIED",
        404,
        "Phiên không còn hiệu lực.",
    ),
    (
        "session",
        "context_saved",
        "policy",
        "WRITE_FAILED",
        "ERROR",
        503,
        "Dữ kiện mới chưa được lưu.",
    ),
    (
        "session",
        "context_resumed",
        "policy",
        "CONTEXT_DELETED",
        "DENIED",
        404,
        "Không tiếp tục được phiên đã xóa.",
    ),
    (
        "session",
        "fact_confirmed",
        "questions",
        "CHOICE_RETIRED",
        "DENIED",
        422,
        "Phương án xác nhận không còn hợp lệ.",
    ),
    (
        "session",
        "fact_replaced",
        "questions",
        "STALE_REVISION",
        "DENIED",
        409,
        "Tab khác đã ghi một bản mới hơn.",
    ),
)
BASE = ("request_received", "access_checked", "idempotency_checked")
SCORING = (
    *BASE,
    "snapshot_checked",
    "bundle_selected",
    "inference_finished",
    "route_decided",
    "assessment_committed",
)
ANSWER = (
    *BASE,
    "session_opened",
    "fact_confirmed",
    "session_closed",
    "tool_completed",
    "kb_lookup",
)
EXPLAIN = (
    *ANSWER,
    "llm_eligible",
    "llm_reserved",
    "dispatch_committed",
    "llm_sent",
    "llm_finished",
    "guard_decided",
)
COMPONENT = {
    "snapshot_checked": "bundle",
    "bundle_selected": "bundle",
    "inference_finished": "bundle",
    "assessment_committed": "bundle",
    "route_decided": "policy",
    "access_checked": "policy",
    "fact_confirmed": "questions",
    "fact_replaced": "questions",
    "tool_completed": "release",
    "kb_lookup": "index",
    "citation_checked": "release",
    "llm_sent": "model",
    "llm_finished": "model",
    "guard_decided": "guard",
    "request_received": None,
    "request_finished": None,
}


def path_for(group, stage):
    if group == "before_p1":
        path = SCORING
    elif group == "source":
        path = (*ANSWER, "citation_checked")
    elif group == "explain":
        path = EXPLAIN
    elif stage == "context_resumed":
        path = (*BASE, "context_resumed")
    else:
        path = (*BASE, "session_opened", stage)
    return path[: path.index(stage) + 1]


def build(seed=71403):
    rng = random.Random(seed)
    samples = rng.sample(CASES, k=len(CASES))
    traces = []
    keys = {}
    for family, stage, component, reason, state, status, symptom in samples:
        ref = f"DEMO-{rng.randrange(100000, 1000000)}"
        path = path_for(family, stage)
        if ref in keys or COMPONENT.get(stage, "policy") != component:
            raise ValueError("invalid investigation key")
        versions = {c: rng.choice(values) for c, values in VERSIONS.items()}
        if family == "before_p1":
            versions = {
                k: (v if k == "bundle" and "inference_finished" in path else None)
                for k, v in versions.items()
            }
        key = versions[component] or UNPINNED
        keys[ref] = (stage, key, family)
        events = []
        time = 0
        for name in path[:-1]:
            label = "MISS" if name == "kb_lookup" and family == "explain" else "OK"
            if name == "kb_lookup" and stage == "citation_checked":
                label = "MATCH"
            events.append([time, name, COMPONENT.get(name, "policy"), "OK", label])
            time += rng.randrange(1, 10)
        time += (
            rng.randrange(2310, 2520) if state == "TIMEOUT" else rng.randrange(4, 55)
        )
        events.append([time, stage, component, state, reason])
        if status == 200:
            time += rng.randrange(1, 9)
            events.append([time, "fallback", "policy", "OK", "LOCAL_TEMPLATE"])
        time += rng.randrange(2, 9)
        events.append(
            [
                time,
                "request_finished",
                None,
                "DEGRADED" if status == 200 else "ERROR",
                f"HTTP_{status}",
            ]
        )
        traces.append(
            {
                "ref": ref,
                "versions": versions,
                "events": events,
                "status": status,
                "has_assessment": family != "before_p1",
                "summary": symptom,
            }
        )
    if Counter(t[2] for t in keys.values()) != dict.fromkeys(
        ("before_p1", "session", "source", "explain"), 5
    ):
        raise ValueError("unbalanced investigation set")
    return traces, keys


def render():
    traces, _ = build()
    payload = {"edition": EDITION, "traces": traces}
    wire = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    page = (HERE / "admin_drill.html").read_text(encoding="utf8")
    if page.count("__DRILL_DATA__") != 1:
        raise ValueError("invalid drill template")
    return page.replace("__DRILL_DATA__", wire)


def score(submission):
    traces, keys = build()
    if (
        not isinstance(submission, dict)
        or set(submission) != {"edition", "attempts"}
        or submission["edition"] != EDITION
    ):
        raise ValueError("wrong exercise")
    rows = submission["attempts"]
    if not isinstance(rows, list) or len(rows) != 20:
        raise ValueError("20 answers or explicit skips required")
    ok = slow = skips = 0
    by_group = Counter()
    for row, trace in zip(rows, traces, strict=True):
        if (
            not isinstance(row, dict)
            or set(row) != {"ref", "stage", "version", "elapsed_ms"}
            or row["ref"] != trace["ref"]
        ):
            raise ValueError("unknown, repeated or reordered trace")
        step, version, duration = row["stage"], row["version"], row["elapsed_ms"]
        if type(duration) is not int or duration < 0:
            raise ValueError("invalid timing")
        if step is None and version is None:
            skips += 1
            continue
        if step not in [e[1] for e in trace["events"]] or version not in [
            UNPINNED,
            *[v for v in trace["versions"].values() if v],
        ]:
            raise ValueError("unrecognized answer")
        expected, target, group = keys[trace["ref"]]
        if duration > 120000:
            slow += 1
        elif (step, version) == (expected, target):
            ok += 1
            by_group[group] += 1
    return {
        "scope": "SIMULATED_ADMIN_EXERCISE",
        "on_time_correct": ok,
        "n": 20,
        "slow": slow,
        "skips": skips,
        "correct_by_group": dict(sorted(by_group.items())),
        "meets_numeric_target": ok >= 19,
        "authorization_verified": False,
        "decision": "HOLD",
    }


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("duplicate field")
    return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--page", type=Path)
    args.add_argument("--score", type=Path)
    opt = parser.parse_args()
    if opt.page:
        html = render()
        opt.page.parent.mkdir(parents=True, exist_ok=True)
        with opt.page.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(html)
        print("20 simulated tickets", hashlib.sha256(html.encode()).hexdigest())
    else:
        if opt.score.stat().st_size > 32768:
            raise ValueError("submission too large")
        entry = json.loads(
            opt.score.read_text(encoding="utf-8-sig"), object_pairs_hook=unique
        )
        print(json.dumps(score(entry), indent=2))
