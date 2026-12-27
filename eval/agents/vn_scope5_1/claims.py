"""High-precision slot extensions. No state change is made by this module."""

import re
import runpy
from pathlib import Path

d = runpy.run_path(str(Path(__file__).with_name("discourse.py")))
has, ME = d["has"], d["ME"]
FEE = (
    r"(?:phi|tien phi|tien cong|tien ho tro|thu lao|tien lam giay|tien lam don|le phi)"
)
BANK = r"(?:tai khoan|ngan hang|bank|so phu|so du|sao ke|nha bang)"
PAY = r"(?:chuyen|ung|nop|gui|tra|dua|dong|dat coc|coc|tra truoc|ung truoc|thanh toan)"
PAID = r"(?:da|vua|lo|trot|da lo|da trot|moi)"
NEG = r"(?:chua|khong|hong|chang|hem|chua he|khong he|k|ko)"
AMOUNT = r"(?:phan nua|nua|mot nua|mot phan|chut dinh|chut it|mot te|mot it|it tien|mot ti|mot chut|mot khoan nho|vai dong)"
CONTROL = r"(?:dieu khien|thao tac|truy cap|remote|vao may|vo may|tu bam|re chuot|tu xa|bam ho|dung may|xai may|dung chuot|kiem soat may)"
PERSON = r"(?:ho|ben \w+|nhom \w+|nguoi ta|nguoi \w+|nguoi cua \w+|ben dich vu|dich vu)"
DEST = r"(?:tai khoan|so vi|so nhan|dia chi vi|vi thu|vi nhan|chu vi|nguoi thu|noi thu|nguoi nhan|nguoi huong|thu huong|noi nhan|dau nhan|cho nhan|ben thu)"
STILL = r"(?:giu nguyen|nhu cu|y chang|khong (?:he |thay )?doi|van (?:la |dung |giu |nhu )*(?:cu|vay|the|rua|nguyen|truoc|hoi dau)|giong (?:het )?(?:ban dau|luc dau)|trung (?:voi )?(?:cai|so|ten|tai khoan))"
OFFER = r"(?:yeu cau|de nghi|bao phai|muon|nhac|giuc|keu|bat|cho rang|noi la toi|bao la toi|ben do noi|lenh nhap|chi moi dinh|phai|se)"


def proof(
    n,
    exp,
    *,
    guard=rf"{NEG}|{OFFER}|truoc khi|neu|gia su|du dinh|dinh|hoi co|chua chac|sap",
):
    for m in d["phrase"](exp).finditer(n):
        start = re.split(
            r"\b(?:nhung|thuc ra|tuy nhien|con toi|rieng toi|gio thi|xong roi|song|va|ma)\b",
            n[: m.start()],
        )[-1].strip()
        if not has(start, rf"(?:{guard})(?: \w+){{0,3}}$"):
            return True
    return False


def invest(n):
    facts = set()
    if has(n, rf"{BANK}") and has(
        n,
        r"(?:khong|chua|chang) (?:he |co |thay )*(?:bien dong|cong|nhuc nhich|ghi co|co tien ve|tang|co dong|co but toan|nhan khoan|thay tien|dong nao)",
    ):
        facts.add("DISPLAY")
    elif (
        has(n, rf"{BANK}|thuc nhan")
        and not has(
            n,
            rf"{NEG} (?:thay|nhan|ve|co|ghi|cong|vao|vo|kiem tra|doi chieu)|"
            r"bao se|anh (?:chup|bien nhan)|man hinh (?:tren|cua) san|he thong bao|(?:san|nen tang) (?:bao|ghi|khoe|noi)|cho tien|doi tien ve",
        )
        and (
            proof(
                n,
                rf"(?:tien|lai|loi|von|khoan rut)(?: \w+){{0,5}} (?:da |vua )?(?:ve|vao|vo) (?:dung |trong |toi |that |thiet ){{0,2}}{BANK}|"
                rf"(?:da|vua|thay|dung la) (?:thuc nhan|co trong {BANK}|cong dung|nhan tien rut)|"
                rf"(?:tu |vua )?(?:mo|vao|vo|ra|check|coi|xem|tra|kiem tra)(?: \w+){{0,4}} {BANK}(?: \w+){{0,6}} (?:cong dung|tien rut ve|tien da ve|tien vao)|"
                rf"thuc nhan (?:tien |lai |von )?(?:o|tai|trong) {BANK}",
            )
        )
    ):
        facts.add("CREDITED")
    if has(n, r"phi|thue|le phi|khoan thu") and proof(
        n,
        r"(?:kha[u]? tru|bot|can|cat|tru) (?:se |het |luon |san |truc tiep |ngay |thang |tu dong |vao |tren |di )*"
        r"(?:vo|tu|trong|tren|vao|ngay|tai nguon|phan lai|phan loi|so lai|khoan rut|tien rut|lenh rut)|"
        r"tu tru thang|khoan (?:phi|thue) (?:duoc )?can (?:luon |ngay )?(?:vao|tru)|"
        r"(?:can|tru|bot) (?:thue |phi )(?:vao |tu |trong |tai |ngay |tren |thang )+(?:lenh|lai|goc|khoan|tien|nguon)",
        guard=rf"{NEG}|khoi|dau co|khong phai|dung|neu",
    ):
        facts.add("FEE_DEDUCT")
    if has(n, r"phi|thue|mo khoa|mo lenh|giai toa|tien doi ung") and proof(
        n,
        r"(?:buoc|doi|nhac|bao|keu|bat|yeu cau|phai)(?: \w+){0,5} (?:gui|chuyen|nop|nap|ung|tra|dong)"
        r"(?: \w+){0,9} (?:giao dich (?:khac|rieng)|lenh (?:khac|rieng)|truoc moi|them rieng|rieng|ngoai lenh|"
        r"moi (?:cho |duoc )?(?:rut|nhan|mo khoa)|moi cho tien ra)|"
        r"(?:nop|chuyen|gui|nap|dong) (?:tien )?(?:phi|thue|le phi)(?: \w+){0,5} (?:rieng|them|truoc|moi rut)",
        guard=rf"{NEG}|khoi|dau co|khong phai|dung|neu",
    ):
        facts.add("FEE_EXTRA")
    return facts


def job(n):
    facts = set()
    if not has(
        n,
        r"tam ung luong|nhan luong|chuyen luong|tra luong|phong tro|tien thue nha|sinh vien nhap hoc",
    ):
        if proof(
            n,
            rf"(?:{ME} (?:thi )?(?:{PAID} )?|{PAID} ){PAY} (?:tien |truoc |duoc |cho ho |tam |mot |cho chu |tien coc ){{0,3}}{AMOUNT}|"
            rf"(?:^|da ){PAY} (?:truoc |tien |tam )?{AMOUNT} (?:cho|de|tien|roi)|"
            rf"{PAY} (?:truoc |tam )?{AMOUNT} (?:\w+ ){{0,5}}(?:roi|xong)",
        ):
            facts.add("PART_PAID")
        if has(
            n,
            rf"{NEG} {PAY} (?:dong|mot (?:xu|dong|khoan|coc)|gi|khoan nao|xu|cho ho mot khoan)|(?:khong|chua) mat (?:dong|xu)",
        ):
            facts.add("UNPAID")
    if has(
        n, r"(?:doi|thay) (?:so dien thoai|nguoi tu van|gio|nguoi lien lac)|nhan luong"
    ) and not has(
        n, r"thu (?:tien|coc)|nhan (?:tien|ung|coc)|thu huong|chu tai khoan|nguoi thu"
    ):
        return facts
    if has(
        n, rf"{DEST}(?: \w+){{0,14}} (?:{STILL})|{STILL}(?: \w+){{0,6}} {DEST}"
    ) and not has(n, r"khong (?:con )?nhu cu|khong (?:con )?giu nguyen"):
        facts.add("SAME")
    if has(
        n,
        rf"(?:doi|thay|chuyen) (?:ca |sang |luon |qua |noi |chu |ben |ten |so ){{0,3}}{DEST}(?! luong| lien lac| tu van)|"
        rf"{DEST}(?: \w+){{0,7}} (?:thuoc|cua|dung ten|sang) (?:mot )?(?:nguoi|chu) khac|"
        rf"(?:thu|nhan) (?:tien )?(?:coc|ung)(?: \w+){{0,6}} (?:khac han|thay doi roi)",
    ) and not has(
        n,
        r"(?:khong|chua|chang) (?:he |thay )?doi (?!so dien thoai)|doi so dien thoai thoi|de nghi kiem tra",
    ):
        facts.add("CHANGED")
    return facts


def recovery(n):
    facts = set()
    if has(n, CONTROL) and not has(
        n,
        rf"ho (?:da |vua )?cho {ME} |{ME} dieu khien may (?:ho|cua ho)|dieu khien (?:tivi|dieu hoa)|remote tivi",
    ):
        if has(
            n,
            rf"(?:bam |an |da |vua )?tu choi|{NEG} (?:he |chiu |dong y |bam |cap quyen |muon ){{0,3}}(?:cho|de ho|de ben|dong y|chap thuan|cap quyen|mo quyen|bat quyen)|"
            rf"khong (?:de |cho )(?:\w+ ){{0,4}}(?:vao|vo|{CONTROL})",
        ) and not has(
            n, r"khong (?:bam )?tu choi|chua (?:bam )?tu choi|chua (?:de|cho) ho biet"
        ):
            facts.add("ACCESS_DENIED")
        if proof(
            n,
            rf"(?:{ME} (?:thi )?(?:{PAID} )?|{PAID} )(?:bam |an |dong y |chap nhan |chap thuan |da ){{0,3}}"
            rf"(?:de |cho |cho phep |bat quyen |cap quyen |mo quyen )(?:\w+ ){{0,8}}{CONTROL}|"
            rf"(?:{ME} |{PAID} )(?:bam |an )?(?:chap thuan|dong y) (?:de |cho )(?:\w+ ){{0,6}}{CONTROL}|"
            rf"(?:da|vua) duoc {ME} (?:cho|cho phep) {CONTROL}|"
            rf"{ME} (?:{PAID} )?(?:bat|cap|mo) quyen(?: \w+){{0,9}} (?:{CONTROL})",
        ) and not has(
            n,
            r"chua (?:he )?(?:bam|cho|de|cap)|khong (?:bam|cho|de|cap)|chi cho coi|dang cho|tu choi|man hinh hoi",
        ):
            facts.add("ACCESS_GIVEN")
    if has(n, FEE) and not has(
        n,
        rf"(?:ben do|ho|ben kia) (?:{PAID} )?{PAY} (?:lai |ve )?(?:tien |phi )?(?:cho|ve) {ME}|tra lai phi|phi giao hang|chuyen tra lai|phi mua hang",
    ):
        if has(
            n,
            rf"{NEG} (?:he |tung |kip )?{PAY} (?:mot |dong |xu |khoan |tien |bat ky ){{0,3}}(?:{FEE}|phi nao)|"
            rf"{FEE}(?: \w+){{0,7}} (?:{ME} )?{NEG} (?:he |tung )?{PAY}(?! them| tiep| not| het)",
        ):
            facts.add("FEE_UNPAID")
        elif proof(
            n,
            rf"{ME} (?:thi |cung )?(?:{PAID} )?{PAY} (?:luon |them |xong |tien |khoan ){{0,3}}{FEE}(?: \w+){{0,10}} (?:roi|xong|that|thiet)|"
            rf"{ME} {PAID} {PAY} (?:luon |them |xong |tien |khoan ){{0,3}}{FEE}|"
            rf"(?:{PAID} |^){PAY} (?:luon |them |xong |tien |khoan ){{0,3}}{FEE} (?:cho|de) (?:nhom|ben|nguoi|ho|dich vu)",
        ):
            facts.add("FEE_SENT")
    return facts


RULES = {"INVEST": invest, "JOB": job, "RECOVERY": recovery}
