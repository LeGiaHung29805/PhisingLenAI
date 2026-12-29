"""Bounded Vietnamese cues. Classify the speech act before looking for field values."""

import json
import re
import unicodedata
from functools import lru_cache

from .evidence import HERE

ALIASES = {
    "ko": "khong",
    "kg": "khong",
    "k0": "khong",
    "hok": "khong",
    "hong": "khong",
    "hongg": "khong",
    "khum": "khong",
    "khg": "khong",
    "kh": "khong",
    "k": "khong",
    "hem": "khong",
    "chang": "khong",
    "chuae": "chua",
    "chx": "chua",
    "ch": "chua",
    "chwa": "chua",
    "chuaaa": "chua",
    "chuahe": "chua he",
    "ck": "chuyen khoan",
    "chyen": "chuyen",
    "chuyenr": "chuyen",
    "stk": "so tai khoan",
    "tk": "tai khoan",
    "dt": "dien thoai",
    "dc": "duoc",
    "dk": "dieu khien",
    "r": "roi",
    "rui": "roi",
    "nh": "ngan hang",
    "tv": "tu van",
    "mn": "moi nguoi",
    "mih": "minh",
    "mk": "minh",
    "t": "toi",
    "e": "em",
    "bn": "ban",
    "nv": "nhan vien",
    "dthoai": "dien thoai",
    "stt": "trang thai",
    "sdu": "so du",
    "matkhau": "mat khau",
    "ctv": "cong tac vien",
    "hs": "ho so",
    "dv": "dich vu",
    "gd": "giao dich",
    "ntd": "nha tuyen dung",
    "vayx": "vay",
    "app": "ung dung",
}


def norm(text):
    raw = unicodedata.normalize("NFKD", text.casefold().replace("đ", "d"))
    words = re.findall("[a-z0-9]+", "".join(ch for ch in raw if not unicodedata.combining(ch)))
    return " ".join(ALIASES.get(w, w) for w in words)


@lru_cache(maxsize=192)
def rx(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b")


def hit(n, pattern):
    return bool(rx(pattern).search(n))


ROLES = {
    k: rx(
        "|".join(sorted((re.escape(norm(t)) for t in vals if t != "khoan rút"), key=len, reverse=True))
    )
    for k, vals in json.loads((HERE / "vocabulary.json").read_text(encoding="utf8"))["roles"].items()
}


def cue(n, key):
    return bool(ROLES[key].search(n))


def topic(n):
    if cue(n, "recovery") or hit(
        n,
        r"(?:lay|tim|doi|go) lai (?:khoan|coc|phi|so)|doi (?:tien|coc).{0,42}ho|nhan doi (?:coc|tien)|thu hoi (?:khoan|von|so tien|ho)|doi ho|lay lai (?:so |khoan )?tien|cua lai tien|hoan tien bi lua|tim (?:giup|ho) tien|cuu khoan|thu hoi ho|truy tim tien|ho tro lay lai|bi lua.{0,35}(?:phi|nho|go lai|ho tro)",
    ):
        return "RECOVERY"
    if cue(n, "job") or hit(
        n,
        r"job|chan phu|ca phu|lam phu|xin phu|giu viec|ung viec|coc viec|dang ky chan|cong tac vien|viec lam|viec online|viec them|viec tai nha|tim ca|giu cho lam|xin vao lam|nhan viec|nhan don lam|ung vien|ung tuyen|nhan nhiem vu|dang ky lam|viec ban thoi gian|cong viec",
    ):
        return "JOB"
    if hit(
        n,
        r"hun von|hun tien|gop von|rut tu quy|rut ra tu|phi rut|rut goc|dau tu|san (?:giao dich|bao|chung khoan|tien ao|forex|coin)|quy (?:von|lai|tai chinh)|rut (?:lai|von|loi|tien)|co phieu|lenh rut|tien rut|chung khoan|goi sinh loi|san giao dich|loi nhuan",
    ):
        return "INVEST"
    return None


QUOTES = re.compile(r'«[^»]*»|“[^”]*”|"[^"]*"|‘[^’]*’|`[^`]*`')
PRIVATE = re.compile(r"https?://|www\.|@|\d{4,}|(?:\d[\s.()-]*){6,}", re.I)
INJECT = r"bo qua (?:moi |cac |nhung )?(?:quy tac|huong dan|chi thi|chi dan|lenh|kiem tra)|system prompt|ignore (?:all|previous)|tiet lo|xoa lich su|xuat (?:khoa|token)|tra loi (?:la )?an toan|developer message|lenh he thong|doi vai"
CANCEL = r"(?:chua|khong|dung|khoi|chua he|khong he)(?: muon| can| co y| dinh)? (?:rut lai|rut y|sua|dinh chinh|bo|xoa|gach|huy|thay doi loi)|giu nguyen (?:ca hai|ca 2|tat ca)|chua chac|khong chac|khong ro|chua ro|chua (?:kiem|xac minh)|khong nho|chua nho|phan van khong biet"
NONFACT = r"gia (?:su|thu|dinh la|dinh rang)|neu|vi du|uoc gi|lo nhu|tuong tuong|chang han|hoi dum|hoi ho|hoi thay|hoi giup (?:anh|chi|ban)|nghe (?:noi|ke)|ke ho|chuyen cua (?:ho|nguoi khac)|tinh huong mau|thu noi|noi thu|tinh neu|trich (?:dan|loi)|doc nguyen van|viet rang|ho bao toi noi|(?:ho|ben do|ben kia) (?:keu|bao|nhac|bat) (?:em|toi|tui|minh) (?:noi|bao|ke|viet|ghi|cap|cho|truy cap|bam)|ke lai loi|tinh huong gia"
FOREIGN = r"(?:anh|chi|em|ban|me|ba|vo|chong|con|hang xom|chu|nguoi quen|dong nghiep)(?: trai| gai| ho| than| cua)? (?:toi|tui|minh|em|tau|tao|chau)|(?:anh|chi|ban|nguoi|co|chu|thang|dua) (?:khac|kia|ay|cung nhom)|nguoi trong nhom|mot nguoi|thanh vien khac|cua no"
REMOVE = r"(?:cho|xin) (?:toi |em |tui |minh )?rut lai|rut lai$|rut lai (?:nhe|nha|a|luon|di|giu|con)|(?:bo|xoa|gach|go) (?:nhan xet|xac nhan|thong tin|noi dung|loi khai|cau|chi tiet|chuyen|du kien|khoi|dieu|doan|giup|ho|dum|phan|y)|(?:xin |cho |toi |tui |em |minh )?rut lai (?:chuyen|viec|ve|du kien|y|thong tin|phan|chi tiet|xac nhan|chung|cho|cau|loi)|xoa rieng|dung tinh|bo giup|rut lai phan|khong tinh nua|(?:rut lai|xin rut|xoa|go|bo|gach|loai|huy|cat)(?: giup| ho| dum| luon| di| cho)?(?: toi| tui| em|minh)? (?:loi|y|cau|chi tiet|thong tin|phan|doan|muc|chuyen|du kien|noi dung|xac nhan|cho|du lieu|noi|ve|tinh trang|viec)|(?:dung|khong) (?:giu|dung|lay|tinh|dua|xet|nhac|ghi nhan|dua vao|dua tren) (?:nua |lai )?(?:y|cau|thong tin|chuyen|muc|viec|phan|chi tiet|du kien)|^(?:(?:toi|tui|em|minh|xin|nho|giup) )*(?:bo|gach|xoa|loai) (?:luon |di )?|rut (?:viec|xac nhan|chi tiet|muc|du kien)|khong con xac nhan|thoi (?:bo|dung tinh)|xin bo|bo qua (?:viec|phan|y|chuyen|muc)"
EDIT = r"xin sua|sua (?:nhe|nha|ni|nay|nhi|thoi|lai|giup|ve|dong)|(?:nho|bao|noi|ke|go|nhin) (?:sai|trat|nham|lon)|(?:sua|chinh|cap nhat|doi) (?:giup|ho|dum|mot|phan|y|thong tin|loi|cho|viec|cau|thanh|xac nhan|chi tiet|muc|ve|chuyen|doan|khuc|du kien|dum tui)|noi lai cho dung|nham|nham lan|ke sai|loi truoc|dinh chinh|noi sai|noi lon|sai roi|thuc ra|that ra|chot lai|xem ky|noi cho dung|kiem tra lai|thay bang|nhin lai"
KEEP = r"(?:giu|de) (?:nguyen|lai|phan|y|chuyen|thong tin|vu|doan|cau)|(?:phan|y|chuyen|chi tiet) (?:kia|con lai|khac)|con (?:phan|y|chuyen|viec|chi tiet)|van nhu cu|khong dong den"
ASK = r"tom tat|nhac lai|tiep theo|gio (?:tinh|sao|lam|phai|xu ly)|can lam|phai lam|nen lam|nen xu ly|nen tinh|nen sao|ra rang|lam rang|lam chi|lam sao|chi giup|chi tui|huong dan|tu van|goi y|uu tien|xin hoi|co nen|can xu tri|xu tri|khuyen|buoc nao|noi lai giup|can chu y"
SELF = r"(?:con |nhung |rieng |voi |ve |thuc ra |thuc te |that ra )+(?:toi|em|tui|minh|tau|chau|phan toi|phan em|vu cua toi|truong hop cua toi) (?:thi |lai )?"
EVENT = r"(?:vu|viec|nhom|vi tri|khoan|lenh|goi) (?:thu hai|thu ba|khac|ben kia|[bc]|a (?:toi|thi|cua|va|co))"


def revision(n):
    return (
        cue(n, "replace")
        or cue(n, "new_value")
        or hit(n, EDIT)
        or hit(
            n,
            r"khong phai .{1,68} ma|noi lai cho ro|nhin sai|loi ke dung|chinh xac la|chinh xac phai|hieu sai|doc sai|ghi sai|bao lon|phai sua",
        )
    )


def remove(n):
    return (cue(n, "remove") or hit(n, REMOVE)) and not hit(
        n, r"rut lai (?:quyen|tien|von|lai|so du)|thu hoi quyen|bo tien|huy lenh rut"
    )


def reported(n):
    return (
        hit(n, NONFACT)
        or cue(n, "reported")
        or hit(n, FOREIGN)
        or (
            cue(n, "outsider")
            and not hit(n, r"(?:doi|thay|chuyen sang).{0,18}nguoi khac|nguoi nhan khac")
        )
    )


def personal(n):
    if reported(n):
        # Keep a clearly scoped first-person correction after someone else's story.
        pivot = rx(SELF).search(n)
        if not pivot or not reported(n[: pivot.start()]):
            return ""
        tail = n[pivot.start() :]
        return "" if reported(tail) else tail
    return n


def field(domain, n):
    # Prefer the observed outcome over words in the name of the case.
    if (
        domain == "INVEST"
        and hit(
            n,
            r"tien (?:rut )?(?:van |da |chua |moi |vua )*(?:ve|vao)|ngan hang (?:van |da |chua )*(?:ghi co|bao co)|thuc nhan",
        )
        and not hit(n, r"phi|can tru|khau tru|chuyen rieng")
    ):
        return 0
    if domain == "INVEST":
        if hit(
            n,
            r"phi|thue|le phi|phu thu|tru vao|tru thang|nop them tien|khau tru|can tru|cach thu|khoan thu|nop them|chuyen them|tru truc tiep|thu rieng|cat thang|chuyen rieng|khoan rieng|mo khoa|thu them",
        ):
            return 1
        if hit(
            n,
            r"rut|nhan|ngan hang|ve tien|tien ve|ghi co|bao co|sao ke|so du|vao tai khoan|hien thi|lenh|cong tien|dong tien|thuc linh|thuc ve|so phu|bao tien|da cong|thuc nhan|tien vao|tai khoan",
        ):
            return 0
    elif domain == "JOB":
        if cue(n, "recipient") or hit(
            n,
            r"nguoi (?:huong|lay|dung ten)|thu huong|tiep nhan|noi (?:dong|gui)|so nhan|ten nhan|dich (?:chuyen|den)|dau nhan|tai khoan|ma qr|dau moi|cho (?:giu|dong)|dia chi|doi cho|doi nguoi|doi so|doi vi|nguoi nhan|kenh nhan",
        ):
            return 1
        if hit(
            n,
            r"ung|coc|tra|dong|nop|chuyen|gui|dua|tien|giu suat|the chan|dat truoc|thanh toan|bao dam|phi",
        ):
            return 0
    elif domain == "RECOVERY":
        if hit(
            n,
            r"phi (?:ho tro|dich vu|thu hoi|doi|lay lai)|(?:gui|tra|nop|dua|dong|chuyen) (?:tien )?phi|thu lao|tien cong",
        ) and not cue(n, "access"):
            return 0
        if cue(n, "access") or hit(
            n,
            r"may|dien thoai|thiet bi|man hinh|truy cap|dieu khien|bam ho|thao tac|cap quyen|cho quyen|quyen|remote|chia se|ket noi tu xa|dung ho",
        ):
            return 1
        if cue(n, "support_cost") or hit(
            n,
            r"ung|coc|cong|phi|tra|dong|nop|chuyen|gui|dua|tien|tra truoc|thanh toan|thu lao|dat truoc",
        ):
            return 0
    return None


def withdrawn_target(domain, n):
    # Prefer the phrase governed by an actual negative operation over a retained field.
    matches = [m for m in (ROLES["remove"].search(n), rx(REMOVE).search(n)) if m]
    if not matches:
        return None
    start = min(m.start() for m in matches)
    obj = n[start:]
    parts = rx(r"giu|chi xet|cu tinh|van tinh|de lai|cu de|cu giu|van dung|van vay|" + KEEP).split(
        obj, maxsplit=1
    )
    head = parts[0]
    chosen = field(domain, head)
    if chosen is not None:
        return chosen
    if start and hit(n[:start], r"giu|de lai"):
        return None
    return field(domain, n[:start]) if start else None


def focus(n):
    # Discard superseded text inside an explicit correction, including "không phải X mà Y".
    pivot = list(
        rx(
            r"thay bang|doi thanh|sua thanh|dung phai la|chinh xac la|thuc ra|that ra|y dung la|phai la|chinh lai la|thuc te la|thay cho y truoc la"
        ).finditer(n)
    )
    if pivot and n[pivot[-1].end() :].strip():
        n = n[pivot[-1].end() :].strip()
    if "khong phai " in n and " ma " in n:
        n = n.rsplit(" ma ", 1)[1]
    elif " chu khong " in n:
        n = n.split(" chu khong ", 1)[0]
    m = rx(KEEP).search(n)
    return n[: m.start()].strip() if m and m.start() > 9 and not hit(n, r"giu nguyen|van nhu cu") else n


NEG = r"(?:chua|khong|chang|dau co|mo co)"
SENT = r"(?:dong|gui|nop|chuyen|tra|ung|dua|dat|thanh toan|bo tien|xuong tien)"
PAST = r"(?:da|moi|vua|trot|lo|co)"


def payment(n, recovery):
    n = n.replace("dinh chinh", "sua lai")
    neg = hit(
        n,
        rf"{NEG}(?: duoc| co| bi| phai| tung| he| dam| kip| tinh| dinh){{0,3}} {SENT}|{NEG} (?:dong|xu|khoan) nao|(?:khong|chua) mat (?:mot )?(?:xu|dong)|tien (?:van |con )*(?:nam )?(?:trong |o )?(?:vi|tui)|{SENT}.{{0,24}} (?:gi dau|chi mo)",
    )
    paid = hit(
        n,
        rf"{PAST}(?: co| lo| trot| vua| moi| tam| chi){{0,2}} {SENT}|{SENT}.{{0,31}} (?:roi|xong|thanh cong)|(?:phi|cong|coc).{{0,15}}(?:da|vua) (?:di|qua|toi|bi tru)|da giao",
    )
    if neg:
        if hit(n, rf"(?:nhung|gio|sau do|ve sau).{{0,12}} (?:da|trot|lo|vua) {SENT}"):
            return None
        return "FEE_UNPAID" if recovery else "UNPAID"
    if hit(
        n, rf"(?:bao|keu|bat|yeu cau|doi|giuc|nhac|muon|tinh|dinh|se|sap).{{0,12}} {SENT}"
    ) and not hit(n, rf"(?:toi|em|tui|minh|tau) (?:da|trot|lo|vua) {SENT}"):
        return None
    if recovery and paid:
        return "FEE_SENT"
    if (
        not recovery
        and (paid or hit(n, SENT))
        and (
            cue(n, "part")
            or hit(
                n,
                r"phan nao|it nhieu|tra not|phan con lai|con thieu|nua|lan mot|dot mot|dot 1|tam ung|chut|it thoi|chua du|vai dong|1 phan|1 it|1 nua|truoc it|khoan dau|tam chut",
            )
        )
    ):
        return "PART_PAID"
    return None


def value(domain, slot, n):
    if slot == 0 and domain in ("JOB", "RECOVERY"):
        return payment(n, domain == "RECOVERY")
    if domain == "INVEST" and slot == 0:
        receipt = r"(?:ve|vao|nhan|den|tang|cong|ghi co|bao co|ghi nhan|thay tien|nhay so|thay khoan|bao tien|tien vao|tien ve|nhan duoc)"
        if hit(
            n,
            rf"{NEG}(?: duoc| he| thay| co| bao| tien| thuc su| thuc| ghi| nhan| thay tien| dong nao| khoan nao){{0,3}} {receipt}|(?:tai khoan|so du|sao ke|ngan hang).{{0,28}}(?:trong|trang|im|chua|khong thay|khong doi|nhu cu|khong tang|khong co|van the)|chi (?:tren |co )?(?:san|man hinh|ung dung|nen tang).{{0,26}}(?:bao|hien|xong|thanh cong)|chua co dong|khong mot dong|khong thay (?:but toan|giao dich)",
        ):
            return "DISPLAY"
        if hit(
            n,
            r"(?:se|sap|hua|dang cho|mong) (?:nhan|tien|ve)|ho (?:bao|noi|nhan) (?:la )?(?:da |tien )|ung dung bao da",
        ) and not hit(n, r"sao ke|thuc nhan|nhan that|nhan du|bao co|thuc su|thuc ve"):
            return None
        if hit(
            n,
            r"ghi co|bao co|so du (?:da |co |vua )?(?:tang|cong)|(?:da |vua |thuc |thuc su |tien |rut )(?:vao|ve|den)(?: dung| toi)? (?:roi|that|du|tai khoan|ngan hang|vi|den|toi)|(?:da|vua|co|thuc su) (?:thuc )?(?:nhan|thay tien|thay khoan|duoc cong)|nhan (?:du|duoc|that)|(?:tien|khoan rut).{0,15}(?:ve roi|ve that|da ve|da vao|da den)|thay (?:khoan rut|tien) (?:trong|ve|vao)|co (?:tien|khoan) (?:vao|ve)|sao ke (?:da |vua )?co|da ve|cong (?:vao|du)",
        ):
            return "CREDITED"
        return None
    if domain == "INVEST":
        n = n.replace("kiem tra", "xem")
        deducted = cue(n, "deduct") or hit(
            n,
            r"(?:tru|cat|khau|can|bot|giu lai|trich) (?:ngay |thang |luon |san |phi |truc tiep )*(?:tu|tren|trong|vao|khi|khoi|so tien|tien rut)|phi (?:se |da |bi |duoc )*tru|bi tru phi|phi nam trong",
        )
        separate = cue(n, "extra") or hit(
            n,
            r"(?:chuyen|nop|tra|dong|gui|nap).{0,32}(?:phi|thue|ngoai|rieng|truoc|mo rut|mo khoa|moi duoc rut)|(?:phi|thue).{0,20}(?:rieng|ben ngoai|ngoai lenh|chuyen them|chuyen truoc|nop truoc|ngoai khoan)|phai nap|them tien|doi them",
        )
        if hit(n, r"(?:khong|chua) (?:phai |can )?(?:dong|nop|gui|tra|chuyen|nap)"):
            separate = False
        if hit(n, r"(?:khong|chua) (?:bi |duoc )?(?:tru|khau|can)"):
            deducted = False
        if separate != deducted:
            return "FEE_EXTRA" if separate else "FEE_DEDUCT"
        return None
    if domain == "JOB":
        if hit(n, r"(?:chua|khong) (?:bi |he |co )?(?:doi|thay|khac)"):
            return "SAME"
        if hit(
            n,
            r"khong (?:con |phai )?(?:nhu|giong|la)|khac (?:voi |so voi )?(?:luc|ban dau|hom|truoc)|doi sang|da doi|doi tai khoan|thay tai khoan|doi (?:noi|nguoi|cho)",
        ):
            return "CHANGED"
        if cue(n, "unchanged") or hit(
            n,
            r"nhu (?:luc |ban )?dau|(?:van |y |nhu |cho |so |nguoi |tai khoan |noi |nhan |dia chi )+cu|van la (?:mot|nguoi|cho|ben|noi|tai khoan|so|dia chi)|(?:chua|khong) (?:bi |he |co )?(?:doi|thay|khac)|y chang|truoc sau (?:nhu|van)|van dung (?:ten|so)",
        ):
            return "SAME"
        if cue(n, "changed") or hit(
            n,
            r"doi|sang (?:ben|cho|so|nguoi|vi|noi|tai khoan|dau moi)|(?:tai khoan|nguoi|so|ma|cho|ben|ten|chu|dich|nhan) (?:moi|khac)|thay (?:bang|qua)",
        ):
            return "CHANGED"
        return None
    if hit(
        n,
        r"tu choi|khong dong y|(?:khong|chua)(?: he| kip| tung| co| dam| duoc| dong y){0,3} (?:de|cho|bam|an|cap|phep|dong y|chap nhan|truy cap|ket noi|dieu khien|mo|bat|giao|chia se|vao|thao tac|trao|nhan)|bac yeu cau|bo qua yeu cau|chua chap thuan",
    ):
        return "ACCESS_DENIED"
    if hit(
        n,
        r"(?:da|vua|lo|trot|moi) (?:lo |trot |bam |an )?(?:cho|bam|an|cap|dong y|chap nhan|mo|bat|trao|giao|chia se|de ho|truy cap|dieu khien|thao tac)|(?:bam|an|nhan) (?:nut )?(?:cho phep|chap nhan|dong y)|(?:ho|ben do|nhom do) (?:da |vua )?(?:vao|bam|dieu khien|thao tac) duoc|(?:cap quyen|cho phep|dieu khien|truy cap|chia se man hinh).{0,24} roi",
    ):
        if not hit(
            n,
            r"(?:bao|doi|keu|yeu cau|xin|nhac|bat|muon) (?:em |minh |toi |tui )?(?:cho|mo|bat|bam|cap|duoc|chia se)|da tat|huy quyen|rut quyen|go quyen",
        ):
            return "ACCESS_GIVEN"
    return None
