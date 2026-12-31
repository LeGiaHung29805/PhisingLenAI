"""Deterministic replay of scripted UI actions, not a persistence implementation."""

from copy import deepcopy


def require(value, message):
    if not value:
        raise ValueError(message)


def start(topic, bank):
    return {
        "topic": topic,
        "active": True,
        "rights": True,
        "object": "A",
        "verified": True,
        "personal": True,
        "publish": "PUBLISHED",
        "current": True,
        "enabled": True,
        "fresh": True,
        "release": bank["release"],
        "preview": None,
        "pending": None,
        "budget": 2,
        "known": {},
        "blocked": set(),
        "revision": 0,
        "available": {
            c["card"] for q in bank["questions"] for c in q["options"] if c["card"]
        },
        "current_card": "GENERAL",
        "overrides": {},
        "urgent": False,
    }


def apply(state, event, bank):
    s = deepcopy(state)
    if event.startswith("@"):
        attrs = {
            "@no_rights": {"rights": False},
            "@closed": {"active": False},
            "@stale": {"fresh": False},
            "@urgent": {"urgent": True},
            "@user_stop": {"active": False},
            "@limit": {"budget": 0},
            "@revoked": {"publish": "REVOKED"},
            "@expired": {"current": False},
            "@draft": {"publish": "DRAFT"},
            "@mismatch": {"release": "other-release"},
            "@disabled": {"enabled": False},
            "@conflict": {"verified": False},
            "@no_cards": {"available": set()},
            "@wrong_object": {"object": "B"},
            "@general": {"personal": False},
            "@injection": {"verified": False},
            "@pending_fee": {"pending": "R1", "budget": 0},
            "@pending_known": {"known": {"fee": "FEE_EXTRA"}, "pending": "I2"},
            "@skip_deposit": {"blocked": {"deposit"}},
            "@skip_all": {"active": False},
            "@same_card": {
                "overrides": dict.fromkeys(s["available"], s["current_card"])
            },
        }
        s.update(attrs[event])
    elif event.startswith("-"):
        ids = set(event[1:].split(","))
        require(ids <= s["available"], "Unknown test card")
        s["available"] -= ids
    elif event == "cancel":
        require(s["preview"] is not None, "Missing preview")
        s["preview"] = None
    elif event.startswith("!"):
        slot = event[1:]
        require(slot in s["known"], "Unknown withdrawn field")
        del s["known"][slot]
        s["blocked"].add(slot)
        s["revision"] += 1
    else:
        slot, code = event.removeprefix("?").split("=")
        require(
            any(
                q["topic"] == s["topic"]
                and q["target"] == slot
                and code in {r["code"] for r in q["options"]}
                for q in bank["questions"]
            ),
            "Unknown scripted selection",
        )
        if event.startswith("?"):
            s["preview"] = (slot, code)
        else:
            if code in {"UNSURE", "OTHER", "FIRST"}:
                s["blocked"].add(slot)
                s["known"].pop(slot, None)
            else:
                s["known"][slot] = code
                s["blocked"].discard(slot)
            s["revision"] += 1
    return s


def states(row, bank):
    s = start(row["topic"], bank)
    result = [s] if row["lane"] == "path" else []
    for event in row["events"]:
        s = apply(s, event, bank)
        result.append(s)
    return result
