"""One local utterance, read-only snapshot. Never render QA content or call a provider."""

import re

from .vn_scope8 import language as vi
from .vn_scope8.evidence import SLOTS
from .vn_scope82 import Agent, domain

# A negation can govern the *claim* rather than the payment/access event.
# A remaining installment says nothing conclusive about the initial amount.
UNCERTAIN = (
    r"(?:chua|khong|chang) (?:he )?(?:xac nhan|khang dinh|ro|biet|chac|nho|the noi|noi la)"
    r"|chua the (?:xac nhan|khang dinh)|khong phai la|khong dam chac|chua kiem chung"
    r"|(?:gia su|neu nhu|gia nhu|hinh nhu|nghe noi|chac la|co le|khong biet lieu)"
)
BALANCE = r"(?:chua|khong) (?:he )?(?:nop|tra|dong|chuyen|gui|dua|coc)(?: khoan)? (?:not|het|du|them|phan con|dot sau|lan hai|tiep)"
# Abbreviated replies are only meaningful for an open slot with its sibling
# confirmed. Bare yes/no, unknown, quotes and guesses never change a fact.
SHORT = {
    "JOB": [
        (r"(?:chua (?:nop|dong|chuyen|dua)(?: dong nao)?|chua coc)", "UNPAID"),
        (r"(?:(?:moi |da )?(?:nop|dong|chuyen|dua|coc) (?:co )?(?:mot |phan )?nua)", "PART_PAID"),
        (r"(?:van )?(?:y )?nhu cu|(?:van )?(?:khong|chua) doi", "SAME"),
        (r"(?:ho |ben tuyen )?(?:da )?doi (?:noi nhan|nguoi nhan|tai khoan)", "CHANGED"),
    ],
    "INVEST": [
        (r"(?:chi |moi )?(?:thay |hien )?(?:tien )?tren (?:san|ung dung) thoi", "DISPLAY"),
        (r"ngan hang da ghi co", "CREDITED"),
        (r"(?:ho )?(?:yeu cau |bao |bat )?(?:nop|dong) (?:them |phi )?rieng", "FEE_EXTRA"),
        (r"(?:ho )?(?:khau )?tru (?:phi )?(?:thang |luon )?vao (?:khoan|tien) rut", "FEE_DEDUCT"),
    ],
    "RECOVERY": [
        (r"chua (?:tra|dong|chuyen) phi", "FEE_UNPAID"),
        (r"da (?:tra|dong|chuyen) phi", "FEE_SENT"),
        (r"chua (?:cap quyen|cho dieu khien)", "ACCESS_DENIED"),
        (r"da (?:cap quyen|cho dieu khien)", "ACCESS_GIVEN"),
    ],
}


def shorthand(n, topic, prior, question):
    if len(prior) != 1:
        return None
    slot = 1 - next(iter(prior))
    if question != f"v1-{topic}-{slot}":
        return None
    for pattern, code in SHORT[topic]:
        if code in SLOTS[topic][slot] and re.fullmatch(
            r"(?:(?:toi|em|minh|tui|tau) )?(?:" + pattern + r")(?: roi)?(?: a| nhe| nha| mo)?", n
        ):
            return {"topic": topic, "code": code, "retract": False, "previous": None}
    return None


def propose(line, topic, facts, question=None):
    if topic not in SLOTS or not isinstance(line, str) or not 0 < len(line) <= 500:
        return None
    if any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in line) or vi.PRIVATE.search(line):
        return None
    normalized = vi.norm(line)
    detected = domain(normalized)
    if vi.hit(normalized, vi.INJECT) or (detected and detected != topic):
        return None
    if vi.hit(normalized, UNCERTAIN):
        return None
    if topic in {"JOB", "RECOVERY"} and vi.hit(normalized, BALANCE):
        return None
    # Parsing has no dependency on an index. A non-null sentinel prevents opening any review corpus.
    agent = Agent(object())
    agent.topic = topic
    slots = SLOTS[topic]
    prior = {}
    for fact in facts:
        if fact["topic"] != topic or fact["object_key"] != "A":
            continue
        slot = next((i for i, codes in enumerate(slots) if fact["code"] in codes), None)
        if slot is None or slot in prior:
            return None
        prior[slot] = fact["code"]
    short = shorthand(normalized, topic, prior, question)
    if short:
        return short
    agent.facts.update(prior)
    result = agent.ingest(line)
    slot = agent.last_slot
    if (
        result not in {"ANSWER", "RETRACT"}
        or slot is None
        or agent.topic != topic
        or agent.hold
        or agent.pending
        or agent.disputed
        or agent.expect is not None
        or agent.new_case
    ):
        return None
    changed = {i for i in set(prior) | set(agent.facts) if prior.get(i) != agent.facts.get(i)}
    remove = result == "RETRACT"
    code = prior.get(slot) if remove else agent.facts.get(slot)
    if changed != {slot} or code not in slots[slot] or (remove and slot in agent.facts):
        return None
    return {"topic": topic, "code": code, "retract": remove, "previous": prior.get(slot)}
