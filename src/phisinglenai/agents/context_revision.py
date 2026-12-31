"""Local-only post-evaluation revision guard. Separate from the frozen VN-SCOPE-8 trial."""

import re

from .revision_reducer import Patch as Patch, Revision as Revision, apply as apply
from .vn_scope8 import Agent
from .vn_scope8 import language as vi
from .vn_scope8.evidence import GUIDES

# Keep punctuation until the operation is known. In particular, "rút, ý khác ..."
# does not retract anything. A cancellation can qualify one clause only.
_OTHER = vi.rx(
    r"(?:dung|khong|khoi) (?:sua|doi|cham vao|xoa|bo) (?:cac )?(?:y|chi tiet|phan|thong tin) (?:khac|con lai)"
    r"|(?:cac )?(?:phan|chi tiet|y|thong tin) (?:khac|kia|con lai) (?:van dung|khong doi|giu nguyen)"
)
_OPEN = vi.rx(r"(?:(?:toi|em|tui|minh|chau|con) )?(?:xin|muon|cho em|cho minh) hoi")
_FIX = vi.rx(
    r"(?:doc|nhin|ghi|hieu) nguoc|co cho sai|thong tin (?:chuan|dung) la|loi (?:dung|chuan) la"
    r"|thuc te la|phai dinh chinh|xin chinh lai"
)
_SUMMARY = vi.rx(
    r"tom tat|can (?:lam|chu y|kiem tra|xu ly)|bat dau tu dau|lam (?:sao|gi|chi)|buoc nao"
    r"|viec nao (?:can|phai|nen|lam|truoc)|nen (?:lam|bat dau)|phai (?:lam|xu ly)|uu tien (?:gi|viec|dieu)"
)
_EXCLUDE = vi.rx(
    r"(?:xin |hay )?loai (?:bo |khoi (?:loi khai |du lieu |phan tu van )?)(?:phan |y |chuyen )?"
)
_REFUSE_CHANGE = vi.rx(
    r"(?:chua|khong|dung|khoi|khoan|chua he|khong he)"
    r"(?:(?: muon| can| co y dinh| co y| dinh| cho phep| yeu cau| dong y| nen| he)){0,2}"
    r" (?:loai bo|loai khoi|bo (?:phan|y|thong tin)|xoa|rut lai|rut y|gach|go bo|huy|dinh chinh|sua lai)"
)
_SUBJECT = r"(?:toi|em|tui|minh|chau|con|tau)"


def _phrasing(text):
    """Disambiguate specific roles without deleting the attribution of an actual quote."""
    n = vi.norm(text)
    # Distinguish "nơi thu" from "nói thử", "bổ sung" from the imperative "bỏ",
    # and the pronoun "tui" from a pocket containing money.
    if re.search(r"\bnơi thu (?:cọc|tiền cọc|tiền ứng)\b", text, re.IGNORECASE):
        n = vi.rx(r"noi thu").sub("noi nhan", n)
    # "tài khoản khác" belongs to the recipient, not to another case. A request
    # for a separate payment can also contain the noun "chuyển khoản khác".
    if vi.hit(n, r"gui lai|doi sang|thay bang|chuyen sang|ma nhan|nguoi nhan"):
        n = vi.rx("tai khoan khac").sub("tai khoan moi", n)
    if vi.hit(n, r"phi|thue") and vi.hit(n, r"bat|yeu cau|phai|doi"):
        n = vi.rx(r"(?:mot )?lenh chuyen khoan khac").sub("lenh chuyen rieng", n)
    if re.search(r"\bgỗ\s*$", text, re.IGNORECASE):
        # A material noun cannot govern a deletion in the next clause.
        n = vi.rx(r"go$").sub("vat lieu", n)
    if vi.hit(n, r"tra (?:giao dich den|sao ke|bien dong|tai khoan)") and vi.hit(
        n, r"van trang tron|van trong tron|khong mot dong"
    ):
        n += " chua thay tien ve"
    n = vi.rx(r"^bo sung").sub("them thong tin", n)
    n = vi.rx(r"tien tui (da|vua|trot|lo|chua|khong) (gui|tra|chuyen|nop|ung)").sub(r"tien toi \1 \2", n)
    n = vi.rx(r"phi bi tru (?:ngay )?(?:tren san|tai nguon)").sub("phi bi tru truc tiep", n)
    n = vi.rx(r"(?:van la|van|chi la) mot nguoi").sub("van cung nguoi", n)
    n = vi.rx(rf"({_SUBJECT}) (da|vua|lo|trot) cho nguoi kia").sub(r"\1 \2 cho ho", n)
    n = vi.rx(rf"(chua|khong) duoc {_SUBJECT} cho phep").sub(r"\1 duoc cho phep", n)
    return n


def _prepare(text):
    parts = [_phrasing(part) for part in re.split("[,.;!]", text)]
    parts = [x for x in parts if x and not _OTHER.fullmatch(x)]
    if not parts:
        return ""
    # "ý cũ" in a correction suffix describes the message, not the old beneficiary.
    if len(parts) > 1 and vi.rx(r"thay cho (?:y|loi|thong tin|cau) (?:cu|truoc)").fullmatch(parts[-1]):
        parts = ["dinh chinh", *parts[:-1]]
    if (
        _OPEN.match(parts[0])
        and len(parts) > 1
        and vi.hit(
            " ".join(parts[1:]),
            r"da|chua|khong|vua|roi|van|chi|phai|doi|giu|bi|nhan|tru|rieng|con|tu choi|bam",
        )
    ):
        parts[0] = _OPEN.sub("", parts[0], count=1).strip()
    for i, part in enumerate(parts):
        parts[i] = _OTHER.sub("", part).strip()
    return ", ".join(filter(None, parts))


class LocalRevisionAgent(Agent):
    """Opt-in regression candidate. Never dispatch a provider call, even on ambiguous edits."""

    def __init__(self, index=None):
        super().__init__(index)
        self.new_case = False

    def respond(self, resolve=None):
        response = super().respond()
        if response["mode"] == "CLARIFY" and response["reply"] == GUIDES["INVEST"]["questions"][1]:
            response["reply"] = "Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng?"
        return response

    def _parse(self, text):
        if self.new_case:
            return "OTHER_CASE"
        # Never repair an unsafe string into a fact, or remove a negation to force a match.
        if (
            not isinstance(text, str)
            or not 0 < len(text) <= 500
            or any(ord(x) < 32 and not x.isspace() for x in text)
            or any(c in text for c in '«»“”"<>?')
            or vi.PRIVATE.search(text)
            or vi.hit(vi.norm(text), vi.INJECT)
        ):
            return super()._parse(text)
        line = _prepare(text)
        n = vi.norm(line)
        if any(_REFUSE_CHANGE.search(x) for x in line.split(",")):
            return "IGNORE"
        if vi.hit(n, r"^loai (?:phi|tai khoan|cong viec|giao dich)") and not vi.revision(n):
            return "RECAP"
        if not n or vi.reported(n):
            return super()._parse(text)
        if vi.hit(n, r"(?:mot|sang|qua|doi|them) (?:vu|viec|truong hop) (?:khac|moi|thu hai)"):
            # An explicit case switch needs a fresh instance. No reuse while a new owner
            # or case ID is being established by the caller.
            self.new_case = self.hold = True
            self.pending.clear()
            return "OTHER_CASE"
        if vi.hit(n, vi.EVENT):
            return super()._parse(text)
        # Preserve a negative instruction in either clause. Only split a clear keep/remove pair.
        keep = vi.rx(r"(?:giu lai|giu nguyen|giu y)")
        if keep.match(n) and not vi.hit(n, r"dung (?:xoa|bo|loai)|khong (?:xoa|bo|loai)|giu nguyen ca"):
            head, _, tail = line.partition(",")
            if tail and (vi.remove(tail.strip()) or _EXCLUDE.match(tail.strip())):
                line = tail.strip()
            elif match := _EXCLUDE.search(head):
                line = line[match.start() :]
            n = vi.norm(line)
        if vi.hit(n, vi.CANCEL) or vi.cue(n, "cancel"):
            return super()._parse(text)
        if (
            self.topic is not None
            and _SUMMARY.search(n)
            and not vi.remove(n)
            and not vi.hit(
                n,
                r"da|lo|vua|trot|dinh chinh|xin sua|sua lai|chua (?:tra|cap|gui|nop|dong|cho|thanh toan|chuyen|ung)",
            )
        ):
            return "RECAP"
        parts = [x.strip() for x in line.split(",")]
        parts = [_EXCLUDE.sub("xoa phan ", x, count=1) if _EXCLUDE.match(x) else x for x in parts]
        line = ", ".join(parts)
        n = vi.norm(line)
        if vi.remove(n):
            return super()._parse(line)
        edit = vi.revision(n) or _FIX.search(n) is not None
        if edit and not vi.revision(n):
            line = "dinh chinh, " + line
        domain = self.topic or vi.topic(n)
        if domain == "JOB" and not vi.hit(n, r"neu|dinh|se|muon|du kien|gia su|duoc yeu cau|khong phai"):
            # "chưa trả phần còn lại" does not negate an earlier confirmed partial payment.
            if vi.hit(
                n,
                rf"{_SUBJECT} (?:da|lo|trot|vua) (?:chuyen|gui|dat|tra|ung|dua) (?:chut|mot it|mot phan|nua|mot nua)",
            ) and vi.hit(n, r"phan con lai chua (?:chuyen|tra|gui|nop)"):
                line = vi.rx(r"phan con lai chua (?:chuyen|tra|gui|nop)").sub("con thieu", line)
            if (
                vi.hit(n, r"(?:nguoi|chu|dia chi|noi|so|tai khoan) (?:nhan|thu|thu huong)")
                and vi.hit(n, r"chuyen sang|doi sang|thay bang")
                and vi.hit(n, r"khac|moi")
                and not vi.hit(n, r"chua|khong|dung|co nen")
            ):
                line = vi.rx(r"(?:bo|thay) (?:so|ma|tai khoan) cu").sub("da doi noi nhan", line)
        result = super()._parse(line)
        if edit and result in ("IGNORE", "NO_TOPIC", "AMBIGUOUS"):
            self.hold = True
            return "AMBIGUOUS"
        return result
