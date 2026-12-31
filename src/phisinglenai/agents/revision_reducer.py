"""Small transactional reducer for an in-memory event. No inference or I/O here."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Revision:
    event: tuple[str, str]
    number: int = 0
    values: tuple[str | None, str | None] = (None, None)
    withdrawn: frozenset[int] = frozenset()
    last: int | None = None

    def slots(self):
        return {i: v for i, v in enumerate(self.values) if v is not None}


@dataclass(frozen=True)
class Patch:
    event: tuple[str, str]
    expected: int
    write: tuple[str, ...] = ()
    drop: int | None = None
    preserved: tuple[str, ...] = ()


def apply(current, proposal, schema, *, incompatible=()):
    """Validate the entire proposal before returning a new immutable version.

    Unmentioned fields survive. Removal needs an existing slot. A kept value
    is an assertion about the prior revision, never an implicit new fact.
    """
    if (
        not isinstance(current, Revision)
        or not isinstance(proposal, Patch)
        or not isinstance(current.event, tuple)
        or len(current.event) != 2
        or not all(isinstance(v, str) and v for v in current.event)
        or type(current.number) is not int
        or current.number < 0
        or not isinstance(current.values, tuple)
        or not isinstance(current.withdrawn, frozenset)
        or any(type(v) is not int or v not in (0, 1) for v in current.withdrawn)
        or not isinstance(proposal.write, tuple)
        or not isinstance(proposal.preserved, tuple)
        or type(proposal.expected) is not int
        or proposal.expected != current.number
        or proposal.event != current.event
        or len(current.values) != 2
    ):
        raise ValueError("stale or wrong event")

    def slot(code):
        if (
            not isinstance(code, str)
            or code not in schema
            or type(schema[code]) is not int
            or schema[code] not in (0, 1)
        ):
            raise ValueError("unknown code")
        return schema[code]

    prior = current.slots()
    if current.last is not None and (
        type(current.last) is not int or current.last not in prior
    ):
        raise ValueError("invalid previous slot")
    if any(
        slot(code) != key or key in current.withdrawn for key, code in prior.items()
    ):
        raise ValueError("invalid existing state")
    drop = proposal.drop
    if drop is not None and (type(drop) is not int or drop not in prior):
        raise ValueError("no such value")
    if drop is None and not proposal.write:
        raise ValueError("empty change")
    changes = {}
    for code in proposal.write:
        i = slot(code)
        if i in changes or i == drop:
            raise ValueError("conflicting changes")
        changes[i] = code
    for code in proposal.preserved:
        i = slot(code)
        if prior.get(i) != code or i == drop or i in changes:
            raise ValueError("unverified keep")
    updated = prior.copy()
    deleted = set(current.withdrawn)
    if drop is not None:
        del updated[drop]
        deleted.add(drop)
    updated.update(changes)
    deleted.difference_update(changes)
    if any(set(pair) <= set(updated.values()) for pair in incompatible):
        raise ValueError("incompatible values")
    changed = [i for i in changes if prior.get(i) != changes[i]]
    if not changed and drop is None:
        return current
    return Revision(
        current.event,
        current.number + 1,
        (updated.get(0), updated.get(1)),
        frozenset(deleted),
        changed[0] if len(changed) == 1 else None,
    )
