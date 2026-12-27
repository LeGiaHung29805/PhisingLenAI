"""Offline M/A acceptance lab with the 20 demo traces. Never a live admin API.

An independent receipt roster detects missing terminals. Roles come from the
in-memory test registry. Opaque cursors refer to frozen, projected snapshots.
No raw context, real accounts, cloud SDKs, or external storage are supported.
"""

import argparse
import json
import math
import re
import runpy
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

HERE = Path(__file__).resolve().parent
DEMO = runpy.run_path(str(HERE / "admin_drill.py"))
TARGET = HERE / "monitor-lab.json"
DAY = 86400
STAGES = {
    "access_checked",
    "assessment_committed",
    "bundle_selected",
    "citation_checked",
    "context_resumed",
    "context_saved",
    "dispatch_committed",
    "fact_confirmed",
    "fact_replaced",
    "fallback",
    "guard_decided",
    "idempotency_checked",
    "inference_finished",
    "kb_lookup",
    "llm_eligible",
    "llm_finished",
    "llm_reserved",
    "llm_sent",
    "request_finished",
    "request_received",
    "route_decided",
    "session_closed",
    "session_opened",
    "snapshot_checked",
    "tool_completed",
}
REASONS = {
    "AUTH_UNAVAILABLE",
    "BUDGET_UNAVAILABLE",
    "CHOICE_RETIRED",
    "CONTEXT_DELETED",
    "HTTP_200",
    "HTTP_404",
    "HTTP_409",
    "HTTP_413",
    "HTTP_422",
    "HTTP_503",
    "INDEX_HASH",
    "INDEX_TIMEOUT",
    "INFERENCE_DEADLINE",
    "INVALID_LOCATOR",
    "LOCAL_TEMPLATE",
    "MATCH",
    "MISS",
    "NO_READY_BUNDLE",
    "OK",
    "PLAN_CHANGED_ACTION",
    "QUOTA",
    "RELEASE_UNAVAILABLE",
    "RESPONSE_DEADLINE",
    "SESSION_EXPIRED",
    "SOURCE_REVOKED",
    "SOURCE_TOO_LARGE",
    "STALE_REVISION",
    "UNKNOWN_DELIVERY",
    "WRITE_FAILED",
    "WRITE_ROLLBACK",
}
CODES = {200, 404, 409, 413, 422, 503}
STATUS = {"OK", "DEGRADED", "DENIED", "ERROR", "TIMEOUT"}
VERSION = {
    "bundle": "B1|B3",
    "policy": "P",
    "questions": "Q",
    "index": "I",
    "release": "KB",
    "model": "M",
    "guard": "G",
}


class Denied(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(str(code))


def require(condition, code=422):
    if not condition:
        raise Denied(code)


def natural(v):
    return type(v) is int and v >= 0


def opaque_ref(value):
    return isinstance(value, str) and bool(re.fullmatch("DEMO-[0-9]{6}", value))


@dataclass(frozen=True, slots=True)
class Step:
    ref: str
    seq: int
    ms: int
    stage: str
    component: str | None
    status: str
    reason: str

    def validate(self):
        require(opaque_ref(self.ref) and natural(self.seq) and natural(self.ms))
        require(
            self.stage in STAGES and self.status in STATUS and self.reason in REASONS
        )
        require(self.component is None or self.component in VERSION)
        require((self.seq == 0) == (self.stage == "request_received"))
        require((self.stage == "request_finished") == self.reason.startswith("HTTP_"))


class Roster:
    def __init__(self):
        self.attempts = {}
        self.events = {}
        self.duplicate = 0

    def receive(self, row, at):
        ref = row["ref"]
        require(opaque_ref(ref) and natural(at) and ref not in self.attempts)
        require(
            type(row["has_assessment"]) is bool and set(row["versions"]) == set(VERSION)
        )
        for k, v in row["versions"].items():
            require(
                v is None
                or isinstance(v, str)
                and bool(re.fullmatch(r"(?:" + VERSION[k] + r")\.[0-9]{1,4}", v))
            )
        self.attempts[ref] = (at, row["has_assessment"], dict(row["versions"]))
        self.events[ref] = {}
        # Never copy summary, context, arbitrary payload fields or user strings.

    def add(self, event):
        require(isinstance(event, Step))
        event.validate()
        require(event.ref in self.attempts, 404)
        events = self.events[event.ref]
        if event.seq in events:
            require(events[event.seq] == event, 409)
            self.duplicate += 1
            return
        for prior in events.values():
            require(
                (prior.ms < event.ms) == (prior.seq < event.seq)
                and prior.ms != event.ms,
                409,
            )
            if prior.stage == "request_finished":
                require(event.seq < prior.seq, 409)
            if event.stage == "request_finished":
                require(event.seq > prior.seq, 409)
        events[event.seq] = event

    def read(self, ref):
        require(opaque_ref(ref) and ref in self.attempts, 404)
        at, assessed, versions = self.attempts[ref]
        events = self.events[ref]
        rows = [events[i] for i in sorted(events)]
        final = rows[-1] if rows and rows[-1].stage == "request_finished" else None
        status = int(final.reason[5:]) if final else None
        return {
            "ref": ref,
            "created": at,
            "has_assessment": assessed,
            "versions": dict(versions),
            "http": status,
            "duration_ms": final.ms if final else None,
            "complete": bool(final and final.seq + 1 == len(rows)),
            "events": [[e.ms, e.stage, e.component, e.status, e.reason] for e in rows],
        }

    def window(self, start, end, *, status=None):
        require(natural(start) and natural(end) and 0 < end - start <= 7 * DAY)
        require(status is None or type(status) is int and status in CODES)
        rows = [
            self.read(ref)
            for ref, (at, _, _) in self.attempts.items()
            if start <= at < end
        ]
        rows.sort(key=lambda r: (r["created"], r["ref"]), reverse=True)
        return [r for r in rows if status is None or r["http"] == status]


def stats(rows):
    received = [r for r in rows if r["http"] is not None]
    ns = len(received)
    errs = sum(500 <= r["http"] < 600 for r in received)
    ms = sorted(r["duration_ms"] for r in received)
    return {
        "attempts": len(rows),
        "missing_terminal": len(rows) - ns,
        "replied": ns,
        "server_error": errs,
        "http_rate": errs / ns if ns else None,
        "p95_ms": ms[math.ceil(0.95 * ns) - 1] if ns else None,
        "complete": sum(r["complete"] for r in rows),
        "before_p1": sum(not r["has_assessment"] for r in rows),
        "alert": "LOW_VOLUME" if ns < 100 else "ALERT" if 100 * errs > ns else "OK",
    }


def projected_counts(rows, owners):
    units = {}
    for r in rows:
        code = r["http"]
        require(code in CODES and r["ref"] in owners and natural(owners[r["ref"]]), 409)
        units.setdefault(code, set()).add(owners[r["ref"]])
    require(bool(units), 409)
    # A hidden group is not recoverable by subtracting totals. Omit the
    # total and a second visible group whenever a small group exists.
    small = {k for k, group in units.items() if len(group) < 5}
    visible = units.keys() - small
    if small and visible:
        visible.remove(min(visible, key=lambda k: (len(units[k]), k)))
    return {
        "environment": "DEMO",
        "unit": "unique_owners_per_status",
        "suppressed": bool(small),
        "cells": [{"status": k, "count": len(units[k])} for k in sorted(visible)],
    }


class Desk:
    def __init__(self, roster):
        self.roster = roster
        self.owners = {}
        self.roles = {}
        self.ticket = {}
        self.audit = []
        self.available = True
        self.cursors = {}
        self.files = {}
        self.now = 0
        self.access_epoch = Counter()

    def advance(self, clock):
        require(natural(clock) and clock >= self.now)
        self.now = clock
        for token, (_, expiry, _) in list(self.files.items()):
            if self.now >= expiry:
                del self.files[token]

    def provision(self, actor, role, scope, *, active=True):
        require(
            natural(actor)
            and role
            in {
                "SUPPORT",
                "AUDITOR",
                "RELEASER",
                "USER",
                "ML_ENGINEER",
                "KB_EDITOR",
                "KB_REVIEWER",
            }
        )
        self.roles[actor] = (role, frozenset(scope), active)
        for key, (binding, *_) in list(self.files.items()):
            if binding[0] == actor:
                del self.files[key]
        for key, (binding, *_) in list(self.cursors.items()):
            if binding[0] == actor:
                del self.cursors[key]
        self.access_epoch[actor] += 1
        self.ticket[actor] = uuid4().hex
        return self.ticket[actor]

    def operation(self, actor, ticket, purpose, command, **args):
        require(self.available is True, 503)
        role, scope, active = self.roles.get(
            actor if natural(actor) else None, ("NONE", frozenset(), False)
        )
        code = 200
        tasks = {"read", "compare", "page", "export", "download"}
        try:
            require(
                natural(actor) and active is True and role in {"SUPPORT", "AUDITOR"},
                403,
            )
            require(
                ticket == self.ticket[actor]
                and purpose == ("AUDIT" if role == "AUDITOR" else "SUPPORT_CASE"),
                403,
            )
            require(isinstance(command, str) and command in tasks, 403)
            allowed = {
                "page": {"start", "end", "cursor", "limit", "status"},
                "compare": {"refs"},
                "read": {"refs"},
                "export": {"start", "end"},
                "download": {"handle"},
            }
            require(args.keys() <= allowed[command])
            binding = (actor, role, self.access_epoch[actor], purpose)
            if command in {"read", "compare"}:
                refs = args["refs"]
                require(
                    len(refs) == (1 if command == "read" else 2)
                    and len(set(refs)) == len(refs)
                )
                require(all(opaque_ref(k) and k in scope for k in refs), 404)
                return [self.roster.read(k) for k in refs]
            if command == "page":
                start, end = args["start"], args["end"]
                limit = args.get("limit", 20)
                status = args.get("status")
                require(type(limit) is int and 1 <= limit <= 100)
                require(natural(start) and natural(end) and 0 < end - start <= 7 * DAY)
                require(status is None or type(status) is int and status in CODES)
                filters = (start, end, status, limit)
                cursor = args.get("cursor")
                if cursor is None:
                    rows = [
                        r
                        for r in self.roster.window(start, end, status=status)
                        if r["ref"] in scope
                    ]
                    partial = len(rows) >= 2000
                    point = self.now
                    rows = rows[:2000]
                else:
                    require(cursor in self.cursors, 409)
                    pin, selection, point, partial, rows = self.cursors[cursor]
                    require(binding == pin and filters == selection, 409)
                nxt = None
                if len(rows) > limit:
                    nxt = uuid4().hex
                    self.cursors[nxt] = (binding, filters, point, partial, rows[limit:])
                return {
                    "items": deepcopy(rows[:limit]),
                    "cursor": nxt,
                    "as_of": point,
                    "partial": partial,
                }
            require(role == "AUDITOR", 403)
            if command == "export":
                # Only the test server knows the owner projection.
                rows = [
                    r
                    for r in self.roster.window(args["start"], args["end"])
                    if r["ref"] in scope
                ]
                require(len(rows) < 2000, 409)
                cells = projected_counts(rows, self.owners)
                handle = uuid4().hex
                self.files[handle] = (binding, self.now + 900, cells)
                return handle
            file = args["handle"]
            require(file in self.files, 404)
            pin, expiry, body = self.files[file]
            require(binding == pin, 403)
            if self.now >= expiry:
                del self.files[file]
                raise Denied(410)
            del self.files[file]
            return body
        except Denied as exc:
            code = exc.code
            raise
        except (KeyError, TypeError, ValueError) as exc:
            code = 422
            raise Denied(code) from exc
        finally:
            self.audit.append(
                (
                    self.now,
                    actor if natural(actor) else None,
                    role,
                    command
                    if isinstance(command, str) and command in tasks
                    else "INVALID",
                    code,
                )
            )


def feed(roster, trace, at, *, omit=None):
    roster.receive(trace, at)
    events = [
        Step(trace["ref"], seq, *entry) for seq, entry in enumerate(trace["events"])
    ]
    for e in reversed(events):
        if e.seq != omit:
            roster.add(e)
    return events


def run():
    traces, _ = DEMO["build"]()
    stream = Roster()
    lost = next(r for r in traces if not r["has_assessment"] and r["status"] == 503)
    final = None
    for i, t in enumerate(traces):
        events = feed(stream, t, i, omit=len(t["events"]) - 1 if t is lost else None)
        if t is lost:
            final = events[-1]
        stream.add(events[0])
    before = stats(stream.window(0, 20))
    require(final is not None and before["missing_terminal"] == 1)
    stream.add(final)
    after = stats(stream.window(0, 20))
    for t in traces:
        masked = stream.read(t["ref"])
        require(
            masked["events"] == t["events"]
            and masked["http"] == t["status"]
            and masked["complete"]
        )
    require(after["missing_terminal"] == 0 and after["before_p1"] == 5)
    return {
        "scope": "IN_MEMORY_DEMO",
        "unique_events": sum(len(x) for x in stream.events.values()),
        "duplicate_events": stream.duplicate,
        "before_backfill": before,
        "after_backfill": after,
        "product_monitoring": "NOT_RUN",
        "admin_authorization": "NOT_RUN",
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    board = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(board, indent=2) + "\n")
    require(json.loads(TARGET.read_text(encoding="utf8")) == board)
    print(board)
