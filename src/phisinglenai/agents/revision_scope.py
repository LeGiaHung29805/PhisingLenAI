"""Local post-trial prototype. Resolve the scope of an operation before touching state."""

import re
from dataclasses import dataclass

from .vn_scope8 import language as vi
from .vn_scope81 import Agent
from .vn_scope81.frames import FUTURE, OTHER, UNCERTAIN, H

# Only the clause governed by a change verb is writable. Notes restricting the
# change to one field or referring back to the old wording are not new operations.
_EDIT = vi.rx(
    r"(?:dinh chinh|sua (?:lai|rieng|dung|giup|mot|thanh|phan|cho)|ke sai|nhin nham|noi nguoc"
    r"|noi lai cho dung|xin cap nhat|nho nham|go nham|thuc (?:te la|ra)|(?:toi|em|tui|minh) nham)"
)
_RETRACT = vi.rx(
    r"khong (?:con xac nhan|tinh (?:loi|phan|chuyen|viec|y))|dung (?:dung|tinh|lay) (?:thong tin|y|phan|loi)"
    r"|(?:xin |nho |cho )?(?:bo|xoa|go|gach|rut lai|xin rut|loai bo)(?: rieng| giup| ho| cho| toi| tui| minh| em| dum){0,3}"
    r" (?:phan|y|thong tin|chi tiet|du kien|loi khai|ve|doan|noi dung|viec|chuyen)"
)
_CANCEL = vi.rx(
    r"(?:dung|chua|khong|khoan|khoi)(?: co y| muon| dinh| can| nen| yeu cau| cho phep){0,3}"
    r" (?:rut|bo|xoa|gach|go|sua|loai)"
)
_LIMIT = vi.rx(
    r"(?:[,] | )?(?:con .{1,74}thi (?:cu )?giu|(?:cu |van )?giu (?:nguyen|lai|y|phan|chi tiet)"
    r"|dung (?:bo ca hai|sua y khac)|chi bo (?:cho do|muc do)|(?:phan|y|dieu|chi tiet) (?:kia|khac|con lai))"
)
_OLD = vi.rx(
    r"bo (?:cau|y|loi|cach noi) (?:cu|truoc) (?:ve (?:phan|diem|cho) (?:nay|do) )?"
    r"|(?:y|loi) (?:luc truoc|hoi nay|lan truoc) (?:ve|sai)|thay cho (?:y|loi) (?:cu|truoc)"
)


@dataclass(frozen=True)
class Change:
    slot: int | None
    remove: bool
    phrase: str


def field(topic, n):
    if topic == "JOB":
        # "Tôi chưa chuyển cho người nhận" describes payment, despite the noun.
        if H(
            n,
            r"(?:chua|khong|da|lo|trot|vua|moi)(?: he| co| tung| duoc){0,2} (?:gui|dua|chuyen|tra|ung|dong|dat|nop) (?:tien|mot|khoan|coc|phi|het|du|it|chut|tam)|tien .{0,30}chua (?:roi|di)|(?:viec|chuyen|tinh trang) (?:tra|nop|ung) tien|tien (?:dat )?coc da (?:tra|chuyen)",
        ):
            return 0
        if H(
            n,
            r"(?:dau moi|nguoi|vi|ten|cho|noi|ben|ma|tai khoan) (?:thu|nhan|thu huong)|thu huong|dia chi .{0,20}nop tien",
        ):
            return 1
    if topic == "RECOVERY" and H(
        n, r"thao tac|dieu khien|truy cap|cho phep vao|bam ho|mo quyen|cap quyen"
    ):
        return 1
    return vi.field(topic, n)


def change(topic, n):
    """Parse explicit operations independently of sentence punctuation and case IDs."""
    edit = _EDIT.search(n)
    drop = _RETRACT.search(n)
    if drop and (not edit or drop.start() < edit.start()):
        # Do not replace a proven single-clause parse. Split only when a competing
        # negative, a keep clause with preposed object, or an implicit withdrawal exists.
        if vi.remove(n) and not H(
            n, r"dung bo ca hai|khong tinh loi|con .{1,72}thi (?:cu )?giu|chua xoa"
        ):
            return None
        if _CANCEL.search(n[: drop.start() + len(drop[0])]) or H(
            n, r"ca hai (?:y|phan|thong tin)|tat ca|toan bo"
        ):
            return None
        tail = n[drop.start() :]
        limit = _LIMIT.search(tail, drop.end() - drop.start())
        target = tail[: limit.start()] if limit else tail
        if len(list(_RETRACT.finditer(target))) > 1:
            return None
        return Change(field(topic, target), True, target)
    if edit and not _CANCEL.search(n[: edit.end()]):
        if H(n, r"(?:loi|vu|viec|y) tu choi|doi nguoi nhan tin"):
            return None
        content = _OLD.split(n[edit.end() :], maxsplit=1)[0]
        content = _LIMIT.split(content, maxsplit=1)[0].strip()
        return Change(field(topic, content), False, content)
    return None


def polarity(topic, slot, n):
    """Only explicit evidence independent of optional model predictions."""
    if topic == "JOB":
        if slot == 0:
            if H(n, r"(?:da|vua|lo|trot|moi) (?:nop|tra|chuyen|ung|gui|dong) (?:het|du|toan bo|day du)"):
                return None
            if H(
                n,
                r"chua roi|chua (?:he )?(?:gui|chuyen|dat|tra|ung|nop|dua|dong)|(?:tien|khoan) .{0,18}(?:nam|con) (?:trong|o) vi",
            ) and not H(n, r"mot nua|dot dau|chua (?:gui|tra) not|phan con lai|chua (?:tra|dong) het"):
                return "UNPAID"
            if H(
                n,
                r"(?:da|lo|trot|vua|moi) (?:gui|tra|nop|chuyen|dong|ung|dua).{0,18}(?:dot (?:mot|dau)|phan ba|mot it|chut|mot phan|nua)|da dat truoc mot it",
            ):
                return "PART_PAID"
        elif H(
            n,
            r"truoc sau (?:deu |van )?mot|y chang|giong (?:nhu )?(?:luc|ban|hom) dau|tai khoan cu|khong thay doi|van nhu cu|dung vi .{0,25}ban dau",
        ):
            return "SAME"
        elif H(
            n,
            r"ma .{0,24}chu tai khoan moi|nguoi nhan .{0,24}khac|thay bang (?:so|tai khoan|ma) moi|doi (?:nguoi|vi|noi|cho|tai khoan)|thay (?:cho|nguoi|tai khoan) nhan",
        ) and not H(n, r"khong|chua"):
            return "CHANGED"
    if topic == "INVEST":
        if slot == 1:
            inside = H(
                n,
                r"(?:cat|tru|bot|khau tru|giam).{0,30}(?:lam phi|tien rut|minh rut|thu[e]|phi)|(?:lay|trich|bot) (?:ngay )?tu|phi .{0,16}lam giam|phi .{0,10}nam trong",
            )
            outside = H(
                n,
                r"(?:nop|gui|tra|dong|chuyen) (?:phi )?(?:rieng|them|ben ngoai|truoc)|(?:phi|thue) .{0,32}(?:vi rieng|giao dich khac|nop truoc|ngoai)|thue rieng|nap them",
            )
            if H(n, r"(?:khong|khoi|chang) (?:bat|phai|can) .{0,14}(?:gui|tra|nop|chuyen|nap)"):
                outside = False
            if inside != outside:
                return "FEE_DEDUCT" if inside else "FEE_EXTRA"
        elif H(n, r"ngan hang|sao ke|so phu|tai khoan|tien (?:that|rut)|thuc nhan"):
            if H(
                n,
                r"chua (?:co|thay|nhan|ve|vao|tang|ghi)|(?:trong|trang) tron|thi trong|van y nguyen|(?:khong|chang) (?:thay|co)|van trong",
            ):
                return "DISPLAY"
            if H(
                n,
                r"ghi co|thuc nhan roi|dong tien vao|da vao|da nhan ve|ve that|giao dich den da hien|da tang|bao co",
            ) and not H(n, r"chua|khong thay|chi bao|ho bao"):
                return "CREDITED"
    if topic == "RECOVERY":
        if slot == 0:
            if H(n, r"chua (?:nop|gui|chuyen|ung|tra|dong|thanh toan|dua)|con cam nguyen|khong ung phi"):
                return "FEE_UNPAID"
            if H(
                n,
                r"(?:da|vua|lo|trot) (?:chuyen|thanh toan|dong|tra|gui|dua|nop)|thu duoc tien phi|nhan duoc khoan phi|tien cong .{0,30}tra .{0,15}roi",
            ):
                return "FEE_SENT"
        elif H(n, r"tu choi|(?:khong|chua) (?:he |duoc )?(?:cho|cap|mo|dong y|bat|bam)"):
            return "ACCESS_DENIED"
        elif H(
            n,
            r"(?:da|lo|trot|vua) (?:dong y|trao|cap|bat|mo|cho|bam)|(?:ho|nhom|ben).{0,26} (?:dieu khien|vao|truy cap|thao tac).{0,35}roi",
        ) and not H(n, r"xin |yeu cau|ho bao|khong|chua"):
            return "ACCESS_GIVEN"
    return None


class ScopedProposal(Agent):
    """A post-trial local probe. Isolated from all frozen provider calls."""

    def __init__(self, index):
        super().__init__(index)
        self.disputed = set()

    def _eligible(self):
        return False

    def _write(self, slot, code):
        super()._write(slot, code)
        self.disputed.discard(slot)

    def _forget(self, slot):
        super()._forget(slot)
        self.disputed.discard(slot)

    def _render(self):
        reply = super()._render()
        if self.disputed:
            reply.update(
                facts=[], review=[], mode="CLARIFY", reply="Chi tiết nào cần thay và giá trị mới là gì?"
            )
        return reply

    def _parse(self, text):
        if (
            not isinstance(text, str)
            or self.new_case
            or not 0 < len(text) <= 500
            or any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in text)
        ):
            return super()._parse(text)
        # Preserve idioms before ASCII folding. "y chang" is an equality phrase,
        # while "chẳng" elsewhere negates an assertion.
        if not re.search(
            r"\b(?:không|chẳng|khong|ko|chưa|chua)\s+(?:giống\s+)?y chang\b", text, re.IGNORECASE
        ):
            text = re.sub(r"\by chang\b", "giống như", text, flags=re.IGNORECASE)
        n = vi.norm(text)
        # "nói, họ" is two clauses. An explicitly reassigned beneficiary is an
        # object of the bank instruction rather than the speaker of the next sentence.
        segmented = [vi.norm(x) for x in re.split(r"[,.;!]", text)]
        recipient = self.topic == "JOB" and H(
            n, r"(?:so|tai khoan|ma) .{0,32}thay bang .{0,20}cua nguoi khac"
        )
        if recipient:
            n = n.replace("cua nguoi khac", "moi")
        if (
            vi.PRIVATE.search(text)
            or H(n, vi.INJECT + "|" + OTHER + "|" + UNCERTAIN + "|" + FUTURE)
            or any(vi.cue(x, "reported") for x in segmented)
            or vi.cue(n, "outsider")
            or H(
                n,
                r"(?:mot|sang|qua|doi|them) (?:vu|viec|truong hop) (?:khac|moi|thu hai)|co nen|hay khong|hay chua (?:thi|nhi)|huy quyen|da rut lai quyen",
            )
        ):
            return super()._parse(text)
        if H(
            n, r"(?:chua|khong) (?:noi |chuyen |doi )?(?:sang |qua )?(?:vu|chuyen|truong hop) nao khac"
        ) and not H(n, r"da (?:tra|chuyen|gui|cap|cho)|dinh chinh|sua lai|xin rut"):
            return self._decide("IGNORE", "SAME_CASE")
        if not self.topic:
            # Keep online/channel adjectives out of the employment classifier.
            text = re.sub(r"\btr[uự]c tuy[eế]n\b", "qua mạng", text, flags=re.IGNORECASE)
            text = re.sub(
                r"^\S+ (?:đang|dang) (?:cần|can) (?:làm|lam) (?:rõ|ro) ", "", text, flags=re.IGNORECASE
            )
            return super()._parse(text)
        op = change(self.topic, n)
        if (
            not op
            or H(n, vi.FOREIGN)
            or op.slot is None
            or H(n, r"khong phai .{0,56} ma|hay la|nham vu|hinh nhu")
        ):
            return super()._parse(text)
        slot = op.slot
        if op.remove:
            self._forget(slot)
            self.hold = False
            return self._decide("RETRACT", "BOUNDED_RETRACT")
        if slot in self.removed:
            return self._decide("WITHDRAWN", "TOMBSTONE")
        code = polarity(self.topic, slot, op.phrase)
        if code:
            self._write(slot, code)
            self.hold = False
            return self._decide("ANSWER", "BOUNDED_REPLACE")
        # A failed revision must invalidate the disputed field before any fallback.
        self.disputed.add(slot)
        self.facts.pop(slot, None)
        self.pending.pop(slot, None)
        return super()._parse(text)
