"""Positive evidence for each field, separated from the operation and speaker."""

from ..vn_scope81.frames import FEE, RECIPIENT, H

PAY = r"(?:tra|nop|dua|gui|chuyen|ung|dat|dong(?! y)|thanh toan)"
PERSON = r"(?:toi|em|tui|minh|tau|chau|con)"
NEG = r"(?:chua|khong|dau co|mo co)(?: he| tung| co| kip| duoc| muon){0,2}"
DONE = r"(?:da|vua|trot|lo|moi|co)(?: lo| duoc| trot| tu){0,2}"
PLACE = RECIPIENT + r"|(?:vi|ben|dau moi|so|ten|diem|noi|nguoi|chu) (?:thu|nhan|tai khoan)|ma thanh toan"
REAL = r"tai khoan van|so phu|sao ke|ngan hang|nha bang|so du thuc|tai khoan (?:thuc|that)|tien that|bien dong so du"
DEVICE = r"thiet bi|may|dien thoai|tu xa|truy cap|dieu khien|thao tac|bam ho|quyen"
PART = r"(?:mot |vai |dot |chung |duoc |chua toi |gan |ti |co |tam ){0,3}(?:phan|nua|it|chut|dot (?:mot|dau)|ky dau|lan dau|phan ba|phan tu)"
AMOUNT = (
    FEE
    + r"|thu lao|cong (?:doi|lay)|tien (?:xu ly|ho tro|mo ho so|nhan ho)|khoan moi|dich vu|ben ho tro|doi ho|nguoi (?:nhan|giup)|nhom (?:nhan|do)"
)


def job(n):
    paid = H(
        n,
        rf"{PAY} (?:khoan |truoc )?{PART}|{PAY} .{{0,20}}(?:van|con) (?:no|thieu|lai mot phan|doi dot sau)",
    )
    negative = H(
        n,
        rf"{NEG} {PAY}(?! (?:het|not|du|tron|phan con|dot (?:sau|hai)|lan hai|tiep))|(?:tien|coc).{{0,26}}chua (?:roi|di khoi)|(?:tien|coc).{{0,27}}(?:nam|con) (?:trong|o) vi",
    )
    if negative and H(
        n, rf"{NEG} {PAY} (?:du |ca |mot |bat ky )?(?:mot |chut |phan )?(?:phan|dong|it|chut|nua)"
    ):
        paid = False
    if paid and not H(n, rf"{NEG} {PAY} (?:truoc )?{PART}"):
        yield 0, "PART_PAID"
    if negative and not (paid and H(n, r"con (?:mot )?nua chua|con lai chua|dot sau chua")):
        yield 0, "UNPAID"
    if not H(n, PLACE):
        return
    stable = H(
        n,
        r"(?:khong|chua) (?:he |co |tung )?(?:thay (?:doi )?|doi)(?! y)|van (?:giu |la |dung |mot |y |giong |nhu |nguyen |trung |cung |theo )|(?:truoc sau|tu dau).{0,21}(?:deu |van |chi )?(?:mot|nhu nhau)|(?:giong|y het|trung) (?:nhu |voi )?(?:hom|luc|tin|lan|ban|ban dau|cu)|(?:van )?la (?:nguoi|ben) trong tin dau|(?:van|chi) mot (?:nguoi|dau moi)",
    )
    changed = H(
        n,
        r"(?:doi|thay) (?:sang |qua |lai )?(?:cho|noi|ma|tai khoan|ten|so|vi|dau moi|nguoi|ben|diem) (?!nhan tin)|(?:bi|da|vua|moi) (?:doi|thay)(?: bang| sang| roi)|thay (?:cho )?(?:so|ma|vi|ten|tai khoan) .{0,22}cu|(?:thu huong|nhan|ten|so|tai khoan|vi).{0,27}(?:khac|moi thay|thay bang)|khong (?:con )?(?:giong|trung|phai la|nhu) .{0,17}(?:dau|cu|truoc)",
    )
    if changed and not H(n, rf"{NEG} (?:doi|thay)|khong khac|doi y|doi nguoi nhan tin"):
        yield 1, "CHANGED"
    elif stable and not H(n, r"khong (?:con |he )?(?:giong|nhu|trung)|van (?:doi|thay)|khong phai"):
        yield 1, "SAME"


def invest(n):
    cost = H(n, FEE)
    if (
        cost
        and H(
            n,
            r"khau tru|can tru|tru (?:vao|tu|truc tiep|ngay|phi|thue)|(?:trich|bot|tru|cat|giu lai|lay) (?:ngay |mot it |phi |tien phi |thue )?(?:trong|tu|lam phi|tien rut)|(?:nam|tinh|tru) (?:san )?trong|lam giam|so tien con lai",
        )
        and not H(n, r"(?:khong|chua) (?:duoc |he )?(?:tru|khau tru|trich|bot)")
    ):
        yield 1, "FEE_DEDUCT"
    separate = (
        cost
        and H(
            n,
            r"chuyen rieng|(?:nop|chuyen|tra|dong|nap|gui) (?:them|truoc|ngoai)|(?:vi|tai khoan|ma|giao dich|khoan) .{0,20}khac|(?:phi|thue|rut|lenh|dong|chuyen|giu|khoan|vi|tien|muc) rieng|tu ngoai|ben ngoai|nap .{0,18}truoc",
        )
    ) or H(
        n,
        r"(?:doi|bat|yeu cau|phai) (?:chuyen|nap|dong|gui|nop) (?:rieng|them).{0,41}(?:rut|duyet|thong lenh)",
    )
    if separate and not H(
        n,
        rf"khoi (?:tra|dong|nap|nop)|{NEG} (?:phai |bat |can |yeu cau |{PERSON} ){{0,3}}{PAY}|{NEG} (?:can |phai )?nap",
    ):
        yield 1, "FEE_EXTRA"
    real = H(n, REAL)
    if real and H(
        n,
        r"(?:chua|khong) (?:co|ghi co|nhan|ve|bao|tang|vao|thay|cong)|(?:van |thi )?(?:trong|y nguyen|khong doi)$|(?:van|con) y nguyen|thi trong|khong co but toan",
    ):
        yield 0, "DISPLAY"
    elif (
        real
        and H(
            n,
            r"da (?:ve|vao|ghi co|cong|nhan ve|bao co|tang)|(?:giao dich den|tien vao|dong tien vao|khoan rut vao)|(?:tang|co) dung|thuc nhan roi|rut duoc that|ghi co (?:dung|khoan)",
        )
    ) or H(n, r"khoan rut .{0,22}da (?:ve|vao) that|nhan duoc khoan rut .{0,24}tai khoan (?:that|thiet)"):
        yield 0, "CREDITED"


def recovery(n):
    if H(n, AMOUNT):
        if H(n, rf"{NEG} {PAY}|(?:phi|tien cong).{{0,33}}(?:con cam|van giu|con giu|nam trong vi)"):
            yield 0, "FEE_UNPAID"
        if H(
            n,
            rf"{DONE} {PAY}|da nhan duoc (?:khoan )?(?:tien |phi)|thu duoc (?:tien )?phi|{PAY} (?:tien cong|phi) .{{0,19}}roi",
        ) and not H(n, rf"{NEG} {PAY}|da (?:chuyen|gui) (?:anh|file|giay|thong tin|ho so)"):
            yield 0, "FEE_SENT"
    if H(n, DEVICE):
        if H(
            n,
            rf"{NEG} (?:bam |dong y |duoc |{PERSON} ){{0,3}}(?:cho|mo|cap|bat|co quyen|dong y|bam)|tu choi",
        ):
            yield 1, "ACCESS_DENIED"
        elif H(
            n,
            rf"{DONE} (?:bam dong y|bam cho phep|dong y|mo quyen|cho phep|trao quyen|cap quyen|bat quyen|cho .{{0,39}}(?:vao may|dieu khien|bam ho|thao tac|truy cap))|da (?:vao duoc|dieu khien|thao tac|truy cap) .{{0,39}}roi|(?:mo quyen|cho .{{0,25}}dieu khien).{{0,36}}roi",
        ):
            yield 1, "ACCESS_GIVEN"


PARSERS = {"JOB": job, "INVEST": invest, "RECOVERY": recovery}


def extract(topic, n):
    values = {}
    for slot, code in PARSERS[topic](n):
        if values.setdefault(slot, code) != code:
            return None
    return values
