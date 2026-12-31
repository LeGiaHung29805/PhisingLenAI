"""Additional literal evidence for the nine comparison domains."""

import runpy
from pathlib import Path

sig = runpy.run_path(str(Path(__file__).with_name("signals.py")))
has, ok, NEG, ME = (sig[k] for k in ("has", "affirmed", "NEG", "ME"))
CUES = {
    "BANK": r"lenh chuyen|giao dich chuyen|chuyen tien|chuyen khoan|bao no|ghi no|tien bi tru|tru tien|tai khoan (?:da |bi )?tru|cho xu ly|tien cuoc",
    "DELIVERY": r"ma kien|ma giao|kien hang|nguoi giao|giao hang|nguoi giao hang|bu(u|u ) kien|van don|buu gui|don giao|shipper|giao toi|ma tren goi|mot kien|nhieu kien|ma thung",
    "EDU": r"ho so (?:khoa|hoc|nop|xet|thi|du|xin|dang|lai|ung|vao)|xin hoc|dung ten di hoc|lop hoc|dang ky (?:thi|hoc|lop)|hoc bong|tuyen sinh|nhap hoc|khoa hoc|thi tuyen|hoc phi|dung ten hoc",
    "SHOP": r"tra (?:bo|hang)|tien tra lai|tien ve vi|nhan lai (?:du|mot phan)|doi tra|tra hang|tra lai hang|hoan (?:tien|don|hang|ve vi|du|mot phan)|tien hoan|tra lai (?:shop|bo|mon|san pham)|mua hang|don mua|shop",
    "TRAVEL": r"xac nhan giu cho|du lich|khach san|phong nghi|dat phong|nha nghi|dat cho(?! hoi| tre| co | ong | em | ch[aá]u )|dat ve|thue leu|tien coc phong|coc phong|dat leu|khu nghi|homestay|giu phong|cho o",
    "SOCIAL": r"phu nhan|binh chon|dang nhap|quet (?:ma|qr)|tai khoan mang xa hoi|nho quet|duyet truy cap|ma qr",
    "PUBLIC": r"ho chieu|phuong|tam tru|dich vu cong|dinh danh|thue dien tu|khai thue|ke khai|tam tru|tro nang|ung dung cong|ben phuong|can bo thue|app thue|doi bang|cong an|vneid",
    "REWARD": r"bao trung|bao giai|nhan giai|trung (?:giai|thuong|qua)|nhan qua|chuong trinh (?:tang|boc|rut)|rut tham|cuoc thi|du thi|duoc giai|bao minh trung",
    "LOAN": r"vay|giai ngan|duyet khoan|hop dong tin dung|tien duyet|tin dung|nguoi di vay",
}


def extra(t, n, values):
    a = set(values)
    if t == "BANK":
        if has(
            n,
            r"bi tru tien|tai khoan (?:bi |da |vua )?tru|tru mat roi|so du giam|bao tru tien|da ghi no|ghi no roi|tien (?:da )?bi tru",
        ) and not has(n, r"chua (?:he |bi )?tru|chua ghi no|chua giam|chua bi ghi no|khong bi tru"):
            a.add("DEBITED")
        if has(
            n,
            r"lenh (?:dang |con |van )?(?:treo|doi|cho)|chua xu ly xong|cho he thong|dang cho duyet|cho xu ly|cho xac nhan",
        ):
            a.add("PENDING")
        if has(n, r"bao|goi|noi|nhan lai|xem roi|thong tin lai|nhan duoc tien|phia nhan"):
            if has(
                n,
                rf"{NEG} (?:nhan|thay|bao co|co tien|vao|vo|ve)|tien (?:van )?(?:chua|khong) (?:toi|den|vo|ve|vao)",
            ):
                a.discard("RECEIVED")
                a.add("NOT_RECEIVED")
            elif has(
                n,
                r"nhan (?:du|duoc|roi)|tien (?:\w+ ){0,6}(?:ve|vo|den|vao|toi) roi|tien (?:da )?(?:toi|vo|ve|vao)|da thay tien|bao co roi|co tien roi",
            ):
                a.add("RECEIVED")
    elif t == "SHOP":
        if has(
            n,
            r"(?:nhan lai|ve duoc|vo duoc) mot phan|hoan (?:lai )?(?:mot phan|mot nua)|moi (?:duoc |co |ve |nhan ){0,3}(?:phan nua|mot nua|mot it|mot phan)|"
            r"con thieu tien|chua hoan du|hoan (?:tien )?chua du",
        ):
            a.discard("FULL_REFUND")
            a.add("PART_REFUND")
        elif ok(
            n,
            r"nhan (?:lai )?(?:du|het) tien|ve du (?:tung dong|het|roi|ca)|hoan (?:tra |tien )?(?:day du|du|tron|toan bo)|du tien hoan|tra lai du",
        ):
            a.add("FULL_REFUND")
        if has(
            n,
            r"ra ngoai san|kenh rieng|chat ngoai|qua trang khac|lien ket rieng|tin rieng|nhan rieng|ngoai (?:ung dung|he thong|san)",
        ):
            a.add("OUTSIDE")
        elif has(
            n,
            r"ngay trong don|trong muc (?:don|hoan)|trong ung dung mua|ngay tren san|qua muc hoan|trong lich su mua|ngay o don",
        ):
            a.add("IN_APP")
        if has(n, "mua (?:.* )?tren san") and not has(
            n, "hoan (?:.* )?tren san|ngay (?:trong|tren)|trong don"
        ):
            a.discard("IN_APP")
    elif t == "EDU":
        if has(
            n,
            rf"{ME} (?:tu |la nguoi )?dung ten|dung ten (?:dang ky|hoc)|ho so (?:do )?{ME} (?:tu )?(?:nop|dung ten)|chinh {ME} (?:tu )?(?:hoc|dang ky)|tu dang ky (?:hoc|cho minh)",
        ):
            a.add("SELF")
        if has(
            n,
            r"(?:dang ky|lam|nop|dien|gui) (?:ho|thay|giup|dum) (?:em|con|ban|chau|anh|chi|cho)|"
            r"(?:lam|nop|dang ky) (?:ho so )?(?:thay|cho) (?:em|con|chau|anh|chi|ban)|dung ten (?:con|em|chau|anh|chi)",
        ):
            a.add("PROXY")
        if has(n, r"anh|hinh|ban chup|ban scan|file|giay khai sinh|can cuoc|cccd|giay to"):
            if has(
                n,
                r"chua (?:gui|nop|tai len|dua|chuyen|up)|chi (?:nam|luu|de|moi chup)|nam trong may|van (?:trong|o) may",
            ):
                a.discard("DOC_SENT")
                a.add("DOC_LOCAL")
            elif ok(
                n,
                r"(?:gui|up|tai len|nop|chuyen) (?:ca |luon |tam |file |ban |cai )?(?:anh|hinh|ban chup|can cuoc|giay to|ban scan|cccd)",
            ):
                a.add("DOC_SENT")
    elif t == "DELIVERY":
        if has(n, r"mot (?:thung|kien|buu pham|goi hang|buu kien|goi duy nhat)|mot goi thoi"):
            a.add("ONE")
        if has(n, r"(?:hai|ba|bon|vai|nhieu|may) (?:goi|thung|kien|buu pham|buu kien)"):
            a.add("MULTIPLE")
        if has(n, r"ma|van don|doi chieu"):
            if has(n, rf"{NEG} (?:trung|khop|giong|dung)|khac (?:voi|ma|nhau)|sai ma|lech|khac han"):
                a.discard("MATCH")
                a.add("MISMATCH")
            elif has(n, r"trung|khop|giong (?:het|nhau|voi)|dung ma|y chang|y nhau"):
                a.add("MATCH")
    elif t == "TRAVEL":
        if has(
            n, r"khong (?:co|tim|thay|tra ra|ghi nhan)|chua (?:co|thay)|khong ra|chang thay|khong ton tai"
        ):
            if has(n, r"phong|dat cho|cho dat|ma dat|ten|lich dat|xac nhan|thong tin|giu cho|trong so"):
                a.discard("FOUND")
                a.add("ABSENT")
        elif ok(
            n,
            r"xac nhan giu cho|(?:xac nhan|tim thay|co|ghi nhan|tra ra|thay|co dung) (?:ten|dat cho|ma dat|cho dat|thong tin dat|cho|phong|lich dat)|da giu phong|co ghi so",
        ):
            a.add("FOUND")
        if has(
            n, r"nhan coc|nhan tien|gui coc|tai khoan|chuyen coc|cho cu|vi nhan|nguoi thu huong|noi thu"
        ):
            if has(
                n,
                r"khong (?:thay )?doi|van (?:la |nhu )?(?:cu|ban dau|nhu cu|nhu truoc)|giu nguyen|de nguyen|nhu cu|cho cu|tai khoan cu|dau co doi|van (?:\w+ ){1,6}ban dau",
            ):
                a.discard("SWITCHED")
                a.add("UNCHANGED")
            elif ok(
                n,
                r"doi (?:tai khoan|nguoi|noi|ben|cho|dia chi|sang)|tai khoan (?:moi|khac)|da doi|chuyen sang|thay so",
            ):
                a.add("SWITCHED")
    elif t == "PUBLIC":
        if has(n, r"quyen|truy cap|tro nang|may anh|camera|danh ba|dieu khien|vi tri|micro"):
            if has(
                n,
                r"chua (?:dong y|bat|mo|cho|cap|bam)|tu choi|moi (?:hoi|xin)|chi (?:hoi|xin)|chua chap nhan",
            ):
                a.discard("GRANTED")
                a.add("REQUESTED")
            elif ok(n, r"da (?:cap|bat|cho|mo|bam|dong y)|lo (?:cap|bam|bat)|cho phep roi|bat roi"):
                a.add("GRANTED")
        if (
            has(n, r"tai (?:tep|ve|xong|file|app|ung dung)|da tai")
            and has(n, r"chua (?:bam |mo )?cai|moi tai|chi tai|de (?:trong|o) may")
            and not has(n, "da cai|cai xong|cai roi")
        ):
            a.discard("INSTALLED")
            a.add("DOWNLOADED")
        elif ok(
            n,
            r"(?:da|vua|lo|trot|co) cai|cai (?:vo|vao) dien thoai|cai (?:dat )?(?:xong|roi)|cai (?:cai )?(?:app|ung dung)(?: \w+){0,18} roi",
        ):
            a.discard("DOWNLOADED")
            a.add("INSTALLED")
    elif t == "LOAN":
        if has(
            n,
            r"chi (?:moi )?(?:co|nhan|thay) (?:tin|thong bao|giay|duyet)|moi duyet|moi (?:bao|co tin|nhan tin) duyet|chua giai ngan",
        ):
            a.discard("DISBURSED")
            a.add("NOTICE")
        elif ok(
            n,
            r"(?:da|vua|duoc) (?:duoc )?giai ngan|giai ngan (?:vao|xong|roi)|tien vay (?:da )?(?:vo|ve|vao)|da nhan duoc tien vay",
        ):
            a.add("DISBURSED")
        relative = r"(?:me|bo|ba|ma|vo|chong|em (?:gai|trai|ruot)|anh trai|chi gai|anh ruot|chi ruot|con trai|con gai|nguoi nha|nguoi than)"
        if has(
            n,
            rf"{relative}(?: \w+){{0,5}} dung ten|nguoi (?:vay|dung ten)(?: \w+){{0,6}} la {relative}|{relative}(?: \w+){{0,3}} la nguoi vay",
        ):
            a.discard("OWN")
            a.add("RELATIVE")
        elif has(
            n,
            rf"{ME} (?:tu |la nguoi )?dung ten (?:tren |khoan |di )?(?:vay|hop dong)|nguoi (?:vay|dung ten)(?: \w+){{0,5}} la {ME}|{ME} la nguoi vay",
        ):
            a.add("OWN")
    elif t == "REWARD":
        if has(
            n,
            rf"co du thi chi mo|{NEG} (?:tham gia|dang ky|du|thi|ghi danh|nop bai|gui bai|choi)|dau co thi|khong he thi",
        ):
            a.discard("ENTERED")
            a.add("NO_ENTRY")
        elif ok(
            n,
            r"(?:co|da|vua|tung) (?:thi|tham gia|du thi|dang ky|nop bai|gui bai)|dang ky (?:thi|chuong trinh)|da du",
        ):
            a.add("ENTERED")
        if has(n, r"mua them|mua hang|dat (?:them )?(?:don|hang|san pham)|mua (?:mot|goi|kem)") and not has(
            n, r"khong (?:can |phai )?mua"
        ):
            a.add("BUY_MORE")
        if has(
            n,
            r"(?:thu|chuyen|nop|tra|dong|gui|dua|doi) (?:tien |them |khoan )?phi|phi nhan (?:qua|giai)|phi giao hang",
        ):
            a.add("PAY_FEE")
    elif t == "SOCIAL":
        if has(n, r"chua (?:bam |xac nhan )?(?:duyet|dong y|chap nhan)|chi (?:moi )?quet|moi quet"):
            a.discard("APPROVED")
            a.add("SCANNED")
        elif ok(
            n,
            r"da (?:bam |an |nhan )?(?:duyet|dong y|chap nhan|xac nhan dang nhap)|duyet (?:dang nhap )?roi|bam duyet xong",
        ):
            a.add("APPROVED")
        if has(n, r"phu nhan|khong (?:he |co )?nho|chang nho|noi la khong nho|khong yeu cau"):
            a.discard("AGREED")
            a.add("DENIED")
        elif has(
            n,
            r"xac nhan (?:\w+ ){1,5}nho|xac nhan (?:chinh |la |dung la |co )*(?:nho|nguoi nho)|dung la (?:co )?nho|bao co nho|noi co nho",
        ):
            a.add("AGREED")
    return a
