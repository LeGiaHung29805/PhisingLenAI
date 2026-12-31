"""Enrich a dedicated offline ranker with pinned vocabulary and bounded clarification.

Never place a transcript or an unverified phrase in output. The caller supplies
verified local state for a *single* event and rechecks its revision on display.
"""

import hashlib
import json
from pathlib import Path

PINS = {
    "hints.json": "b4980f00d5c41490b7c978a5228053f9a4c64cb27c09ac1febf320964274743d",
    "question-bank.json": "2986a36b109ba7b3577a7e8235db3a0949e7939f2cbd589a8a345b7f37f2a65d",
}


def verified(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    if hashlib.sha256(text.encode()).hexdigest() != PINS[path.name]:
        raise ValueError("unapproved question bank revision")
    document = json.loads(text)
    if document["edition"] != "VN-SCOPE-5.1" or document["status"] != "DRAFT_LOCAL":
        raise ValueError("wrong scope or edition")
    return document


class Questions:
    """Install once on a newly created offline index, before serving any turn."""

    def __init__(self, root, index, slots, fold):
        if not index.enabled or index.revoked or index.epoch:
            raise ValueError("requires a fresh local index")
        self.index = index
        self.signals = verified(root / "hints.json")["signals"]
        bank = verified(root / "question-bank.json")
        self.questions = bank["prompts"]
        self.prefixes = bank["confirmed_prefix"]
        self.slots = slots.copy()
        if not (
            self.prefixes.keys()
            == self.signals.keys()
            == index.cards.keys()
            == slots.keys()
        ):
            raise ValueError("question scope drift")
        if self.questions.keys() != {index.topic[c] for c in slots}:
            raise ValueError("topic mismatch")
        extra = {}
        for hints in self.signals.values():
            ids = set(hints["profiles"])
            if not ids or not ids <= index.matrix.keys():
                raise ValueError("unknown query profile")
            for phrase in hints["phrases"]:
                parts = tuple(fold(phrase).split())
                if not 2 <= len(parts) <= 12:
                    raise ValueError("invalid alias size")
                extra.setdefault(parts, set()).update(ids)
        # Width of the BM25 corpus stays unchanged. Update dense trigger coverage only.
        for parts, ids in extra.items():
            index.aliases[parts].update(ids)
        index.longest = max(map(len, index.aliases))

    def preview(
        self,
        rank,
        topic,
        slot,
        confirmed,
        *,
        current=False,
        authorized=False,
        variant=0,
    ):
        """Return only an optional offline preview. It never commits an answer."""
        if (
            type(slot) is not int
            or slot not in (0, 1)
            or type(variant) is not int
            or variant not in (0, 1)
            or not isinstance(confirmed, dict)
            or any(
                type(k) is not int
                or not isinstance(c, str)
                or c not in self.slots
                or self.slots[c] != k
                or self.index.topic[c] != topic
                or c in self.index.revoked
                for k, c in confirmed.items()
            )
        ):
            return None
        hits = self.index.hints(rank, topic, authorized=authorized, current=current)
        if not any(self.slots[code] == slot for code in hits):
            return None
        other = confirmed.get(1 - slot)
        # A previous assertion for the *uncertain* slot is never echoed as true.
        prefix = self.prefixes[other] + " " if other else ""
        return prefix + self.questions[topic][slot][variant]
