"""Offline Vietnamese topic cues and candidate facts for nine dialogue groups.

Input is folded and tokenized. No session, subject or event is selected here.
Short replies may support several groups until the caller resolves the topic.
"""
from functools import lru_cache
import re


# "Y chang" means identical, whereas "chẳng" negates the next predicate.
NEG = r"(?:khong|hong|honk|hem|hok|hongg|ko|k|kh|khg|khum|chua|chx|ch|chwa|(?<!\by )chang|cha|dau co|nao co)(?: he| co| tung| bao gio| con)?"
DONE = r"(?:roi|rui|roy|ui|r|xong|xog|lun|luon|mat roi)"
PAST = r"(?:da|vua|moi|lo|trot|lo tay|vua moi|da lo)"
ME = r"(?:toi|minh|tui|to|tau|t|em|e|con|chau|chi|anh|min|mk)"
KIN = r"(?:nguoi nha|nguoi than|me|ma|ba|bo|cha|vo|chong|anh hai|anh trai|chi gai|em trai|em gai|con trai|con gai|co ruot|di|cau|chu|anh|chi|em|con|chau)"
SAY = r"(?:bao|noi|nhan lai|keu|nhan la|nhan rang|goi bao|tra loi|xac nhan|khang dinh|phan hoi)(?: lai| la| rang){0,2}"
ACCOUNT = r"(?:(?:so )?(?:tai khoan|tk)|stk|nguoi thu huong|nguoi nhan|ben nhan)"
PACKAGE = r"(?:kien|goi hang|buu kien|buu gui|buu pham|don hang)"
PHOTO = r"(?:anh|hinh|ban chup|ban scan|scan|file anh)(?: chup)?(?: giay to| ho so| cccd| can cuoc| hoc ba)?"
SEND = r"(?:gui|nop|chuyen|up|tai len|upload)"
PERM = r"(?:(?:quyen )?(?:tro nang|truy cap|dieu khien|kiem soat|accessibility)|quyen)"
LOGIN = r"(?:dang nhap|login)"
APPROVE = r"(?:phe duyet|duyet|dong y|chap thuan|chap nhan|cho phep|xac nhan)"
PRESS = r"(?:bam|an|nhan|chon|tich)(?: vao| nut| muc){0,2}"


@lru_cache(maxsize=256)
def _phrase(expr):
    return re.compile(r"\b(?:" + expr + r")\b")


def detect(n: str) -> tuple[set[str], dict[str, set[str]]]:
    def has(expr):
        return bool(_phrase(expr).search(n))

    def affirmative(expr, *, request=False):
        # Do not let a positive subphrase inside a denial, instruction or
        # hypothetical become evidence of a completed step.
        stop = rf"{NEG}|bo yeu cau|huy yeu cau" if request else rf"{NEG}|neu|se|dung co|truoc khi|yeu cau|bao phai"
        for m in _phrase(expr).finditer(n):
            prefix = n[:m.start()].rstrip()
            if not request and _phrase(r"(?:dinh|sap|muon)$").search(prefix):
                continue
            if _phrase(NEG).search(m[0]):
                continue
            if not _phrase(rf"(?:{stop})(?: \w+){{0,2}}$").search(prefix):
                return True
        return False

    bank, shop, delivery, edu, travel, loan, reward, public, social = (set() for _ in range(9))
    evidence = {
        "BANK": bank, "SHOP": shop, "DELIVERY": delivery, "EDU": edu,
        "TRAVEL": travel, "LOAN": loan, "REWARD": reward, "PUBLIC": public,
        "SOCIAL": social,
    }

    # Sending and receiving are separate observations. "Đã chuyển" by itself
    # does not imply a debit, and "đã nhận tin" does not imply a credit.
    recipient = r"(?:(?:ben|phia|dau|cho|nguoi) (?:nhan|kia|do|te|ban|thu huong)|nguoi ta|ho)"
    report = rf"(?:{recipient}(?: \w+){{0,6}} {SAY}|{recipient}|{SAY})(?: van| cung| thi| rang| la){{0,2}}"
    money = r"(?:tien|khoan|coc|so tien|bao co)"
    credit = rf"(?:(?:nhan|thay)(?: duoc| dc| du| du het)? {money}|co tien|duoc (?:cong|ghi co)|tien(?: \w+){{0,3}} (?:vao|vo|ve|toi|den))"
    if affirmative(r"(?:dang|con|van|cho|doi) (?:dang |duoc |cho |doi )*(?:xu ly|treo|pending|duyet lenh)|"
                   r"(?:lenh|giao dich|trang thai)(?: \w+){0,3} (?:bi treo|pending|dang cho)"):
        bank.add("PENDING")
    if affirmative(rf"(?:da|bi|vua|moi|bao|ngan hang|bank|nh) (?:bi )?(?:tru (?:tien|khoan|so du|vao|trong|khoi)|ghi no|bao no)|"
                   rf"(?:so du|tai khoan|tk|tien)(?: cua)?(?: {ME})? (?:da |vua )?(?:bi tru|da giam|da tru)|tru tien {DONE}"):
        bank.add("DEBITED")
    if has(rf"{report} {NEG} (?:{credit}|nhan(?: duoc| dc)?(?: dau| gi| mo)?$|thay$|vao|vo|ve)|"
           rf"{NEG} (?:nhan|thay)(?: duoc| dc)? (?:tien|khoan|bao co)|"
           rf"tien (?:van )?{NEG} (?:ve|vao|vo|den|toi) (?:tay )?{recipient}"):
        bank.add("NOT_RECEIVED")
    if affirmative(rf"{report}(?: da| co| vua| moi| vua moi){{0,2}} (?:{credit}|nhan(?: duoc| dc)? {DONE}|bao co)|"
                   rf"{report} (?:da|vua|moi) nhan(?: duoc| dc)?(?: dau| roi| nha| nhe| a)?$|"
                   rf"{report} tien (?:da |vua )?(?:vo|vao|ve|toi|den)|"
                   rf"{recipient} (?:da |vua )?(?:nhan duoc|nhan|thay tien) {DONE}"):
        bank.add("RECEIVED")

    refund = rf"(?:hoan|tra lai|nhan lai|nhan ve|nhan duoc|nhan|tien hoan|khoan hoan|tien ve)(?: lai| duoc| dc| co| tien| ve| moi| chi| da| {ME}){{0,4}}"
    if affirmative(rf"{refund} (?:(?:mot|1) (?:phan|it|nua)|phan nua|nua|thieu|50 phan tram)") or has(rf"{refund} {NEG} du"):
        shop.add("PART_REFUND")
    if affirmative(rf"{refund} (?:day du|du|het|tron|toan bo|100 phan tram)|(?:da |vua )?ve du (?:tien|roi|het)"):
        shop.add("FULL_REFUND")
    if affirmative(r"ngoai (?:san|app|ung dung|don)|(?:link|trang|web|duong dan) (?:gui )?(?:rieng|ngoai|khac|shop gui|ho gui)|"
                   r"(?:keu|bao|doi|chuyen|dan)(?: \w+){0,3} (?:qua|sang) (?:zalo|tin nhan rieng)", request=True):
        shop.add("OUTSIDE")
    if affirmative(r"(?:trong|tren|tai|tu) (?:don|san|app|ung dung)(?: cua)?(?: san| goc| mua| hang)?|"
                   r"(?:muc|nut) (?:hoan tien|tra hang|doi tra)", request=True):
        shop.add("IN_APP")

    if affirmative(rf"(?:hai|ba|bon|nam|sau|bay|tam|chin|muoi|[2-9]|nhieu|may|vai|hon mot|hon 1) {PACKAGE}|"
                   r"(?:don|kien|goi hang) (?:bi )?(?:trung ten|de lan|de nham|trung nguoi nhan)"):
        delivery.add("MULTIPLE")
    if affirmative(rf"(?:mot|1) {PACKAGE}|(?:chi|dung|co moi) (?:co )?(?:mot|1) don|(?:don|kien) (?:nay|ni) thoi") and not has(r"hon (?:mot|1)"):
        delivery.add("ONE")
    code = r"(?:ma|so van don|day so|ma vd|ma giao|ma kien|ma van don)"
    same = r"(?:an khop|khop|trung|giong|y chang|y het|y nhau|nhu nhau|dung (?:voi|het|ca|ma))"
    if has(rf"{NEG} {same}|het khop") or affirmative(rf"(?:sai|lech|khac|nham) {code}|{code}(?: \w+){{0,7}} (?:lech|sai|khac|mot dang mot neo)"):
        delivery.add("MISMATCH")
    elif affirmative(rf"{same}(?: voi)? (?:ma|phieu|don|app|nhau|het|khit)|{code}(?: \w+){{0,13}} (?:{same}|dung$)"):
        delivery.add("MATCH")

    # A kinship noun can itself contain a first-person pronoun, e.g. "mẹ em".
    kin = rf"(?:{KIN} {ME}|nguoi nha|nguoi than|me|ma|ba|bo|cha|vo|chong|anh trai|em trai|em gai|chi gai|anh hai)"
    signer = r"(?:(?:moi )?la (?:nguoi|ng) )?(?:dung ten|ky ten|di vay|dang ky vay)"
    owner = (r"(?:(?:nguoi dung ten(?: vay)?|nguoi vay|nguoi dang ky|ten nguoi vay)(?: van| chinh)? la|"
             r"(?:dung ten|ghi ten|mang ten)(?: cua)?|(?:hop dong|ho so|don vay|khoan vay)(?: nay| ni| vay)? (?:la )?cua)")
    if affirmative(rf"{kin} {signer}|{owner} (?:chinh )?{kin}|(?:vay|dang ky vay) (?:bang|duoi) ten {kin}"):
        loan.add("RELATIVE")
    elif affirmative(rf"{ME} (?:tu )?{signer}|{owner} (?:chinh )?(?!anh\b|chi\b){ME}|{ME} tu (?:di )?vay"):
        loan.add("OWN")
    if affirmative(r"(?:chi|moi) (?:co |nhan |duoc |tin |thong bao |bao ){1,5}duyet|cho giai ngan") or has(
            rf"{NEG} (?:duoc |co |nhan duoc )?(?:giai ngan|nhan tien|nhan khoan vay|tien vay)|"
            rf"(?:tien|tien vay|khoan vay) (?:van )?{NEG} (?:ve|vao|vo|toi|den)|{NEG} (?:thay|co) tien (?:ve|vo|vao)"):
        loan.add("NOTICE")
    if affirmative(rf"(?:tien vay|khoan vay|tien giai ngan)(?: \w+){{0,5}} (?:da |vua |moi )?(?:vo|vao|ve|nhan du) (?:du|tk|tai khoan|{DONE})|"
                   rf"(?:tien|khoan vay) (?:cung )?(?:da|vua) (?:ve|vao|vo|toi)|"
                   rf"{PAST} nhan (?:duoc |dc |du )?(?:tien vay|khoan vay|tien giai ngan)|"
                   rf"(?:da|vua) (?:vao|vo|ve) (?:tk|tai khoan)"):
        loan.add("DISBURSED")

    if affirmative(r"(?:nop|lam|dien|dang ky|gui|man) (?:giup|gium|dum|thay|ho(?! so))|"
                   r"(?:ho so|hs|nop|dang ky)(?: \w+){0,6} (?:thay|gium|giup|dum|ho(?! so)) (?:con|em|anh|chi|chau|nguoi|mot|dua|thang)|"
                   rf"(?:ho so|hs|don)(?: \w+){{0,4}} (?:cho|cua) (?:{kin}|con|chau)|"
                   rf"{kin} (?:la nguoi )?dung ten"):
        edu.add("PROXY")
    elif affirmative(rf"(?:cho|cua) (?:chinh|ban than) {ME}|(?:ho so|hs|don)(?: \w+){{0,7}} (?:la )?(?:cho|cua) {ME}|"
                     rf"{ME} (?:tu )?dung ten|(?:ghi ten|mang ten|dung ten) {ME}|{ME} tu (?:lam|nop|dang ky) (?:ho so|don)"):
        edu.add("SELF")
    if affirmative(rf"{PAST} {SEND} (?:may |cac |file )?{PHOTO}|{SEND} (?:may |cac )?{PHOTO}(?: \w+){{0,6}} {DONE}|"
                   rf"{PHOTO}(?: \w+){{0,5}} (?:da |vua |duoc |{ME} ){{1,4}}{SEND}|"
                   rf"chup {PHOTO} (?:roi|xong|va) {SEND}"):
        edu.add("DOC_SENT")
    elif has(rf"{NEG} (?:duoc |co )?{SEND} (?:{PHOTO}|di|cho ho)|{PHOTO}(?: \w+){{0,12}} {NEG} (?:duoc |co )?{SEND}") or affirmative(
            rf"(?:moi|chi) (?:chup|luu|giu|scan) (?:{PHOTO}|giay to|cccd|can cuoc)|{PHOTO} (?:van |con )?(?:nam|de|luu) trong may"):
        edu.add("DOC_LOCAL")

    booking = r"(?:phong|dat phong|dat cho|cho|don|ma|ten|booking|thong tin dat)"
    lookup = r"(?:tra|tim|kiem|tra so)"
    if has(rf"{NEG} (?:{lookup} )?(?:thay|ra|co)(?: \w+){{0,3}} {booking}|{lookup} (?:hoai |mai )?{NEG} (?:ra|thay)"):
        travel.add("ABSENT")
    elif affirmative(rf"{lookup} (?:thay|ra) (?:co )?{booking}|(?:xac nhan|ghi nhan) (?:da |co )*{booking}|"
                     rf"(?:xac nhan|bao|noi|tra loi)(?: \w+){{0,5}} (?:co|ghi nhan) {booking}|co ten(?: \w+){{0,2}} trong danh sach"):
        travel.add("FOUND")
    account = rf"{ACCOUNT}(?: nhan coc| thu coc| coc| nhan tien| thu tien)?"
    if has(rf"{NEG} (?:bi )?(?:thay doi|doi|thay) {ACCOUNT}|{account}(?: \w+){{0,4}} {NEG} (?:bi )?(?:doi|thay doi|khac)") or affirmative(
            rf"(?:giu nguyen|van dung|van ghi) {account}(?! moi)|{account}(?: \w+){{0,10}} (?:giu nguyen|van the|van la|y rua|y nhu cu|nhu cu|nhu ban dau|nhu (?:bua|hom|lan) truoc)|van (?:la )?{account} cu"):
        travel.add("UNCHANGED")
    elif affirmative(rf"(?:doi|doi sang|chuyen sang|thay) {ACCOUNT}|{account}(?: \w+){{0,4}} (?:doi|khac|moi)") or has(
            rf"{account} {NEG} (?:la|giong|trung)"):
        travel.add("SWITCHED")

    participation = r"(?:tham gia|du thuong|du thi|du(?! (?:tien|phi))|dang ky|quay so|quay thuong|boc tham|rut tham|gui ma|dien phieu|ghi ten|bo phieu)"
    if has(rf"(?:{NEG}|co bao gio|co he)(?: tung| he| lan nao| bao gio){{0,2}} {participation}"):
        reward.add("NO_ENTRY")
    elif affirmative(rf"(?:da|co|tung) {participation}|{participation} {DONE}|"
                     rf"(?:co|da|tung) (?:gui|dung|nhap|dien|nop)(?: \w+){{1,5}} du thuong|{ME} (?:tham gia|dang ky) (?:dot|chuong trinh|su kien)"):
        reward.add("ENTERED")
    if affirmative(r"(?:mua|dat|chot|len) them|(?:phai|bat|yeu cau|buoc)(?: \w+){0,2} (?:mua hang|dat don|chot don|mua san pham)", request=True):
        reward.add("BUY_MORE")
    if affirmative(r"(?:tra|dong|nop|thu|doi|gui|chuyen|ck|thanh toan) (?:truoc |them |tien ){0,2}(?:phi|phsi|cuoc|tien ship)|"
                   r"phi (?:nhan qua|nhan giai|van chuyen|ship) (?:thi )?phai", request=True):
        reward.add("PAY_FEE")

    enable = rf"(?:cap|bat|mo|cho|cho phep|dong y cap) (?:app |ung dung |no |ho |xai |su dung ){{0,3}}{PERM}"
    if affirmative(rf"{PAST} (?:vo |vao |{PRESS} )?{enable}|{enable}(?: \w+){{0,6}} {DONE}|"
                   rf"{PERM} (?:da |dang |duoc ){{1,3}}(?:bat|mo|cap)|gat sang bat|cai(?: \w+){{0,10}} va {enable}"):
        public.add("GRANTED")
    elif has(rf"{NEG} (?:{enable}|cho phep|cho dieu khien)|{PERM}(?: \w+){{0,7}} {NEG} (?:bat|cap|mo|cho)|"
             rf"(?:yeu cau|doi|xin|bao|keu|bieu|hoi|phai)(?: \w+){{0,4}} {PERM}|tu choi {enable}"):
        public.add("REQUESTED")
    install = r"cai(?: dat)?"
    if affirmative(rf"(?:{PAST}|co) {install}(?! dat lai)|{install} (?:vo may |vao may |tren may )?(?:{DONE}|thanh cong)|"
                   rf"(?:app|ung dung|tep|apk) (?:da )?duoc cai|hoan (?:tat|thanh) cai dat"):
        public.add("INSTALLED")
    elif affirmative(r"(?:moi|chi) (?:tai|download|down|luu) (?:tep|file|app|apk|ung dung|ve|xuong|bo cai)|"
                     r"tai (?:ve|xuong) (?:thoi|thui)") or has(rf"(?:tai|download|down|tep|file|apk)(?: \w+){{0,14}} {NEG} cai"):
        public.add("DOWNLOADED")

    scan = r"(?:quet|scan)"
    if affirmative(rf"{PAST} (?:{PRESS} )?(?:{APPROVE}|cho) (?:phien |yeu cau |cho |may kia |may khac ){{0,3}}{LOGIN}|"
                   rf"{PRESS} (?:{APPROVE}|{LOGIN})(?: luon| cho may khac| cho may kia)? (?:{DONE}|{LOGIN})|"
                   rf"(?:duyet|cho phep|cho|dong y|chap thuan) {LOGIN} {DONE}|{LOGIN} (?:da )?duoc duyet|"
                   rf"{scan}(?: \w+){{0,4}} (?:roi|xong|va) (?:{PRESS} )?(?:{APPROVE}|cho)"):
        social.add("APPROVED")
    elif affirmative(rf"(?:{PAST}|chi) {scan}|{scan} (?:ma |qr |ma qr )?(?:thoi|thui|xong|roi|r)|"
                     rf"dung (?:lai )?o buoc {scan}") or has(rf"{scan}(?: \w+){{0,20}} {NEG} (?:{PRESS}|{APPROVE}|cho)"):
        social.add("SCANNED")
    if has(rf"{NEG} (?:tung |gui |loi |nhan ){{0,3}}nho|(?:phu nhan|bac bo) (?:loi|viec|da|co|tin nhan)|"
           r"nho(?: \w+){0,9} (?:hoi nao dau|luc nao dau|bao gio dau)"):
        social.add("DENIED")
    elif affirmative(rf"(?:co|da) (?:nhan |gui loi )?nho|(?:dung la|chinh|xac nhan)(?: \w+){{0,3}} nho|xac nhan loi nho"):
        social.add("AGREED")

    # Topic selection needs stronger anchors than a possible follow-up.
    anchors = {
        "BANK": r"giao dich|lenh (?:ck|chuyen|thanh toan|coc)|khoan chuyen|ck mua|bien dong so du|tru (?:tien|khoan)",
        "SHOP": r"hoan (?:tien|hang|don|du|mot|co|dc|duoc|het|trong|ngoai)|(?:tien|khoan|duoc|dc) hoan|ngoai san|san mua sam|ung dung (?:cua )?san|tra hang|doi tra|shopee|lazada|tiki|tiktok shop",
        "DELIVERY": rf"van don|ma giao(?! dich)|ma chuyen giao|giao hang|shipper|buu cuc|buu ta|buu gui|buu kien|kien hang|phi giao|ship (?:goi|bao)|(?:mot|1|hai|[2-9]|ba|bon|may|vai|nhieu) {PACKAGE}",
        "EDU": r"hoc bong|tuyen sinh|tuyen thang|xet tuyen|du hoc|nhap hoc|nha truong|giao vu|phong dao tao|ky tuc xa|truong noi tru|(?:the|cong|ma) sinh vien|(?:ho so|hs|dang ky|nop don|ghi danh) (?:xin |vao |thi )?(?:hoc|thi|lop|truong|lien thong|chung chi|cao hoc)|hoc nghe",
        "TRAVEL": r"khach san|ks|le tan|homestay|home stay|nha nghi|nghi duong|resort|booking|agoda|airbnb|(?:giu|dat|coc|book|kiem|thue) phong(?! tro)|(?:tai khoan|tk|stk) (?:thu |nhan )?coc|ky trang mat",
        "LOAN": r"vay (?:mua|de|von|tien|online|nong|tin chap|tra gop|hoc|mo|sua)|(?:khoan|nguoi|ten|giay|tien|ho so|app|don|hop dong|cho) vay|giai ngan|han muc tin dung",
        "REWARD": rf"(?:du|trung|quay|linh|nhan) thuong|(?:bao|noi) (?:{ME} )?trung(?! voi| ma| nhau| khop)|(?:nhan|trung|linh|giao) (?:qua|giai)|quay so|boc tham|rut tham|minigame|mini game|giveaway",
        "PUBLIC": r"(?:dich vu|dv) cong|vne ?id|vssid|bhxh|bao hiem xa hoi|dinh danh dien tu|etax|(?:co quan|can bo|cuc) thue|(?:app|ung dung) (?:dvc|thue|ho khau|ho chieu)|cap lai bang lai|tra phat nguoi",
        "SOCIAL": r"binh chon|bau chon|binh bau|vote|nho bau|bau cho|ma bau|bo phieu(?! du thuong)|(?:duyet|phep|quyen|phien|cho|xac nhan) dang nhap|dang nhap (?:bang )?qr|facebook|messenger|mang xa hoi",
    }
    topics = {topic for topic, expr in anchors.items() if has(expr)}
    if not topics and has(r"ngan hang|chuyen (?:tien|khoan)"):
        topics.add("BANK")
    if bank and has(r"tien|khoan chuyen|nhan coc|lenh|so du|nhan (?:dc |duoc )?khoan|ben nhan|nguoi thu huong") and not topics.intersection({"LOAN", "SHOP", "TRAVEL"}):
        topics.add("BANK")
    if travel and has(r"coc|dat cho|dat phong"):
        topics.add("TRAVEL")
    return topics, evidence
