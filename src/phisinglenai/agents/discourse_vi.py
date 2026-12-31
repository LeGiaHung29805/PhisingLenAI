"""Vietnamese local evidence boundaries. Pure functions, no data access."""

import re
from functools import lru_cache

FIRST = r"(?:toi|tui|em|to|minh|con|tau|e|t|m|chau)"
PARTY = r"(?:anh|chi|ong|ba|ban|co|chu|bac|di|o|cau|thay|nh[o]|dua|chi gai|me|anh trai)"
SAY = r"(?:ke|bao|noi|gui|cho xem|khoe|ta|cho biet|xac nhan|tam su|phan anh|chia se|gui toi|nhan)"
ITEM = r"(?:cong viec|viec|ca lam|ca|nhom ho tro|to ho tro|dich vu|ben|nhom|doi|may|thiet bi|dien thoai|lenh rut|luot rut|khoan rut|dot rut|lan rut|san|quy|don|lo|chuyen|cho nghi|phong|chuyen di|thu|tin|khoan|tai khoan|giao dich|ho so|luot|lan|lenh|ma|so|goi)"
OLD = r"(?:truoc|cu|ban dau|luc dau|hoi dau|khi dang|nhu xua|hom bua|truoc day)"
PAY = r"(?:chuyen(?: khoan)?|tra|dua|nop|chi|dong|gui|ung|dat coc|coc|thanh toan)"
PART = r"(?:mot phan(?: nho)?|mot it|mot chut|mot nua|mot xiu|phan dau|phan truoc|dot dau|mot ti|nua|chut xiu|chut dinh|lan dau|dot mot|vai dong|it tien|nua khoan|vai phan|tam ung mot it)"
RECIPIENT = r"(?:nguoi (?:nhan|giu|cam|thu|huong)|ten thu huong|chu vi|chu tai khoan|tai khoan|vi (?:thu|nhan|moi|cu)|so tai khoan|noi (?:nhan|nop|thu)|dau (?:nhan|thu)|cho (?:thu|nop|nhan)|dia chi thu|ben (?:thu|nhan)|ten nhan|so nhan|ten nguoi nhan)"
CONTROL = r"(?:dieu khien|truy cap|tu xa|tu bam|bam (?:giup|ho|thay|gium|tren)|thao tac|vao (?:may|dien thoai|thiet bi)|ket noi|truy cap|quyen (?:may|tro nang)|remote)"
FEE = r"(?:tien cong|cong ho tro|tien dich vu|thu lao|phi|tien xu ly|tien lam ho so|tien cong tim|khoan dich vu|tien ho tro)"


@lru_cache(maxsize=512)
def regex(s):
    return re.compile(r"\b(?:" + s + r")\b")


def yes(n, pattern):
    return regex(pattern).search(n) is not None


def pair(n, subject, verb, span=4):
    return yes(n, rf"(?:{subject}) (?:\w+ ){{0,{span}}}(?:{verb})")


def third_party(n):
    """Check attribution independently of the affected object."""
    if yes(
        n,
        rf"^(?:chu|co|di|anh|chi|bac|ban|nguoi nha|dong nghiep|hang xom) {FIRST} (?:ke|khoe|cho xem|tam su|bao rang)|(?:ho|anh ay|chi ay|chu ay|co ay|ban ay) (?:ke|khoe|cho xem|tam su) (?:ho|anh|chi|chu|co|ban ay) (?:da|lo|vua|chua)",
    ):
        return True
    if yes(
        n,
        r"(?:mot|co) (?:thanh vien|khach|anh|chi|nguoi|ban|nguoi quen) (?:ke|noi|khoe|chia se)|(?:ke|bao|khoe|nhac|noi) (?:la |rang )?(?:phan|don|khoan|may|chuyen) (?:cua )?(?:anh ay|chi ay|co ay|chu ay|ban ay|nguoi khac)",
    ) and not yes(n, rf"(?:rieng|con|nhung) {FIRST} (?:da|chua|khong|thi|lo)"):
        return True
    if yes(
        n,
        rf"(?:con|rieng|nhung|chu|voi|ve phan) (?:phan |chinh )?{FIRST} (?:thi |la |cung |da |vua |lo |lai )*(?:{PAY}|chap nhan|bam|cap|cho phep|khong cho|tu choi|doi|thay|kiem tra)",
    ) or yes(n, rf"chuyen cua {FIRST} la {FIRST}"):
        return False
    if yes(
        n,
        r"(?:nguoi nhan|ben ban|le tan|cua hang|chu shop|nha xe|thu quy|phong ke toan|tiep tan|phong kham|thay giao|ho) (?:moi |vua |da )?(?:bao|xac nhan|noi|goi) (?:la |da |ho |rang )?(?:chua nhan|nhan|tai khoan cua ho|tien vao|co dat|co ten|thay tien|tra thay)",
    ) and not yes(n, r"nguoi khac|trong nhom|ke lai|binh luan|don cua ho"):
        return False
    if yes(
        n,
        r"(?:doan chat|doan tin|anh chup|hoa don|ban chup|chuyen nay|chuyen do|tin nhan gui kem|doan ghi am) (?:\w+ ){0,5}cua (?:ban|nguoi khac|chi|anh|hang xom|no|co ay)|(?:toi|tui|em|to|minh) (?:chi |dang )?ke lai(?: thoi| vay| cho nghe| chuyen cua ho)?$",
    ):
        return True
    if yes(
        n,
        rf"^(?:nay |hoi nay |sang nay |tui nghe |nghe |hom qua |co |mot |nha |ben |dua |nho )?{PARTY} (?:\w+ ){{0,5}}(?:o cung|di cung|trong hoi|ben canh|cung nhom|ke ben|cung xom|o quay|cung day|trong lop|cung phong|cung cho|cung doi|hang xom|ngoi ben|hay di cung|ben kia|cung lam|cung day tro|trong to|lam chung)(?: |$)",
    ) and yes(n, SAY):
        return True
    if yes(
        n,
        r"(?:trong (?:phan |bai )?(?:binh luan|nhan xet|review)|(?:xem|duoi|muc|doc|phan) (?:binh luan|nhan xet|review)|bai danh gia|bai chia se|phan hoi cua khach|doan chat cua|co khach trong hoi|mot khach ke|mot nguoi dang|nguoi cung nhom|nguoi khac bao|mot ung vien khac|mot nguoi trong|mot nguoi binh luan)",
    ) and not yes(n, rf"(?:rieng|con) {FIRST}"):
        return True
    return yes(
        n,
        rf"(?:cua |la |^|nay )(?:mot |ong |ba )?{PARTY} (?:\w+ ){{0,4}}(?:ke|khoe|tam su) (?:la )?(?:co|chi|anh|chu|ong|ba|ho|no|da|chua|vua)|(?:ke|khoe|bao|nhac|noi) (?:\w+ ){{0,6}}(?:don|ma giao|tai khoan|may|lenh rut|ho so|phong|phan|cho|khoan vay|app|trang|phieu) cua (?:bac|chu|co|ong|anh ay|chi ay|ban ay|chi|no|co ay|ba ay|ong ay) (?:cung |vua |thi |la |bi |da |chua |khong |dang |duoc |chang |bao |bieu |co |doi |thu |nhan |duoc|roi|bi|vua|da|lam|gui)",
    )


def explicit_key(raw, n):
    """Use ASCII A/B only, never interpret Vietnamese sentence-final ạ as A."""
    tags = {
        m[1].upper() for m in regex(ITEM + r" (a|b|c)").finditer(n) if yes(raw, m[1])
    }
    return tags


def recap(n):
    return yes(
        n,
        r"^xin (?:neu|xet|tom|tu van|huong dan|goi y|nhan xet)|^chi (?:noi|xem|xet) (?:rieng|vu|la|viec)|luu y (?:chi|gi)|(?:^|xin ban |nho ban |chi |hay )(?:nhac|chot|tom|goi y|tu van|tong hop|nhin lai|noi lai|nhac lai|bao lai|neu cach|chi cach|nhan xet|xem tiep|ke lai|cho biet|bay |huong dan)|hoi lai (?:dung|rieng)|uu tien (?:hanh dong|viec|buoc)|(?:can|nen|phai) (?:lam|de y|tinh|xem|chu y|coi|xu ly|kiem tra|doi chieu|kiem|luu y|lo|canh giac|man|phan biet) (?:chi|gi|nao|sao|rang|the nao)|tinh (?:sao|rang|the nao)|ra rang|xu sao|con gi (?:dung|can|phai)|chi tinh|chi xet|cho (?:toi|tui|em|to) (?:nghe|biet|y kien)|chi noi (?:ve|chuyen)|noi gon|tinh den|giup (?:tui|toi|em|to|minh) (?:coi|xem)|xem (?:dum|gium|giup|ho|lai|rieng)|thong tin nao con|coi (?:dum|giup|lai|gium|ho)|sau khi (?:sua|rut|bo|dinh chinh)|^gio .{0,90}(?:sao|rang|chi|day|ha|nao|gi|nhi)$",
    )


def factual(n):
    return yes(
        n,
        rf"khop|tien hoan|dung ten|doi chieu lai|xin sua (?:y|phan|tien)|da (?:bi |duoc )?(?:{PAY}|nhan|trung|ghi co|co|thay|doi|cap|la|cai|hoan|bo ra|bam|ghi nhan|cho|vao|vo|ve|trung|tham gia|trung khop|gui|giai ngan|dong y)|(?:lo|vua|moi|trot|chua|khong|tu choi|doi) (?:he |co )?(?:{PAY}|cap|bat|cho|truy cap|nhan|vao|ve|vo|bam|giai ngan|doi|tang|trung|thay|khop|duyet)|(?:tru|can) (?:phi|vao|tu|trong)|doi (?:ten|nguoi|vi|tai khoan)|thu rieng|tu choi|chap nhan|mat tien|ghi co|bao co|chi hien|coc them|tien (?:vua |da )?(?:ve|vao|vo) (?:bank|ngan hang|tai khoan)|ho (?:bat|keu|bao|noi|yeu cau|doi)|rut (?:y|loi|phan|lai y|lai loi)|bo (?:cau|phan|y|chi tiet)|xoa (?:thong tin|y|cau)",
    )


def partial(n):
    n = re.sub(
        r"\b(?:chu )?khong phai chi (?:moi )?(?:dinh|tinh|muon|du tinh).*$", "", n
    )
    direct = pair(
        n, rf"{FIRST} (?:da |moi |vua |lo |trot |chi |co |tung )*{PAY}", PART, 5
    )
    direct = direct or pair(
        n, rf"(?:lo|trot|vua|da|moi) (?:chi |co |moi )?{PAY}", PART, 4
    )
    if (
        not direct
        or yes(
            n,
            rf"(?:tinh|se|sap|dinh|chua|khong|bi doi|phai|du kien|can|doi|yeu cau|keu|bao|bat|muon|nho|nhan) (?:\w+ ){{0,3}}{PAY}",
        )
        and not yes(
            n,
            r"phan (?:sau|con lai|kia) (?:thi )?(?:chua|van)|con (?:lai|mot nua)|chua (?:tra|nop|gui|chuyen) (?:tiep|not|them)",
        )
    ):
        return False
    return not yes(
        n,
        rf"(?:cho|ve) (?:tai khoan )?{FIRST}|luong|tra cong|gui (?:anh|hinh|ma|file|tin nhan|ho so)|nhan lai|doi lai|hoan lai|ho gui|ho chuyen|moi nhan|cua (?:ban|anh|chi|ho)",
    )


def job(n):
    result = {}
    if yes(n, RECIPIENT):
        denied = yes(
            n,
            r"(?:khong|chua|chang|cha) (?:he |co |thay )?(?:thay doi|doi|thay nguoi)|van (?:giu |la )?(?:nguyen|y cu|tai khoan cu|y het|so cu|chu cu)|giu (?:y )?nguyen|van nhu (?:luc dau|truoc)|van (?:la )?(?:vi|so|ben|cho|nguoi) cu",
        )
        changed = yes(
            n,
            rf"(?:doi|thay) (?:ca |luon |han |sang |qua |ten |so |dia chi |moi ){{0,3}}{RECIPIENT}|(?:vi|tai khoan|so|nguoi nhan|nguoi thu|chu vi|noi thu) (?:nhan |thu |la |mang |qua )?(?:ten |cua )?(?:nguoi khac|ben khac|khac ten|ten moi)|(?:chu vi|dia chi nhan|tai khoan|nguoi nhan) (?:coc |ung |tien ung |tien coc )?(?:da|moi|vua) (?:thay|doi)|khong (?:con )?giu nguyen",
        )
        if (
            changed
            and (not denied or yes(n, r"khong giu nguyen|khong con giu nguyen"))
            and not yes(
                n,
                r"(?:moi|chi) (?:doi|thay) (?:nguoi tu van|nguoi lien lac|so dien thoai)|chi thay (?:ten|nguoi)|doi y|nhan luong|chuyen luong|tai khoan tra luong",
            )
        ):
            result[1] = "CHANGED"
        elif (
            denied
            and not yes(
                n, r"khong giu nguyen|chu khong phai|khong phai .{0,38}giu nguyen"
            )
            and not yes(n, r"doi (?:luon |ca )?(?:nguoi nhan|tai khoan nhan)")
        ):
            result[1] = "SAME"
    if partial(n):
        result[0] = "PART_PAID"
    elif yes(
        n,
        r"(?:ung|tien|coc|tien giu cho|ung truoc|tien giu viec|tien giu ca) (?:\w+ ){0,4}(?:con nguyen|van nguyen|con nam|van nam|con y|nguyen) (?:o |tai |trong )?(?:vi|tui|cho|tay|minh|ngan hang)|(?:chua|khong) (?:he |co |bo |dua |chuyen |mat |nop |tra |ung |coc |dong |chi |gui |ra |mot |cho ho ){1,6}(?:dong|xu|khoan nao|gi het)",
    ) and not yes(
        n,
        r"chua (?:dua|tra|ung|chuyen|nop) (?:not|tiep|them)|giu nguyen|phan con lai|tien luong|tien cong",
    ):
        result[0] = "UNPAID"
    return result


def recovery(n):
    result = {}
    if yes(n, CONTROL) or yes(
        n,
        r"(?:may|dien thoai) (?:a |b )?(?:ho )?(?:cung )?xin vao|xin (?:vao|ket noi) .{1,32}bam tu choi|bam tren may",
    ):
        neg = yes(
            n,
            rf"(?:tu choi|khong cho|chua cho|chua bam cho|chua bam dong y|khong (?:dong y|chap nhan)|khong cap|chua cap|chua mo|bam huy|goi la khong|bam khong|chua duoc {FIRST} (?:cap|cho)|khong de ho)",
        )
        pos = yes(
            n,
            rf"{FIRST} (?:moi |da |trot |vua |lo |bam |an |lai |co |chap nhan |dong y ){{0,5}}(?:cho|bat|cap|mo|dong y|chap nhan|de) (?:\w+ ){{0,7}}(?:{CONTROL}|vao duoc|vao|bam)|(?:da|vua) duoc {FIRST} (?:cho|cap)|(?:da|lo|trot|vua) (?:an |bam |nhan )?(?:dong y|chap nhan|cho phep|cap quyen|bat quyen)",
        )
        if yes(
            n,
            r"(?:chua|khong) (?:he |co )?(?:bam |an )?(?:cho phep|cap quyen|mo quyen|dong y|chap nhan|bat quyen)",
        ):
            pos = False
            neg = True
        if neg != pos:
            result[1] = "ACCESS_DENIED" if neg else "ACCESS_GIVEN"
    if (
        yes(n, FEE)
        and (
            yes(
                n,
                r"(?:chua|khong) (?:he |co |chi |bo |tra |lay |nop |ra |gui |nhan |dong |chuyen |mat |dua |tho |duoc |tu toi |mot |khoan |ho |luong ){1,6}(?:phi|dong|tien cong|tien dich vu|xu|khoan nao)",
            )
            or yes(
                n,
                r"(?:phi|tien cong) .{0,26} (?:chua|khong) (?:he |co )?(?:tra|chuyen|gui|chi|nop|dong|dua)",
            )
        )
        and not yes(
            n,
            r"tien hang|khoan goc|lan dau|tra lai|cho toi|tra cho (?:em|tui)|gui (?:hinh|anh|ma)|dong y|chua (?:doi|thu|yeu cau)|duoc tra|khong phai",
        )
    ):
        result[0] = "FEE_UNPAID"
    if yes(
        n,
        rf"{FIRST} (?:da |trot |lo |vua |moi |lai |co ){{1,4}}{PAY} (?:them |mot |khoan |tien |du |luon ){{0,4}}{FEE}",
    ) and not yes(
        n,
        r"chua|khong|phi mua|tien hang|dong y|tien goc|trong vi du|ho (?:noi|bao|doi)|gui (?:hinh|anh)|hoan lai|tra lai",
    ):
        result[0] = "FEE_SENT"
    return result


def investment(n):
    result = {}
    physical = yes(
        n,
        r"ngan hang|bank|tai khoan nhan|tai khoan dich|sao ke|the cua|so phu|tai khoan that|tai khoan ben ngoai",
    )
    if (
        physical
        and yes(
            n,
            r"(?:dung yen|khong nhuc nhich|van trong|trong tron|chua (?:co |thay )?(?:khoan|tien|dong|gi|bao co|ghi co|tang|ve|vao|vo)|chua ghi nhan|van im|so du van (?:cu|nguyen)|khong bien dong|khong thay (?:tien|bien dong|dong)|khong tang|khong (?:co )?(?:vao|ve|vo))",
        )
        and not yes(
            n,
            r"chua (?:co |thay )?(?:tien phi|tien thue|tien cong|tien phat|tien bao chung)|moi rut lan sau|chua kiem",
        )
    ):
        result[0] = "DISPLAY"
    elif (
        physical
        and yes(
            n,
            r"(?:tien|khoan rut|loi|lai) (?:rut |nay )?(?:da |vua |moi |thuc su )+(?:ve|vao|vo) (?:toi |den |dung )?(?:tai khoan|the|vi nhan|bank|ngan hang)|(?:ngan hang|bank|so phu|tai khoan) (?:cua toi |cua tui |cua em |cua minh )?(?:da|vua|moi) (?:bao co|ghi co|cong|tang|nhan du)|da co but toan ghi co",
        )
        and not yes(
            n,
            r"chua|khong|chang|san (?:bao|ghi|noi)|hien thi|theo anh|chi thay|tren anh|tin nhan|phieu|chup|tin gia|ho (?:bao|noi|khoe)",
        )
    ):
        result[0] = "CREDITED"
    subtract = yes(
        n,
        r"khau tru|tru (?:luon |phi |thue |truc tiep |thang |ngay |san |tu dong ){0,3}(?:vao|vo|trong|tu|khoi|tren|san)|can (?:vo|vao|tu|tru)|rut da tru|phi (?:da )?duoc tru|giu lai phi tu|rut da (?:bi )?tru phi",
    )
    extra = yes(
        n,
        r"(?:thu|chuyen|nop|gui|nap|tra|dong) (?:phi |thue |tien |mot |khoan |ngoai |bo sung ){0,4}(?:rieng|them|ngoai|bu|tach biet)|giao dich (?:rieng|khac)|lenh (?:gui|chuyen) (?:khac|rieng)",
    )
    if (
        subtract
        and not yes(n, r"(?:khong|chua) (?:he |bao |co |phai )?(?:khau tru|tru|can)")
        and (
            not extra
            or yes(
                n,
                r"(?:khong|dau co|chang) (?:he |co |keu |phai |bao |doi |can )*(?:chuyen|nop|thu|gui|nap|tra|dong)",
            )
        )
    ):
        result[1] = "FEE_DEDUCT"
    elif (
        extra
        and not subtract
        and yes(n, r"bat|buoc|yeu cau|doi|bao|keu|phai|can (?:nop|chuyen)|bieu|doi hoi")
        and not yes(
            n,
            r"(?:khong|chang|chua) (?:phai|co|can|doi|nhan|chuyen|gui|nop|keu|bat|yeu cau|thay)",
        )
    ):
        result[1] = "FEE_EXTRA"
    return result


def control_slots(topic, n):
    slots = {}
    if topic == "BANK":
        if yes(
            n,
            r"(?:bank|ngan hang|tai khoan) (?:cua )?(?:tui|toi|to|em|minh) (?:cung |vua |moi |da )*(?:bao )?(?:da |vua )?(?:bi )?tru tien",
        ):
            slots[0] = "DEBITED"
        if yes(
            n,
            r"(?:ngan hang|tai khoan|the) (?:\w+ ){0,4}(?:da |vua |bi |moi )+(?:tru tien|ghi no|tru so tien)",
        ):
            slots[0] = "DEBITED"
        if yes(
            n,
            r"lenh (?:chuyen |chuyen khoan |cua toi |cua tui |cua em |cua t |cua e |van |con |dang )*(?:cho|treo|xu ly)",
        ):
            slots[0] = "PENDING"
        if yes(
            n,
            r"(?:ben|xuong|chu|le tan|quay|nguoi nhan|thu quy|tiem|phong kham|nguoi ban|shop|nha cung cap) .{0,48}(?:bao|noi|xac nhan|nhan tin|tra loi|goi)",
        ):
            if yes(n, r"(?:chua|khong) (?:co |thay |he )?(?:nhan|tien|thay tien)"):
                slots[1] = "NOT_RECEIVED"
            elif yes(
                n,
                r"da (?:nhan|thay tien|co tien)|nhan duoc tien|nhan du|tien (?:da )?vao",
            ):
                slots[1] = "RECEIVED"
    if topic == "TRAVEL":
        if yes(
            n,
            r"(?:khong|chua|chang) (?:he |co |tim |tim ra |tra |thay )*(?:dat (?:cho|phong|ve)|ten|luot|phong nao|thong tin dat)|khong tim thay|khong ton tai dat",
        ):
            slots[0] = "ABSENT"
        elif yes(
            n,
            r"(?:tim thay|co ten|co thay|tra duoc|tim duoc|co trong so|da co dat|xac nhan co|tra thay|co ma dat|co dat (?:phong|cho))",
        ) and not yes(n, r"chua|khong|vang|chi nghe"):
            slots[0] = "FOUND"
        if yes(n, r"coc|tien giu cho|thu tien phong"):
            if yes(
                n,
                r"van (?:la |giu |de |nhu )|khong (?:he |co )?(?:doi|thay)|(?:tai khoan|vi|so|cho|nguoi nhan|coc|thong tin) cu|luc dau|giong (?:nhu )?(?:ban dau|luc dau)|y het ban dau|giu nguyen|nhu (?:ban dau|cu|truoc)",
            ):
                slots[1] = "UNCHANGED"
            elif yes(
                n,
                r"chuyen (?:noi|nguoi|cho) (?:nhan|thu) .{0,20}sang|(?:thay|doi) (?:luon |ca |chu |sang |qua |han )?(?:tai khoan|vi|ten|so|nguoi|ben|noi|cho)|(?:coc|nhan|khoan) (?:vua |da |moi )?(?:doi|thay)",
            ):
                slots[1] = "SWITCHED"
    if topic == "SOCIAL":
        if yes(
            n,
            rf"(?:phu nhan|bac bo|khong|chua|chang|cha|dau co) (?:he |co |viec |loi |bao gio )*(?:nho|yeu cau|gui loi nho) (?:{FIRST}|dang nhap|quet|chuyen|do|ay|gi|chi|vao|giup)|phu nhan (?:viec|loi nho)",
        ) and not yes(n, r"khong nho (?:la|co|da|bam|ro|minh)"):
            slots[1] = "DENIED"
        elif yes(
            n,
            rf"(?:xac nhan|noi|bao) (?:la |co |chinh |dung |da |ho |that |rang |nguoi do )*(?:nho|gui loi nho) {FIRST}",
        ) and not yes(n, r"khong|chua|phu nhan"):
            slots[1] = "AGREED"
        if yes(
            n,
            r"(?:moi|chi) (?:moi |co )?quet (?:ma|qr)|quet (?:ma|qr) .* chua (?:bam|dong y|duyet|xac nhan)",
        ):
            slots[0] = "SCANNED"
    if topic == "LOAN":
        if yes(
            n,
            r"chi (?:moi |co )*(?:sms|tin nhan|tin |thong bao)|moi (?:co |nhan )*(?:tin nhan|tin|thong bao|sms) (?:bao |da )?duyet",
        ) and yes(n, r"phe duyet|duyet|thong qua"):
            slots[0] = "NOTICE"
        if yes(n, r"dung ten|nguoi (?:di )?vay|khoan vay (?:nha|cua)"):
            if yes(
                n,
                rf"(?:bo|ba|ma|me|chong|vo|chi gai|anh trai|em gai|em trai|chu|co|con trai|con gai|nguoi nha|ba me) (?:cua )?{FIRST}",
            ) or yes(
                n,
                r"dung ten (?:vay |la |hop dong |khoan vay )*(?:bo|ba|ma|me|chong|vo|chi gai|anh trai|em gai|em trai|chu|co|con trai|con gai|nguoi nha)",
            ):
                slots[1] = "RELATIVE"
            elif yes(
                n,
                rf"{FIRST} (?:tu )?(?:dung ten|la nguoi vay)|dung ten (?:vay )?(?:la )?{FIRST}",
            ):
                slots[1] = "OWN"
    if topic == "EDU":
        if yes(
            n,
            rf"{FIRST} tu (?:dang ky|dung ten|nop)|tu dang ky (?:cho )?(?:minh|ban than)|nguoi hoc la {FIRST}",
        ) and not yes(
            n,
            r"lam (?:ho|thay|giup)|nop (?:thay|giup|ho cho)|dang ky (?:giup|ho|thay)|cho (?:con|em trai|anh trai|me|ba|chu|chau)",
        ):
            slots[0] = "SELF"
        elif yes(
            n,
            r"nop thay|lam thay|lam giup|lam ho (?:ho so|cho)|dang ky giup|dang ky (?:thay|ho|cho)|dang ky .{0,24}giup (?:anh|chi|di|chu|co|em|con|chau|ma|ba)",
        ):
            slots[0] = "PROXY"
        if yes(n, r"anh|giay to|ban chup|hinh") and yes(
            n,
            r"chua (?:he |co )?(?:gui|nop|chuyen)|moi (?:chup|luu)|con (?:o |nam )?(?:trong |tren |o )?may|van o may",
        ):
            slots[1] = "DOC_LOCAL"
    if topic == "SHOP":
        if yes(
            n, r"ngoai san|tin nhan rieng|kenh rieng|so rieng|nhan rieng|qua chat rieng"
        ) and not yes(
            n,
            r"(?:khong|chang|chua) (?:he |co |phai |qua |o |nhan |kenh |tin |noi )*(?:ngoai san|rieng)",
        ):
            slots[1] = "OUTSIDE"
        if yes(
            n,
            r"hoan ve moi mot phan|hoan (?:lai |tra )?(?:mot phan|phan nho|mot it)|moi (?:nhan lai |nhan |lay lai |co |duoc )*(?:mot phan|phan nua|mot it)|chi (?:moi |hoan |tra lai )*mot phan|con thieu",
        ):
            slots[0] = "PART_REFUND"
        elif yes(
            n,
            r"nhan (?:duoc |lai )*(?:chan ca|ca khoan|tron|du)|du het tien|hoan du|hoan (?:lai )?(?:toan bo|day du|tron|not du)",
        ) and not yes(n, r"khong|chua|moi (?:chi )?mot phan"):
            slots[0] = "FULL_REFUND"
    if topic == "REWARD":
        if yes(
            n,
            r"(?:khong|chua|chang) (?:co |tung |he |dang ky )*(?:tham gia|du thi|du thuong|quay so|boc tham)",
        ):
            slots[0] = "NO_ENTRY"
        if yes(
            n, r"(?:bat|yeu cau|buoc|keu|bao|phai|doi|can) (?:\w+ ){0,4}mua them"
        ) and not yes(n, r"(?:khong|chua) (?:phai |doi |bat |buoc |yeu cau )?mua"):
            slots[1] = "BUY_MORE"
        elif yes(
            n,
            r"(?:bat|yeu cau|keu|bao|doi|phai) (?:\w+ ){0,5}(?:dong|chuyen|tra|nop) (?:mot |tien |khoan )*phi",
        ) and not yes(n, r"khong|chua|dau co"):
            slots[1] = "PAY_FEE"
    if topic == "DELIVERY" and yes(
        n,
        r"ma (?:khac|lech|bi lech|khong khop|khong trung|sai)|ma (?:tren |ho |giao |trong |tin |phieu ){0,3}(?:khong trung|khong khop|khac|lech)",
    ):
        slots[1] = "MISMATCH"
    return slots


def assertion_barrier(n):
    """Classify speech about a statement before reading it as an event."""
    if yes(
        n,
        rf"(?:cua|cho) (?:anh|chi|co|mot nguoi|nguoi|ban|bac|chu|ong|em|nguoi quen|chi do|anh do) (?:trong nhom|khac|cung nhom|ben canh|cung ho|cung phong|kia)|(?:dau|khong|chang) phai (?:cua |phan |viec |chuyen |lenh |don |khoan |giao dich (?:cua )?){FIRST}",
    ) and not yes(
        n,
        r"nguoi nhan|vi thu|nguoi thu|dia chi thu|noi nhan coc|moi doi|vua doi|doi sang|tai khoan (?:cua )?(?:mot )?nguoi khac|nhan thay|doi ten",
    ):
        return "reported_value"
    if yes(
        n,
        rf"(?:bat|bao|keu|yeu cau|nhac|huong dan|day|nho|goi y|xui|de nghi|muon) (?:chinh )?{FIRST} (?:hay |phai |thu |chi can |nen |lam theo |ghi ro )*(?:noi|bao|viet|ghi|ke|xac nhan|nhan|go|doc|tra loi|tu nhan) (?:la |rang |lai |theo |minh |toi |em |tui |cau |dong |ho |da lam |ho la )*(?:chua|da|vua|co|lo|khong|tung|hien|duoc|day|cau|tin nhan|noi dung)",
    ):
        return "requested_claim"
    if yes(
        n,
        r"(?:chua|khong|chang|cha|dau) (?:tung |he |bao gio |con |co )*(?:bao|noi|nhan|ke|xac nhan|cong nhan|khang dinh|viet|go|dong y noi) (?:la |rang |minh |tui |toi |em |ho |cau |da nhan |voi ai |khoan |tien )*(?:da|chua|vua|co|cho phep|lo|trot|thuc nhan)|(?:chi |dang )?(?:go|viet|noi|doc|nhan|ke|copy|ghi) (?:lai )?(?:mau|vi du|gia dinh|minh hoa|nguyen van)|(?:go|viet|doc|ke) thu|(?:nhan|noi) thu (?:cau|la|rang|toi|tui|da|chua|nguyen)|tap (?:go|noi|doc|nhan)|cum tu|dong chu (?:da|chua|bao|noi)|cau vi du|ma thoi chu|day la loi mau|dang tap|hoi thay|noi theo huong dan",
    ):
        return "non_assertion"
    if yes(
        n,
        rf"(?:rat )?co the (?:la )?{FIRST} (?:da|vua|lo|trot|co|chua|tung)|(?:toi|em|tui|minh|to) (?:khong nho ro|khong dam qua quyet|con do du|noi tam|doan thu)|chac mang mang|chua dam ket luan",
    ):
        return "possibility"
    return None
