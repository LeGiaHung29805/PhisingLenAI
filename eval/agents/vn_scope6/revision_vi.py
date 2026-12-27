"""Scope Vietnamese amendments before matching fact predicates. Operates on folded text."""

import re
from functools import lru_cache


@lru_cache(maxsize=512)
def rx(pattern):
    return re.compile(r"\b(?:" + pattern + r")\b")


def has(n, pattern):
    return bool(rx(pattern).search(n))


def vocabulary(terms):
    return rx("|".join(map(re.escape, sorted(set(terms), key=lambda x: (-len(x), x)))))


PERSON = r"(?:toi|minh|tui|em|e|t|to|m|con|tau|chau|ban than toi)"
STOP = r"^khoan da|chua muon|tam dung|tu tu hay|khoan hay|khong (?:muon |can |dinh |cho |duoc |nen )?(?:bo|rut|huy|xoa|go)|(?:khoan|dung|cho co|cho co ma|cam|chua) (?:voi |co |nen )?(?:rut|bo|go|xoa|huy)|giu nguyen ca hai"
EDIT = (
    r"cho (?:minh|tui|toi|em|to|t) (?:xin )?sua|sua (?:vu|lai|dung|giup|ho|dum|rieng|cho|phan|y|loi|khuc|doan|cau|chuyen|cho nay|chi tiet)|"
    r"chinh (?:lai|cho dung)|dinh chinh|cai chinh|xin sua|doi lai y|nhac lai cho dung|"
    r"(?:noi|bao|nhin|ghi|xem|ke|nghe|doc|nhap|nhan|hieu|danh may|go|nho|nhac|tinh|coi|kiem tra) (?:hoi |bi |co |da )?(?:sai|nham|lon|sot|trat|nguoc|thieu)|"
    r"(?:toi|em|tui|to|minh|t|e) (?:bi )?(?:nham|sai|lon|trat)|nham roi|nham (?:phieu|don|khoan|ben|to|tien)|"
    r"(?:hoa|that|thuc|thi) ra|thuc te|dung ra|thong tin dung|chinh xac la|xin noi lai|kiem (?:lai|tra lai)|xem lai thi|doi chieu lai|khong phai .{1,90} ma|khong phai .{1,90} dau|khong phai ho giu nguyen"
)
UNCERTAIN = (
    r"(?:chua|khong|chang|kho|cha|nao) (?:he |dam |the |con |kiem tra |du |biet |co )?(?:to|ro|nho|biet|chac|chot|phan biet|ket luan|xac nhan duoc|kiem chung|dam bao|kiem tra duoc)|"
    r"khong biet|chua the noi|hinh nhu|chac la|chua yen tam|chua dam|chua sang to|"
    r"(?:co|khong) le|khong chac chan|kho noi|phan van|dang doan|nghi la|con nghi ngo|quen mat|"
    r"(?:nho|nghe) (?:mang mang|khong ro|mang lai|lo mang|lang mang|khong chac)|mo ho|may ra|"
    r"chua hieu|chua thong|de (?:kiem tra|mo .{0,30} coi|hoi lai) .{0,20}moi (?:ro|biet|chac)|"
    r"(?:^neu|gia su|vi du|gia dinh|chi de hoi|tinh huong mau|thuc hanh|hoi thu)|"
    r"^(?:se|dinh|sap|tinh) (?:bam|chuyen|nop|cap|gui|bat|dong|tra|cho|ung|mo)|"
    r"(?:chua|khong) (?:biet|nho|ro) .* hay|hay (?:la )?(?:chua|khong|thoi) (?:nua|day|vay|ta|a|nhi)?$"
)
REPORT = (
    r"(?:nguoi(?! khac$)|nha dau tu|ung vien|tai xe|thi sinh|nguoi mua|khach|hoi vien|phu huynh|gia dinh|mot ban|nguoi dat|mot anh|mot chi|nguoi vay|khach hang|dong nghiep|thanh vien|don vi) (?:khac|o nhom|tren nhom|trong nhom|du dot truoc|ben canh|cung doan|di cung|o ke ben)|"
    r"(?:doc|doc duoc|thay|trong|duoi|tren|luot|coi) (?:o |phan |muc |dong |tren |trong )?(?:review|danh gia|binh luan|comment|bai dang|cmt|bai viet)|"
    r"nguoi cung|nguoi ta ke|co khach (?:noi|ke)|mot nguoi (?:noi|ke|khoe)|"
    r"nguoi (?:ben|ke) canh|ben nha khac|chuyen (?:cua )?(?:nguoi khac|nha khac|hang xom)|"
    r"^(?:anh|chi|co|di|chu|bac|ong|ba|o|ban|cau|dua|nho|b) (?:\w+ ){0,6}(?:ke|khoe|noi rang|tam su|cho xem|cung bi)|"
    r"(?:chuyen|don|khoan|may|ho so|goi hang|lenh) cua (?:ho|no|ban ay|anh ay|chi ay|co ay|chi do|nguoi khac|khach khac)|"
    r"(?:nguoi ben canh|mot chi|mot anh|nguoi khac|chi cung|mot bac|hang xom|ban than|ban lam cung|dong nghiep|ban ben|ban hoc|ban cung|nguoi cung|to cung|day tro|canh nha|nha ke ben|chi ben) (?:\w+ ){0,6}(?:noi|ke|khoe|bao|nhac|gui)|"
    r"o phan danh gia|trong video co|dua ban (?:em|toi|minh|tui)|^(?:chi|anh|co|ban|cau) (?:lam cung|di doan khac|cung cho) |hoi (?:dum|giup|ho) (?:ong|chi|anh|ban|ba|me|em|chu)|^noi (?:ho|gium) (?:ban|anh|chi|chau)"
)
SUMMARY = (
    r"tom (?:gon|tat|luoc|lai|dum|giup)|tong (?:ket|hop)|chot (?:giup|lai|cho|dum|gium|ho|tinh|tinh hinh|chuyen|vu|giup)|"
    r"nhac (?:lai|ho|giup|dum|dung|tui|em|minh|phan|rieng|to|chuyen|ngan|theo|lai dung)|"
    r"(?:xem|coi|nhin|noi|ke|doc|noi ngan|dien dat|xet|tinh|huong dan|tu van|chi|bao) (?:lai |gon )?(?:giup|ho|dum|lai|rieng|tom|cho tui|cho toi|cho em|cho to)|"
    r"(?:nen|can|phai) (?:tinh |xu ly |lam |than trong |luu y |de y |kiem tra |coi |canh giac |noi |moi |xem )?(?:gi|sao|the nao|chi|rang|j|the nao day)|"
    r"xet rieng|chi tinh|chi xet|ket luan|huong dan|tu van|goi y|giup (?:em|minh|tui|toi|to|t|m) (?:xem|tinh|xu ly|voi)|"
    r"(?:the|nhu the|ra|tinh|lam|xu ly|lo|den|tiep|phai|thi|la|cho|bay gio|gio|chu|gio tinh|giup|vay|chot) (?:sao|nao|mo|dau|rang|sao day|gi|chi|the nao|nhu nao|nhu the nao)|"
    r"muon nghe lai|de y (?:gi|chuyen)|toi day sao|loi nhac|chuyen chi|xac dinh buoc|^(?:chot|tom|nhac|ket lai|nhin lai|tong ket|tong hop|bay tui|noi rieng|tinh rieng|nho xem)|"
    r"theo (?:thong tin|cap nhat|loi|phan|y|dieu|nhung gi) (?:moi|con|da|vua)|chi (?:cho )?(?:tui|minh|to|em|toi) (?:voi|cach|buoc|xu ly)"
)
OBJECT = rx(
    r"(?:dot rut|lan rut|lenh rut|khoan rut|dot|phieu|lan|may tinh|dien thoai|nhom ho tro|ben ho tro|ca lam|cong viec|viec|job|ca|nhom|dich vu|doi|ben|dich vu thu hoi|goi vay|khoan vay|khoan|tai khoan|khach san|phong|can|chuyen|thiet bi|don hang|don|tin nhan|tin|trang|ung dung|lo|ho so|thu|lenh|chuyen tien|giao dich|san|quy|may|dot hoan|dia chi|vu) (a|b|c|thu nhat|thu hai|thu ba|dau tien)"
)
REMOVE = rx(
    r"(?:go|bo|xoa|huy|rut|thu lai|bac bo|xoa bo|bo qua|bo ra|cho ra|gach|loai bo|ngung dung|dung tinh|thoi tinh|khong tinh|thoi nhac|dung nhac|dung dung|khong dung|khong giu|khong lay) "
    r"(?:lai |ca |nhe |rieng |chi |mot |cho |giup |ho |dung |dum |gium |cai |minh |em |toi |tui |to |t |m |anh |chau |nguyen |di |het |luon |tam |duy nhat ){0,8}"
    r"(?:y|cau|loi(?! nhuan)|viec|noi dung|nhan xet|chi tiet|phan|muc|khuc|chuyen|khang dinh|vua noi|xac nhan|thong tin|doan|du kien|tin|vu|dong|dieu(?! khien)|noi ve|nhung gi|cai|khoan noi|gia thuyet|cho noi|bao rang|toan bo|tat ca|ca hai)|"
    r"(?:coi nhu|xem nhu) (?:toi |minh |tui |em |to )?(?:chua (?:noi|ke|bao|xac nhan)|khong noi)|"
    r"(?:rut lai|xin rut|cho rut|go bo|xin xoa|xin bo|cho bo|cho xoa|xoa giup|bo giup|dung tinh|khong tinh|bo qua) (?:cho |giup |rieng )?(?:toi |tui |em |minh |to )?(?:ve |cau ve |chuyen |bao |da |chua )?(?=phi |tien (?:cong|ve|ung)|chuyen |cap quyen|quyen |doi |noi nhan|khoan phi|tui noi|toi noi|cach thu|co gui|thong tin)"
)
KEEP = rx(
    r"(?:chi |van |con |cu |hay |nho )?giu (?:loi|viec|ket qua|lai|nguyen|rieng|phan|chuyen|y|chi tiet|giup|cho|cai|thong tin|khuc|vu|dung|moi)|"
    r"(?:chi tinh|chi con|de lai|con (?:phan|y|chuyen|viec|khuc|thong tin)|tru (?:phan|y|chuyen))"
)
TAIL = rx(
    r"(?:xin |cho |thi |hay )?(?:bo|go|xoa|gach|rut|huy) (?:di|nhe|giup|cho|ho|dum|lai|gium|ra|thoi|nghen|luon|nha|he|nha|a|$)"
)
SEPARATE = rx(
    r"boi vi|vi (?:toi|tui|to|minh|em|t|e|chua|dang)|de (?:toi|tui|em|minh|to|t|e|coi|kiem)|con (?:viec|phan|cai|y|chuyen|thong tin|chi tiet)|nhung (?:giu|con)|phan con lai"
)
LAST = rx(
    r"(?:gan|sau) nhat|gan day nhat|vua (?:noi|bao|ke|them|nhan|xac nhan)|cuoi(?: cung)?|moi (?:noi|nhan|bao|them)|sau cung"
)
TWO = rx(r"ca (?:hai|doi)|tat ca|toan bo|het (?:y|thong tin|di)|moi (?:y|chi tiet)")


def segmented(raw, fold):
    return " | ".join(filter(None, (fold(x) for x in re.split(r"[,;:…!?\n.]+", raw))))


def explicit_event(raw, text):
    active = set()
    for found in OBJECT.finditer(text):
        token = found[1]
        if token in ("a", "b", "c") and not has(raw, token):
            continue
        if token == "thu hai" and has(text, "hom thu hai|sang thu hai|thu hai tuan"):
            continue
        active.add(
            {"thu nhat": "A", "dau tien": "A", "thu hai": "B", "thu ba": "C"}.get(
                token, token.upper()
            )
        )
    return active


class Resolver:
    def __init__(self, data, fold):
        self.fields = {
            key: [vocabulary(map(fold, words)) for words in parts]
            for key, parts in data["fields"].items()
        }

    def targets(self, topic, text):
        # Composite nouns such as "nơi nhận tiền ứng" refer to the destination.
        if topic == "JOB" and has(
            text,
            r"(?:vi|noi|cho|nguoi|ben|dau|dia chi|so|chuyen|tai khoan) (?:nhan|thu|cu|moi|nop|tien den|de nop)|thay chu|doi vi|doi noi|doi tai khoan|dich nhan|chuyen cho ai|thu huong|tai khoan nhan",
        ):
            return {1}
        if topic == "INVEST":
            if has(
                text,
                r"thu phi|cach (?:thu|tinh|dong|tru)|tinh phi|tien phi|phi|thue|giao dich rieng|khoan phu|chuyen them|nop them|nop rieng|thu rieng|tru (?:thang|tu|san|trong)|khau tru",
            ):
                return {1}
            if has(
                text,
                r"rut|ve tai khoan|so du|tien (?:da |chua )?(?:ve|nhan|vao|vo)|chua (?:nhan|co)|nhan du|con so|trang thai|da ve|chua ve|tien that|tien o san|da nhan",
            ):
                return {0}
        if topic == "RECOVERY" and has(
            text,
            r"may|dieu khien|cap phep|cho phep|khong cho|cho vao|truy cap|quyen|thao tac|dung ho|bam ho|remote",
        ):
            return {1}
        if topic == "SHOP" and has(
            text, r"hoan (?:lai |duoc |tien )?(?:mot|phan|may|it)|hoan|so tien"
        ):
            return {0}
        if topic == "EDU" and has(text, r"hinh|giay to|tep da gui"):
            return {1}
        if topic == "EDU" and has(text, r"lam thay|lam ho|nop thay|ho so ho"):
            return {0}
        if topic == "SOCIAL" and has(text, r"ban ay|xac nhan|nho"):
            return {1}
        if topic == "TRAVEL" and has(text, r"coc|noi nhan"):
            return {1}
        if topic == "LOAN" and has(text, r"dung vay|nguoi di vay|nguoi dung ten"):
            return {1}
        if topic == "LOAN" and has(
            text, r"tien da ve|chua co tien|tin (?:nhan )?duyet"
        ):
            return {0}
        if topic == "REWARD" and has(text, r"choi|du thi|co du|co thi"):
            return {0}
        if topic == "PUBLIC" and has(text, r"camera|vi tri|dinh vi|danh ba|tro nang"):
            return {0}
        hits = {i for i, terms in enumerate(self.fields[topic]) if terms.search(text)}
        if (
            not hits
            and topic in ("JOB", "RECOVERY")
            and has(
                text,
                r"(?:chuyen|ung|da gui|tra cong|nop|tien dich vu|tra them|da dong|da dua|khong dua)",
            )
        ):
            return {0}
        return hits

    def drop(self, topic, text, state):
        """Return None for a non-removal, -1 for an unresolved removal, else a slot."""
        if has(
            text,
            r"khong (?:he |con |co |thuc su |bao gio )*(?:muon |co y |dinh |tinh |can )?(?:xoa|rut y|rut lai y|bo y|bo phan|go y)|khoan (?:bo y|rut y|rut lai y|xoa|go)|dung (?:bo|huy|xoa|rut|go)",
        ) and not REMOVE.search(
            text.split(" | ")[0].split(" dung ")[0].split(" khong ")[0]
        ):
            return -1
        if " | " in text and REMOVE.search(text.split(" | ", 1)[0]):
            text = re.sub(
                r" \| (?:nhung )?(?:dung|khong duoc|khong) (?:rut|xoa|bo|go|huy) ",
                " | giu lai ",
                text,
            )
        if has(
            text,
            r"^khoan da|khoan (?:xoa|bo|rut lai y)|dung (?:bo|xoa|huy|rut y|rut lai y)|khong (?:muon|dinh|can) (?:bo|xoa|rut|huy)",
        ):
            return -1
        if has(
            text,
            r"rut (?:lai|loi) (?:tu|dau tu|thang|qua|ve ngan hang|tren|cua|xong|nhuan|la|o|luc|thi)|rut (?:tien|von|lai|loi)$",
        ) and not has(text, r"y|thong tin|chi tiet|phan|chuyen"):
            return None
        if has(text, STOP) and not has(
            text, r"hay khong (?:giu|bo)|khoan rut(?! lai y| y| loi)"
        ):
            return -1
        action = REMOVE.search(text)
        suffix = TAIL.search(text)
        if not action and (
            not suffix
            or not has(
                text[: suffix.start()],
                r"y|phan|chi tiet|khuc|cau|thong tin|muc|tin|chuyen|doan|vu",
            )
        ):
            return None
        if TWO.search(text) or has(
            text,
            r"hay la|khong muon|khong (?:phai|he) (?:rut|bo|xoa)|dinh (?:rut|bo|xoa)|co nen|thu hoi quyen|dung (?:bo|xoa)|bo (?:xac nhan|qua) (?:dang nhap|chuyen tien)",
        ):
            return -1
        if action:
            lead, part = text[: action.start()], text[action.end() :].strip()
        else:
            lead = text[: suffix.start()].strip()
            part = lead
            lead = ""
        keep = KEEP.search(part)
        kept = set()
        if keep:
            kept = self.targets(topic, part[keep.start() :])
            part = part[: keep.start()].strip()
        if KEEP.search(lead):
            kept.update(self.targets(topic, lead))
        fragments = part.split(" | ")
        sub = SEPARATE.split(fragments[0], 1)[0]
        if not sub.strip(" |") and len(fragments) > 1:
            sub = fragments[1]
        if len(fragments) > 1:
            tail = " ".join(fragments[1:])
            if has(
                tail,
                r"van (?:dung|giu|the)|thi dung|thi giu| (?:giu|con) nguyen|la co that|thi co that|la dung",
            ):
                kept.update(self.targets(topic, tail))
        if has(sub, r"va|lan|kem ca|cung voi"):
            mentioned = set().union(
                *(
                    self.targets(topic, c)
                    for c in rx("va|lan|kem ca|cung voi").split(sub)
                )
            )
            if len(mentioned) > 1:
                return -1
        candidates = self.targets(topic, sub)
        if not candidates and (LAST.search(sub) or LAST.search(lead)):
            candidates = {state.last}
        if (
            not candidates
            and not KEEP.search(lead)
            and has(lead, r"y|phan|chi tiet|khuc|cau|thong tin|muc|tin|chuyen|doan|vu")
        ):
            candidates = self.targets(topic, lead)
        if (
            not candidates
            and len(kept) == 1
            and has(text, r"chi giu|phan con lai|con lai|y kia|y con lai")
        ):
            candidates = {0, 1} - kept
        prior = state.slots()
        if (
            len(candidates) != 1
            or not candidates <= prior.keys()
            or not kept <= prior.keys()
            or candidates & kept
        ):
            return -1
        return next(iter(candidates))


# In "bỏ ý phí, đừng xóa ý tiền về", the second clause is a hold,
# whereas "đừng bỏ ý phí" has no positive removal instruction.
def keep_only(text):
    head = text.split(" | ", 1)[0]
    stop = rx(
        r"(?:^khoan da$|tam dung|giu nguyen ca hai|(?:khong|chua|dung|khoan|cho co) (?:he |co |thuc su |bao gio |muon |dinh |tinh |can |voi |nen |co y |duoc |muon toi |cho )*(?:xoa|huy|rut (?:y|loi|lai y|lai cau|phan)|bo (?:cau|y|phan|loi|thong tin|chuyen)|go (?:loi|y|cau|phan|thong tin)))"
    )
    return bool(
        stop.search(text)
        and (stop.search(head) or not REMOVE.search(head))
        and not any(REMOVE.search(p) and not stop.search(p) for p in text.split(" | "))
    )


def removal_conflict(topic, text, prior):
    """Test explicit claims about both removed and preserved values.

    Neutral field names are identifiers only. A mismatched assertion,
    composite change or second command needs a fresh confirmation.
    """
    if has(
        text,
        r"(?:bao|keu|bat|doi|yeu cau|nhan|nho|xui|huong dan|noi|de nghi) (?:toi |tui |em |minh |to |hay |nen |phai |la )*(?:bo|xoa|huy|go|rut) (?:lai |rieng |luon )?(?:y|phan|cau|thong tin|khuc|chuyen|chi tiet|loi)|theo (?:yeu cau|huong dan|loi nhan) (?:cua )?(?:ho|ben do)|(?:roi |va )?(?:thay|doi) bang",
    ):
        return True
    if has(
        text,
        r"(?:dong thoi|va|roi|tien the|con|nhan tien) (?:xin |cho |nho |minh |tui |em )?(?:sua|doi lai|dinh chinh|bo sung|chinh lai|cap nhat)|thuc ra|that ra",
    ):
        return True
    clean = re.sub(
        r" \| (?:nhung )?(?:dung|khong duoc|khong) (?:rut|xoa|bo|go|huy) ",
        " | giu lai ",
        text,
    )
    if sum(1 for _ in REMOVE.finditer(clean)) > 1:
        return True
    for part in text.split(" | "):
        claims = set()
        if topic == "INVEST":
            if has(
                part,
                r"(?:chua|khong he|khong thay|chua thay|chua duoc) (?:ve|nhan|vao|co tien|ghi co|bao co|thay tien)",
            ):
                claims.add("DISPLAY")
            elif has(
                part,
                r"(?:da|vua|moi|da duoc) (?:ghi co|bao co|nhan du|nhan tien|ve ngan hang|nhan khoan rut|ve tai khoan|vao tai khoan)|(?:tien|khoan rut) da (?:ve|vao|vo)",
            ):
                claims.add("CREDITED")
            if has(
                part, r"(?:bi |da |phai )?(?:khau tru|tru (?:tu|vao|san|thang|ngay))"
            ):
                claims.add("FEE_DEDUCT")
            if has(
                part, r"(?:nop|chuyen|tra|dong|thu) (?:phi |thue )?(?:them|rieng|ngoai)"
            ):
                claims.add("FEE_EXTRA")
        if topic == "JOB":
            if has(
                part,
                r"(?:chua|khong) (?:he |co |tung )?(?:ung|chuyen|tra|nop|dua|gui|coc)",
            ):
                claims.add("UNPAID")
            elif has(
                part,
                r"(?:da|lo|moi|trot|vua) (?:ung|chuyen|nop|gui|tra|dua|dat coc) (?:truoc )?(?:mot phan|mot nua|mot it|nua|vai dong|dot dau)",
            ):
                claims.add("PART_PAID")
            if has(
                part, r"(?:chua|khong) (?:he |co )?(?:doi|thay)|nhu cu|van giu nguyen"
            ):
                claims.add("SAME")
            elif has(
                part, r"(?:da|vua|moi) (?:doi|thay|chuyen sang)|doi sang|thay sang"
            ):
                claims.add("CHANGED")
        if topic == "RECOVERY":
            if has(
                part,
                r"(?:chua|khong) (?:he |co |tung )?(?:chuyen|tra|nop|dua|gui|dong) (?:tien |khoan )?(?:phi|cong)",
            ):
                claims.add("FEE_UNPAID")
            elif has(
                part,
                r"(?:da|lo|moi|trot|vua) (?:chuyen|tra|nop|dua|gui|dong) (?:tien |khoan )?(?:phi|cong)",
            ):
                claims.add("FEE_SENT")
            if has(
                part,
                r"(?:chua|khong) (?:he |co )?(?:cho|cap|bat|dong y|chap nhan)|tu choi|bam huy",
            ):
                claims.add("ACCESS_DENIED")
            elif has(
                part, r"(?:da|lo|moi|trot|vua) (?:cho|cap|bat|dong y|chap nhan)"
            ) and has(part, r"quyen|thao tac|may|dieu khien|tu xa|truy cap"):
                claims.add("ACCESS_GIVEN")
        if not claims.issubset(prior.values()):
            return True
    return False
