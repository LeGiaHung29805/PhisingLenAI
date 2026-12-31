"""Vietnamese phrase evidence for the three weak VN-SCOPE-3 domains.

Input is a folded clause. A topic cue can open a case, whereas a fact alone
can only refine a case the caller has already resolved. The caller owns
speaker, quotation, uncertainty, event selection and confirmation.
"""

import re


_NO = r"(?:khong|ko|k|kh|khg|kg|hong|hem|hok|khum|chua|chx|ch|chang|cha|dau co|mo co|nao co)"
_NEG = rf"{_NO}(?: he| co| tung| dam| kip| duoc| thay| lan nao){{0,2}}"
_ME = r"(?:toi|minh|tui|tau|em|e|t|mk|to|chau|con|chi|anh|co|chu|bac)"
_DONE = r"(?:roi|rui|roy|r|xong|lun roi)"
_PAST = r"(?:da|vua|moi|trot|lo|da lo|da trot|co)"
_ACCOUNT = r"(?:(?:so )?tai khoan|stk|tk|so tk)"
_BANK = rf"(?:ngan hang|bank|nh|{_ACCOUNT})"
_PAY = r"(?:nop|dong|tra(?! loi)|chuyen(?: khoan)?|ck|gui|dua|thanh toan|bank)"
_FEE = r"(?:(?:(?:khoan|tien|dong|phan) )?phi|tien cong|thu lao|tien dich vu)"
_SCOPE = re.compile(
    rf"\b(?:{_NO}|khoi|mien|dung nen|chua can|tu choi|sap|se|dinh|du dinh|"
    r"neu|gia su|muon|tinh|chuan bi|nen|hay|can|phai|doi hoi|bat|keu|yeu cau|de nghi|"
    r"xin phep|nho|giuc|cho phep toi)(?: \w+){0,2}$"
)
_ORDER = re.compile(rf"\b(?:bao|doi|xin|nhac|huong dan|de nghi|keu) (?:{_ME} )?(?:lam on |hay )?$")


def _has(n, expr):
    return bool(re.search(rf"\b(?:{expr})\b", n))


def _affirmed(n, expr, *, action=False):
    """Reject a local modal/negative prefix, including before a completion cue."""
    for match in re.finditer(rf"\b(?:{expr})\b", n):
        before = n[:match.start()].rstrip()
        before = re.split(r"\b(?:nhung|con toi|con minh|thuc ra|hoa ra|ma gio|gio thi|va)\b", before)[-1]
        if action and _ORDER.search(before + " "):
            continue
        if not _SCOPE.search(before) and not re.match(r" (?:hay chua|hay khong|thi sao)\b", n[match.end():]):
            return True
    return False


def _topics(n):
    topics = set()
    if _has(n, r"(?:lay|doi|go|tim|cuu|kiem) lai (?:duoc |giup |ho |gium |dum )?"
               r"(?:(?:khoan|so|mon) )?(?:tien|von|coc|khoan bi)|"
               r"(?:thu hoi|truy thu|giai cuu) (?:lai |dung |cung |ho )?(?:khoan |so )?(?:tien|von|tai san)|"
               r"(?:go|cuu|mo khoa) (?:khoan )?tien (?:bi )?(?:treo|dong bang|mat|lua)|"
               r"(?:dich vu|nhom|ben|ben nhan|thue|nho|ho tro|phi|luat su|giup|hua) "
               r"(?:di )?doi (?:lai|tien|coc|khoan|no)|doi tien (?:ho|giup|gium|dum|thue)"):
        topics.add("RECOVERY")
    if _has(n, r"bi (?:lua|gat|chiem doat)|mat tien") and _has(n, r"nhan doi (?:tien|khoan|coc)"):
        topics.add("RECOVERY")
    if _has(n, r"dau tu|chung khoan|chung chi quy|co phieu|trai phieu|forex|crypto|quy mo|"
               r"(?:san|nhom|kenh) (?:giao dich|tai chinh|tien ao|tien so|bao lai|cam ket lai)|"
               r"rut (?:von|loi nhuan|tien lai)|rut lai (?:tren|tu|o) san|"
               r"rut (?:tien )?(?:tu|tren|khoi) san|nap von|gop von|chot loi|loi nhuan|lenh rut|phi rut"):
        topics.add("INVEST")
    if _has(n, r"ctv|cong tac vien|tuyen dung|thu viec|nhan viec|tuyen (?:nguoi|nhan vien|nhan su)|"
               r"(?:ben|nguoi|cho|nha|phia) tuyen(?! sinh| thang)|"
               rf"(?:ben|cho|nguoi|nhom) (?:thue|muon) {_ME}|"
               r"(?:viec(?: lam| them)?|kiem tien|lam them|khao sat) (?:online|tai nha|qua mang|tu xa|truc tuyen)|"
               r"(?:lam|nhan|chay|thuc hien) (?:nhiem vu|nv|don ao)|"
               r"(?:nhan|lay|an|huong) hoa hong|giu ca|ung tien cho viec|"
               r"(?:tien|khoan) ung(?! dung| ho)|ung (?:truoc )?(?:dc |duoc )?(?:mot phan|1 phan|dong nao|nua)"):
        topics.add("JOB")
    return topics


def _invest(n):
    facts = set()
    missing = (
        rf"{_BANK} (?:cua )?(?:{_ME} )?(?:van )?{_NEG} (?:nhan|bao co|ghi co|tang)|"
        rf"{_NEG} (?:ve|vao|vo|toi) (?:den |toi )?{_BANK}|{_NEG} (?:nhan|thay) (?:duoc |dc )?(?:tien|khoan) rut|"
        rf"tien (?:rut )?(?:van )?{_NEG} (?:ve|vao|vo)"
    )
    display = (r"(?:chi|moi|chi moi) (?:thay |co )?(?:hien(?: thi)?|nhay so|ghi nhan) "
               r"(?:tren|o|trong) (?:app|web|ung dung|man hinh|san|nen tang|trang|bang theo doi)")
    if _has(n, missing) or _affirmed(n, display):
        facts.add("DISPLAY")
    if _affirmed(n, rf"(?:da|moi|vua) (?:ve|vao|vo) (?:toi |den )?{_BANK}|"
                    rf"(?:tien|khoan rut) (?:da )?(?:ve|vao|vo) {_DONE}|"
                    rf"(?:da |vua |moi )?nhan (?:duoc |dc )?(?:(?:tien|khoan) rut|ve {_BANK})|"
                    r"da nhan (?:duoc |dc )?tien ve|"
                    rf"(?:bao co|ghi co) (?:dung )?(?:tien|khoan|lenh) (?:{_ME} )?rut|"
                    rf"(?:ngan hang|bank|so phu|sao ke) (?:da |vua )?(?:bao co|ghi co)|so du (?:da )?tang dung khoan"):
        facts.add("CREDITED")

    # A request to pay separately is a fact even if payment is still pending.
    if _affirmed(n, rf"(?:(?:bat|doi|keu|yeu cau|bao|giuc) (?:{_ME} )?(?:phai )?|phai )"
                    rf"{_PAY} (?:khoan |tien )?(?:(?:them|rieng)(?: mot khoan)?|{_FEE} (?:\w+ ){{0,5}}(?:truoc|rieng|ngoai|moi rut))|"
                    rf"{_PAY} (?:(?:them|rieng) (?:tien )?phi|{_FEE} (?:rieng|truoc|moi rut))|"
                    r"(?:doi|bat|yeu cau|thu) (?:mot khoan )?phi (?:rieng|ngoai)"):
        facts.add("FEE_EXTRA")
    if _affirmed(n, r"(?:khau |can |cat )?tru (?:tien )?(?:phi )?(?:thang|truc tiep|luon|san|"
                    r"(?:vao|vo|trong|tren|tu|khoi) (?:so |phan )?(?:lenh|tien rut|khoan rut|tien ve|tien loi))|"
                    r"khau tru (?:tien )?phi|phi (?:rut )?(?:bi |duoc |da )?khau tru"):
        facts.add("FEE_DEDUCT")
    return facts


def _job(n):
    facts = set()
    pay = rf"(?:ung(?! dung| ho| tuyen)|dat coc|coc|{_PAY})"
    part = r"(?:mot phan|1 phan|mot it|mot chut|mot nua|phan dau|nua|phan nao do)"
    partial = (rf"{pay} (?:truoc |duoc |dc |cho ho |tien |tien ung |tam ){{0,3}}{part}|"
               rf"{part} (?:tien |khoan )?ung (?:\w+ ){{0,6}}(?:da|vua|moi) {pay}")
    if _affirmed(n, partial, action=True):
        facts.add("PART_PAID")
    if _has(n, rf"{_NEG} {pay}(?! (?:them|not|tiep|het|du|phan con lai|phan sau|luong|phi))") \
            and not _has(n, r"phan con lai|cho du|con thieu|phan sau|tien con lai"):
        facts.add("UNPAID")

    who = rf"(?:{_ACCOUNT}|(?:nguoi|ben|noi|cho|dau|ten|thong tin) (?:thu huong|nhan))"
    change = r"(?:doi|thay doi|thay|chuyen sang|chuyen qua)"
    stable = rf"(?:{_NEG} (?:thay )?doi|giu nguyen|khong thay doi|(?:van |con |y ){{0,2}}nhu (?:cu|ban dau|luc dau|hom tuyen)|"
    stable += r"van la cai cu|van vay|van rua)"
    if _has(n, rf"{stable} (?:so )?{who}|{who} (?:\w+ ){{0,6}}{stable}|"
               rf"(?:van|nhan (?:qua|vao|vo)) (?:\w+ ){{0,6}}{who} (?:nhan |tien |ung |ben ){{0,4}}cu|"
               rf"{who} (?:nhan |tien |ung ){{0,4}}cu (?:tu dau|nhu cu)"):
        facts.add("SAME")
    changed = (rf"{change} (?:sang |qua |ra )?(?:mot |cai )?{who}(?! (?:cua toi|nhan luong))|"
               rf"{who} (?:moi|khac)|{who} (?:\w+ ){{0,7}}(?:da |vua |moi )?doi {_DONE}")
    if _affirmed(n, changed) and not _has(n, r"nhan luong|tra luong|tai khoan cua toi"):
        facts.add("CHANGED")
    return facts


def _recovery(n):
    facts = set()
    if _has(n, _FEE):
        if _has(n, rf"{_NEG} {_PAY}(?! (?:them|tiep|not|lan nua))"):
            facts.add("FEE_UNPAID")
        incoming = _has(n, rf"{_PAY} {_FEE} (?:lai )?(?:cho|ve) {_ME}|"
                           rf"(?:ho|ben (?:do|ay|kia)) (?:{_PAST} )?{_PAY} {_FEE}")
        paid = (rf"{_PAST} {_PAY} (?:cho (?:\w+ ){{1,4}})?{_FEE}|"
                rf"{_PAY} {_FEE} (?:\w+ ){{0,8}}{_DONE}|"
                rf"{_PAY} cho (?:ho|ben do|nhom do) {_DONE}")
        if not incoming and _affirmed(n, paid, action=True):
            facts.add("FEE_SENT")

    control = r"(?:dieu khien|truy cap|kiem soat|thao tac tren|vao may|remote)"
    boundary = rf"(?:{_NO}|xin(?! viec)|yeu cau|nhung|cho(?! nhan)|keu|de nghi)"
    recipient = rf"(?:(?!{boundary}(?: |$))\w+ ){{0,15}}"
    grant = rf"(?:cho {recipient}{control}|(?:cap|mo|bat|trao|giao) quyen)"
    if _has(n, rf"(?:{_NEG}|tu choi|khong dong y) {grant}|tu choi (?:yeu cau )?{control}"):
        facts.add("ACCESS_DENIED")
    given = (rf"{_PAST} (?:dong y )?{grant}|{grant} (?:\w+ ){{0,6}}{_DONE}|"
             rf"da duoc {_ME} {grant}|(?:ho|ben do) (?:da |vua )?{control} duoc {_DONE}")
    if _affirmed(n, given, action=True):
        facts.add("ACCESS_GIVEN")
    return facts


def detect(n: str) -> tuple[set[str], dict[str, set[str]]]:
    return _topics(n), {"INVEST": _invest(n), "JOB": _job(n), "RECOVERY": _recovery(n)}


if __name__ == "__main__":
    assert detect("chua giai ngan ho nhan doi coc")[0] == set()
    assert detect("viec online chx ung dong nao van la tk cu")[1]["JOB"] == {"UNPAID", "SAME"}
    assert detect("tui ung nua roi con lai chua gui them")[1]["JOB"] == {"PART_PAID"}
    assert detect("ho chua doi nguoi nhan")[1]["JOB"] == {"SAME"}
    assert detect("ho bat em nop phi rieng")[1]["RECOVERY"] == set()
    assert detect("ho da chuyen phi cho em roi")[1]["RECOVERY"] == set()
    assert detect("em chua cho nhom nay dieu khien may")[1]["RECOVERY"] == {"ACCESS_DENIED"}
    assert detect("ho xin dieu khien may tu xa")[1]["RECOVERY"] == set()
    assert detect("san bao tru thang vao lenh khoi nop rieng")[1]["INVEST"] == {"FEE_DEDUCT"}
    assert detect("chua ve bank ho bat minh dong phi rieng")[1]["INVEST"] == {"DISPLAY", "FEE_EXTRA"}
