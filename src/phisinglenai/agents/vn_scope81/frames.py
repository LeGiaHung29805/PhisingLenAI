"""Bounded event extraction. Separate discourse roles from the polarity of each fact."""

from dataclasses import dataclass

from ..context_revision import _prepare
from ..vn_scope8 import language as vi
from ..vn_scope8.evidence import GUIDES

H = vi.hit
ACTION = r"cap(?! nhat)|dat|dua|doi|tra|chuyen|ghi co|mo|bam|nhan|cho|nop|nop tien|truy cap|gui|rut|dong|ung|vao|duyet|thu|tru"
META = (
    r"(?:doc|xem|coi|luu|ra soat|tim) (?:lai |may |doan |cac |phan )*(?:tin nhan|doan chat|trao doi|hoi thoai|tin cu)"
    r"|dang noi la chuyen|chi muon kiem tra (?:dung |lai )?truong hop|cung (?:mot )?vu|cac y .{0,30}cung"
)
ASK = r"tom tat|viec nao can|buoc nao|huong xu ly|can lam gi|ra rang|tinh sao|nen lam gi|bat dau tu dau|nhac lai|uu tien gi|phai lam sao|xu ly sao"
ASSERT = rf"(?:da|chua|khong|vua|trot|lo|moi|xin|dung|van|duoc|bi)(?: he| the| kip| bam| cho| duoc| bi| lo| co| dong y){{0,3}} (?:{ACTION})"
REVISE = (
    r"thuc (?:ra|te)|that ra|dinh chinh|xin chinh|sua (?:lai|thanh|giup|ho|dum)|noi lai cho|co cho sai"
    r"|cap nhat (?:lai|cho|phan)|loi truoc|chinh lai|(?:noi|ke|doc|go|nho|bao|nhin) (?:lon|nguoc|nham|sai|trat)"
    r"|(?:em|toi|tui|minh|tau) (?:da )?nham|thay cho (?:y|loi)|thong tin (?:chuan|dung)|hoi nay .{0,12}nham"
)
OTHER = r"gia su|thi du|vi du|gia dinh (?:la|rang)|neu|nguoi ta ke|ke rang|gia thu|uoc gi|ke ho|trich loi|chi chep|chi la vi du|tinh huong mau"
DENY = r"chua|khong|chang|dau co|mo co|khoi|tu choi"
UNCERTAIN = r"chua (?:xac minh|kiem tra|chac|ro|biet)|khong (?:ro|nho|chac|biet)|chua nho|khong biet|chua quyet|co le|hinh nhu|co the la|khong dam chac"
FUTURE = r"(?:(?:toi|tui|em|minh|tau|chau|dang|moi|chi|van) (?:dinh|muon)|du tinh|mong|sap|se|du kien|tinh se|co nen)(?: se| sap| duoc| cho| moi| thu){0,2} (?:gui|chuyen|nop|tra|dong|ung|cho|cap|cai|bam|mo)"
FEE = r"phi|thue|le phi|phu thu|tien cong|thu lao|tien dich vu"
REAL = r"ngan hang|so phu|sao ke|bien dong|tai khoan (?:that|thuc)|so du thuc|tien thuc|giao dich den|nha bang"
REMOTE = (
    r"truy cap|dieu khien|thao tac|bam (?:ho|tren)|vao (?:may|dien thoai|thiet bi)|quyen|chia se man hinh"
)
RECIPIENT = r"thu huong|nguoi nhan|noi (?:nhan|thu|nop)|ma (?:nhan|qr)|tai khoan|ben nhan|cho nhan|vi nhan|dau moi|dia chi nhan"


@dataclass(frozen=True)
class Frame:
    text: str
    parts: tuple[str, ...]
    topic: str | None
    correction: bool
    speech: str


def frame(raw, current):
    """Do not join role/withdrawal keywords across a comma. Preserve quotation handling upstream."""
    # A payout predicate followed by a new subject is not a kinship marker.
    prepared = _prepare(raw)
    prepared = vi.rx(r"(?:lenh rut|san|he thong) (?:hien |bao )?da chi (?=toi |em |minh |tui )").sub(
        "san bao da thanh toan ", prepared
    )
    parts = tuple(p.strip() for p in prepared.split(",") if p.strip())
    n = " ".join(parts)
    topic = current or vi.topic(n)
    correcting = H(n, REVISE) or any(vi.revision(p) and not H(p, META) for p in parts)
    speech = "FACT"
    # A correction suffix alone is not an assertion. Resolve speaker before the field.
    if H(n, OTHER) or vi.cue(n, "reported") or (vi.cue(n, "outsider") and vi.reported(n)):
        speech = "REPORTED"
    elif H(n, ASK) and not H(n, ASSERT) and not any(vi.remove(p) for p in parts):
        speech = "RECAP"
    elif (
        H(n, META)
        and not H(n, ASSERT + "|" + FEE + "|" + REMOTE + "|" + RECIPIENT + "|coc")
        and not correcting
        and not any(vi.remove(p) for p in parts)
    ):
        speech = "IGNORE"
    elif any(vi.remove(p) for p in parts):
        speech = "OPERATION"
    return Frame(n, parts, topic, correcting, speech)


def investment(n):
    # Fee basis and actual receipt are orthogonal. A debit against proceeds is not
    # a demand for an extra transfer. Do not use the substring "tra" in "tra cuu".
    has_fee = H(n, FEE)
    debit = has_fee and H(
        n,
        r"(?:tru|khau tru|can tru|giu lai|trich|cat|bot|khau).{0,40}(?:tu|vao|ngay|thang|tren|truc tiep|trong|tai nguon|tien rut|khoan rut)|(?:phi|thue) (?:lai |bi |duoc |da )*(?:tru|khau tru)|(?:tru|cat) (?:luon )?phi",
    )
    separate = H(
        n,
        r"(?:chuyen|nop|dong|tra|gui|nap|thanh toan) (?:them|rieng|ngoai|truoc)|(?:phi|thue).{0,16}(?:tach rieng|ben ngoai|rieng|ngoai lenh|ngoai khoan)|(?:lam|tao) (?:mot )?lenh khac|phai nap",
    )
    if H(n, r"(?:chua|khong|khoi|chang)(?: can| phai| he){0,2} (?:dong|nop|gui|tra|chuyen|nap)"):
        separate = False
    if H(n, r"(?:chua|khong|chang)(?: bi| duoc| he){0,2} (?:tru|khau|can|trich|giu lai)"):
        debit = False
    if has_fee:
        if debit and separate:
            return "CONFLICT"
        if debit or separate:
            return "FEE_DEDUCT" if debit else "FEE_EXTRA"
    if H(n, REAL) and not has_fee:
        if H(
            n,
            r"(?:chua|khong)(?: thay| co| he| duoc| thay tien| co khoan| mot| khoan| nao| giao dich){0,4} (?:vao|ve|tang|ghi co|bao co|cong|phat sinh)|(?:ngan hang|so du|sao ke|so phu|giao dich den).{0,28}(?:van |con )?(?:trang tron|trong tron|dung yen|nhu cu|khong doi|bat dong)",
        ):
            return "DISPLAY"
        if H(
            n,
            r"(?:da |vua |thuc su )?(?:tang|cong them|cong tien|ghi co|bao co|nhay so|co but toan cong|cong dung|tien ve that)",
        ) and not H(n, DENY + "|ho bao|ho noi|ung dung bao|san bao|dang cho"):
            return "CREDITED"
    return None


def recovery(n):
    access = H(n, REMOTE) or H(n, r"chua cap|chua cho phep|khong cap")
    if access:
        if H(
            n,
            r"tu choi|(?:khong|chua)(?: duoc| co| he| bam| dong y| tung){0,3} (?:cho|vao|dieu khien|truy cap|cap|bam|dong y)",
        ):
            return "ACCESS_DENIED"
        if not H(n, DENY + "|yeu cau|bao toi|xin phep|chi cai|moi cai") and H(
            n,
            r"(?:da|trot|vua|lo|moi) (?:cho|cap|cho phep|bam dong y|mo quyen)|(?:truy cap|dieu khien|thao tac|vao may).{0,45}(?:duoc roi|thanh cong|duoc that)|(?:ho|ben do|nhom do) (?:da |vua )(?:vao|thao tac|truy cap|dieu khien)",
        ):
            return "ACCESS_GIVEN"
    if H(n, FEE) and not access:
        # The old loss and the payment for help have different beneficiaries.
        if H(
            n,
            r"(?:tien cong|thu lao|phi|tien dich vu).{0,30}(?:trong|nam o|con o) (?:tui|vi)|chi mat (?:khoan|tien) goc.{0,60}(?:chua|van con)|(?:chua|khong)(?: duoc| tung| he| co){0,2} (?:dong|tra|nop|chuyen|gui|ung)",
        ):
            return "FEE_UNPAID"
        if H(
            n,
            r"(?:da|vua) (?:nhan|thu)(?: duoc| xong)? (?:khoan |tien )?(?:phi|thu lao|tien cong)|(?:phi|thu lao|tien cong).{0,30}(?:da den|da toi|da qua|da vao|da duoc thanh toan)",
        ) and not H(n, DENY + "|nhan lai|ho hua|ho noi|ho bao"):
            return "FEE_SENT"
    return None


def employment(n):
    if H(n, RECIPIENT):
        if H(
            n,
            r"(?:khong|chua|chang)(?: he| tung| co| bi){0,2} (?:doi|thay|khac)|(?:van|y|nhu|dung) (?:la )?(?:cu|ban dau|luc dau|mot nguoi)|truoc sau van",
        ):
            return "SAME"
        if H(
            n,
            r"khac (?:ten|so|nguoi|han|ban dau|truoc|hoan toan)|(?:doi|chuyen) sang|(?:chu|ten|so|noi|tai khoan|nguoi nhan) (?:da |vua )?(?:thay doi|doi|moi|khac)",
        ) and not H(n, DENY):
            return "CHANGED"
    if H(
        n,
        r"(?:da|lo|trot|vua|moi) (?:gui|chuyen|ung|nop|dong|tra|dua) (?:duoc )?(?:mot |tam )?(?:it|nua|chut|phan|phan ba|phan tu|dot dau)|tra dot dau roi",
    ) and not H(
        n,
        r"chua (?:he )?(?:tra|chuyen|ung|gui|dong|nop).*(?:dong nao|phan nao|lan nao)|chi moi dinh|khong phai|chua tra het$",
    ):
        return "PART_PAID"
    return None


EXTRACT = {"INVEST": investment, "RECOVERY": recovery, "JOB": employment}


def explicit(f):
    """Use a scoped extractor only with sufficient evidence. Conflicts never vote by order."""
    if f.topic not in EXTRACT:
        return {}
    hits = {}
    for clause in f.parts:
        if H(clause, FUTURE) or H(clause, UNCERTAIN) or H(clause, vi.FOREIGN):
            continue
        if H(clause, r"khong phai|chu khong"):
            clause = vi.focus(clause)
        code = EXTRACT[f.topic](clause)
        if code == "CONFLICT":
            return None
        if code:
            slot = GUIDES[f.topic]["states"][code]["slot"]
            if slot in hits and hits[slot] != code:
                return None
            hits[slot] = code
    return hits
