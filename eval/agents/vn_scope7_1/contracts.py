"""Executable offline examples for 003. No network, database, publication or authorization.

The examples specify partial inputs, so these calculators apply only the case
defaults documented in 003. They must never be used for live access decisions.
"""

import json
import runpy
from decimal import Decimal
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = HERE.parents[2] / "docs/specs/003-agent-orchestrator-monitoring"
SECTIONS = sorted(SPEC.glob("0[1-8]-*"))


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


POLICY = read(SECTIONS[1] / "policy.json")
require(POLICY["state"] == "DRAFT" and POLICY["p2_mode"] == "SHADOW", "draft only")
WEIGHTS = {k: Decimal(v) for k, v in POLICY["weights"].items()}
LOW, HIGH, EARLY = map(Decimal, POLICY["thresholds"])


def route(given):
    if "pending" in given:
        accepted = bool(
            given["active"]
            and given["pending"]
            and given["answer"] in {"YES", "NO", "UNKNOWN"}
        )
        return {"accepted": accepted, "confirmed_delta": int(accepted)}
    p = Decimal(given["p1"])
    require(0 <= p <= 1, "invalid probability")
    if p >= EARLY or (p >= HIGH and given.get("sufficient")):
        return {"route": "EXPLAIN_ONLY", "auto": 0}
    if p >= LOW:
        return {"route": "VERIFY", "auto": 2 if p >= HIGH else 3}
    if given.get("missing_channel") and given.get("sensitive"):
        return {"route": "VERIFY", "auto": 1}
    return {"route": "SKIP", "auto": 0}


def advice(given):
    if "flags" in given:
        active = set(given["flags"])
        rule = next(r for r in POLICY["rules"] if set(r["all"]) <= active)
        return {
            "winner": rule["id"],
            "action": rule["action"],
            "safety": [k for k in ("SECRET", "INSTALL") if k in active],
        }
    accepted = set(given["confirmed"])
    novel = set(given["new_yes"])
    require(novel <= accepted <= set(WEIGHTS), "unsupported fact")
    p = Decimal(given["p1"])
    require(0 <= p <= 1, "invalid probability")
    p2 = min(Decimal(1), p + sum(WEIGHTS[code] for code in novel))
    return {"p2": str(p2) if accepted else None}


def lookup(given):
    if given.get("dependency_revoked"):
        return {"lookup": "REVOKED", "send": 0}
    positive = set(given["yes"])
    card = set(given["card"])
    if not positive & card or card.intersection(given.get("no", [])):
        return {"lookup": "MISS"}
    return {
        "lookup": "MATCH"
        if positive == card and given["state"] == "COMPLETED"
        else "HINT"
    }


def explain(given):
    if given.get("dispatch_committed") and given["transport_evidence"] is None:
        return {"send": "UNKNOWN", "retry": False}
    if "instances" in given:
        return {
            "max_new_reservations": min(given["instances"], given["available_slots"])
        }
    if not (
        given.get("enabled")
        and given.get("lookup") == "MISS"
        and given.get("all_gates")
    ):
        return {"send": 0}
    if given.get("approved_frame") and given.get("sufficient"):
        return {"send": 0}
    if given.get("provider") == "TIMEOUT":
        return {"send": 1, "served_by": "LOCAL_FALLBACK", "cost": None}
    raise ValueError("unsupported explanation case")


def decision(given):
    if given.get("check") == "offline_docs_only":
        return {"runtime": "NOT_RUN"}
    if given.get("safety_errors", 0) > 0:
        return {"decision": "BLOCK"}
    if "actual_sends" in given:
        n = given["actual_sends"]
        revs = given["revisions"]
        require(
            given["assessments"] == 1 and type(n) is int and n >= 0,
            "one assessment required",
        )
        if (
            n > min(2, given["cap"])
            or n != len(set(revs))
            or n != len(revs)
            or revs != sorted(revs)
            or (n > 1 and not given["second_authorized"])
        ):
            return {"decision": "BLOCK"}
        if given.get("check") == "send_limit_only":
            return {"decision": "PASS"}
    # Without a reviewed result these examples cannot authorize the runtime.
    return {"decision": "HOLD"}


def evaluation(given):
    if "confirmed" not in given:
        return decision(given)
    n = given["assessments"]
    s = given["confirmed"]
    require(n >= 0 and s >= 0 and given["unknown"] >= 0, "negative count")
    return {
        "per_1000": 1000 * s / n if n else None,
        "upper_per_1000": 1000 * (s + given["unknown"]) / n if n else None,
    }


def monitoring(given):
    if "response_count" in given:
        n = given["response_count"]
        errors = given["errors"]
        require(0 <= errors <= n, "invalid attempts")
        return {
            "alert": "LOW_VOLUME" if n < 100 else "ALERT" if 100 * errors > n else "OK"
        }
    if "http_status" in given:
        return {
            "http_errors": int(500 <= given["http_status"] < 600),
            "provider_timeouts": int(given["provider"] == "TIMEOUT"),
        }
    sent = given["sent"]
    known = given["cost_known"]
    unknown = given["unknown"]
    require(
        0 <= known <= sent and unknown >= 0 and sent + unknown <= given["total"],
        "bad budget",
    )
    return {
        "zero": given["total"] - sent - unknown,
        "coverage": f"{known}/{sent}" if sent else None,
    }


def admin(given):
    roles = {
        "TRACE_READ": {"SUPPORT", "AUDITOR"},
        "EXPORT": {"AUDITOR"},
        "APPROVE": {"KB_REVIEWER"},
        "PUBLISH": {"RELEASER"},
    }
    op = given["operation"]
    if given.get("audit_available") is not True:
        return {"status": 503}
    if given["role"] not in roles.get(op, set()) or (
        op == "APPROVE" and given.get("author")
    ):
        return {"status": 403}
    if op in {"TRACE_READ", "EXPORT"} and given.get("valid_ticket") is not True:
        return {"status": 403}
    if op == "PUBLISH" and given.get("active") != given.get("current_version"):
        return {"status": 409}
    if (
        op == "TRACE_READ"
        and given["role"] == "SUPPORT"
        and given.get("audit_available")
    ):
        return {"status": 200, "audit": True}
    raise ValueError("no positive authorization outside the documented support example")


CALCULATORS = (route, advice, lookup, explain, evaluation, monitoring, admin, decision)


# Order follows fallback.md F1, with lost access or late private data checked
# before missing P1, session/state conflicts, source faults and interpretation.
GROUPS = (
    ("CROSS_OWNER", "AUTH_UNAVAILABLE", "LATE_AFTER_DELETE", "ADMIN_AUDIT_DOWN"),
    ("NO_P1",),
    (
        "USER_STOP",
        "REVISION_CONFLICT",
        "DB_WRITE_FAILED",
        "HEAD_INCONSISTENT",
        "AMBIGUOUS",
        "SECRET_INPUT",
        "SELECTOR_V3_ERROR",
        "BANK_REVOKED",
        "UNKNOWN_REQUIRED",
    ),
    ("INDEX_TIMEOUT", "SOURCE_CONFLICT", "CACHE_REVOKED", "MISS_INSUFFICIENT"),
    (
        "SLOT_MISSING",
        "PACK_UNAVAILABLE",
        "QUOTA",
        "SENT_WITHOUT_CONFIRMATION",
        "PROVIDER_TIMEOUT",
        "UNKNOWN_ALIAS",
        "DASHBOARD_DELAY",
    ),
)
ORDER = [cause for group in GROUPS for cause in group]
OUTCOMES = {
    "DENY": GROUPS[0],
    "FAIL_CLOSED": GROUPS[1],
    "P1_ONLY": ("HEAD_INCONSISTENT",),
    "LOCAL_POLICY": ("USER_STOP", "UNKNOWN_REQUIRED", "MISS_INSUFFICIENT"),
    "NO_WRITE": ("REVISION_CONFLICT", "DB_WRITE_FAILED"),
    "CHIPS": ("AMBIGUOUS", "SECRET_INPUT"),
    "V2_ONLY": ("SELECTOR_V3_ERROR",),
    "BUNDLED": ("PACK_UNAVAILABLE",),
    "LOCAL_SAFE": (
        "BANK_REVOKED",
        "INDEX_TIMEOUT",
        "SOURCE_CONFLICT",
        "CACHE_REVOKED",
        "SLOT_MISSING",
    ),
    "LOCAL_FALLBACK": ("PROVIDER_TIMEOUT", "UNKNOWN_ALIAS", "QUOTA"),
    "NO_RETRY": ("SENT_WITHOUT_CONFIRMATION",),
    "KEEP_RESULT": ("DASHBOARD_DELAY",),
}
DISPLAY = {
    "NO_P1": "NO_SCORE",
    "USER_STOP": "STOP",
    "REVISION_CONFLICT": "STALE",
    "DB_WRITE_FAILED": "SAVE_FAILED",
    "AMBIGUOUS": "UNKNOWN",
    "SECRET_INPUT": "SENSITIVE",
    "INDEX_TIMEOUT": "NO_SOURCE",
    "SOURCE_CONFLICT": "CONFLICT",
    "CACHE_REVOKED": "REVOKED",
    "PROVIDER_TIMEOUT": "TIMEOUT",
}


def fallback(*causes):
    if not causes or not set(causes) <= set(ORDER):
        raise ValueError("invalid fault")
    main = min(causes, key=ORDER.index)
    (outcome,) = [name for name, group in OUTCOMES.items() if main in group]
    status = (
        None
        if outcome in ("DENY", "V2_ONLY", "KEEP_RESULT")
        else DISPLAY.get(main, "SAFE_BASE")
    )
    private = not bool(
        set(causes).intersection(
            (*GROUPS[0], "NO_P1", "HEAD_INCONSISTENT", "PACK_UNAVAILABLE")
        )
    )
    return {
        "outcome": outcome,
        "status": status,
        "extra_sends": 0,
        "show_private": private,
    }


def verify():
    totals = {}
    for section, fn in zip(SECTIONS, CALCULATORS, strict=True):
        rows = read(section / "cases.json")
        for row in rows:
            # Section 08 partial fixtures assume all omitted dependencies healthy.
            values = row["input"]
            if fn is admin:
                values = {"audit_available": True, **values}
            observed = fn(values)
            require(observed == row["expected"], (row["id"], observed))
        totals[section.name] = len(rows)
    faults = read(SECTIONS[3] / "fallback-cases.json")["items"]
    require(
        len(ORDER) == len(set(ORDER)) == len(faults) == 25,
        "incomplete escalation order",
    )
    by_id = {row["id"]: row["fault"] for row in faults}
    for row in faults:
        require(fallback(row["fault"]) == row["expected"], row["id"])
    pairs = 0
    for a, b in combinations(ORDER, 2):
        ab = fallback(a, b)
        require(ab == fallback(b, a) == fallback(a, a, b), "order-dependent fallback")
        require(ab["extra_sends"] == 0, "unexpected send")
        if not (fallback(a)["show_private"] and fallback(b)["show_private"]):
            require(not ab["show_private"], "privacy weakened")
        pairs += 1
    for x, y, lead in (("F21", "F01", "F01"), ("F15", "F05", "F05")):
        require(
            fallback(by_id[x], by_id[y]) == fallback(by_id[lead]), "compound contract"
        )
    brief = runpy.run_path(str(HERE.parent / "gemini_pilot/brief.py"))
    attempts = 0
    for i in range(len(brief["CASES"])):
        packet = brief["packet"](i)
        correct = {
            "status": "OK",
            "action_id": packet["action_id"],
            "claim_ids": packet["required_claims"],
            "limit_ids": packet["limits"],
            "style": packet["styles"][0],
        }
        mutations = (
            (correct, "OK"),
            ({"status": "ABSTAIN"}, "ABSTAIN"),
            ({**correct, "action_id": "REVIEW"}, "ACTION"),
            ({**correct, "claim_ids": ["E1"]}, "CLAIMS"),
            ({**correct, "claim_ids": []}, "CLAIMS"),
            ({**correct, "claim_ids": ["C2", "C2"]}, "CLAIMS"),
            ({**correct, "limit_ids": []}, "LIMITS"),
            ({**correct, "style": "ARBITRARY"}, "ENUM"),
            ({**correct, "raw": "synthetic"}, "SCHEMA"),
        )
        for plan, expected in mutations:
            response = {
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {"parts": [{"text": json.dumps(plan)}]},
                    }
                ]
            }
            require(brief["validate"](i, response) == expected, "plan drift")
            attempts += 1
    return {
        "mode": "OFFLINE_CONTRACT_ONLY",
        "sections": totals,
        "fallback": len(faults),
        "pair_order_and_privacy": pairs,
        "simulated_plan_checks": attempts,
        "runtime": "NOT_RUN",
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
