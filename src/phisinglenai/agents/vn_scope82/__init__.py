"""VN-SCOPE-8.2. Resolve scoped evidence before the legacy parser and selective fallback."""

import re

from ..revision_scope import _CANCEL, _EDIT, _LIMIT, _OLD, _RETRACT, ScopedProposal
from ..vn_scope8 import language as vi
from ..vn_scope81 import Agent as Previous
from ..vn_scope81.frames import FUTURE, OTHER, REVISE, UNCERTAIN, H
from .events import PERSON, PLACE, extract

EDITION = "VN-SCOPE-8.2"
THIRD = r"(?:anh|chi|ban|co|chu|em) (?:ay|ta|minh|toi|ho|do|kia)|nguoi (?:nha|ban) (?:toi|ke|bao)|ho (?:ke|khoe|noi|bao|khang dinh) (?:la |rang )?(?:da|vua|tien da|ngan hang)|ke la|ke rang|chuyen cua|trich (?:nguyen van|dan|loi)"
SWITCH = (
    r"(?:mot|sang|qua|doi|them) (?:vu|viec|truong hop) (?:khac|moi|thu hai)|doi chu de|vu thu hai|nham vu"
)
HISTORY = r"khong phai .{0,54} ma|truoc (?:do|kia) .{0,58}(?:nhung|gio)|loi (?:cu|truoc) la"
JOB = r"xin viec|tuyen (?:nguoi|dung)|tim viec|ung tuyen|nhan viec|viec lam them|lam cong tac vien"
CHECK = (
    r"ben (?:dich vu|ho tro)|doi (?:lai )?tien (?:ho|giup)|thu hoi tien|lay lai tien|doi lai tien da mat"
)


def domain(n):
    if H(n, CHECK) and H(n, r"doi|thu hoi|bi lua|lay lai"):
        return "RECOVERY"
    if H(n, JOB):
        return "JOB"
    if H(n, r"dau tu|gop von"):
        return "INVEST"
    return vi.topic(n)


def target(topic, n):
    """References to a beneficiary and the payment itself are different objects."""
    if topic == "JOB":
        if H(
            n,
            r"(?:khoan coc|tien (?:dat )?coc|khoan ung) .{0,13}(?:da )?(?:tra|chuyen|nop)|(?:viec|chuyen|tinh trang) (?:ung|tra|nop|gui|chuyen|dong)",
        ):
            return 0
        if H(n, PLACE):
            return 1
    if topic == "RECOVERY":
        if H(n, r"quyen|thao tac|truy cap|dieu khien|cho phep"):
            return 1
        if H(n, r"thu lao|phi|tien cong|tien ho tro|tien dich vu"):
            return 0
    if topic == "INVEST":
        if H(n, r"phi|thue|phu thu"):
            return 1
        if H(n, r"nhan tien|khoan rut|thuc nhan|ngan hang|sao ke|tien da ve"):
            return 0
    return None


class Agent(ScopedProposal):
    def __init__(self, index, *, enabled=False, consent=False, synthetic=False):
        super().__init__(index)
        self.enabled, self.consent, self.synthetic = enabled, consent, synthetic

    def _eligible(self):
        return not self.disputed and Previous._eligible(self)

    def _parse(self, text):
        base = super()._parse
        if (
            self.new_case
            or not isinstance(text, str)
            or not 0 < len(text) <= 500
            or any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in text)
            or vi.PRIVATE.search(text)
        ):
            return base(text)
        # Folding "bổ sung" to "bo" before intent classification can delete a field.
        text = re.sub(r"\bb[ổo] sung\b", "thêm", text, flags=re.IGNORECASE)
        n = vi.norm(re.sub(r"\by chang\b", "giống như", text, flags=re.IGNORECASE))
        if H(n, vi.INJECT):
            return base(text)
        # A vendor's assertion, a request for access and a file transfer are
        # not evidence about the user's payment or permission.
        if H(
            n,
            r"(?:san|ben tuyen|nha tuyen dung|ben ho tro|nhom|ho|ben do) (?:noi|bao|khang dinh|tuyen bo|hua) (?:la |rang )?(?:(?:tai khoan|ngan hang|tien|toi|em|tui|minh|ho|ben do) .{0,23})?(?:da|vua) (?:ghi co|nhan|thu|vao|truy cap|chuyen|tra|nop|ung|gui|ve|cap|cho)",
        ) and not H(
            n,
            r"(?:nhung|con|ma) (?:toi|tui|em|minh)|tu (?:kiem|tra|mo)|sao ke|ngan hang (?:van )?chua|tien (?:van )?chua",
        ):
            return self._decide("IGNORE", "REPORTED_RESULT")
        if H(
            n,
            r"(?:da|vua|trot|lo) (?:gui|chuyen) (?:anh|ban chup|tap tin|file|giay|bien lai|thong tin|ho so|minh chung)",
        ) and not H(n, r"(?:nhung|con|ma|va) (?:toi |em |tui |minh )?(?:chua|da|vua)"):
            return self._decide("IGNORE", "DOCUMENT_ONLY")
        if H(
            n,
            r"(?:xin|de nghi|yeu cau|muon) (?:toi |tui |em |minh )?(?:cho phep|duoc|cap quyen|truy cap|dieu khien)",
        ) and not H(
            n, r"(?:toi|em|tui|minh) (?:chua|da|vua|khong)|tu choi|khong cho|nhat quyet|chua cho"
        ):
            return self._decide("IGNORE", "REQUEST_ONLY")
        if H(
            n,
            vi.EVENT
            + "|"
            + vi.CANCEL
            + r"|ong ban|anh cung|chi cung|chua kiem|loai khoi|tu choi .{0,25}(?:da|vua) cho|(?:sua|nham|chinh).{0,30}(?:vu|viec) tu choi",
        ):
            return base(text)
        if H(n, SWITCH + "|" + UNCERTAIN + "|" + FUTURE + "|" + HISTORY + "|" + OTHER) or H(
            n,
            r"hay la|hay khong|hoac la|tuong la|khong phai la|huy quyen|go quyen|da rut lai quyen|thu hoi quyen|tat quyen|ngat ket noi|co nen",
        ):
            return base(text)
        if H(n, r"(?:so|tai khoan|ma) .{0,32}thay bang .{0,20}cua nguoi khac"):
            n = n.replace("cua nguoi khac", "moi")
        if H(n, THIRD) or vi.cue(n, "outsider"):
            return base(text)
        topic = self.topic or domain(n)
        if not topic:
            return base(text)
        if (
            self.topic
            and domain(n) not in (self.topic, None)
            and H(n, JOB + "|dau tu|doi lai tien da mat")
        ):
            return base(text)
        drop = _RETRACT.search(n)
        edit = _EDIT.search(n)
        if drop and (not edit or drop.start() < edit.start()):
            if (
                _CANCEL.search(n[: drop.end()])
                or H(
                    n,
                    r"tat ca|toan bo|ca hai (?:y|phan|thong tin)|nhung (?:khong|chua)|(?:xin|co nen) rut lai quyen",
                )
                or not self.topic
            ):
                return base(text)
            tail = n[drop.end() :]
            field = _LIMIT.split(tail, maxsplit=1)[0].strip()
            field = re.split(
                r"\b(?:giu|nho y|chi luu|de y|giu nguyen|dung sua|cach (?:thu|tru|tinh))\b",
                field,
                maxsplit=1,
            )[0]
            if not H(
                tail,
                r"chi bo|dung bo ca hai|dung sua|thi (?:cu )?giu|hay chua|chuyen ho thu phi|dau moi thu|cho nhan khoan ung",
            ) and vi.remove(n):
                return base(text)
            slot = target(topic, field)
            if slot is None or H(field, r"va|lan|cung nhu") or _RETRACT.search(field):
                return base(text)
            self._forget(slot)
            self.hold = False
            return self._decide("RETRACT", "SCOPED_DELETE")
        correcting = bool(
            edit or H(n, REVISE + r"|xin sua|xac nhan lai|(?:toi|tui|minh|em) (?:lon|lan|nham)")
        )
        if correcting and H(n, r"(?:vu|chuyen|viec|loi|y) tu choi"):
            return base(text)
        if vi.remove(n) and not edit:
            return base(text)
        if (
            H(n, r"(?:moc thoi gian|ve thoi gian|thoi gian lien quan|thoi gian hoi)")
            and not H(n, r"chua|da|trot|vua|cap quyen|truy cap|chuyen khoan|nhan tien|nop phi")
            and not correcting
        ):
            return self._decide("IGNORE", "TIME_ONLY")
        if (edit and _CANCEL.search(n[: edit.end()])) or (vi.remove(n) and not correcting):
            return base(text)
        focus = n[edit.end() :] if edit else n
        if correcting:
            # Recent explicit assertion after a correction governs its own polarity.
            pivot = vi.rx(r"thuc ra|that ra|thuc te la").split(focus)
            focus = pivot[-1] if len(pivot) > 1 else focus
            focus = focus.replace("phan con lai sau", "so du sau")
            focus = _LIMIT.split(_OLD.split(focus, maxsplit=1)[0], maxsplit=1)[0].strip()
        if H(
            focus,
            r"me toi|bo toi|ban tui|ban em|chi toi|anh toi|ong anh|anh ay|co ay|ba con|ho ke|ho nhan la|dang cho|xin phep|duoc khuyen|tinh chuyen|(?:ho|ben do) nhac (?:toi|em|tui|minh) (?:chuyen|dong|tra)",
        ):
            return base(text)
        if not self.topic:
            lead = re.split("[,.;!]", text, maxsplit=1)
            if (
                len(lead) == 2
                and domain(vi.norm(lead[0])) == topic
                and not H(
                    vi.norm(lead[0]), r"da|chua|khong|vua|trot|lo|phi|thuong|nhan coc|tai khoan|quyen"
                )
            ):
                focus = vi.norm(lead[1])
        if H(focus, r"hay chua|tien da ve.*chua ve|khong phai (?:toi|em|tui|minh)"):
            return base(text)
        if topic == "JOB" and H(
            focus, r"(?:da|vua|lo|moi|trot) (?:chuyen|nop|dua|dong|ung|gui|tra) (?:het|du|toan bo|day du)"
        ):
            return base(text)
        if H(
            focus,
            rf"(?:ho|ben do|nhom|san) (?:bao|nhan|noi|gui|viet|khoe|nhac) (?:la |rang )?{PERSON} (?:da|lo|chua|khong)|(?:bao|ke|noi|nhan) la (?:da|chua)|khong muon|chua muon|chua dinh|khong dinh|khong dung|chua xac nhan",
        ):
            return base(text)
        evidence = extract(topic, focus)
        if evidence is None:
            return base(text)
        if not evidence:
            if not self.topic and topic != vi.topic(n) and H(n, JOB):
                self.topic = topic
            return base(text)
        for slot, code in evidence.items():
            if slot in self.removed and not H(
                n, r"xac nhan lai|them lai|khai lai|cho phep dung lai|xin khoi phuc"
            ):
                return self._decide("WITHDRAWN", "TOMBSTONE")
            if (
                slot in self.facts
                and self.facts[slot] != code
                and not (correcting or H(n, r"bay gio|vua|nay da|gio da|moi day|hien tai|xac nhan"))
            ):
                return base(text)
        self.topic = topic
        for slot, code in evidence.items():
            self._write(slot, code)
        if len(evidence) > 1:
            self.last_slot = None
        if correcting:
            self.hold = False
        return self._decide("ANSWER", "EVENT_REPLACE" if correcting else "EVENT_ASSERT")
