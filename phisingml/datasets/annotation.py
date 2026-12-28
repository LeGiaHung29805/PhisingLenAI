"""Offline review of a blinded T01–T07 pilot. Never consume a model prediction as ground truth."""
from collections import Counter, defaultdict
from dataclasses import dataclass, field


LABELS = tuple(f"T{i:02}" for i in range(1, 8))
VALUES = ("YES", "NO", "UNKNOWN")


@dataclass(frozen=True)
class Review:
    sample_id: str
    label: str
    reviewer: str
    value: str
    locator: str = field(repr=False)
    excerpt: str = field(repr=False)
    round: int = 1
    adjudicated: bool = False


def adjudicate(samples, reviews, *, round_number, verify):
    """Return agreement and masked labels. verify(sample_id, locator, excerpt) checks the original."""
    ids = set(samples)
    if len(ids) < 100 or not all(ids) or round_number < 1:
        raise ValueError("Requires at least 100 distinct snapshots and one round")
    cells = defaultdict(list)
    for row in reviews:
        if (row.sample_id not in ids or row.label not in LABELS or not row.reviewer.strip()
                or row.round != round_number or row.value not in VALUES):
            raise ValueError("Unknown review or mixed rounds")
        if row.value != "UNKNOWN" or row.locator or row.excerpt:
            if not row.locator or not row.excerpt or not verify(row.sample_id, row.locator, row.excerpt):
                raise ValueError("Unverified evidence")
        cells[row.sample_id, row.label].append(row)
    decisions, report = {}, {}
    for label in LABELS:
        pairs, final = [], Counter()
        panel = None
        for sample in sorted(ids):
            rows = cells[sample, label]
            initial = sorted((r for r in rows if not r.adjudicated), key=lambda r: r.reviewer)
            if len(rows) != 3 or len(initial) != 2 or len({r.reviewer for r in rows}) != 3:
                raise ValueError("Two reviewers and an independent adjudicator required for each cell")
            reviewers = tuple(r.reviewer for r in initial)
            if panel is not None and panel != reviewers:
                raise ValueError("Cohen kappa requires the same reviewer pair")
            panel = reviewers
            resolved = next(r for r in rows if r.adjudicated)
            pairs.append(tuple(r.value for r in initial))
            final[resolved.value] += 1
            decisions[sample, label] = {"YES": 1, "NO": 0, "UNKNOWN": None}[resolved.value]
        n = len(pairs)
        left, right = (Counter(column) for column in zip(*pairs))
        agreed = sum(a == b for a, b in pairs)
        chance = sum(left[v] * right[v] for v in VALUES) / n**2
        report[label] = dict(n=n, agreement=agreed/n, disagreements=n-agreed,
                             kappa=(agreed/n-chance)/(1-chance) if chance < 1 else None,
                             support={v: final[v] for v in VALUES}, review_again=100*agreed < 85*n)
    if any(item["review_again"] for item in report.values()):
        return report, None
    return report, decisions
