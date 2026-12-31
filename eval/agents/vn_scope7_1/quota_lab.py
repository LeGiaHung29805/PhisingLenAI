"""Offline B2/C01–C05 exercise. Clock and dispositions are synthetic.

Never place model traffic. Count hypothetical quota grants on an independent
pilot stream. Do not attach these figures to the zero-call VN-SCOPE result.
"""

import argparse
import json
import runpy
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
EFF = runpy.run_path(str(HERE.parent / "efficiency.py"))
Receipt = EFF["Receipt"]
TARGET = HERE / "quota-lab.json"
DAY = 86400


@dataclass(frozen=True, slots=True)
class Hold:
    assessment: int
    slot: int
    revision: int
    meaning: str
    day: int
    amount: int
    probe: bool


class Pilot:
    """Single-threaded logical server. The separate SQL exercise tests races."""

    def __init__(self, limit=None):
        self.limit = limit
        self.now = -1
        self.daily = Counter()
        self.owned = Counter()
        self.times = deque()
        self.active = {}
        self.ledger = {}
        self.caps = {}
        self.held = Counter()
        self.spent = Counter()
        self.pending = set()
        self.failures = deque()
        self.block_until = None
        self.probe = False

    def advance(self, now):
        if type(now) is not int or now < 0 or now < self.now:
            raise ValueError("server clock moved backwards")
        self.now = now
        for window in (self.times, self.failures):
            while window and window[0] <= now - 60:
                window.popleft()

    def grant(
        self,
        now,
        owner,
        assessment,
        revision,
        meaning,
        *,
        cap=2,
        amount=None,
        permitted=False,
        confirmed_edit=False,
        requested=False,
        healthy=False,
    ):
        self.advance(now)
        if (
            any(type(v) is not int or v < 0 for v in (owner, assessment, revision, cap))
            or cap > 2
            or not isinstance(meaning, str)
            or not meaning
        ):
            raise ValueError("invalid budget request")
        if self.caps.setdefault(assessment, (owner, cap)) != (owner, cap):
            return "SCOPE"
        if (
            permitted is not True
            or not cap
            or type(amount) is not int
            or amount <= 0
            or type(self.limit) is not int
            or self.limit <= 0
        ):
            return "LOCAL"
        previous = self.ledger.get(assessment, [])
        if len(previous) >= cap:
            return "CAP"
        if previous:
            prior, status = previous[-1]
            if (
                status != "SUCCESS"
                or prior.revision >= revision
                or meaning == prior.meaning
                or confirmed_edit is not True
                or requested is not True
            ):
                return "NO_SECOND"
        probe = self.block_until is not None
        if probe and (now < self.block_until or healthy is not True or self.probe):
            return "CIRCUIT"
        day = now // DAY
        if self.daily[day] >= 100:
            return "DAILY"
        if len(self.times) >= 10:
            return "ROLLING_MINUTE"
        if self.owned[day, owner] >= 2:
            return "OWNER"
        if len(self.active) >= 4:
            return "IN_FLIGHT"
        if self.held[day] + self.spent[day] + amount > self.limit:
            return "MONEY"
        ticket = Hold(
            assessment, len(previous) + 1, revision, meaning, day, amount, probe
        )
        self.daily[day] += 1
        self.owned[day, owner] += 1
        self.times.append(now)
        self.held[day] += amount
        self.ledger.setdefault(assessment, []).append((ticket, "RESERVED"))
        self.active[ticket] = now
        if probe:
            self.probe = True
        return ticket

    def finish(self, now, ticket, state, cost=None):
        self.advance(now)
        if ticket not in self.active:
            raise ValueError("no active reservation")
        if state not in (
            "SUCCESS",
            "ABSTAIN",
            "CANCELLED",
            "TIMEOUT",
            "UNKNOWN",
            "ERROR",
        ):
            raise ValueError("bad evidence")
        if state in ("UNKNOWN", "TIMEOUT", "CANCELLED"):
            if cost is not None:
                raise ValueError("no explicit cost expected")
        elif type(cost) is not int or cost < 0 or cost > ticket.amount:
            raise ValueError("invalid cost")
        del self.active[ticket]
        self.ledger[ticket.assessment][-1] = (ticket, state)
        if state in ("UNKNOWN", "TIMEOUT"):
            self.pending.add(ticket)
        else:
            self.held[ticket.day] -= ticket.amount
            if cost is not None:
                self.spent[ticket.day] += cost
        if ticket.probe:
            self.probe = False
        if state in {"TIMEOUT", "ERROR", "UNKNOWN"}:
            self.failures.append(now)
            if len(self.failures) >= 5 or ticket.probe:
                self.block_until = now + 300
        elif state in {"SUCCESS", "ABSTAIN"}:
            self.failures.clear()
            if ticket.probe:
                self.block_until = None

    def reconcile(self, ticket, cost):
        if (
            ticket not in self.pending
            or type(cost) is not int
            or cost < 0
            or cost > ticket.amount
        ):
            raise ValueError("unreconciled receipt required")
        self.pending.remove(ticket)
        self.held[ticket.day] -= ticket.amount
        self.spent[ticket.day] += cost


def track(owners, per_owner, burst):
    """Same declared population each time. Twelve out of 100 are eligible.
    Each 1,000 contains 114 fully served locally and six hypothetical misses.
    """
    server = Pilot(limit=2000)
    paths = Counter()

    def receipts():
        for i in range(owners * per_owner):
            # A full block of 1000 has 120 eligible and 6 not covered.
            owner = i % owners
            eligible = i % 100 < 12
            wants = eligible and i % 1000 in {0, 100, 200, 300, 400, 500}
            if not wants:
                yield Receipt(i, owner, 2, eligible, "COMPOSE" if eligible else "LOCAL")
                continue
            # Start just before a UTC boundary. Burst is entirely on the first
            # date. Spread is 1 assessment per second, across multiple days.
            tick = DAY - 30 + (0 if burst else i)
            result = server.grant(
                tick, owner, i, 0, "original", amount=10, permitted=True
            )
            if isinstance(result, Hold):
                server.finish(tick, result, "SUCCESS", cost=6)
                yield Receipt(i, owner, 2, True, "SENT", (6,), currency="TST")
            else:
                if result not in {
                    "DAILY",
                    "ROLLING_MINUTE",
                    "OWNER",
                    "IN_FLIGHT",
                    "MONEY",
                }:
                    raise ValueError("unexpected decline")
                paths[result] += 1
                yield Receipt(i, owner, 2, True, "QUOTA")

    stats = EFF["summarize"](receipts())
    if (
        stats["cut"] != sum(paths.values())
        or stats["confirmed"] != sum(server.daily.values())
        or max(server.daily.values(), default=0) > 100
        or max(server.owned.values(), default=0) > 2
    ):
        raise ValueError("quota accounting")
    return {
        "owners": owners,
        "per_owner": per_owner,
        "shape": "same_second" if burst else "spread",
        "cut_by_reason": paths,
        "grants_by_utc_day": dict(sorted((str(d), v) for d, v in server.daily.items())),
        "stats": stats,
    }


def illustration():
    """Exact, assumed example from budget.md. No claim about observed savings."""

    def cohort(upgraded):
        for i in range(10000):
            if i >= 1200:
                path = "LOCAL"
            elif i < 20:
                path = "QUOTA"
            elif i < (30 if upgraded else 80):
                path = "SENT"
            elif i < (1070 if upgraded else 980):
                path = "TEMPLATE"
            else:
                path = "COMPOSE"
            yield Receipt(i, i, 2, i < 1200, path, (None,) if path == "SENT" else ())

    left, right = list(cohort(False)), list(cohort(True))
    return {
        "old": EFF["summarize"](left),
        "new": EFF["summarize"](right),
        "paired": EFF["paired_avoidance"](zip(left, right, strict=True)),
    }


def run():
    return {
        "scope": "SYNTHETIC_CLOCK_AND_DISPOSITIONS_ONLY",
        "provider_calls": 0,
        "currency": "TST",
        "illustration": illustration(),
        "workloads": [
            track(n, count, burst)
            for n in (100, 1000, 10000, 100000)
            for count in (1, 2)
            for burst in (False, True)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = run()
    if args.write:
        with TARGET.open("x", encoding="utf8", newline="\n") as stream:
            stream.write(json.dumps(data, indent=2) + "\n")
    if json.loads(TARGET.read_text(encoding="utf8")) != data:
        raise ValueError("budget lab drift")
    print("synthetic only", len(data["workloads"]), "workloads, real provider calls", 0)
