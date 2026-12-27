"""C01–C05 on reconciled, unique assessments. No provider or database client.

Input rows have already been joined to the assessment cohort. Count individual
deliveries, not telemetry messages. Both cost and the dispatch cap belong to
the original assessment. Supplying a second row for a retry is an error.
"""

from collections import Counter
from dataclasses import dataclass


def ratio(n, d, scale=1):
    return round(n * scale / d, 8) if d else None


@dataclass(frozen=True, slots=True)
class Receipt:
    assessment: int
    owner: int
    cap: int
    eligible: bool
    path: str
    # One entry per confirmed delivery, including duplicate transmissions.
    # Known costs are integer minor units. None indicates a missing receipt.
    costs: tuple[int | None, ...] = ()
    unknown: int = 0
    currency: str | None = None

    def validate(self):
        if (
            any(
                type(k) is not int or k < 0
                for k in (self.assessment, self.owner, self.cap, self.unknown)
            )
            or self.cap > 2
        ):
            raise ValueError("invalid identity or cap")
        if not isinstance(self.costs, tuple) or any(
            c is not None and (type(c) is not int or c < 0) for c in self.costs
        ):
            raise ValueError("invalid charge")
        if self.currency is not None and not (
            isinstance(self.currency, str)
            and self.currency.isascii()
            and self.currency.isalpha()
            and self.currency.isupper()
            and len(self.currency) == 3
        ):
            raise ValueError("currency")
        if not self.currency and any(c is not None for c in self.costs):
            raise ValueError("currency not supplied")
        if type(self.eligible) is not bool or self.path not in {
            "LOCAL",
            "TEMPLATE",
            "COMPOSE",
            "QUOTA",
            "SENT",
            "CANCELLED",
            "UNRESOLVED",
            "FALLBACK",
        }:
            raise ValueError("invalid route")
        if self.path in {"LOCAL", "TEMPLATE", "COMPOSE", "QUOTA", "CANCELLED"} and (
            self.costs or self.unknown
        ):
            raise ValueError("local cases cannot have model traffic")
        if not self.eligible and self.path != "LOCAL":
            raise ValueError("unknown eligibility")
        if (
            self.path == "SENT"
            and not self.costs
            or self.path == "UNRESOLVED"
            and not self.unknown
        ):
            raise ValueError("missing evidence")


def summarize(rows):
    seen = set()
    owners = set()
    reached = set()
    possible = set()
    counts = Counter()
    classes = Counter()
    blocked = Counter()
    known = Counter()
    complete = Counter()
    costs = Counter()
    for row in rows:
        row.validate()
        if row.assessment in seen:
            raise ValueError("duplicate assessment")
        seen.add(row.assessment)
        owners.add(row.owner)
        n = len(row.costs)
        if n:
            reached.add(row.owner)
        if n or row.unknown:
            possible.add(row.owner)
        counts["confirmed"] += n
        counts["unknown"] += row.unknown
        counts["eligible"] += int(row.eligible)
        counts["local_coverage"] += int(row.path in ("TEMPLATE", "COMPOSE"))
        counts["quota_cut"] += int(row.path == "QUOTA")
        counts["would_send"] += int(
            row.path in ("SENT", "QUOTA", "CANCELLED", "UNRESOLVED")
            or row.path == "FALLBACK"
            and (n + row.unknown) > 0
        )
        counts["fallback"] += int(
            row.path in ("FALLBACK", "QUOTA", "CANCELLED", "UNRESOLVED")
        )
        if n > row.cap:
            classes["over_cap"] += 1
        elif row.unknown:
            classes["unknown"] += 1
            blocked["possible_over_cap"] += int(n + row.unknown > row.cap)
        else:
            classes[str(n)] += 1
        if n:
            counts["sent_assessments"] += 1
            if row.currency:
                known[row.currency] += sum(c for c in row.costs if c is not None)
            if (
                row.currency
                and not row.unknown
                and all(c is not None for c in row.costs)
            ):
                complete[row.currency] += 1
                costs[row.currency] += sum(row.costs)
    n = len(seen)
    s, u = counts["confirmed"], counts["unknown"]
    funded = sum(complete.values())
    charges = {
        unit: {
            "known_minor": known[unit],
            "complete_assessments": complete[unit],
            "mean_complete_minor": ratio(costs[unit], complete[unit]),
        }
        for unit in sorted(known)
    }
    return {
        "assessments": n,
        "owners": len(owners),
        "classes": {k: classes[k] for k in ("0", "1", "2", "over_cap", "unknown")},
        "possible_over_cap": blocked["possible_over_cap"],
        "confirmed": s,
        "unknown_slots": u,
        "C01_per_1000": ratio(s, n, 1000),
        "C01_upper_per_1000": ratio(s + u, n, 1000),
        "C02_covered": counts["local_coverage"],
        "eligible": counts["eligible"],
        "C02": ratio(counts["local_coverage"], counts["eligible"]),
        "would_send": counts["would_send"],
        "cut": counts["quota_cut"],
        "C04": ratio(counts["quota_cut"], counts["would_send"]),
        "C05": ratio(len(reached), len(owners)),
        "C05_upper": ratio(len(possible), len(owners)),
        "fallback": counts["fallback"],
        "cost_coverage": ratio(funded, counts["sent_assessments"]),
        "charges": charges,
    }


def paired_avoidance(records):
    """Estimate C03 only on unambiguous matched receipts, with attribution."""
    seen = set()
    saved = reverse = base = unknown = 0
    for before, after in records:
        before.validate()
        after.validate()
        if before.assessment in seen or any(
            getattr(before, k) != getattr(after, k)
            for k in ("assessment", "owner", "eligible", "cap")
        ):
            raise ValueError("cohort mismatch")
        seen.add(before.assessment)
        if (
            before.unknown
            or after.unknown
            or len(before.costs) > before.cap
            or len(after.costs) > after.cap
        ):
            unknown += 1
            continue
        base += int(bool(before.costs))
        saved += int(bool(before.costs) and after.path in {"TEMPLATE", "COMPOSE"})
        reverse += int(bool(after.costs) and not before.costs)
    return {
        "paired": len(seen),
        "base_sent": base,
        "local_replacements": saved,
        "reversed": reverse,
        "incomplete": unknown,
        "C03": None if unknown else ratio(saved - reverse, base),
    }
