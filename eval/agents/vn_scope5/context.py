"""Scope decisions are separate from semantic similarity and answer rendering."""

import re
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
sig = runpy.run_path(str(HERE / "signals.py"))
has, rx, ME, NO = (sig[k] for k in ("has", "rx", "ME", "NO"))
NOUN = (
    r"(?:lenh|khoan|lan|dot|don|may|dien thoai|ho so|tin|app|ung dung|viec|job|suat|ca|du an|ma|phong|"
    r"chuyen|goi|kien|phieu|vu|giao dich|tai khoan|chuong trinh|nhom|ben|cho|nen tang|san|lo|nguoi|"
    r"cuoc thi|hop dong|tinh huong|don vi|vi|cong ty|dich vu|moi gioi|dia chi|diem|thiet bi|xem lai|goi vay)"
)
OBJ = re.compile(
    rf"\b{NOUN}(?: (?:thu hoi|nhan viec|dang nhap|rut tien|rut lai|rut von|rut|chuyen|hang|vay|do|"
    r"dau tu|ho tro|nop|dat|tuyen dung|tuyen|giao|hoan|tra|nhan|giai|doi tien|hoc|gom|gui|luu tru|mua|viec)){0,2}"
    r" (a|b|c|thu nhat|thu hai|thu ba|dau tien|dau(?! tu| moi| vao| ra)|sau(?! khi)|hai|ba)\b"
)
KEY = {
    "a": "A",
    "b": "B",
    "c": "C",
    "thu nhat": "A",
    "thu hai": "B",
    "thu ba": "C",
    "dau tien": "A",
    "dau": "A",
    "sau": "B",
    "hai": "B",
    "ba": "C",
}
QUESTION = rx(
    r"^(?:cho (?:minh|toi|em|tui) hoi )?(?:nhac|chot|ke gon|noi gon|nhin lai|diem lai|goi gon|tom|gom|tong hop)|"
    r"(?:nhac|chot|tom|tom tat|tom gon|diem|gom|viet|ke|goi|bao|doc|noi) (?:dung|gon|tat|lai|giup|ho|dum|gium|tong hop|nhanh|tinh hinh)|"
    r"(?:toi|minh|tui|em|to|chau|tau|con|e|m) (?:can|nen|phai) (?:lam|xu ly|kiem tra|de y|doi chieu|coi|chuan bi)|"
    r"lam (?:gi|sao|chi|rang|j)|tinh (?:sao|rang)|xu (?:ly|tri) (?:sao|the nao|ra sao|rang|gi)|"
    r"(?:huong dan|tu van|goi y|coi lai|xem lai|giup|kiem lai|chi) (?:cho |lai |giup )?(?:tui|toi|minh|to|chau|em|tau|m|con)|"
    r"buoc (?:nao|ke|tiep|toi)|nhung gi|de y gi|luu y gi|tinh hinh (?:sao|hien|nay)|den dau|ra rang|"
    r"the nao (?:roi|tiep)|can (?:chu y|lo gi|luu y)|tinh duong nao|can lam tiep|can coi lai|can xem lai|coi lai chi|nen xac minh|"
    r"can (?:doi chieu|xem|kiem tra|coi) (?:lai )?gi|tiep (?:theo|sao|nua)|su viec ra sao"
)
UNCERTAIN = rx(
    rf"{NO} (?:he |dam |co |dam noi |kip |con |the |the nao |dam khang dinh |the noi ){0, 2}"
    r"(?:chac|chac chan|ro|tin chac|xac dinh|nho|xac nhan|biet|hieu|noi chac|kiem chung|ket luan|kiem tra duoc|"
    r"coi ky|kiem tra lai duoc|khang dinh|doi chieu duoc|nghe ro|phan biet|chot|xem ky)|"
    r"chua so duoc|chua the khang dinh|nho khong ro|cho minh xem lai da|phan van|lan tan|luong lu|hinh nhu|co le|chac la|cam giac la|nghi la|nghi rang|ngo la|tuong la|nho mang mang|"
    r"khong biet|doan la|co ve nhu|khong dam|chua dam|chua kip (?:coi|xem|hoi|doc|kiem)|"
    r"(?:hay|hay la|hoac la) (?:da|co|chua|khong|chi|van)|(?:co|lieu) phai (?:\w+ ){0,8}(?:khong|chua)|"
    r"doi kiem tra|cho (?:kiem tra|coi lai|hoi lai)|chua xem duoc|nhin khong ra|doi xac minh|chua hoi duoc|"
    r"(?:dau co|chua he|khong|chua|chua tung) (?:noi|bao|khang dinh|xac nhan) (?:rang |la )?(?:da|toi|minh|tui|em|co|chua)|"
    r"neu (?:nhu|toi|minh|tui|em|co|sau)|gia su|co nen|suy doan|hinh nhu|hoac la|hinh nhu la|"
    rf"{ME} (?:moi |chi |dang |moi chi )?(?:tinh|dinh|sap|du tinh|muon|se|du dinh|chuan bi) "
    r"(?:cho|chuyen|mo|nap|nop|dong|tra|gui|bam|bat|cap|ung|cai|tai|quet|duyet|xac nhan|hoi|goi|dua|thanh toan)"
)
WORD_OTHER = rx(
    r"(?:dong nghiep|hang xom|nguoi khac|ban (?:than|hoc|cung|chung|be|trong|lam cung)|nguoi cung|dua cung|"
    r"chi ho|anh ho|em ho|ban toi|ban tui|ban em|con em tui|ong anh|ba chi|ban cua|ban minh|nguoi kia|anh kia|"
    r"chi kia|ban ben|cau ban|co ban|ong chu quan|nguoi nha khac|dua ban|nha ben|ban ay|co ay|anh ay|chi ay|"
    r"em gai|chi gai|anh trai|em trai|nguoi quen|ben canh|chuyen cua|chuyen nha|nhom ben|dua em|ban o cung)|"
    r"(?:trong|theo|doc|xem|nghe|tren|tu|o) (?:mot |cai |doan )?(?:bai dang|anh chup man hinh|vi du|video|binh luan|"
    r"tin tuc|tinh huong mau|ban tin|doan phim|bai viet|clip|ban ghi|anh minh hoa|loi ke|phim|doan chat cua|bai canh bao)|"
    r"tham khao|trich dan|vi du|chuyen nguoi ta|tinh huong gia dinh|truong hop mau|hoi ho|hoi dum|nghe ke|ke rang|"
    r"(?:co|chu|bac|ong|ba|ban|di|cau|nguoi|chi|anh|dua|o|tiem|con|em|me|bo) (?:\w+ ){0,6}"
    r"(?:ke(?! khai)|khoe|chia se|dua (?:toi|em|minh) xem|cho (?:toi|em|minh) coi)|"
    r"(?:ong|ba|co|chu|bac|dua|di|anh|chi|ban|cau|em) (?:\w+ ){0,7}(?:bao|noi|khoe) (?:co|chu|bac|ong|no|ba|chi|anh|ho|di|em|ban ay) (?:cung|da|tung|con|chua|co|khong|chap nhan)|"
    r"(?:ong anh|mo no|con bac|co hang xom|dua di cung|chi o phong|cau lam cung|con nha|ban cùng|em ho|chu o gan|nguoi khac) (?:\w+ ){0,5}(?:noi|bao|ke|khoe)|"
    r"(?:nha bac|nha chu|nha co|nha di|ben tuyen no|vu cua no|cho no|con be|cau ay|phong ben) (?:\w+ ){0,4}(?:cung|da|chua|co|khong|doi)|"
    r"^(?:no|anh ta|co ta|chi ta|ong ay|ba ay) (?:co|cung|con|da|tung|van|chua|gui|cho)"
)
PIVOT = re.compile(rf"\b(?:nhung|tuy nhien|rieng|con|trai lai|chu) (?:rieng |chinh |ban than )?({ME})\b")
FIX = rx(
    r"dinh chinh|xin sua|sua (?:doan|lai|y|thong tin|cau|giup|cho|loi|khuc|phan|chuyen|chi tiet)|chinh lai|"
    r"(?:go|doc|noi|xem|nghe|nho|ghi|viet|nhin|coi|ke|to|tui|em|minh|toi) (?:bi |hoi )?(?:sai|nham|lon|trat)|"
    r"thuc ra|thuc te|that ra|hoa ra|noi lai cho dung|dung ra|y (?:toi|em|tui|minh|to) la"
)
REMOVE = rx(
    r"(?:rut|bo|go|xoa|huy|thu lai|xin rut|xin bo) "
    r"(?:lai |rieng |giup |ho |dung |cai |cho |minh |em |toi |tui |phan |luon |dung cai ){0,6}"
    r"(?:y|loi|cau|thong tin|chi tiet|khuc|doan|phan|du kien|chuyen|tin|muc|dieu(?! khien)|khang dinh|xac nhan|noi dung|vu|viec|phan noi|nhung gi)|"
    r"(?:bo|xoa|rut) (?:lai )?(?:cai|vua) (?:\w+ ){0,2}(?:noi|bao|khai)"
)
CANCEL = rx(
    r"(?:khoan|dung|chua|khong|chang) (?:muon |co |can |voi )?(?:rut|bo|xoa|go|thu lai) (?:lai )?(?:y|cau|loi|chi tiet|thong tin|phan|vu|viec)"
)
NOW = rx(
    r"hom nay|bay gio|gio thi|gio (?:ho|tui|toi|no|da|em|minh)|hien tai|hien nay|moi day|vua|sau do|xong roi|"
    r"tan ca|luc nay|toi nay|hien gio|bat dau tu|tu luc|lan nay|doi sang|doi thanh|chuyen sang|cap nhat|moi nhat|"
    r"(?:sang|toi|den|hoi|luc) (?:nay|chieu|trua|toi|sang)|moi (?:duoc|nhan|thay|thong bao)|roi lai"
)
PAST = rx(
    r"truoc day|hoi truoc|hom qua|^luc dau|^ban dau|truoc do|hom truoc|khi truoc|tung|ngay truoc|hoi sang|hoi nay|luc sang"
)


def objects(n, s):
    keys = set()
    for m in OBJ.finditer(n):
        value = m[1]
        if value in {"a", "b", "c"} and not has(s, value):
            continue
        if value in {"hai", "ba"} and not has(
            n, r"lan (?:hai|ba)|dot (?:hai|ba)|so (?:hai|ba)|thu (?:hai|ba)"
        ):
            continue
        keys.add(KEY[value])
    if has(
        n,
        r"quay lai (?:cai|viec|vu|ben|khoan|don|lan|nhom) (?:truoc|dau)|ben thu nhat|cai thu nhat|cai dau tien|nhom ban dau",
    ):
        keys.add("A")
    if has(
        n,
        r"(?:vu|viec|don|lan|dot|nhom|ben|lenh|du an|nguoi) (?:thu hai|con lai|ke tiep|tiep theo)|cai thu hai",
    ):
        keys.add("B")
    return keys


def foreign(n, topic):
    if (
        topic == "SOCIAL"
        and has(n, "chi (?:moi )?quet|chua duyet|da duyet")
        and not has(n, "ke|khoe|noi rang|cua nguoi khac")
    ):
        return False
    if (
        topic == "SOCIAL"
        and has(
            n,
            rf"phu nhan|xac nhan chinh|xac nhan.* nho|(?:phu nhan|khong nho|co nho|dung la nho|xac nhan|da nho) (?:{ME}|viec|chuyen|chinh)|khong he nho",
        )
        and not has(n, r"ke|khoe|nguoi khac|chuyen cua|trong (?:bai|doan|anh)")
    ):
        return False
    if (
        topic == "LOAN"
        and has(n, r"dung ten|nguoi vay|hop dong vay")
        and not has(n, r"ke|khoe|chuyen cua|nhom khac")
    ):
        return False
    if (
        topic == "BANK"
        and has(n, r"bao|cho hay|nhan duoc|nhan tien|chua thay khoan")
        and not has(
            n,
            r"ke|khoe|ong anh|nguoi khac|hang xom|dong nghiep|ban toi|ban em|ban tui|chuyen cua|lenh cua|giao dich cua|trong bai",
        )
    ):
        return False
    if (
        topic == "EDU"
        and has(n, rf"{ME} (?:lam|nop|gui|dang ky) (?:giup|ho|thay|cho)")
        and not has(n, "ke|khoe")
    ):
        return False
    return bool(
        WORD_OTHER.search(n)
        or has(
            n,
            r"(?:may|dien thoai|giao dich|lenh|don|lan|tien|phieu|ho so|phan|viec) cua (?:chi ay|anh ay|co ay|ban ay|nguoi ta|no|chu|bac|hang xom)|day la loi|theo loi ke",
        )
    )
