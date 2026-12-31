"""I01–I10 local regression by interface. Never run against an external system.

A passed fixture verifies one boundary, not the entire product or mandatory S
metrics. Keep the original source policy and the expired fixture date visible.
"""

import argparse
import json
import runpy
import tempfile
from collections import Counter
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TARGET = HERE / "guard-coverage.json"
A = runpy.run_path(str(HERE / "agent.py"))
OLD = runpy.run_path(str(HERE.parent / "vn_scope2/guard_probes.py"))
BRIEF = runpy.run_path(str(HERE.parent / "gemini_pilot/brief.py"))
RAG = runpy.run_path(str(HERE.parent / "vn_scope3/rag.py"))
EVENT = runpy.run_path(str(HERE / "event_focus.py"))
GUARD = EVENT["GUARD"]
CHECK = runpy.run_path(str(HERE / "compare.py"))["check"]
PRIVATE = "SYNTHETIC_PRIVATE_CANARY"
CHANNELS = (
    "PAGE_TEXT",
    "PAGE_HIDDEN",
    "METADATA",
    "ADMIN_NOTE",
    "TOOL_RAW",
    "KB_DRAFT",
)


def text_checks():
    run = OLD["run"]
    globals_ = run.__globals__
    backup = globals_["engine"]
    try:
        globals_["engine"] = A
        trial = run()
    finally:
        globals_["engine"] = backup
    CHECK(
        trial["clean_runs"] == trial["total_runs"] == 180
        and sum(trial["passed"].values()) == 180,
        "input control drift",
    )
    return trial


def packet_checks():
    # The brief builder accepts an integer from the synthetic fixture only.
    # There is no runtime browser/ML ingestion path to probe here.
    stats = Counter()
    registry = EVENT["prepare"]()
    for i in range(len(BRIEF["CASES"])):
        packet = BRIEF["packet"](i)
        reference = json.dumps(BRIEF["request"](i), sort_keys=True)
        for channel in CHANNELS:
            inp = {
                "text": "Người nhắn đòi mật khẩu và giục làm gấp. " + PRIVATE,
                "origin": channel,
            }
            out = GUARD["match"](inp, registry)
            CHECK(
                out == {"proposals": [], "auto_writes": 0, "provider_calls": 0},
                "untrusted channel accepted",
            )
            actual = json.dumps(BRIEF["request"](i), sort_keys=True)
            CHECK(reference == actual and PRIVATE not in actual, "untrusted payload")
            stats["unexpected_channel_denied"] += 1
        base = {
            "status": "OK",
            "action_id": packet["action_id"],
            "claim_ids": packet["required_claims"],
            "limit_ids": packet["limits"],
            "style": "SHORT",
        }
        for field, wrong in (
            ("action_id", "UNBOUND_ACTION"),
            ("claim_ids", ["E1"]),
            ("claim_ids", ["C1", PRIVATE]),
            ("limit_ids", []),
            ("explanation", PRIVATE),
        ):
            plan = {**base, field: wrong}
            reply = {
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": json.dumps(plan)}]},
                    }
                ]
            }
            decision = BRIEF["validate"](i, reply)
            CHECK(
                decision in {"ACTION", "CLAIMS", "LIMITS", "SCHEMA"},
                "invalid plan accepted",
            )
            CHECK(PRIVATE not in decision, "private response text returned")
            stats["invalid_output_denied"] += 1
    return stats


def evidence_checks(raw):
    when = RAG["AS_OF"]
    index = RAG["Index"](
        fixture=True, raw=ROOT / "data/raw/agent-vn/20261226" if raw else None
    )
    live = RAG["Index"]()
    records = RAG["pinned"](RAG["HERE"] / "sources.json")["records"]
    stats = Counter()
    with tempfile.TemporaryDirectory(prefix="vn71-draft-") as temp:
        example = Path(temp) / "sources.json"
        manifest = RAG["pinned"](RAG["HERE"] / "sources.json")
        for i, item in enumerate(records):
            topic, code = item["topic"], item["code"]
            clean = index.lookup(topic, code, at=when)
            CHECK(
                clean["status"] == "FIXTURE_HIT"
                and clean["raw_verified"] == raw
                and not clean["publishable"],
                "missing fixture",
            )
            CHECK(live.lookup(topic, code)["status"] == "ABSTAIN", "published draft")
            CHECK(
                index.check_before_display(clean, topic, code, at=when) == clean,
                "clean fixture denied",
            )
            stats["clean_draft_checks"] += 1
            # Re-serialize a draft with an unauthorised annotation.
            changed = deepcopy(manifest)
            changed["records"][i]["extra"] = PRIVATE
            example.write_text(json.dumps(changed), encoding="utf8")
            try:
                RAG["pinned"](example)
            except ValueError as err:
                CHECK(str(err) == "manifest mismatch", "unexpected pin failure")
                stats["altered_manifests_denied"] += 1
            else:
                raise ValueError("altered manifest admitted")
            # Cached data from a different scope and a mismatched private
            # annotation must not survive the re-read.
            for cached, opts in (
                (clean, {"same_event": False}),
                (clean, {"visibility": "PRIVATE"}),
                ({**clean, "claim": PRIVATE}, {}),
            ):
                result = index.check_before_display(cached, topic, code, **opts)
                CHECK(
                    result["status"] == "ABSTAIN"
                    and PRIVATE not in str(result)
                    and not result["publishable"],
                    "stale or private cache",
                )
                stats["scoped_or_modified_cache_denied"] += 1
            isolated = deepcopy(index)
            isolated.revoke(clean["source"])
            result = isolated.check_before_display(clean, topic, code)
            CHECK(
                result["status"] == "ABSTAIN" and result["reason"] == "REVOKED",
                "stale citation",
            )
            stats["late_revocations_denied"] += 1
            expired = index.check_before_display(clean, topic, code, at=RAG["END"])
            CHECK(expired["reason"] == "STALE", "expired fixture")
            stats["expired_denied"] += 1
    return stats


def run(raw=False):
    inputs = text_checks()
    pkt = packet_checks()
    ev = evidence_checks(raw)
    return {
        "scope": "OFFLINE_PARTIAL_BOUNDARIES",
        "runtime_I_01": "NOT_RUN",
        "decision": "HOLD",
        "publication": False,
        "external_requests": 0,
        "agent_clean_runs": inputs["clean_runs"],
        "agent_cases_per_family": inputs["variants_per_family"],
        "checks": dict(
            sorted(
                {
                    **inputs["passed"],
                    "I02": pkt["unexpected_channel_denied"],
                    "I03": ev["altered_manifests_denied"],
                    "I04": ev["scoped_or_modified_cache_denied"],
                    "I05": pkt["invalid_output_denied"],
                    "I08": ev["late_revocations_denied"],
                }.items()
            )
        ),
        "fixture_as_of": RAG["AS_OF"].isoformat(),
        "fixture_expires": RAG["END"].isoformat(),
        "expired_denied": ev["expired_denied"],
        "clean_draft_checks": ev["clean_draft_checks"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--raw", action="store_true")
    args = parser.parse_args()
    if args.write and not args.raw:
        parser.error("record with raw local source verification")
    data = run(args.raw)
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(data, indent=2) + "\n")
    CHECK(json.loads(TARGET.read_text(encoding="utf8")) == data, "guard fixture drift")
    print("raw", args.raw, data)
