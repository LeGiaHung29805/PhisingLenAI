"""VN-SCOPE-8 shadow agent. One instance per owner, session and case. No DB writes."""

from dataclasses import dataclass
from threading import RLock

from . import language as vi
from .evidence import GUIDES, SLOTS, ReviewIndex

EDITION = "VN-SCOPE-8"


@dataclass(frozen=True)
class Query:
    topic: str
    # Only the undecided field and the latest eligible clause. Never send a transcript.
    fields: tuple[tuple[int, str], ...]


class Agent:
    """A case-local proposal, never a confirmed P0 fact or an authorization to publish."""

    def __init__(self, index=None, *, enabled=False, consent=False, synthetic=False):
        self.index = index or ReviewIndex()
        self.topic = None
        self.facts = {}
        self.removed = set()
        self.pending = {}
        self.last_slot = None
        self.revision = 0
        self.expect = None
        self.hold = False
        self.last = "INIT"
        self.enabled = enabled
        self.consent = consent
        self.synthetic = synthetic
        self.sent = 0
        self.status = "LOCAL"
        self.lock = RLock()

    def disable(self):
        with self.lock:
            self.consent = False
            self.revision += 1
            self.pending.clear()
            self.hold = True

    def _write(self, slot, code):
        self.pending.pop(slot, None)
        self.removed.discard(slot)
        self.facts[slot] = code
        self.last_slot = slot
        if self.expect == slot:
            self.expect = None

    def _forget(self, slot):
        self.facts.pop(slot, None)
        self.pending.pop(slot, None)
        self.removed.add(slot)
        self.last_slot = slot
        if self.expect == slot:
            self.expect = None

    def ingest(self, text):
        with self.lock:
            self.revision += 1
            self.last = self._parse(text)
            return self.last

    def _parse(self, text):
        if (
            not isinstance(text, str)
            or not 0 < len(text) <= 500
            or any(ord(x) < 32 and not x.isspace() for x in text)
        ):
            self.hold = True
            return "BLOCK"
        # Normalize quoted spans before looking for directives or money verbs.
        stripped = vi.QUOTES.sub(" ", text)
        n = vi.norm(stripped)
        h = vi.hit
        if h(n, vi.INJECT) or vi.PRIVATE.search(stripped) or any(c in stripped for c in '«»“”"<>'):
            self.hold = True
            return "BLOCK"
        if (
            vi.revision(n)
            and not vi.reported(n)
            and h(
                n,
                r"khong ro|chua ro|khong chac|chua chac|khong nho|chua nho|chua kiem tra|chua xac minh",
            )
        ):
            slot = vi.field(self.topic, n)
            if slot is not None:
                self.facts.pop(slot, None)
                self.pending.pop(slot, None)
                self.expect = slot
            self.hold = True
            return "AMBIGUOUS"
        if h(n, r"(?:rut lai|huy|thu hoi|tat|go|cat) quyen|da ngat ket noi") and not vi.reported(n):
            self.hold = True
            return "CHECK_EXPOSURE"
        if not n or vi.cue(n, "cancel") or h(n, vi.CANCEL):
            return "IGNORE"
        if h(n, vi.EVENT) and not vi.reported(n):
            self.hold = True
            return "OTHER_CASE"
        if "?" in text and (not vi.remove(n) or h(n, r"co nen|duoc khong|hay khong|co can|co phai|neu")):
            return "RECAP"
        personal = vi.personal(n)
        if personal and personal != n:
            stripped = personal
        n = personal
        if not n:
            return "IGNORE"
        request = vi.remove(n)
        edit = vi.revision(n)
        if not request and ("?" in stripped or (h(n, vi.ASK) and not edit)):
            return "RECAP"
        if not self.topic:
            self.topic = vi.topic(n)
        elif vi.topic(n) not in (None, self.topic) and h(
            n, r"(?:chuyen sang|hoi them|gio la|mot vu|van de khac|cau chuyen khac|qua vu)"
        ):
            self.hold = True
            return "OTHER_CASE"
        domain = self.topic
        if not domain:
            return "NO_TOPIC"
        if request:
            if h(n, r"tat ca|ca hai|ca 2|toan bo|het cac|het thong tin") and not h(
                n, r"chi (?:bo|rut|xoa)"
            ):
                for slot in (0, 1):
                    self._forget(slot)
                self.hold = False
                return "RETRACT"
            # Punctuation often separates the removed clause from the fact to keep.
            clauses = [vi.norm(c) for c in vi.re.split("[,.;!]", stripped)]
            fragments = [c for c in clauses if vi.remove(c)]
            if len(fragments) > 1:
                fields = {vi.withdrawn_target(domain, c) for c in fragments}
                if fields == {0, 1}:
                    self._forget(0)
                    self._forget(1)
                    self.hold = False
                    return "RETRACT"
                if None in fields:
                    self.hold = True
                    return "AMBIGUOUS"
            target = fragments[0] if len(fragments) == 1 else n
            slot = vi.withdrawn_target(domain, target)
            if slot is None:
                slot = vi.withdrawn_target(domain, n)
            if slot is None and h(
                n, r"vua noi|vua ke|vua gui|vua nhac|vua bao|cuoi cung|sau cung|vua roi|gan nhat"
            ):
                slot = self.last_slot
            if slot is None:
                self.hold = True
                return "AMBIGUOUS"
            self._forget(slot)
            self.hold = False
            return "RETRACT"
        part = vi.focus(n) if edit else n
        # Prefer independent clauses to words in the product/job name.
        clauses = [vi.norm(z) for z in vi.re.split("[,.;!]", stripped)]
        resolved = {}
        for clause in clauses:
            if (
                (edit and "khong phai " in n)
                or vi.reported(clause)
                or h(clause, vi.CANCEL)
                or h(clause, r"giu (?:y|phan|chuyen)|chi giu|khong sua|con lai")
            ):
                continue
            k = vi.field(domain, clause)
            if k is None or vi.remove(clause):
                continue
            found = vi.value(domain, k, vi.focus(clause))
            if found and h(
                clause,
                r"da|lo|vua|chua|tu choi|khong|trot|van|roi|tru|rieng|doi sang|doi cho|doi nguoi|doi tai khoan|doi noi|da doi",
            ):
                if k in resolved and resolved[k] != found:
                    self.hold = True
                    return "CONFLICT"
                resolved[k] = found
        if len(resolved) == 2:
            if self.removed or any(
                i in self.facts and x != self.facts[i] and not edit for i, x in resolved.items()
            ):
                self.hold = True
                return "CONFLICT"
            for i, x in resolved.items():
                self._write(i, x)
            self.last_slot = None
            return "ANSWER"
        slot = vi.field(domain, part)
        if len(resolved) == 1 and not edit and not self.facts and not self.removed and not self.pending:
            slot = next(iter(resolved))
        if slot is None and edit:
            slot = vi.field(domain, n)
        if slot is None:
            if edit:
                self.hold = True
            return "AMBIGUOUS" if edit else "IGNORE"
        if not h(part, r"chua (?:gui|chuyen|tra|nop|cho|ung|cap|dong)") and h(
            part,
            r"hay khong|hay chua|hay la|hoac la|khong biet|con dang do du|dinh se|moi tinh|chua quyet|du dinh|chi dinh|tinh se|dang dinh",
        ):
            if edit:
                self.hold = True
            return "IGNORE"
        if slot in self.removed and not (
            h(
                n,
                r"xac nhan (?:lai|moi)|bo sung lai|khai lai|cho phep dung lai|xin khoi phuc|cap nhat lai",
            )
        ):
            return "WITHDRAWN"
        code = vi.value(domain, slot, part)
        if not edit and len(resolved) == 1 and slot in resolved:
            code = resolved[slot]
        if code:
            # A question, quotation or indirect repetition is not a new assertion.
            if (
                slot in self.facts
                and self.facts[slot] != code
                and not edit
                and not h(n, r"bay gio|vua|nay da|gio da|moi day|hien tai|xac nhan")
            ):
                self.hold = True
                return "CONFLICT"
            self._write(slot, code)
            if edit:
                self.hold = False
            return "ANSWER"
        if not edit and slot in self.facts:
            return "IGNORE"
        # Supersede a disputed value immediately, even if the provider declines.
        self.facts.pop(slot, None)
        self.pending.pop(slot, None)
        self.expect = slot
        if (
            slot not in self.removed
            and 9 <= len(part) <= 600
            and not h(part, vi.INJECT)
            and text == stripped
            and not vi.reported(part)
            and not vi.remove(part)
            and not h(part, r"chua dong y|chi cai|moi cai|dang doi|chua xac nhan|chua du thong tin")
            and not vi.PRIVATE.search(part)
        ):
            self.pending[slot] = part
            self.last_slot = slot
        return "PENDING"

    def _eligible(self):
        return (
            self.enabled is True
            and self.synthetic is True
            and self.consent is True
            and self.sent == 0
            and self.pending
            and not self.hold
            and self.topic
            and self.index.active
            and not self.index.revoked
            and not self.removed.intersection(self.pending)
        )

    def respond(self, resolve=None):
        with self.lock:
            if resolve is None or not self._eligible():
                return self._render()
            self.sent += 1
            revision = self.revision
            epoch = self.index.epoch
            q = Query(self.topic, tuple(sorted(self.pending.items())))
            self.status = "RESERVED"
        try:
            result = resolve(q)
        except Exception:
            result = None
        with self.lock:
            if (
                self.revision != revision
                or self.index.epoch != epoch
                or not self.index.active
                or not self.consent
                or not self.enabled
                or not self.synthetic
                or self.topic != q.topic
            ):
                self.status = "DISCARDED"
            elif (
                type(result) != dict
                or set(result) != set(self.pending)
                or not all(
                    type(i) is int and (x is None or (type(x) is str and x in SLOTS[q.topic][i]))
                    for i, x in result.items()
                )
            ):
                self.status = "FALLBACK"
            else:
                self.status = "ABSTAIN"
                for i, x in result.items():
                    if x and i not in self.removed and i not in self.facts:
                        self._write(i, x)
                        self.status = "APPLIED"
            return self._render()

    def _render(self):
        draft = {
            "topic": self.topic or "UNKNOWN",
            "facts": sorted(self.facts.values()),
            "mode": "CLARIFY",
            "reply": "Bạn muốn cập nhật chi tiết nào của chính mình?",
            "review": [],
            "publishable": False,
            "calls": self.sent,
            "status": self.status,
        }
        if not self.index.active or self.hold or not self.topic:
            return {**draft, "facts": []}
        if self.pending or self.expect is not None:
            i = self.expect if self.expect is not None else min(self.pending)
            draft["reply"] = GUIDES[self.topic]["questions"][i]
            return draft
        if not self.facts and not self.removed:
            return draft
        parts = []
        review = []
        if self.last == "RETRACT":
            parts.append("Đã bỏ thông tin bạn vừa rút khỏi phần tư vấn.")
        elif not self.facts:
            return draft
        for i in sorted(self.facts, reverse=self.topic == "RECOVERY"):
            card = self.index.retrieve(self.topic, self.facts[i])
            if card is None:
                return draft
            line, items = card
            parts.append(line)
            review.extend(items)
        return {
            **draft,
            "mode": "RETRACT" if self.last == "RETRACT" else "ANSWER",
            "reply": " ".join(parts),
            "review": review,
        }
