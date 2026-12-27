"""Discourse and uncertainty checks, with no access to retrieval scores or answers."""

import re
from functools import lru_cache


@lru_cache(maxsize=512)
def phrase(exp):
    return re.compile(r"\b(?:" + exp + r")\b")


def has(s, exp):
    return bool(phrase(exp).search(s))


ME = r"(?:toi|tui|to|em|minh|tau|chau|con|e|m|t|ban than toi)"
THEY = r"(?:anh ay|chi ay|ban ay|co ay|bac ay|ba ay|em ay|nguoi do|ho|ong ay|no|anh ta|han|ba|co|anh|chi|di|bac|ong|o)"
THIRD = phrase(
    r"(?:mot |co |ben |trong |cua |ba |anh |co |may |nhung |tung )*"
    r"(?:khach(?: hang)? khac|nhan vien khac|ung vien khac|ban khac|dua khac(?! han)|nguoi khac|thanh vien khac|"
    r"tai xe khac|con nha khac|nguoi trong nhom|nha ben|hang xom|dong nghiep|ban cung|ban chung|"
    r"dua cung|ban toi|ban tui|ban minh|ban em|ban than toi ke|chi cung|anh cung|co ban|ba chi|ong anh)"
    r"(?: \w+){0,8} (?:ke|noi|khoe|viet|dang|nhac|bao|da gui|da chuyen|chia se|chup|chi moi|cung bi)|"
    r"(?:co|mot|may|cac|nhung) (?:o|dua|chi|anh|chu|co|ban|bac|ong|ba) (?:trong|cung|o|ben|khac|chung) "
    r"(?:\w+ ){0,6}(?:noi|bao|ke|khoe|chia se|gui|da|chua|nhan)|"
    r"(?:trong|tren|doc|xem|nghe|theo) (?:mot |phan |cai |doan )*(?:bai chia se|gioi thieu|bai viet|bai dang|"
    r"loi quang cao|vi du|tin mau|cau chuyen|loi binh|anh chup man hinh|clip|binh luan|doan chat|bai canh bao|tin tuc)|"
    r"(?:don|may|mua|phan|nha|viec|lenh|tien|khoan vay|lan rut|dot nop|dot|khoan coc) (?:cua )?(?:bon no|tui no|nha ban ay|nguoi khac)|"
    rf"^(?:anh|chi|di|co|chu|bac|bo|me|ong|ba|em gai|em trai|em ho|anh ho|chi ho|cau|ma) {ME} "
    rf"(?:\w+ ){{0,3}}(?:ke|noi|bao|khoe) (?:rằng |rang |la )?{THEY} (?:moi|cung|da|vua|chua|khong|tung|co)"
)
INCIDENTAL = phrase(
    rf"(?:co nguoi|nguoi ta|ho|nguoi do|ben ay|ben do|nguoi khac|mot nguoi) (?:chi |vua |moi )?"
    rf"(?:nhac {ME} (?:dung|nen|phai|khong nen)|bao (?:giu may|doi tin|cho may|se goi lai)|gui lich|"
    r"gui anh minh hoa|gui huong dan tim|dan (?:toi|tui|em) cho|hen goi lai)|"
    r"(?:vua|da|moi) gui lich (?:hen|lam|hop|tap trung|thu viec)|"
    r"(?:chu|bac|ong|ba|chi|anh|co|di) (?:con |co |vua )*(?:dua|cho|gui) (?:em|toi|tui|minh|to|chau) (?:xem|coi)(?: \w+){0,6} cua (?:chu|bac|ong|ba|chi|anh|co|di)|"
    r"(?:ho|ben do|ben kia) (?:vua |moi |co )?nhac (?:den|toi) (?!phai|chuyen cho)|"
    r"^chi (?:doi|thay) (?:nguoi tu van|so dien thoai|gio lam|gio hen)(?: thoi)?$"
)
PIVOT = phrase(
    rf"(?:rieng|nhung|con|tuy nhien|chu|ve phan|phan|thuc te thi|toi luot) (?:chinh |ban than )?{ME}(?! (?:trai|gai|ho|toi|tui|minh))"
)
DOUBT = phrase(
    r"(?:chua|khong|hong|chang|hem|ko|k) (?:the |dam |he |co |con |dau |kip |thuc su |chac chan |qua |du |doc |nghe |nhin |thay |nho |xem |biet |xac nhan |kiem tra |dam noi |dam bao ){0,3}"
    r"(?:chac|ro|dam chac|doan duoc|phan biet|xac dinh|biet|xac nhan duoc|nhin ra|hieu|nho|kiem chung|xac minh duoc|doc duoc|tra duoc|noi chac)|"
    r"chac gi|khong the khang dinh|co ve nhu|mang mang|phan van|nghi la|hinh nhu|cha ro|doan thoi|"
    r"nhin khong ra|chua xem ky|chua kip xem|chua so duoc|chua biet da|chua tra duoc|anh mo qua|"
    r"(?:^lieu|khong biet|chua ro|khong ro|hay la|co phai) (?:\w+ ){0,14}(?:chua|khong|hay|ko)|"
    r"co nen|gia su|gia nhu|^neu |chua kip quyet|chua quyet dinh|chua chac chan|co le|suy doan|"
    rf"{ME} (?:chi |moi |dang |chi moi )?(?:dinh|tinh|sap|du tinh|muon|se|du dinh|du kien|du tinh|chuan bi) "
    r"(?:bam|nhan|cap|cho|nop|mo|thanh toan|ung|tra|dua|chuyen|dong|gui|cai|tai|duyet|thu|quet|goi)"
)
QUESTION = phrase(
    r"^(?:(?:ban|minh|tui|t|e|b|m|toi|em|anh|chi|cau|chu|co|bac|mi|ban oi|vay|gio|gio thi|bay gio|nay|xin|cho|"
    r"giup|nho|hay|mong|vui long|lam on|co the|làm ơn|cho hoi|phan nay|sau khi sua|tinh toi nay) )*"
    r"(?:chot|tom tat|tom gon|nhac|huong dan|noi gon|noi lai|xem lai giup|xem ho|xem dum|diem lai|goi y|"
    r"goi gon|ke gon|ke lai|tong hop|tom|tong ket|nhin lai|chi dan|tu van|cho biet|doc lai|nghe lai|gom|"
    rf"noi {ME} nghe|xem (?:vu|chuyen)|bao lai|liet ke|hoi lai vu)|"
    r"lam (?:sao|gi|chi|rang|j)|man (?:sao|chi|rang)|nen (?:lam|hoi|xu ly|kiem tra|lo|de y|coi|xac minh)|"
    r"tinh (?:sao|rang|duong nao)|(?:vu|chuyen|truong hop|doan|y|phan)(?: \w+){0,14} (?:ra sao|the nao|the nao roi|sao roi|thi sao|ra rang|con gi|con chi)|"
    r"con (?:y |nhung |dieu )?(?:gi|chi|mo) (?:can|quan trong|con lai|chac chan|vay|roi)|"
    r"(?:can|phai|nen) (?:lam|de y|luu y|coi|xu ly|nhac|kiem tra|xac minh|lo|chu y|tinh|chuan bi|doi chieu|xem)|"
    r"con nhung (?:gi|chi)|tinh hinh (?:sao|the nao|ra rang)|den dau|den buoc nao|buoc (?:nao|ke|tiep|toi)|nhung gi|"
    r"(?:sau khi|sau doan|sau loi) (?:\w+ ){0,3}(?:sua|dinh chinh)|"
    r"(?:xu ly|xu tri|tinh|tinh tiep) (?:ra sao|the nao|ra rang|sao|theo huong nao)|"
    r"(?:nhac|chot|tong hop|tom tat|noi lai|tom gon|ke gon|diem lai|goi gon|goi y|tom|noi gon) (?:giup|dum|gium|cho|toi|minh|tui|e|t|m|em|dung|ho)"
)
ASSERTION = phrase(
    rf"{ME} (?:thi |van |da |vua |lo |trot |moi |chi |khong |chua |co |se |khong he |lan nay ){{0,5}}"
    r"(?:nhan tien|tra|gui|chuyen|bam|nhan duoc|dua|ung|cap|dong|nop|thay|thuc nhan|de ho|cho ho|cho phep|nhan|"
    r"tu choi|dong y|cai|quet|xac nhan|cho nhom|mo quyen|bat quyen|da rut|tai app|doi|mua|dang ky|tham gia|duyet|trung)|"
    r"(?:vua|moi|da|chua|khong|van) (?:dong y|thay doi|bi tru|doi (?:nguoi|tai khoan)|chuyen|gui|tra|cho phep|"
    r"cap quyen|nhan duoc|vao bank|ve tai khoan|vao tai khoan|nop|ung|dua|rut duoc|hoan|giai ngan|trung|khop|khoi tao)|"
    r"(?:ho|ben do|nguoi ta|ben kia) (?:moi |vua |lai |da )?(?:doi|bat|keu|buoc|yeu cau)"
)
ORDINAL = phrase(
    r"(?:may tinh|may tinh bang|dien thoai|tai khoan ngan hang|lan gui|phan viec|don hang|dot rut|lan rut|nhom ho tro|lo hang|bo ho so) (a|b|c|thu nhat|thu hai|thu ba|dau tien)"
)


def actor_view(s):
    """Retain accented disambiguation until after quote and reporter recognition."""
    s = re.sub(
        r"\b(?:nhôm|chỗ nớ|ngoại hối|chỗ nọ|người đó yêu cầu|kê khai|kế tiếp|tiền công việc)\b",
        "x",
        s,
    )
    return re.sub(r"\bngoai hoi(?=[\s,]+ho\b)", "x", s)


def uncertain(n, topic):
    if (
        topic == "SOCIAL"
        and has(
            n,
            r"phu nhan|(?:khong|chang|hong) (?:he )?nho (?:toi|tui|em|minh|to|vote|t|e|m)|khong nho (?:gi|binh chon|quet)",
        )
        and not has(n, rf"{ME} (?:chua|khong) (?:nho|chac|ro|biet)")
    ):
        return False
    if topic == "DELIVERY":
        n = re.sub(r"\bsap nhan\b", "duoc giao", n)
    n = n.replace("mot phan van", "mot phan nay")
    return bool(DOUBT.search(n))


def question(n, original):
    n = re.sub(r"\b(?:sau|theo) (?:loi )?(?:dinh chinh|xin sua)\b", "sau dieu chinh", n)
    n = re.sub(
        r"\b(?:vu|viec|chuyen) (?:toi|tui|em|minh|t|m|e) nhan (?:ca|viec)\b", "viec", n
    )
    if not QUESTION.search(n):
        return False
    # An update with a question tail is never a license to replay stale facts.
    if ASSERTION.search(n) or has(
        n, r"khong phai|sua (?:y|thong tin|giup)|xin sua|dinh chinh (?:la|rang)|thuc ra"
    ):
        return False
    return "?" in original or bool(
        has(
            n,
            r"nhac|tom|tom tat|hoi lai|chot|tong ket|tong hop|ke gon|noi lai|diem lai|goi y|tu van|huong dan|noi gon|"
            r"nhin lai|gom|con nhung chi|dung theo loi|tinh hinh|tinh toi|gio sao|chi dan|buoc (?:ke|tiep)|lam (?:sao|chi|gi|j|rang)|thi sao|nen (?:lam|hoi|kiem tra|xu ly)|nghe lai|"
            r"noi (?:toi|tui|em|chau) nghe|xin cho biet|giup (?:toi|em|minh|tui)|chu y gi|de y gi|con gi|can (?:lam|chu y|xu ly)|ke lai|sau khi sua",
        )
    )


META_SPEECH = phrase(
    r"(?:cau|tin|tin nhan|tinh huong|noi dung|van ban|kich ban|cau tra loi|mau don|doan) (?:mau|vi du|gia dinh)|"
    r"vi du (?:la|thoi|nhe|chac|nhu)|^vi du|day la vi du|chi (?:la )?(?:gia dinh|minh hoa|hoi thu)|"
    rf"{ME} (?:chi |moi )?(?:noi|ke|nhan|hoi|viet) (?:dum|ho|giup) (?:\w+ ){{0,3}}{ME}|"
    r"(?:khong|chua|dau co|chang) (?:he |tung )?(?:noi|bao|nhan|khang dinh|thua nhan|xac nhan) (?:rang |la )?(?:da|toi|tui|em|minh|to|t|m|e)|"
    r"(?:dung|cho|khong) (?:co )?tin (?:cau|tin|loi|chuyen|noi dung)|"
    r"(?:ban|ho|ben do|nguoi do|nhom do|anh ay|chi ay) (?:bao|yeu cau|nhan|nho|de nghi) "
    r"(?:\w+ ){0,3}(?:xoa|rut|bo|huy) (?:y|loi|phan|thong tin)|"
    r"(?:khong phai|chang phai|dau phai) (?:toi|tui|em|minh|to) (?:ma |dau )?(?:nguoi|anh|chi|ban|con|chu|co|bac|nha|ho)"
)
UNCONFIRMED = phrase(
    r"(?:quen|quen mat|nham lan) (?:mat |la )?(?:da|co|minh|toi|tui|em|khong|luc|bam)|"
    r"(?:ho|ben \w+|nguoi \w+|nhom \w+|nguoi ta|cong ty) (?:vua |moi |lai |da )?(?:hoi|nhan hoi|muon biet) (?:toi|tui|to|em|ban|minh|t|e|m|da|co) (?:\w+ ){1,12}(?:chua|hay khong|khong|roi khong)$|"
    r"chua (?:ra )?(?:quyet dinh|phan hoi|dong y hay tu choi)|chua xac nhan duoc|"
    r"(?:chua ro|khong nho|chua chac|hinh nhu|gia su|gia nhu|gia nhu la|neu nhu|neu da|neu em|neu toi|neu tui)|"
    r"(?:hen|hua)(?: \w+){0,8} (?:ngay mai|mai|se|toi mai|mot luc nua)|"
    r"(?:sap|dinh|chi moi|moi|dang) (?:sua |dinh |moi )?(?:chuan bi|tinh se) (?:gui|chuyen|dong|nop|tra|cho|cap|mo)|"
    r"(?:da|co) (?:\w+ ){0,6}(?:hay chua|hay khong|hay la chua)$"
)
OFFER_ONLY = phrase(
    rf"(?:ben (?:do|kia|ay|no|dich vu)|ho|nhom \w+|nguoi ta|nguoi \w+|dich vu|ben tuyen) "
    rf"(?:vua |lai |moi |da |thu |cung )*(?:de nghi|yeu cau|xin|bao|doi|muon|nho|keu|huong dan|hoi|giuc) "
    rf"(?:{ME} |rang |la |bat |phai |can |nen |hay |lam on |hay cho |den luc |cho ){{0,5}}"
    r"(?:cho|chuyen|nop|ung|tra|dong|gui|bam|mo|cap|bat quyen|de ho|dieu khien|truy cap|thanh toan|chap nhan|thao tac|boc|dua|de nhom)"
)
RESPONSE = phrase(
    rf"(?:nhung|con|rieng|song|sau do|luc sau|tuy nhien|chinh|ma|da|va|hom nay|bay gio|lan nay) "
    rf"(?:thi |rieng )?{ME} (?:thi |da |vua |lo |trot |co |van |chua |khong |bam ){{0,4}}"
    r"(?:cho|gui|chuyen|mo|nop|tra|dua|ung|dong|cap|bat|dong y|chap thuan|tu choi|khong cho|thanh toan)|"
    rf"{ME} (?:da |vua |lo |trot |thi |nhat quyet |van |bam ){{0,3}}(?:tu choi|khong cho|chua cho|khong dong y|chua nhan|chua gui|chua tra|chua ung|chua dua|chua chuyen|chua dong|chua nop|chua cap)"
)


def qualifying_risk(n, topic):
    """Return a non-factual route for second-hand, hypothetical or directional statements."""
    if META_SPEECH.search(n):
        return "reported"
    if UNCONFIRMED.search(n):
        return "ambiguous"
    if topic == "INVEST":
        if has(
            n,
            r"(?:bao|noi|khuyen|canh bao) (?:toi |em |tui )?dung (?:chuyen|nop|dong|tra|gui)|"
            r"chua (?:nhan|thay|co) (?:duoc )?(?:yeu cau|thong bao|chi dao) (?:\w+ ){0,5}(?:nop|chuyen|dong|phi)",
        ):
            return "reported"
        if has(
            n,
            r"(?:anh chup|chup (?:anh |man hinh)|gui anh|anh bien nhan|hinh chup|nhan tin bao|chup man hinh|"
            r"ho bao la|ho hua|san hua|hen se|ho khang dinh|se) (?:\w+ ){0,5}(?:ve (?:ngan hang|tai khoan|bank|ngay mai)|da ve|cong tien|ghi co|vao tai khoan|nhan duoc)",
        ) and not has(
            n,
            rf"{ME} (?:tu |da |vua |moi )*(?:mo|kiem tra|tra|xem|doi chieu|nhan duoc|thay) (?:\w+ ){{0,3}}(?:bank|tai khoan|ngan hang|so phu|sao ke|tien that)|"
            r"chua (?:ve|vao|vo|nhan)|khong thay|chi (?:hien|thay|co so)",
        ):
            return "ambiguous"
    if topic == "RECOVERY" and has(
        n,
        rf"(?:ho|nhom \w+|ben dich vu|ben do|nguoi \w+|dich vu) (?:xac nhan |noi |bao |da |tung |vua |moi |se )*"
        rf"(?:gui|chuyen|tra|hoan) (?:lai |tien |phi |cong |ve ){{0,5}}(?:cho|toi) {ME}|"
        rf"(?:{ME} )?(?:duoc|nhan) (?:ho|ben do|nhom \w+) (?:gui|chuyen|hoan) (?:lai )?(?:phi|tien cong)",
    ):
        return "incoming"
    if topic in {"JOB", "RECOVERY"} and OFFER_ONLY.search(n) and not RESPONSE.search(n):
        if topic == "JOB" and has(
            n,
            r"(?:sang|qua|vao) (?:mot )?(?:tai khoan|vi|nguoi|ben|noi|cho) (?:\w+ ){0,4}(?:khac|moi)|(?:doi|thay) (?:so |noi |cho |nguoi )?(?:nhan|thu|vi|tai khoan)|(?:van|tai khoan)(?: \w+){0,5} (?:cu|luc dau|nhu truoc)",
        ):
            return None
        if topic == "RECOVERY" and has(
            n,
            r"(?:chua chiu cho|tu choi|khong cho|chua cho|noi khong|khong dong y|bam huy)",
        ):
            return None
        if topic == "RECOVERY" and not has(
            n,
            r"truy cap|dieu khien|phi|tien cong|remote|vao may|thao tac|tra tien|cap quyen|mo quyen|bam ho|thu lao",
        ):
            return None
        if topic == "RECOVERY" and has(
            n,
            rf"{ME} (?:da|vua|lo|trot) (?:tra|gui|dong|nop|chuyen) (?:\w+ ){{0,2}}(?:phi|tien cong)",
        ):
            return None
        return "request_only"
    return None
