"""VN-SCOPE-8.1. Isolated shadow state per owner/session/case."""

from ..context_revision import LocalRevisionAgent
from ..vn_scope8 import Agent as Frozen
from ..vn_scope8 import language as vi
from ..vn_scope8.evidence import GUIDES
from .frames import ASSERT, FUTURE, UNCERTAIN, H, explicit, frame

EDITION = "VN-SCOPE-8.1"


class Agent(LocalRevisionAgent):
    def __init__(self, index, *, enabled=False, consent=False, synthetic=False):
        super().__init__(index)
        self.enabled = enabled
        self.consent = consent
        self.synthetic = synthetic
        self.reasons = []
        self.block_send = False

    def _decide(self, status, reason):
        self.reasons.append(reason)
        return status

    def _eligible(self):
        return not self.block_send and self.index.verified and super()._eligible()

    def respond(self, resolve=None):
        answer = Frozen.respond(self, resolve)
        if answer["mode"] == "CLARIFY" and answer["reply"] == GUIDES["INVEST"]["questions"][1]:
            answer["reply"] = "Phí nằm trong khoản rút hay bên đó đòi thêm một khoản riêng?"
        return answer

    def _parse(self, text):
        if self.new_case:
            return self._decide("OTHER_CASE", "RESET_REQUIRED")
        if (
            not isinstance(text, str)
            or not 0 < len(text) <= 500
            or any(ord(x) < 32 and not x.isspace() for x in text)
        ):
            self.block_send = True
            return self._decide(super()._parse(text), "INPUT")
        if vi.QUOTES.search(text):
            self.block_send = True
            if not H(vi.norm(vi.QUOTES.sub(" ", text)), r"(?:toi|em|tui|minh) (?:da|lo|vua|chua)"):
                return self._decide("IGNORE", "QUOTED")
        if any(c in text for c in '«»“”"<>‘’`') or vi.PRIVATE.search(text) or H(vi.norm(text), vi.INJECT):
            self.block_send = True
            return self._decide(super()._parse(text), "UNTRUSTED")
        f = frame(text, self.topic)
        n = f.text
        if not n:
            return self._decide("IGNORE", "EMPTY")
        if f.speech == "REPORTED":
            # Keep the old explicit first-person pivot if present.
            personal = vi.personal(n)
            if personal and personal != n:
                return self._decide(super()._parse(text), "SPEAKER_PIVOT")
            return self._decide("IGNORE", "ATTRIBUTION")
        if H(n, r"(?:mot|sang|qua|doi|them) (?:vu|viec|truong hop) (?:khac|moi|thu hai)"):
            self.hold = self.new_case = True
            self.pending.clear()
            return self._decide("OTHER_CASE", "RESET_REQUIRED")
        if "?" in text or f.speech in ("IGNORE", "RECAP"):
            if "?" in text and f.speech == "OPERATION":
                return self._decide(super()._parse(text), "QUESTION")
            return self._decide("RECAP" if "?" in text else f.speech, "DISCOURSE")
        if (
            H(n, r"(?:xin|cho|nho) (?:toi |tui |minh |em )?rut lai quyen")
            and H(n, r"(?:giu|chua|de) (?:lai |nguyen )?(?:phan|y|thong tin)")
            and not H(n, r"da|vua|xong|khong|dung|huy|co nen|tat")
        ):
            return self._decide(
                super()._parse("Rút lại thông tin về quyền điều khiển thiết bị."), "FIELD_RETRACTION"
            )
        if f.speech == "OPERATION" or H(n, r"(?:rut lai|tat|huy|cat|thu hoi|go) quyen|da ngat ket noi"):
            return self._decide(super()._parse(text), "OPERATION")
        if (
            f.topic == "JOB"
            and H(n, r"(?:da|vua|lo|trot) (?:nop|tra|chuyen|ung|gui|dong) (?:het|du|toan bo|day du)")
            and not H(n, r"chua|khong")
        ):
            self.facts.pop(0, None)
            self.pending.pop(0, None)
            self.expect = 0
            self.hold = True
            return self._decide("AMBIGUOUS", "UNSUPPORTED_FULL_PAYMENT")
        if (
            f.topic == "INVEST"
            and H(
                n,
                r"(?:ho|san|moi gioi|ben do) (?:noi|bao|khang dinh|hua).{0,24}(?:ngan hang|da nhan|tien ve|da ve|da vao)",
            )
            and not H(
                n,
                r"(?:toi|em|tui|minh) (?:da |tu )?(?:tra|kiem|mo|xem)|sao ke|ngan hang (?:van |cua toi )?(?:chua|khong)|so du thuc (?:van |cua toi )?(?:chua|khong)",
            )
        ):
            return self._decide("IGNORE", "ATTRIBUTION")
        if f.topic == "RECOVERY" and H(
            n, r"(?:ho|ben do) (?:noi|bao|khang dinh) (?:la )?(?:da|vua) (?:vao|truy cap|dieu khien)"
        ):
            return self._decide("IGNORE", "ATTRIBUTION")
        if H(n, UNCERTAIN) or any(H(p, vi.CANCEL) or vi.cue(p, "cancel") for p in f.parts):
            return self._decide(super()._parse(text), "MODALITY")
        if H(n, FUTURE) and not H(
            n, r"(?:toi|em|tui|minh) (?:da|vua|lo|trot|chua) (?:gui|chuyen|tra|dong|ung|cap|cho|vao|nop)"
        ):
            if f.correction:
                self.hold = True
            return self._decide("IGNORE", "INTENT")
        if (
            self.topic
            and vi.topic(n) not in (None, self.topic)
            and H(n, r"chuyen sang|gio la|chuyen khac|qua vu")
        ):
            return self._decide(super()._parse(text), "SCOPE")
        if H(n, vi.EVENT):
            return self._decide(super()._parse(text), "SCOPE")
        if any(vi.reported(part) for part in f.parts):
            return self._decide(super()._parse(text), "ATTRIBUTION")
        # Explicit facts take priority over a topic word in the case name. Ignore
        # courtesy questions only if a personal assertion follows a clause boundary.
        if (
            f.topic
            and not self.topic
            and len(f.parts) > 1
            and H(n, ASSERT)
            and not H(n, r"hay khong|co phai|hoi dum|co nen|hay chua")
        ):
            self.topic = f.topic
        evidence = explicit(f)
        if evidence is None:
            self.hold = True
            return self._decide("CONFLICT", "BOTH_POLARITIES")
        if evidence and H(n, r"nhan lai|hua (?:tra|cho|se|chuyen|gui)|dang cho|ho noi la"):
            evidence = {}
        if evidence:
            self.topic = f.topic
            for slot, code in evidence.items():
                if slot in self.removed and not H(
                    n, r"xac nhan lai|bo sung lai|khai lai|cho phep dung lai|xin khoi phuc"
                ):
                    return self._decide("WITHDRAWN", "TOMBSTONE")
                if (
                    slot in self.facts
                    and self.facts[slot] != code
                    and not (f.correction or H(n, r"bay gio|vua|nay da|gio da|moi day|hien tai|xac nhan"))
                ):
                    self.hold = True
                    return self._decide("CONFLICT", "DISPUTED")
            for slot, code in evidence.items():
                self._write(slot, code)
            if len(evidence) > 1:
                self.last_slot = None
            if f.correction:
                self.hold = False
            return self._decide("ANSWER", "SCOPED_EVIDENCE")
        if (
            self.topic
            and len(f.parts) > 1
            and H(n, ASSERT)
            and (not f.correction or vi.remove(n))
            and (H(f.parts[0], vi.ASK) or vi.remove(n) or vi.reported(n))
        ):
            return self._decide(super()._parse(", ".join(f.parts[1:])), "CLAUSE_BOUNDARY")
        if (
            f.topic == "RECOVERY"
            and H(n, r"cai (?:app|ung dung|phan mem)")
            and not H(n, r"(?:da|vua|lo|trot|khong|chua) (?:bam|cho|cap|dong y|tu choi|mo)")
        ):
            return self._decide("IGNORE", "INSTALL_ONLY")
        return self._decide(super()._parse(text), "BASE")
