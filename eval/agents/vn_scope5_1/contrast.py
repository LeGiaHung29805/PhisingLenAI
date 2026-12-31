"""Limit false positives from neighboring domains with explicit predicates."""

import runpy
from pathlib import Path

C = runpy.run_path(str(Path(__file__).with_name("claims.py")))
has, ME, NEG = C["has"], C["ME"], C["NEG"]
ROOTS = {
    "BANK": r"lenh chuyen|ben nhan|bao co|so phu|chuyen khoan|chuyen tien|giao dich chuyen|bi tru tien|lenh dang cho|ngan hang tru|bao (?:ho )?(?:da |chua )?nhan duoc tien",
    "SHOP": r"tien hoan|hoan tien|hoan don|tra hang|doi tra|ngoai (?:san|nen tang)|trong don|shop|doi hang|yeu cau hoan|viec hoan",
    "DELIVERY": r"ma (?:van don|giao|tren (?:phieu giao|kien|don|thung|hop)|kien|don hang)|kien hang|lo hang|bu(u|u ) kien|phieu giao|kien nho|tung kien",
    "PUBLIC": r"cong an|dich vu cong|tam tru|tam vang|dia chinh|giao thong|chu xe|an sinh|quy hoach|khai sinh|dinh danh|dinh cu|cu tru|ben phuong|thue dien tu|thue thu nhap|bao hiem|ho chieu|can cuoc|vneid|dich vu doi giay|dang kiem|giay phep lai xe|can bo|xa phuong|tro cap",
    "EDU": r"xin hoc|nop hoc|tuyen sinh|nhap hoc|hoc bong|nguoi hoc|lop hoc|dang ky hoc|ho so (?:hoc|lop|tuyen|nhap)|ho so (?:\w+ ){0,5}hoc|nop ho so (?:\w+ ){0,3}(?:lop|truong)|di hoc",
    "SOCIAL": r"ma qr|quet qr|dang nhap|nho (?:\w+ ){0,4}(?:tham gia|binh chon|vote|vao xem|vao nhom|quet)|thi anh|binh chon|bieu quyet|mang xa hoi",
    "TRAVEL": r"dat (?:cho|phong|tour|ve)|ve dat|phong nghi|khach san|tien coc phong|cho nghi|nha nghi|du lich|chuyen bay|dat truoc phong|le tan|homestay|khu luu tru|giu (?:phong|cho)|nha xe|dat leu",
    "LOAN": r"giai ngan|duyet vay|vay (?:tien|mua|ngan hang|ho|von)|khoan vay|tien vay|duyet khoan vay|dung ten vay|hop dong vay|nguoi vay|vay tieu dung",
    "REWARD": r"trung (?:giai|thuong|qua)|trao giai|tham gia (?:chuong trinh|cuoc thi|rut tham|boc tham)|bao trung|nhan giai|nhan qua|phat thuong|quay (?:so|thuong)|rut tham|giai thuong|bao giai",
}

PAST = r"(?:da |vua |lo |trot |moi |da lo |thuc su |thuc te |tu |chinh |da tu |chi |moi chi ){0,4}"


def bank(n):
    found = set()
    if has(
        n,
        r"cho (?:xu ly|duyet|xac nhan)|dang cho|treo lenh|trang thai cho|cho ngan hang xu ly",
    ) and not has(n, r"het cho|khong con cho"):
        found.add("PENDING")
    if C["proof"](
        n,
        rf"(?:tai khoan|vi|ngan hang|so du)(?: \w+){{0,5}} (?:tru tien|tru khoan|da tru|bao no|ghi no|bi tru)|{ME} da bi tru tien|tien da bi tru",
    ):
        found.add("DEBITED")
    if has(
        n,
        r"(?:ho|ben nhan|nguoi nhan|ben kia|bac|co|chu|ba|ong|chi|anh|quan|xuong|cua hang|tiem|don vi|noi nhan|nguoi ban|ben do|ban|tho|khach|nguoi thu)(?: \w+){0,12} (?:bao|noi|nhan|goi|nhan tin|xac nhan|cho hay|kiem tra|coi|thay)|ben nhan|noi nhan|ve ben ho",
    ):
        if has(
            n,
            rf"{NEG} (?:he |co |thay |nhan |nhan duoc ){{0,2}}(?:thay|nhan|co tien|ghi co|khoan|tien)",
        ) and not has(n, r"chua bi tru|chua tru"):
            found.add("NOT_RECEIVED")
        elif has(
            n,
            r"(?:bao|noi|xac nhan|nhan tin|cho hay|nhan|da|vua|co)(?: \w+){0,6} (?:nhan|thay|co|ghi co) (?:duoc |dung |du |ca |so |khoan |mon ){0,3}(?:tien|khoan)|(?:tien|khoan)(?: \w+){0,9} (?:vao ben ho|ve ben ho|ve cho ho|vao roi|vo roi)",
        ):
            found.add("RECEIVED")
    return found


def shop(n):
    found = set()
    refund = has(
        n,
        r"tra lai|hoan|nhan lai|tien tra|tien(?: \w+){0,6} ve vi|tien ve|tra ve|tien da ve",
    )
    if refund:
        if has(
            n,
            r"(?:hoan|tra lai|nhan lai|tien ve)(?: \w+){0,6} (?:mot phan|mot nua|phan nao|nua tien|chua du|con thieu)|chi (?:nhan|hoan) (?:\w+ ){0,3}(?:nua|phan)",
        ):
            found.add("PART_REFUND")
        elif has(
            n,
            r"(?:hoan|tra lai|ve vi|tien ve|nhan lai)(?: \w+){0,6} (?:du|het|tron ven|day du|toan bo)|hoan du|tien (?:da )?du ca",
        ) and not has(n, r"chua|khong|con thieu|hinh nhu|hen|se|bao sap"):
            found.add("FULL_REFUND")
    if has(
        n,
        r"(?:ra |ben )?ngoai (?:san|nen tang|ung dung)|(?:nhan|doi|chat|noi chuyen) rieng(?: \w+){0,4} (?:tren|qua)",
    ) and not has(n, r"khong (?:can |phai )?(?:ra |di )?ngoai"):
        found.add("OUTSIDE")
    elif has(
        n,
        r"(?:ngay|trong|tren) (?:muc |chinh )?(?:don|san|ung dung cua san)|khong (?:can )?ra ngoai san",
    ):
        found.add("IN_APP")
    return found


def edu(n):
    found = set()
    if has(
        n,
        rf"(?:nguoi hoc|nguoi dang ky di hoc|don nay la de|nguoi dung ten|nguoi di hoc) (?:la |chinh ){{0,2}}{ME}(?! (?:trai|gai|ho|toi|tui|minh))|"
        rf"{ME} (?:tu |chinh |da |moi ){{0,2}}(?:dung ten|dang ky va dung ten|dang ky di hoc|tu di hoc)",
    ) and not has(
        n, r"khong (?:phai )?(?:toi|tui|to|em|minh|dung ten)|nop ho |lam ho |thay mat"
    ):
        found.add("SELF")
    elif has(
        n,
        r"thay mat|(?:nop|lam|dang ky|dien|gui|dung ra nop) (?:giup|gium|ho|thay) (?!so|ai)|dung ten (?:con|em trai|em gai|chau toi)|ho so (?:cua|cho) (?:chau|con|em|anh|chi)",
    ) and not has(n, r"khong (?:lam|nop|dang ky|thay mat)"):
        found.add("PROXY")
    if has(
        n,
        r"(?:anh|hinh|ban chup|anh chup|tep|ban scan) (?:chup |cua )?(?:cccd|giay|can cuoc|bang|the|ho chieu|hoc ba)|hinh giay to|anh van|anh con",
    ):
        if has(
            n,
            r"(?:chua|khong) (?:gui|nop|tai len|up)|(?:luu|giu|nam|o|con) (?:lai |tren |trong |o )*(?:may|dien thoai|dt|thu muc)|chi moi chup",
        ):
            found.add("DOC_LOCAL")
        elif has(
            n,
            rf"{ME} {PAST}(?:gui|nop|tai len|up)(?: \w+){{0,6}} (?:anh|hinh|ban chup)|"
            rf"(?:anh|hinh|ban chup)(?: \w+){{0,7}} (?:da |vua |lo |{ME} )+(?:gui|tai len|up)",
        ) and not has(n, r"doi|bao toi|yeu cau|muon|chua"):
            found.add("DOC_SENT")
    return found


def public(n):
    found = set()
    if has(n, r"app|ung dung|phan mem|tap tin|tep|file|cai dat") and not has(
        n, r"(?:yeu cau|huong dan|keu|bat|bao|nhac) (?:\w+ ){0,3}cai"
    ):
        if has(n, r"chua (?:bam )?cai|khong cai|chi tai (?:tep|file)") and has(
            n,
            r"tai (?:tep|duoc|file|ve|roi|xuong|xong|ung dung)|moi tai|da tai|chi tai",
        ):
            found.add("DOWNLOADED")
        elif C["proof"](
            n,
            rf"{ME} {PAST}cai (?:dat )?(?:app|ung dung|phan mem|tep)|(?:da|vua|lo|trot) cai (?:dat )?(?:app|ung dung|phan mem)|cai (?:xong|roi)",
        ) and not has(n, r"chua cai|khong cai|du dinh|dinh cai|tinh cai|sap cai|neu "):
            found.add("INSTALLED")
    if has(
        n,
        r"quyen|cho phep|de nghi|truy cap|danh ba|tro nang|vi tri|may anh|camera|tin nhan|thong bao|doc anh|micro|bo nho",
    ):
        if has(
            n,
            r"(?:chua|khong|chang) (?:he |bam |muon )*(?:dong y|cap|cho|bat|mo|chap nhan)|tu choi",
        ):
            found.add("REQUESTED")
        elif C["proof"](
            n,
            rf"{ME} {PAST}(?:nhan |bam )?(?:dong y|chap nhan|cho phep|cap|bat quyen) (?:cho|quyen|doc|dung|truy cap|ung dung|app)|"
            r"(?:da |vua |lo )?(?:cap|bat|mo) quyen(?: \w+){0,5} (?:roi|xong)",
        ) and not has(n, r"hoi|bao phai|yeu cau|de nghi|nhac"):
            found.add("GRANTED")
    return found


def simple(topic, n):
    codes = set()
    if topic == "DELIVERY":
        if has(n, r"ma|van don"):
            if has(
                n,
                r"(?:khong|hong|chang|chua|cha|ko|k) (?:he )?(?:khop|trung|giong)|sai ma|khac (?:voi )?ma|khac han|lech (?:ma|voi|mot)",
            ):
                codes.add("MISMATCH")
            elif has(n, r"trung (?:kho[p]?|voi|ma)|khop (?:voi|ma|roi)|y nhu ma"):
                codes.add("MATCH")
        if has(
            n,
            r"nhieu kien|vai kien|may kien hang|(?:hai|ba|bon) (?:goi|kien|thung)|nhieu thung",
        ):
            codes.add("MULTIPLE")
        elif has(
            n,
            r"(?:dung |chi |co |gom |la |dong |nguyen |ve |gui )+mot (?:kien|goi|thung)",
        ):
            codes.add("ONE")
    elif topic == "LOAN":
        if has(
            n,
            r"chua (?:he |duoc )?(?:giai ngan|nhan tien|co tien)|chua thay tien|chi moi (?:co )?(?:tin|tn|bao) duyet|moi (?:co |nhan )?(?:tin nhan|tn|tin|thong bao) duyet",
        ) and has(n, r"duyet|thong bao|chap thuan"):
            codes.add("NOTICE")
        elif C["proof"](
            n,
            r"(?:da|vua|tien) (?:duoc |ngan hang |thuc su |thuc te )*giai ngan|giai ngan (?:roi|vo tai khoan|tien roi|xong|vao tai khoan)",
        ) and not has(n, r"chua|bao se|se giai ngan|sap|chi moi bao"):
            codes.add("DISBURSED")
        if has(
            n,
            rf"(?:nguoi vay|dung ten vay|dung ten (?:trong|tren)|nguoi dung ten)(?: \w+){{0,8}} (?:chinh )?la {ME}(?! (?:gai|trai|ho|toi|tui|minh))|{ME} (?:tu |chinh |la nguoi )+dung ten (?:hop dong|vay)",
        ) and not has(n, r"khong dung ten"):
            codes.add("OWN")
    elif topic == "TRAVEL":
        if has(
            n,
            r"khong (?:co |tim |thay |kiem |tra |tim thay |tim duoc )*(?:thay|ra|ten|phong|ve|don dat|dat cho)|khong (?:ghi nhan|co) (?:don|dat|ten)",
        ):
            codes.add("ABSENT")
        elif has(
            n,
            r"(?:xac nhan|bao|noi|tim thay|tra ra|kiem tra)(?: \w+){0,5} (?:co ten|co ve|co phong|co don|co dat cho|co cho|ten toi|ten tui|thay dat cho)",
        ):
            codes.add("FOUND")
        if has(n, r"coc|tai khoan|noi nhan|nguoi nhan|thu huong") and has(
            n,
            r"van nhu (?:cu|luc dat)|van y chang|khong thay doi|giu nguyen|van trung|van la (?:so|tai khoan) cu",
        ):
            codes.add("UNCHANGED")
    elif topic == "REWARD":
        if has(
            n,
            r"chua tung (?:dang ky|du|tham gia)|khong (?:he |co |tung )*(?:dang ky|du thi|du quay|tham gia|du boc tham|du thuong)",
        ):
            codes.add("NO_ENTRY")
        elif has(
            n,
            rf"{ME} (?:co |da |tung |dung la |co tung )+(?:dang ky|gui bai|du thi|tham gia|du quay|du boc tham|du thuong)",
        ):
            codes.add("ENTERED")
        if has(
            n, r"(?:bat|doi|buoc|phai|yeu cau|bao|keu)(?: \w+){0,6} mua (?:them|kem)"
        ) and not has(n, r"khong (?:can |phai )?mua"):
            codes.add("BUY_MORE")
        elif has(
            n,
            r"(?:bat|doi|buoc|phai|yeu cau|bao|keu)(?: \w+){0,5} (?:nop|dong|gui|chuyen) (?:tien )?(?:phi|le phi)",
        ):
            codes.add("PAY_FEE")
    elif topic == "SOCIAL":
        if has(
            n,
            r"(?:phu nhan|khong|chang|hong) (?:he |co |bao |chuyen )*(?:nho|yeu cau)|xac nhan khong nho",
        ):
            codes.add("DENIED")
        elif has(
            n,
            rf"(?:xac nhan|bao|noi|keu|goi|nho that|dung la)(?: \w+){{0,6}} (?:co |da |dung la )?nho (?:{ME}|tham gia|quet|binh chon|vote)",
        ):
            codes.add("AGREED")
        if has(
            n,
            r"chi (?:moi )?quet|quet (?:ma |qr )(?:xong )?(?:nhung |ma |van )?chua (?:bam|xac nhan|duyet|dong y)",
        ) and not has(n, r"(?:da|roi) (?:bam|duyet|chap nhan)"):
            codes.add("SCANNED")
        elif C["proof"](
            n,
            rf"(?:{ME} |da |vua |lo |trot )+(?:bam |nhan |an )*(?:dong y|duyet|xac nhan|cho phep) (?:cho |vao )?dang nhap",
        ) and not has(
            n, r"chua|khong (?:dong y|duyet|cho phep|bam)|yeu cau|muon|sap|dinh"
        ):
            codes.add("APPROVED")
    return codes


READ = {"BANK": bank, "SHOP": shop, "EDU": edu, "PUBLIC": public}


def infer(n, topic):
    if not topic:
        matches = [key for key, pattern in ROOTS.items() if has(n, pattern)]
        if len(matches) != 1:
            return None, set()
        topic = matches[0]
    if topic not in ROOTS:
        return None, set()
    return topic, READ[topic](n) if topic in READ else simple(topic, n)
