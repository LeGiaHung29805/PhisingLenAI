"""Vietnamese clause policy. Search proposes candidates, it cannot establish polarity."""

import re
from functools import lru_cache


@lru_cache(maxsize=768)
def rx(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b")


def has(n, pattern):
    return bool(rx(pattern).search(n))


NO = r"(?:chua|khong|chang|cha|hong|hem|chx|ko|hok|dau co|nao co|mo co)"
ME = r"(?:toi|tui|minh|em|to|tau|con|chau|t|m|e|anh|chi)"
NEG = rf"{NO}(?: co| he| tung| kip| thay| duoc| dam| bam| dong y| muon){{0,3}}"
DONE = r"(?:da|vua|trot|lo|moi|co|da lo|da trot)"
BANK = r"(?:(?:tai khoan|ngan hang|bank|so phu|sao ke|tai khoan ngan hang|vi ngan hang))"
CASH = r"(?:nap|chuyen(?: khoan)?|gui|dua|tra(?! loi)|thanh toan|dong|nop|chuyen di|chi)"
FEE = r"(?:phi|tien phi|thu lao|tien ho so|tien cong|cong|tien dich vu|tien ho tro|phi dich vu)"
ACC = r"(?:tai khoan|vi nhan|dia chi vi|so vi|chu vi|chu tai khoan|nguoi huong|nguoi thu huong|dau nhan|noi nhan|cho nhan|ben nhan|nguoi nhan|noi thu|cho thu|dau thu|ben thu|so nhan|ten nguoi nhan)"
CONTROL = r"(?:dieu khien|truy cap|remote|thao tac|vao may|vo may|tu bam|bam ho|su dung may|kiem soat|quyen tren may|cam may|dung may|re chuot)"
HOLD = rf"(?:{NEG}|chua kip|sap|se|dinh|du tinh|neu|tinh|muon|du dinh|chi moi tinh|truoc khi|de nghi|xin|doi|keu|giuc|yeu cau|bao phai|bat|nen|phai)"
BREAK = r"\b(?:nhung|chu|tuy nhien|thuc te|hoa ra|con toi|con tui|rieng toi|ma gio|va|gio thi|sau do)\b"


def affirmed(n, pattern, *, order=True):
    for match in rx(pattern).finditer(n):
        prefix = re.split(BREAK, n[: match.start()].strip())[-1].strip()
        guard = HOLD if order else rf"(?:{NEG}|dung|khong phai|khoi|neu|gia su)"
        if has(prefix, rf"{guard}(?: \w+){{0,2}}$"):
            continue
        if re.match(r" (?:hay khong|hay chua|thi sao|khong nhi)\b", n[match.end() :]):
            continue
        return True
    return False


def investment(n, hard, weak):
    missing = (
        rf"{NEG} (?:ve|vao|vo|cong|tang|ghi co|bao co|tien vao|nhan duoc tien|nhan duoc dong|thay tien|nhuc nhich)|"
        rf"{BANK}(?: \w+){{0,5}} {NEG} (?:nhan|thay|bao|co dong|co tien|cong|tang|ghi|doi)|"
        r"so du (?:van )?(?:y nguyen|dung yen|nhu cu|im re|khong doi)|"
        r"(?:chi|moi) (?:con so|hien|nhay so|thay|thay so|ghi|nam|thong bao|bao)(?: \w+){0,4} (?:san|app|web|man hinh|trang|nen tang|ung dung)"
    )
    credit = (
        rf"(?:tien|khoan rut|rut von|loi nhuan|khoan lai|tien loi)(?: \w+){{0,6}} "
        rf"(?:ve|vao|vo|chay ve|do ve) (?:that |thuc su |thiet |trong |toi |den ){{0,2}}{BANK}|"
        rf"(?:ve|vao|vo) (?:that |thuc su |thiet |trong ){{0,3}}{BANK}(?: \w+){{0,3}} (?:roi|that|thiet)|"
        r"(?:da|vua|moi|thuc su) (?:vao|vo|ve) (?:that|thiet|tai khoan|ngan hang|bank|du)|"
        r"(?:da|vua|co|thay) (?:nhan duoc|nhan|co) (?:dung |khoan )?(?:tien rut|khoan rut|tien lai|tien loi)|"
        r"(?:da |vua )?(?:bao co|ghi co|cong dung|tang dung|cong tien|tien da ve|tien vao roi|tien vo roi)"
    )
    if has(n, missing):
        hard.discard("CREDITED")
        hard.add("DISPLAY")
    elif not has(
        n, r"chua|khong (?:thay|nhan|co|ve|vao)|anh chup|bien nhan cua ho|se ve|doi tien ve"
    ) and affirmed(n, credit):
        if has(n, rf"{BANK}|thuc nhan|that roi|thiet roi|da nhan|nhan duoc|rut ve roi|tien vo roi"):
            hard.add("CREDITED")
        elif has(n, r"da ve|da nhan|cong dung"):
            weak.add("CREDITED")
    if (
        has(n, r"sao ke|ngan hang|so du")
        and has(n, r"(?:rut|tien|von|san)(?: \w+){0,5} ve roi|da vo thiet|da ve thiet")
        and not has(n, NO)
    ):
        weak.add("CREDITED")
    if has(n, r"(?:app|san|trang) (?:ghi|bao|noi|hien) (?:tien )?(?:da )?(?:vao|ve|ghi co)") and not has(
        n, rf"kiem tra|sao ke|tu xem|mo {BANK}"
    ):
        hard.discard("CREDITED")
        weak.discard("CREDITED")

    deduct = (
        r"(?:khau tru|can tru|tru thang|tru vao|tru trong|tru tu|tru ngay|tru luon|tru truc tiep|"
        r"tru vo|can vao|khau vao|cat thang|tru san|can thang|tru tren|giu lai phi|"
        r"tru (?:tien )?(?:phi|thue|cong)(?: \w+){0,3} (?:vao|vo|ngay|tu|tren|trong|khoi|luon|thang))"
    )
    extra = (
        rf"{CASH} (?:them |mot |khoan |phan |tien ){{0,3}}(?:phi |thue |tien )?(?:rieng|ben ngoai|ngoai|truoc|them)|"
        rf"{CASH}(?: \w+){{0,6}} moi (?:cho |duoc )?(?:mo|rut|nhan)|"
        r"(?:doi|bat|thu|yeu cau)(?: \w+){0,4} (?:phi|thue|tien) (?:rieng|ngoai|truoc)|"
        r"(?:phai|can|yeu cau|bao|doi|bat|keu)(?: \w+){0,3} (?:dong|nop|chuyen|nap) (?:tien )?(?:phi|thue) (?:de|mo|moi|truoc)"
    )
    if affirmed(n, deduct, order=False):
        hard.add("FEE_DEDUCT")
    if affirmed(n, extra, order=False) and has(
        n, r"phi|thue|mo lenh|mo khoa|moi rut|yeu cau|doi|phai|bat|bao|keu"
    ):
        hard.add("FEE_EXTRA")
    if has(n, rf"(?:{NO}|khoi) (?:con |can |phai |doi |bat ){{0,2}}{CASH} (?:rieng|them|phi rieng)"):
        hard.discard("FEE_EXTRA")
    if has(n, rf"{NO} (?:khau |can )?tru"):
        hard.discard("FEE_DEDUCT")
    if has(n, rf"{NEG} (?:phi|khoan phi|co phi|tien phi)") and has(n, "khau tru|tru phi|can tru"):
        hard.discard("FEE_DEDUCT")
    if has(
        n, r"(?:phi|thue) (?:ho |se |duoc |bi )*(?:can|tru|cat) (?:khoi|tai nguon|truc tiep)"
    ) and not has(n, NO):
        weak.add("FEE_DEDUCT")
    if has(n, r"(?:doc|xem|tra) bieu phi") and not has(n, r"tru|chuyen|nop"):
        weak.clear()


def job(n, hard, weak):
    part = (
        r"(?:mot it|mot chut|mot nua|mot phan|mot ti|it tien|nua|phan dau|mot khoan nho|phan nho|vai dong)"
    )
    pay = rf"(?:{CASH}|ung(?! tuyen| dung| ho)|dat coc|coc|dat tien)"
    if has(n, r"ung luong|nhan luong|tra luong|luong cua|may nhan tin"):
        hard.difference_update(("SAME", "CHANGED"))
    if has(
        n,
        r"chua (?:tra |nop |ung |gui |chuyen )?(?:not|tiep|them|du|het|phan con lai)|con thieu|tra not|chuyen not",
    ):
        hard.discard("UNPAID")
    elif has(
        n,
        rf"{NEG} (?:lam |bam |thuc su )?{pay}(?! (?:them|not|tiep|het|du|phan con lai|phan sau|luong|phi thu hoi))|"
        r"(?:tien|khoan ung|coc) (?:van |thi )?(?:con nguyen|chua mat|van o cho toi)|"
        r"chua mat (?:mot )?dong|chua dua dong|chua bo dong",
    ):
        hard.add("UNPAID")
    elif has(n, r"van giu tien|chua chi dong|chua mat gi|vi van nguyen|tien con trong tui"):
        weak.add("UNPAID")
    if affirmed(
        n,
        rf"{pay} (?:truoc |cho ho |tien |duoc |da |tam |di |coc ){{0,3}}{part}|"
        rf"{part} (?:khoan |tien )?(?:coc|ung)(?: \w+){{0,3}} (?:da |vua ){pay}|"
        rf"(?:da|trot|lo|vua) {pay}(?: \w+){{0,4}} (?:con thieu|chua het|phan con lai)",
    ):
        hard.add("PART_PAID")
    if has(
        n,
        rf"(?:{NO}|moi (?:chi )?dinh|du tinh|sap|se|de nghi|yeu cau|keu|bat|bao phai) (?:{ME} )?(?:phai )?{pay} (?:truoc )?{part}",
    ):
        hard.discard("PART_PAID")
        if has(n, rf"{NEG} {pay} {part}"):
            hard.discard("UNPAID")
    if affirmed(n, rf"{pay} (?:cho|den|qua) (?:\w+ ){{1,4}}{part} (?:tien|khoan|de|roi|phi)"):
        weak.add("PART_PAID")
    if has(
        n,
        r"tai khoan (?:de |cua toi )?nhan luong|doi so (?:dien thoai|lien lac)|thay nguoi nhan tin|doi nguoi nhan tin",
    ):
        hard.discard("CHANGED")
        if not has(n, r"nhan (?:tien )?(?:ung|coc)|thu (?:tien|coc)|nhan tien|thu huong"):
            hard.discard("SAME")
            return
    stable = (
        r"(?:khong|chua) (?:he |thay )?doi|giu nguyen|van (?:giu |de )?nguyen|van giu|"
        r"van (?:dung |la |y )?(?:nhu |y )?(?:truoc|cu|vay|rua|the|ban dau|luc dau)|"
        r"(?:y |giong |nhu )(?:het |nhu |hoi |luc )?(?:cu|ban dau|luc dau|lan dau|dang tin|hom qua|truoc)|y chang"
    )
    if has(
        n,
        rf"{ACC}(?: \w+){{0,8}} (?:{stable})|(?:{stable})(?: \w+){{0,4}} {ACC}|"
        rf"(?:van|cu) (?:\w+ ){{0,5}}{ACC} (?:\w+ ){{0,3}}cu|"
        r"(?:van|giu) (?:dung |la |y )*(?:so|vi|cho|dau|noi|nguoi|dia chi) cu",
    ):
        hard.add("SAME")
    if affirmed(
        n,
        rf"(?:doi|doi sang|thay|thay doi|chuyen qua|chuyen sang)(?: \w+){{0,3}} {ACC}(?! nhan luong| tin)|"
        rf"{ACC}(?: \w+){{0,5}} (?:da doi|doi roi|khac|doi sang|thay doi|moi roi)|"
        r"(?:sang|qua) (?:mot )?(?:so|vi|nguoi|ten|tai khoan)(?: \w+){0,3} (?:khac|moi)|"
        r"(?:doi|thay) (?:so|vi|ten) (?:moi|khac|nhan)",
    ):
        hard.add("CHANGED")
    if has(
        n, r"(?:khong|chua) (?:he |thay )?doi|giu nguyen|van (?:la |dung )?(?:tai khoan|vi|so|nguoi) cu"
    ):
        hard.discard("CHANGED")
    if has(
        n,
        r"(?:vi|tai khoan|nguoi nhan|cho nhan|noi nhan|thu huong)(?: \w+){0,6} (?:luc dau|ban dau|hoi dau|hoi truoc|khi dang tin)",
    ) and has(n, r"van|giu nguyen|de y"):
        weak.add("SAME")
    if has(n, r"doi (?:so|nguoi lien lac|anh|ten lien lac)|thay nguoi nhan tin") and "SAME" in hard:
        hard.discard("CHANGED")
    if (
        has(n, r"(?:thay|doi) (?:so )?tai khoan")
        and has(n, r"ten (?:chu|nguoi nhan).* (?:giong|cu)")
        and not has(n, NO)
    ):
        hard.discard("SAME")
        hard.add("CHANGED")
    if has(n, r"van nhu cu|van nhu truoc|van nhu luc dau|giu nhu cu|van y chang") and has(
        n, r"so|nhan|thu|cho|vi"
    ):
        weak.add("SAME")
    if has(n, r"vi moi|vi khac|so khac|nguoi khac nhan|gui qua cho khac") and not has(n, NO):
        weak.add("CHANGED")


def recovery(n, hard, weak):
    incoming = has(
        n,
        rf"(?:ho|nhom do|ben do|dich vu|ben kia) (?:da |vua |moi )?{CASH} (?:lai )?(?:{FEE}|tien) (?:lai )?(?:cho|ve) {ME}|"
        rf"(?:nhan|nhan duoc) {FEE} (?:tu|cua)|{FEE} (?:ho )?{CASH} (?:cho|ve) {ME}",
    )
    original = has(
        n,
        r"tien (?:mat|bi lua|lan dau|ban dau)|tien (?:mua|dat|coc) (?:hang|ve|phong)|khoan mat (?:cu|truoc)",
    )
    fee = has(n, rf"{FEE}|tra cong|dong nao|dong mo|tra them|nop them|phi ho so")
    unpaid = has(
        n,
        rf"{NEG} (?:bam |kip |he )?{CASH}(?! (?:tiep|them|not|tien ve))|"
        r"chua dua dong|khong tra dong|tu choi (?:dong|nop|tra|chuyen) (?:tien |khoan )?phi",
    )
    paid = (
        rf"{DONE} {CASH} (?:xong |roi |luon |them |khoan |tien |phan |het ){{0,4}}(?:{FEE}|tien cho (?:nhom|dich vu|ben))|"
        rf"{CASH} (?:xong |them |tien |khoan ){{0,3}}{FEE}(?: \w+){{0,9}} (?:roi|xong)|"
        rf"{CASH} (?:xong|roi) {FEE}|{FEE}(?: \w+){{0,7}} {DONE} {CASH}|"
        rf"{ME} {CASH} (?:tien |khoan )?{FEE} (?:cho|de) (?:ho|nhom|ben|nguoi|dich vu)"
    )
    if has(n, rf"{CASH} (?:lai )?{FEE} (?:lai )?(?:cho|ve) {ME}") and not has(
        n, rf"{ME} (?:vua |da )?{CASH}"
    ):
        incoming = True
    if incoming:
        hard.difference_update(("FEE_SENT", "FEE_UNPAID"))
    elif fee and unpaid:
        hard.add("FEE_UNPAID")
    elif fee and affirmed(n, paid):
        hard.add("FEE_SENT")
    elif has(n, rf"{NEG} {CASH} (?:tien|gi|cho ho|cho nhom|dong nao|dong mo)") and not original:
        weak.add("FEE_UNPAID")
    elif (
        fee
        and not original
        and affirmed(n, rf"{CASH} (?:xong |tien )?{FEE} (?:de ho|cho ben|cho nhom|cho dich vu)")
    ):
        weak.add("FEE_SENT")
    if original and not fee:
        hard.difference_update(("FEE_SENT", "FEE_UNPAID"))
    if fee and has(
        n,
        r"(?:phi|tien cong)(?: \w+){0,4} (?:ho|ben do) (?:co |da |vua )?(?:tra|chuyen|gui) (?:lai |ve )?(?:cho|ve)",
    ):
        hard.difference_update(("FEE_SENT", "FEE_UNPAID"))
    if has(n, rf"(?:ho|nhom do|ben do|ben kia) (?:da |vua |chua |khong )?cho {ME} (?:duoc )?{CONTROL}"):
        hard.difference_update(("ACCESS_GIVEN", "ACCESS_DENIED"))
        return
    if not has(n, rf"{CONTROL}|quyen|cho phep|tu bam|tu re|tu mo"):
        return
    if has(n, r"quyen (?:may anh|camera|micro|doc tin|vi tri|danh ba)|chup anh man hinh") and not has(
        n, CONTROL
    ):
        hard.difference_update(("ACCESS_GIVEN", "ACCESS_DENIED"))
        return
    refusal = (
        rf"(?:{NEG}|tu choi|khong dong y) (?:bam |bat |dong y |cho |duoc {ME} ){{0,3}}"
        rf"(?:cho|mo quyen|cap|bat quyen|phep|{CONTROL}|chap nhan|dong y)|"
        rf"{CONTROL}(?: \w+){{0,12}} {ME} (?:van )?(?:tu choi|chua cho|chua dong y|khong cho|khong dong y)|"
        r"tu choi (?:loi moi|yeu cau|cho phep|cap quyen)"
    )
    grant = (
        rf"{DONE} (?:bam |an |dong y |chap nhan ){{0,3}}(?:cho|mo quyen|bat quyen|cap quyen|giao quyen|cho phep)|"
        rf"{ME} (?:bam |an |dong y )?cho (?:\w+ ){{0,10}}{CONTROL} (?:\w+ ){{0,5}}(?:roi|luon)|"
        rf"(?:ho|ben do|nhom do) (?:da|vua|dang) (?:tu )?(?:re chuot|bam|thao tac|vao may|dieu khien)|"
        r"(?:mo|bat|cap) quyen(?: \w+){0,5} (?:xong|roi)|bam cho phep roi"
    )
    if has(n, refusal):
        hard.add("ACCESS_DENIED")
    elif (
        affirmed(n, grant)
        and has(n, rf"{CONTROL}|cap quyen|bat quyen|mo quyen")
        and not has(
            n,
            r"chi (?:moi )?(?:cai|tai|gui anh|chia se man hinh)|chua (?:cho|cap|mo)|khong cho|roi moi xin",
        )
    ):
        hard.add("ACCESS_GIVEN")
    if has(n, rf"{NO} (?:dong y|bam|cho|cap|mo)"):
        hard.discard("ACCESS_GIVEN")
    if has(n, rf"cho (?:\w+ ){{0,5}}{CONTROL} (?:luon|roi)|ho tu (?:bam|re chuot|thao tac)") and not has(
        n, rf"{NO}|xin|muon|de nghi|bao|hoi|cho xem"
    ):
        weak.add("ACCESS_GIVEN")
    if has(n, r"da thu hoi|da tat quyen|da ngat ket noi|da go quyen"):
        hard.difference_update(("ACCESS_GIVEN", "ACCESS_DENIED"))


def facts(topic, n, base):
    hard, weak = set(base), set()
    {"INVEST": investment, "JOB": job, "RECOVERY": recovery}[topic](n, hard, weak)
    return hard, weak - hard
