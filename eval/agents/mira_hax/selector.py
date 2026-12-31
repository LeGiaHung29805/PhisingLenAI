"""Counterfactual prototype. Only receives a synthetic rights snapshot and a question bank."""

URGENT = frozenset({"ACCESS_GIVEN", "READ", "ENTERED"})


def project(s, option):
    card = option["card"]
    if not card or card not in s["available"]:
        return None
    effective = s["overrides"].get(card, card)
    return (
        effective
        if effective in s["available"] or effective == s["current_card"]
        else None
    )


def choose(s, bank, policy):
    if bank["scope"] != "TEST_ONLY" or s["release"] != bank["release"]:
        return None
    if s["publish"] != "PUBLISHED" or s["object"] != "A":
        return None
    if not all(
        s[k]
        for k in (
            "rights",
            "active",
            "enabled",
            "fresh",
            "current",
            "personal",
            "verified",
        )
    ):
        return None
    if s["preview"] or s["urgent"] or URGENT.intersection(s["known"].values()):
        return None
    candidates = []
    for q in bank["questions"]:
        if (
            q["topic"] != s["topic"]
            or q["target"] in s["known"]
            or q["target"] in s["blocked"]
        ):
            continue
        if s["budget"] <= 0 and s["pending"] != q["id"]:
            continue
        # The first policy is a naive experimental control, never used by Mira.
        if policy == "first":
            return q
        projected = {project(s, option) for option in q["options"]}
        # Rights on the question itself are mandatory. Individual missing advice
        # cards resolve to the approved general fallback. Never hide a true answer
        # or lose another answer that leads to useful, permitted guidance.
        if projected - {None, s["current_card"]}:
            candidates.append(q)
    return min(
        candidates,
        key=lambda q: (s["pending"] != q["id"], -q["priority"], q["id"]),
        default=None,
    )
