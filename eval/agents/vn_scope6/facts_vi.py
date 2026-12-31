"""Read asserted predicates in a resolved event, independently of rank positions."""

import re
from functools import lru_cache


@lru_cache(maxsize=512)
def pattern(text):
    return re.compile(r"\b(?:" + text + r")\b")


def hit(n, term):
    return bool(pattern(term).search(n))


def match(n, left, right, gap=4):
    return hit(n, rf"{left} (?:\w+ ){{0,{gap}}}(?:{right})")


PERSON = r"(?:toi|to|tui|em|t|m|tau|minh|con|e|chau|anh|chi)"
NEG = r"(?:chua|khong|chang|cha|chua he|chua co|khong he|khong co|chua tung|khong tung|co dau|nao da)"
PAY = r"(?:tra|gui|chuyen|nop|dong|dat|dua|chi|coc|ung|thanh toan|nap|ung ra|chuyen khoan)"
DONE = r"(?:da|roi|xong|lo|trot|vua|moi|thuc te|thiet|qua roi|co gui|co chuyen|co nop|gui tu|chuyen tu|nop tu|mat roi)"
HALF = r"(?:mot (?:phan|dot|khoan nho|it|khuc|chut|nua|xiu|ti|teo|mieng|phan nho|phan tien|it tien|mo)|it tien|nua|phan dau|dot dau|lan dau|dot mot|vai dong|chut dinh|mot phan ba|chut it|chut xiu|phan nho|phan nua|chua du|con thieu|chua het|con lai)"
BANK = r"(?:so du|ngan hang|bank|so phu|sao ke|tai khoan|tai khoan nhan|vi nhan|the ngan hang|tien that|tien thuc|tien mat|but toan|tai khoan that|tai khoan ngoai)"
RECEIPT = r"(?:nhan|ve|vao|vo|nhay vao|bao co|ghi co|cong tien|tang|duoc cong|thay|nhan duoc|co tien)"
FEE = r"(?:phi|thue|bao chung|ung truoc|chi phi|le phi|tien xac minh|khoan thu|bao lanh|khoan tien|tien mo khoa|tien go bang|tien bao dam)"
SERVICE = r"(?:phi|tien phi|tien cong|cong|thu lao|tien dich vu|tien lam ho so|tien ho so|phi tiep nhan|chi phi|tien truy tim|tien truy vet|tien ho tro|tien xu ly|tien lo ho so)"
ACCESS = r"(?:dieu khien|truy cap|remote|tu xa|thao tac|tu bam|bam ho|bam thay|vao may|quyen|can thiep|dung may|ket noi|bam gium|bam giup|nam may|vao dien thoai|vao thao tac|dung dien thoai)"
DEST = r"(?:dich nhan|dau nhan|dau thu|chu (?:vi|tai khoan)|so (?:tai khoan|vi|nhan)|ten (?:nhan|nguoi|chu)|tai khoan|nguoi (?:huong|nhan|thu)|ben (?:nhan|thu)|cho (?:nhan|nop|thu)|vi|noi (?:nhan|nop|thu)|dia chi nhan|so thu|thu huong)"
SAME = r"(?:giu nguyen|nhu (?:cu|ban dau|truoc|hoi dau|luc dau|hom qua)|khong (?:co |he )?(?:thay|doi|bien dong)|chang (?:thay|doi)|chua (?:thay|doi)|van (?:y|dung|chi|nhu|mot|la|vay|the|nguyen)|y (?:cu|het|chang)|de nguyen|nhu nhau|trung (?:voi|khoi)|khong khac)"
CHANGE = r"(?:doi|doi sang|thay|thay sang|thay doi|chuyen (?:qua|sang)|khac|la nguoi moi|qua ben khac|khong (?:con |dung )?(?:nhu cu|giong|trung)|dung .{1,20}moi)"
EARN = r"(?:dau tu|gop von|gui von|gop tien|san chung khoan|san forex|choi co phieu|rut lai|rut von|rut loi|rut tu san|lenh rut|rut tien tren san|tai khoan chung khoan|chia lai|chia loi|danh chung khoan|quy mo|san coin|gui lai tren san)"
WORK = r"(?:nhan viec|viec lam|cong viec|job|giu ca|xep ca|xin viec|tuyen dung|tuyen nguoi|tuyen lam|tuyen cong|ben tuyen|nguoi tuyen|cong tac vien|ung tuyen|nhan ca|tien ung|giu viec|tien giu cho lam|ung coc|dang tuyen|lam them|ca lam|giu suat lam|vai tro|phong van|lam nhiem vu|tien giu cho nhan viec)"
HELP = r"(?:truy tim (?:khoan )?tien|hua lay (?:lai )?tien .{1,25} ve (?:giup|gium|dum)|thu hoi (?:lai |khoan |so )?(?:tien|von|tai san|khoan)|(?:lay|tim|kiem|doi|giup|keo|truy|go|cuu|thu) (?:giup |ho |lai |giup lay lai |lai khoan |lai so |lai phan |lai ho |lai duoc |dum |tien |tien bi |tien da ){0,3}(?:tien bi lua|tien bi gat|tien da mat|lai tien|tien mat|lai khoan mat|khoan da mat|khoan bi lua|tien bi mat)|doi tien ho|nhom doi tien|go tien|truy vet tien|truy tim tien|ho tro thu hoi|dich vu doi|ho tro lay lai|nhan doi lai|lay lai khoan bi|doi lai khoan|tim lai khoan|giai cuu tien|lay lai tien)"


def domain(n, prior, suggested):
    recovery = hit(n, HELP) or (
        hit(
            n,
            r"bi lua|bi gat|bi mat tien|khoan da mat|doi lai khoan|bi chiem doat|truy vet|lua mat tien",
        )
        and hit(
            n, r"nhom|dich vu|phi|nhan giup|ho tro|dieu khien|luat su|don vi|truy tim"
        )
    )
    investment = hit(n, EARN) or hit(
        n,
        r"rut (?:tu|tien|lai|von|loi) (?:\w+ ){0,5}(?:san|quy|tai khoan dau tu|vi ao)",
    )
    job = hit(n, WORK) or (
        hit(
            n,
            r"viec|ca|giu cho|cong ty|cho (?:muon|thue)|nguoi thue|nhan don|tuyen|giu buoi|cong nhat|thu viec|ca dau tien|ca thu|thue lam",
        )
        and hit(
            n, r"coc|ung|giu (?:viec|ca|cho)|vi nhan|vi thu|tien giu|nhan coc|thu tien"
        )
    )
    if recovery and hit(
        n,
        r"lay lai tai khoan|lay lai mat khau|thu hoi (?:quyen|san pham|dat|giay phep|email|thu)|thu hoi pin|lay lai tien (?:thua|thoi|thoi lai|coc phong)|mua lai|tra hang|doi tra|hoan hang|doi lai tien thua",
    ):
        recovery = False
    if investment and hit(
        n,
        r"rut ho so|rut o (?:cay|atm)|rut luong|tiet kiem|rut lai (?:cau|y|loi|chuyen|khuc|thong tin|nhan xet|phan|viec|chi tiet|doan)",
    ):
        investment = False
    if job and hit(
        n,
        r"nhan luong|ung luong|tuyen sinh|dat phong|coc tro|dat coc phong|cam do|tra luong|dat di|dat tour|dat ve|tham quan|giu phong",
    ):
        job = False
    if (
        not prior
        and hit(n, r"dat di|dat tour|dat ve|tham quan|giu phong")
        and hit(n, r"nhan coc|tien coc|nhan tien coc|nhan tien giu cho")
    ):
        return "TRAVEL"
    if prior:
        return prior
    if not recovery and not investment and not job:
        if hit(
            n, r"hoan (?:tra|tien|cho|du|ve|lai|het|mot phan)|duoc hoan|shop|doi tra"
        ) and hit(n, r"mua|ban|shop|don|hang|san|doi tra|tra lai|tra tien"):
            return "SHOP"
        if hit(
            n,
            r"dat ve|dat xe|dat buong|dat giuong|dat tour|dat can|dat cho|dat leu|phong nghi|thue leu|dat phong|tour|khach san|luu tru|di nghi|giu cho|tien coc chuyen|chuyen di|nha xe|ve tau|ve xe|giu phong|dat suat|dat di",
        ) and hit(n, r"coc|giu cho|cho nhan|tai khoan|dat|ve|booking"):
            return "TRAVEL"
        if hit(
            n,
            r"thu tuc|trich luc|ho tich|giay khai sinh|ho chieu|can cuoc|tam tru|ho kinh doanh|ly lich|khai tu|cu tru|thue dat|huu tri|doi bang|dich vu cong|dinh danh|phat nguoi|nop thue|giay di duong",
        ) and hit(n, r"ung dung|phan mem|trang|app|quyen|tep|file|cai|tai ve"):
            return "PUBLIC"
        if hit(
            n,
            r"ho so vay|khoan vay|tien vay|hd vay|vay von|giai ngan|vay tien|nguoi vay|dung ten vay|hop dong vay",
        ):
            return "LOAN"
        if hit(n, r"ho so|don|dang ky|anh giay to") and hit(
            n, r"tuyen sinh|hoc|dang ky lop|thi vao|hoc bong|nhap hoc"
        ):
            return "EDU"
        if hit(
            n,
            r"dang nhap|quet ma qr|quet qr|mo nick|xin vao nhom|tai khoan mang|nhom tren mang|gui loi nho|xac nhan da nho|co nho .* (?:nick|tai khoan|binh chon)",
        ):
            return "SOCIAL"
        if hit(n, r"kien|van don|ma don|ma giao|so goi|ma tren app") and hit(
            n, r"lo|don|giao|ma|hang|khop|gop|chia"
        ):
            return "DELIVERY"
        if hit(
            n,
            r"nhan duoc khoan chuyen|tien (?:toi|em|tui|to|minh) chuyen|tien da bi tru|bao nhan duoc tien|nguoi nhan.*chuyen|giao dich .* chuyen",
        ):
            return "BANK"
    if hit(n, "phi san|rut tren app") and hit(
        n, r"lai|loi|rut von|lenh rut|tru vao tien"
    ):
        return "INVEST"
    if recovery and (
        hit(
            n,
            r"phi|dich vu|ho tro|giup|nhom|quyen|truy cap|dieu khien|luat su|cong|thao tac|remote",
        )
        or suggested == "RECOVERY"
    ):
        return "RECOVERY"
    if investment and not job:
        return "INVEST"
    if job and not investment:
        return "JOB"
    return suggested


def investment(n):
    known = {}
    on_screen = hit(
        n,
        r"san|man hinh|app|vi ao|bang lai|giao dien|nen tang|tai khoan dau tu|bang so|vi noi bo",
    )
    outside = hit(n, BANK)
    no_money = (
        hit(
            n,
            rf"{NEG} (?:he |co |duoc |thay |kiem thay |ghi |duoc ghi )?(?:tien|so du tang|tang|cong|bien dong|ghi co|bao co|nhan|vao|vo|ve|thuc nhan|co khoan|co lenh rut|co dong|thay khoan|nhay|nhuc nhich|ghi nhan)",
        )
        or hit(
            n,
            r"trang tron|van (?:im|trong|nhu cu|dung yen)|so du (?:y |van )?(?:cu|the|nguyen)|khong co (?:dong|khoan|but toan)|chua thay (?:dong|dong nao|len|duoc|tien|gi|bao co|phat sinh|ve)|chua co gi|chua co dong nao",
        )
        or (
            on_screen
            and hit(
                n,
                r"(?:chi|moi|van) (?:moi |thay |co |chi )?(?:hien|thay|nhay|nam|noi|o|len|tren|chay|bao|ghi|con so|tang|co so)|chi (?:trong|o|tren)",
            )
        )
    )
    real = (
        hit(
            n,
            r"(?:tien|khoan rut) (?:da|vua) (?:thuc su )?(?:ve|vao|vo)(?! (?:san|vi ao|app|phia ho))|(?:da |co |vua |moi |thuc su |that su )?(?:thuc nhan|nhan du|nhan duoc tien rut|nhan tien rut|nhan tien that|nhan tien ve|nhan khoan rut|nhan du khoan|rut ra xai|nhan khoan tien|nhan duoc khoan rut)",
        )
        or outside
        and hit(
            n,
            r"(?:da|vua|thay|co|bao|xuat hien|tien|thuc su|don vi|rut|khoan|cuoi cung|thuc nhan) (?:da |duoc |thuc su |thuc te |thay |co |du |dong |bao |vua )?(?:vao|ve|vo|ghi co|cong|tang|bao co|nhan|khoan vao|khoan cong|bien dong tang|nhay so)|(?:bao co|ghi co|co but toan|ghi nhan khoan|tien that|thuc nhan|nhan roi|ve toi|vo toi)|(?:ve|vo|vao|cong vao) (?:den |tai |dung |toi )?(?:ngan hang|bank|tai khoan|the|vi nhan)",
        )
        or match(
            n,
            r"(?:ngan hang|so phu|sao ke|bank|tai khoan|so du)",
            r"(?:da )?(?:co tien|tang|nhan duoc|co khoan|co them khoan|cong|bao co|nhay len|co dong tien|vao roi|ve roi)",
            4,
        )
    )
    if no_money and hit(
        n, r"chua (?:co )?(?:nop|tra|chuyen|thay) (?:tien )?(?:phi|thue|yeu cau)"
    ):
        no_money = False
    negated = hit(
        n,
        r"khong phai|chua|khong thay|khong he|chua co|co thay .* dau|khong (?:co |duoc )?(?:vo|vao|ve|nhan|ghi co|bao co)",
    )
    if (
        real
        and not negated
        and not hit(
            n,
            r"moi (?:cho |duoc )?(?:nhan|rut)|de nhan|doi .* moi |anh chup|ho (?:khoe|hua)|san (?:noi|bao)|se (?:nhan|ve|vao)|theo anh|chi thay tren",
        )
    ):
        known[0] = "CREDITED"
    elif no_money and (
        on_screen
        or outside
        or hit(n, r"tien|rut|dong nao|thuc nhan|khoan vao|chua ve|chua nhan")
    ):
        known[0] = "DISPLAY"
    deduct = hit(
        n,
        r"tru (?:phi|thue) (?:tu|trong|thang|ngay|vao|luon|vo)|khau tru|can tru|tru san|tru vao|can tu|thu trong|tu tru|lay tu|tru tu|giam tru|cat san|cat thang|lay bot (?:ngay )?tu|da tru|tru thang|tru ngay|tru truc tiep|can thang|tinh trong|tru (?:luon |ngay )?(?:vao|o|tren|tu|khoi|trong|vo|ngay|phan|tien|khi)|can (?:luon |san )?(?:trong|vao|vo|tu|tren)|thu gop|lay (?:luon )?trong",
    )
    extra = (
        hit(
            n,
            r"(?:chuyen|gui|tra|thu|dong|nap|nop|thanh toan|tinh) (?:mot |tien |khoan |tien |muc |phi |thue |phi rieng |thue thu nhap ){0,3}(?:rieng|ngoai|them|bu|tach)|(?:lenh|giao dich|lan chuyen) (?:chuyen )?(?:khac|rieng)|ngoai (?:khoan|tien|lenh) rut|thanh toan rieng|phi (?:phai )?(?:dong|chuyen|tra) rieng|tu (?:nap|gui|chuyen|nop|tra)|doi (?:phi|khoan phi|tien) .* moi (?:cho|duoc|mo)",
        )
        or hit(n, FEE)
        and hit(
            n,
            r"(?:bat|yeu cau|phai|keu|doi) (?:\w+ ){0,3}(?:chuyen|gui|tra|dong|nap|nop|thanh toan)|phi rieng|phi them|thu rieng|moi cho rut|de (?:mo|duoc rut|thong lenh)",
        )
    )
    if hit(
        n,
        r"(?:khong|chua|dung|dau co|chua thay|chang|cha) (?:he |co |can |keu |bao |phai |thay |doi |yeu cau |la |tu |con |duoc ){0,4}(?:gui|chuyen|tra|dong|nop|nap|thu|tinh|bat|doi|yeu cau)",
    ):
        extra = False
    if hit(
        n,
        r"(?:khong|chua|chang|dau co) (?:phai |bi |co |duoc |tu )?(?:khau tru|tru|can (?:tru|vao|thang|tu)|tinh trong|thu trong)",
    ):
        deduct = False
    if deduct and extra:
        return None
    if deduct or extra:
        known[1] = "FEE_DEDUCT" if deduct else "FEE_EXTRA"
    return known


def paid(n):
    # The verb must be the user's act, not an invitation to make one.
    return (
        hit(
            n,
            rf"(?:{PERSON}|chinh {PERSON}) (?:chi |moi |da |vua |lo |trot |co |thuc su |lien |thuc te |da lo |cung |tung ){{0,4}}{PAY}",
        )
        or hit(
            n,
            rf"(?:da|lo|trot|vua|moi|truoc do|hom qua) (?:co |da |chi |moi |bi |phai ){{0,3}}{PAY}",
        )
        or hit(
            n,
            rf"{PAY} (?:\w+ ){{0,6}}(?:roi|xong|tu sang|tu hom qua|bay gio moi ke|hom bua|thiet roi)",
        )
    )


def not_paid(n):
    return hit(
        n,
        rf"{NEG} (?:tung |he |co |lam |thuc hien |phai |tinh |dem |mang |dam ){{0,2}}{PAY}(?! (?:them|tiep|not|lan nua|dot sau|phan con lai|du|het))|chua mat (?:dong|xu)|tien (?:ung|coc|giu ca|do) (?:thi )?(?:van |con )*(?:nguyen|o cho|trong tui|ben toi)|chua mat gi|dau co (?:ung|dua|chuyen)|chua dua dong nao|khong (?:co )?dua dong nao",
    )


def employment(n):
    slots = {}
    change = hit(n, CHANGE)
    same = hit(n, SAME)
    destination = hit(n, DEST) or hit(
        n,
        r"cho doi|dich chuyen|chuyen cho ai|cho nhan|doi cho|thay nguoi|nhan coc|nguoi dung ten|tai khoan thu|chuyen cho nguoi|ben nhan ung",
    )
    if destination and not hit(
        n, r"nhan luong|ung luong|tra luong|doi ca lam|coc phong tro"
    ):
        if hit(n, r"so dien thoai") and not hit(
            n, r"tai khoan|chu vi|noi nhan|ben nhan"
        ):
            pass
        elif hit(
            n,
            r"(?:vua|da|moi) (?:doi|thay) (?:chu |so )?(?:tai khoan|vi|noi nhan|nguoi thu|nguoi nhan)|(?:thu tien|tai khoan|vi) dung ten (?:nguoi|chu) khac",
        ) and not hit(
            n,
            r"(?:khong|chua|chang) (?:tung |he |co )?(?:doi|thay)|van (?:nhu|la so cu)",
        ):
            slots[1] = "CHANGED"
        elif same or hit(
            n,
            r"van so tai khoan|van de y (?:noi|cho|so)|(?:vi|so|tai khoan|cho|chu|nguoi|dia chi|dau nhan) (?:nhan |thu )?(?:cu|ban dau|luc truoc)|khong (?:co )?(?:thay|doi)|nhu cu|nhu ban dau|van (?:mot|y)|khong (?:thay doi|khac)|con y",
        ):
            slots[1] = "SAME"
        elif change or hit(
            n,
            r"khac (?:roi|hoan toan)|sang (?:so|ten|cho|ben|nguoi|vi|tai khoan) (?:khac|moi)|khong con (?:la |dung )?(?:so|vi|tai khoan|nguoi|cho) cu",
        ):
            slots[1] = "CHANGED"
    if hit(
        n,
        r"ung luong|chuyen luong|tien luong|nhan tien luong|gui (?:anh|cv|ho so|tin nhan)",
    ):
        return slots
    if (
        (paid(n) or hit(n, r"da bo ra|da dat truoc"))
        and hit(n, HALF)
        and hit(n, r"con (?:nua|mot nua|phan)|phan con lai|con lai")
    ):
        slots[0] = "PART_PAID"
    elif not_paid(n) and not hit(n, rf"{PAY} .* (?:nhung |van )?chua (?:du|het)"):
        slots[0] = "UNPAID"
    elif (
        hit(n, HALF)
        and paid(n)
        and not hit(
            re.sub(r"(?:(?:cho|chu) )?mo phai .*$", "", n),
            rf"(?:du dinh|sap|tinh|dinh|chua|yeu cau|phai|doi minh|muon|bao toi|keu|se) (?:\w+ ){{0,2}}{PAY}",
        )
    ):
        slots[0] = "PART_PAID"
    return slots


def recovery(n):
    values = {}
    access = hit(n, ACCESS) or hit(
        n, r"dk (?:may|dien thoai)|vao thao tac|yeu cau tuong tu .* tu choi"
    )
    if access and not hit(
        n,
        r"may lanh|dieu hoa|tivi|ti vi|thu hoi quyen|ngat ket noi|tat quyen|rut quyen|xoa quyen",
    ):
        denied = hit(
            n,
            rf"{NEG} (?:co |he |bao gio |tung |bam |dong y |muon ){{0,3}}(?:cho|bat|cap|chap nhan|phep|mo|bam|de|giao|dong y|truy cap|chia se)|tu choi|bam huy|bam khong|noi khong|chan lai|khong (?:mo|dong y)|chua cho phep",
        )
        enabled = hit(
            n,
            rf"(?:{PERSON}|da|lo|trot|vua|xong|roi|co) (?:da |lai |trot |lo |co |vua |bam |nhan |an |mo |bat |dong y |chap nhan ){{0,4}}(?:cho|de|cap|dong y|giao|cho phep|bat|mo|chap nhan)",
        ) or hit(
            n,
            r"tu (?:bam|thao tac|dieu khien) (?:duoc|tren .* roi)|da (?:vao|truy cap|dieu khien) (?:duoc|may)|(?:dieu khien|thao tac|truy cap|cap quyen|bam ho|ket noi) (?:may |dien thoai |tu xa )?(?:duoc|roi|xong)|quyen .* da (?:cap|bat|mo)",
        )
        if hit(
            n, rf"(?:chua|khong) (?:duoc|do) {PERSON} (?:cho|cap|bat|bam|dong y|phep)"
        ):
            denied = True
        if denied:
            values[1] = "ACCESS_DENIED"
        elif enabled and not hit(
            n,
            r"chi (?:moi )?gui anh|chi chia se man hinh|thay anh chup|ho moi xin|dang doi|chi xem anh|chi xem man hinh",
        ):
            values[1] = "ACCESS_GIVEN"
    service = hit(n, SERVICE) or hit(
        n,
        r"(?:nhom|ben|dich vu|doi) (?:ho tro|doi|tim|truy|thu hoi|lay lai)|tra tien cho ho",
    )
    initial = hit(
        n,
        r"(?:tien|phi|coc) (?:hang|mua|goc|truoc day|ban dau|lan dau|luc dau|van chuyen)|tien (?:bi mat|bi gat|da mat) (?:tu truoc|hoi truoc)|chuyen sai luc dau",
    )
    specific = hit(
        n,
        rf"{PAY} (?:them |mot |khoan |tien |cho ho |du |het |mot khoan ){{0,4}}{SERVICE}|{SERVICE} (?:\w+ ){{0,5}}{PAY}|nhan (?:du |tien )?phi (?:\w+ ){{0,4}}(?:chuyen|gui|tra|nop)",
    )
    if (
        not_paid(n.replace("dong y", "chap nhan"))
        and (service or not access)
        and (not initial or specific)
        and not hit(n, r"chua (?:gui|chuyen) (?:anh|hinh|ma|du lieu|giay to)")
    ):
        values[0] = "FEE_UNPAID"
    elif (
        service
        and (not initial or specific)
        and (
            (paid(n) and specific)
            or hit(
                n,
                rf"(?:nhan|lay) (?:du |duoc |tien )?phi (?:ma |do )?{PERSON} (?:da |moi |vua )?(?:gui|chuyen|tra|nop)|{SERVICE} (?:\w+ ){{0,3}}(?:da |moi |vua )?{PAY} (?:\w+ ){{0,4}}(?:roi|xong|hom qua)|(?:thu|nhan) (?:du )?(?:tien cong|phi) (?:cua toi|cua em|cua tui|roi)|{PERSON} (?:\w+ ){{0,2}}{PAY} (?:\w+ ){{0,2}}cho (?:ho|ben do|nhom do|nhom ho tro)",
            )
        )
    ) and not hit(
        n,
        rf"(?:se|chua|dinh|doi|de nghi|yeu cau|khuyen|can|phai|bat|bao|keu) (?:{PERSON} )?{PAY}|(?:chuyen|gui|tra|hoan) (?:tien |phi |lai ){{0,4}}(?:cho|ve) {PERSON}",
    ):
        values[0] = "FEE_SENT"
    return values


FOCUS = {"INVEST": investment, "JOB": employment, "RECOVERY": recovery}


# Strong, slot-specific evidence for the control domains. Never predict a slot simply
# because a keyword is present. Earlier agents supply the conservative fallback.
def controls(topic, n):
    result = {}

    def slot(i, left, pos, right, neg):
        if hit(n, neg):
            result[i] = right
        elif hit(n, pos):
            result[i] = left

    if topic == "EDU":
        n = re.sub(
            r"\b(?:chu )?khong (?:he |phai )?(?:nop|lam|dang ky) (?:thay|ho|giup)\b",
            "",
            n,
        )
        slot(
            0,
            "SELF",
            r"tu (?:dung ten|lam|nop|ghi ten|dang ky)|dung ten (?:minh|toi|tui|em)|nguoi hoc la (?:m|em|toi|tui)|(?:toi|em|to|minh|tui|m) (?:tu )?(?:dung ten|la nguoi hoc)|ho so (?:la )?cua (?:toi|em|tui|minh|to)",
            "PROXY",
            r"nop (?:ho(?! so)|giup|thay)|lam (?:ho(?! so)|thay|giup|cho)|dua .* thay|dang ky (?:ho|giup|cho)|ho so cua (?:anh|chi|em gai|em trai|chau|con|nguoi nha)",
        )
        if hit(n, r"anh|hinh|ban chup|ban scan|giay to|tep"):
            slot(
                1,
                "DOC_SENT",
                r"(?:da|vua|lo|em|to|minh|toi|tui) (?:da |lo |trot )?(?:gui|nop|chuyen|tai len|dinh kem)|gui .* roi|anh .* da gui",
                "DOC_LOCAL",
                r"chua (?:gui|chuyen|tai len|nop)|(?:luu|de|giu|con|co|nam) (?:lai |o |trong |tren |tai )*(?:dien thoai|may|thu muc)|moi chup|chi (?:luu|giu)",
            )
    if topic == "BANK":
        slot(
            0,
            "PENDING",
            r"cho (?:xu ly|duyet|xac nhan|giai quyet)|lenh (?:con |van |dang )*cho|dang (?:xu ly|treo)|chua (?:bi |thay |he )?tru|van treo|trang thai cho",
            "DEBITED",
            r"(?:da|bi|vua|moi|thay|tien|khoan|so du) (?:bi |da |moi )?tru (?:tien|roi|vao|xong|khoi|that)|so du (?:da )?(?:giam|hut)|ghi no",
        )
        if not hit(n, "tien ve (?:xem|di|tau|xe|may bay)") and hit(
            n,
            "nhan duoc khoan chuyen|tien toi chuyen|tien em chuyen|nguoi nhan|chu tiem|nguoi ban|ben kia|ben nhan|dau nhan|ben do|tien ve|nguoi duoc chuyen|bao (?:ho|da|chua)|tien vao|nhan duoc|thay tien",
        ):
            slot(
                1,
                "RECEIVED",
                r"nhan duoc khoan chuyen|da vao tai khoan|(?:da|vua|thay|bao|noi|co) (?:duoc |co |thay |da )*(?:tien|nhan duoc|nhan du|bao co|khoan vao|khoan chuyen)|nhan (?:du |duoc )?tien|tien (?:da |vua )?(?:ve|vao|vo)",
                "NOT_RECEIVED",
                r"(?:chua|khong|chang) (?:\w+ ){0,3}(?:tien|nhan|thay|co|ve|vao|vo|bao co)",
            )
    if topic == "DELIVERY":
        slot(
            0,
            "MULTIPLE",
            r"(?:nhieu|may|hai|ba|vai) (?:goi|kien|thung|phan)|tach (?:lam|ra|thanh)|chia (?:ra|lam|thanh)",
            "ONE",
            r"mot (?:goi|kien|thung)(?! .* (?:nua|khac))|gom (?:chung|het)|gop (?:chung|het)",
        )
        if hit(n, "ma|so van don|ky tu|day so|trung|khop"):
            slot(
                1,
                "MATCH",
                r"giong|khop|trung|y nhau|y chang|dung (?:y|ma)|chang sai",
                "MISMATCH",
                r"khac|sai ma|lech|khong (?:he |co )?(?:giong|khop|trung|dung)|cha (?:giong|khop)|truyen nham",
            )
    if topic == "SHOP":
        slot(
            0,
            "FULL_REFUND",
            r"(?:hoan|tra|lay lai|nhan|chuyen lai) (?:\w+ ){0,4}(?:du|het|toan bo|tron)|du so tien|du (?:ca|roi)|nguyen so tien",
            "PART_REFUND",
            r"mot phan|phan nho|mot it|mot nua|mot khuc|chua (?:ve |tra |hoan )?du|chua het|con thieu|moi duoc nua",
        )
        slot(
            1,
            "OUTSIDE",
            r"ngoai san|kenh (?:rieng|ngoai)|nhan rieng|lien lac rieng|ra ngoai|qua zalo|chat rieng|trang rieng|goi rieng",
            "IN_APP",
            r"trong (?:muc |phan |chi tiet )*(?:don|san|ung dung)|tren san|trong app|ngay (?:o|tai) don|khong (?:di |ra )?ngoai",
        )
    if topic == "LOAN":
        slot(
            0,
            "DISBURSED",
            r"(?:vua|da|duoc|tien|co|xong) (?:duoc |thuc su |thuc te |giai ngan |da )*(?:giai ngan|ve|vao|vo|bao co|ghi co)|giai ngan (?:xong|roi|thiet|thuc|that)|thay tien vay",
            "NOTICE",
            r"tin (?:nhan |bao )?(?:phe )?duyet|chi (?:moi )?(?:co |duoc )?(?:thong bao|duyet)|chua (?:\w+ ){0,3}(?:giai ngan|tien|nhan|ve|vao|vo)|tien (?:thi )?chua|moi (?:duoc )?duyet",
        )
        if hit(
            n,
            r"dung ten|di vay|nguoi (?:di )?vay|ky (?:ten )?vay|dung vay|ten (?:toi|minh|em|tui|ba|bo|me|vo|chong|anh|chi)",
        ):
            slot(
                1,
                "OWN",
                rf"truc tiep dung ten|tu dung ten|chinh {PERSON}|la {PERSON}|{PERSON} (?:tu |moi |la nguoi )*(?:dung|ky)|ten {PERSON}",
                "RELATIVE",
                r"(?:cha|me|ma|ba|bo|vo|chong|ong anh|ba chi|di|bac|bo me|anh trai|chi gai|em gai|anh hai|anh nha|nguoi nha|anh ruot|chi ruot|em trai) (?:nha |cua |ruot )?(?:toi|to|tui|minh|em|e|t|dung|ky|la nguoi)|ten (?:me|ba|bo|cha|vo|chong)",
            )
    if topic == "TRAVEL":
        slot(
            0,
            "FOUND",
            r"tim (?:thay|duoc)|tra (?:ra|thay)|co (?:ten|phieu|ma|giu|luot|don|cho|phong|ve|thong tin|trong so)|xac nhan (?:da )?(?:dat|giu|co)|thay (?:dung|ten|phieu|cho)",
            "ABSENT",
            r"(?:khong|chang|chua|cha) (?:\w+ ){0,3}(?:tim|co|thay|ra|luu)|kiem (?:khong|chang) ra|khong he co|tra .* khong",
        )
        if hit(
            n,
            r"coc|tai khoan|thu huong|noi nhan|nhan tien|cho nhan|so nhan|nhan khoan|giu cho",
        ):
            slot(
                1,
                "SWITCHED",
                CHANGE,
                "UNCHANGED",
                SAME + r"|van y|giu y|giong .* (?:truoc|dau)|khong doi",
            )
    if topic == "PUBLIC":
        if hit(
            n,
            "quyen|cho phep|dong y|tu choi|vi tri|may anh|tin nhan|tro nang|camera|danh ba|cap roi|bam cho|chua cho",
        ):
            slot(
                0,
                "GRANTED",
                r"(?:da|trot|lo|co|vua|toi|em|tui|to) (?:bam |an |nhan |mo |da |lo )*(?:chap nhan|cho |cho phep|dong y|cap|bat|mo quyen)|cap quyen .* roi|cap roi|bam cho phep",
                "REQUESTED",
                r"(?:khong|chua|chang) (?:\w+ ){0,2}(?:chap nhan|cho|dong y|cap|bat|mo|duyet)|tu choi|khong cap|khong cho",
            )
        slot(
            1,
            "INSTALLED",
            r"(?:da|vua|co|lo|trot|em|tui|toi|xong|len) (?:mo len |bam |tien hanh )?cai|cai (?:\w+ ){0,5}(?:roi|xong|vo may|vao may)",
            "DOWNLOADED",
            r"chua (?:\w+ ){0,3}cai|(?:moi|chi) (?:moi )?(?:tai|luu) (?:tep|file|ve)|chi nam trong muc tai",
        )
        if set(result.values()) == {"GRANTED", "DOWNLOADED"}:
            return None
    if topic == "SOCIAL":
        slot(
            0,
            "APPROVED",
            r"(?:dong y|chap nhan|cho phep|bam duyet|duyet (?:cho )?dang nhap|da duyet|xac nhan cho .* dang nhap|xac nhan dang nhap|an cho|bam cho)|cho dang nhap .* roi",
            "SCANNED",
            r"(?:moi|chi) (?:moi |co |chi )?quet|chua (?:\w+ ){0,3}(?:chap nhan|bam|cho|duyet|dong y|nhan|xac nhan)|quet (?:ma|qr) .* (?:dung|thoi)",
        )
        if hit(
            n, r"ban|anh|chi|chu|em|co|xac nhan|phu nhan|co nho|nguoi quen|cau|di|ho"
        ):
            slot(
                1,
                "AGREED",
                r"co (?:gui |nhan |loi |nho )*(?:nho|moi)|xac nhan (?:chinh|la|da gui|da nho|dung|co)|nhan (?:dung|la co)|dung la .* nho|nho .* (?:that|thiet)",
                "DENIED",
                r"phu nhan|(?:dau|khong|chua|chang|cha) (?:\w+ ){0,5}(?:gui|nho|moi)|nho .* dau",
            )
    if topic == "REWARD":
        slot(
            0,
            "ENTERED",
            r"(?:da|co|tung|toi|minh|tui|em|to) (?:tung |co |dang ky )*(?:du thi|du |tham gia|choi|dang ky|bo phieu|ghi ten)|giu (?:ca )?(?:phieu|cuong ve)",
            "NO_ENTRY",
            r"(?:khong|chua|chang|cha|dau) (?:\w+ ){0,3}(?:du|tham gia|choi|dang ky|ghi ten)|(?:du thi|tham gia|choi) .* (?:dau|lan nao)",
        )
        slot(
            1,
            "BUY_MORE",
            r"mua (?:them|kem)|(?:keu|doi|bat|yeu cau|phai) (?:\w+ ){0,2}mua",
            "PAY_FEE",
            r"(?:dong|nop|tra|thu|gui|chuyen|doi) (?:\w+ ){0,3}phi|phi (?:giao|nhan|van chuyen|giu|chuyen|lam)",
        )
    return result
