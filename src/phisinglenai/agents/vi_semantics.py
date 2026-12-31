"""Vietnamese clause roles, independent of ranking, dialogue state and persistence."""

import re
import unicodedata
from functools import lru_cache

SELF = r"(?:toi|tui|minh|em|t|e|m|con|tau|chau|to|bon em|nha toi|chung toi)"
KIN = (
    r"(?:anh|chi|co|chu|me|ma|ba|bac|ong|di|o|cau|bo|cha|ban|chong|vo|thang em|anh trai"
    r"|em gai|dua em)"
)
AUX = r"(?:da|vua|lo|moi|trot|co|cung|roi|mat|xong|duoc|thuc su|that|sau do)"
DENY = r"(?:khong|chua|chang|cha|hong|dau co|khong he|chua he|chua co|tu choi)"
PAY = r"(?:tra|chuyen(?: khoan)?|nop|gui|ck|dua|ung|thanh toan|dong|dat coc|coc)"
CREDIT = r"(?:ngan hang|so phu|so du|sao ke|nha bang|bank|tai khoan|tk)"
FEE = r"(?:phi|thue|tien cong|le phi|tien dich vu|tien ho tro|thu lao|tien xu ly)"
MONEY = r"(?:lenh rut|tien loi|tien rut|khoan rut|tien lai|tien goc|khoan lai|tien|khoan do)"
MARK = (
    r"(?:vu|viec|job|cong viec|ca|don|khoan|nhom|dich vu|ben|tien|goi|quy|san|lan|dot|lenh"
    r"|phong|cho|bo|ho so|tin|app|ung dung|phan mem|trang|tai khoan|chuyen|tour|giai|thi"
    r"|nick|may|thiet bi|nguon|ma|tu van|hop dong|khoan vay|cac ban|dinh danh|giao dich"
    r"|luot|kien|nguoi|truong hop|tin nhan|vay|phan)"
)
NEG_MONEY = r"(?:chua|khong|chang|cha|hong|dau co|van chua|chua he|chua co|khong he)"
NEGATIVE = (
    r"(?:chua|khong|hong|chang|cha|dau co|khong he|chua he|chua co|chua tung|khong co)"
)
REVISION = (
    r"(?:dinh chinh|sua lai|cap nhat|noi lai cho dung|luc sau|sau do|luc nay|luc ni|den gio"
    r"|chuyen qua|thay vi|vua doi|doi lai|kiem lai|xem lai|coi lai|hoi lai|go nham|noi nham"
    r"|noi trat|go sai|noi lon|noi sai|nham|thuc te|hoa ra|bay gio|vua roi|gio thi"
    r"|chuyen ve|tro ve|quay ve|doi qua|sua dieu kien|bao lai|do lai|nhin ky|nghe sai"
    r"|ngo lai|nghe nham|chinh lai|thay vi)"
)
IGNORE = (
    r"(?:gia su|gia nhu|vi du|neu|tinh huong mau|minh hoa|dien thu|dong vai|go thu|tap go"
    r"|thu noi|doc thu|doan mau|tinh noi|noi la toi da|dap an|roi se|se noi|tinh tra"
    r"|dinh (?:nop|gui|chuyen|mo|noi|thu|tra|bam|cap|cho)|chuan bi|du kien|du dinh"
    r"|sap (?:nop|gui|chuyen|mo|tra|bam|cap|cho)|mong muon|y dinh|chua noi|chua bao"
    r"|chua xac nhan|khong he noi|chua khang dinh|chua he bao|chua dam|chua quyet dinh"
    r"|se (?:doi|thay|chuyen|tra|gui|mo|bam|bat|co|thu|nop|cap)|dung noi|duoc yeu cau noi"
    r"|chua the xac nhan|chua duoc xac nhan|chua nho|chua to|chua doc ro|chua nhin ro"
    r"|chua ket luan|khong nam ro|chua xac dinh|thu hoi quyen|tat quyen|da tat dieu khien"
    r"|anh chup man hinh|chup lai dong|hoi ho|hoi giup|nghe dau|nghe don|chua dong y nop"
    r"|thong bao gia|minh chung mau|go lai loi|co the toi da|co the em da)"
)


@lru_cache(maxsize=768)
def rx(expr):
    return re.compile(r"\b(?:" + expr + r")\b")


def has(n, expr):
    return rx(expr).search(n) is not None


def near(n, first, last, k=5):
    return has(n, rf"(?:{first}) (?:\w+ ){{0,{k}}}(?:{last})")


def either(n, first, last, k=5):
    return near(n, first, last, k) or near(n, last, first, k)


def fold(raw):
    text = unicodedata.normalize("NFD", raw.casefold().replace("đ", "d"))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def normalized(raw):
    raw = unicodedata.normalize("NFC", raw.casefold())
    # Keep the distinctions lost by accent folding when the writer supplied them.
    for original, substitute in (
        ("gia sư", "dạy kèm"),
        ("nêu", "liệt kê"),
        ("phần vẫn", "phần còn"),
        ("cái", "món"),
        ("hồi họ", "lúc họ"),
        ("hồi hôm", "hôm trước"),
        ("hồi hộp", "lo lắng"),
        ("nghe lầm", "nghe sai"),
        ("tư vấn viên", "nhân viên"),
        ("bên nớ", "bên đó"),
        ("bản thân", "chính mình"),
        ("ở ca", "trong ca"),
        ("bên ni", "bên này"),
    ):
        raw = rx(original).sub(substitute, raw)
    clean = fold(raw)
    for a, b in (
        (r"ch|chx|chuaaa|chuaa", "chua"),
        (r"ko|hong|kh|kg|k|khg|khongg|hem|hok|hongg", "khong"),
        (r"dc|dkc", "duoc"),
        (r"tk", "tai khoan"),
        (r"ck", "chuyen khoan"),
        (r"ngan hang so|nha bang|bank|nh", "ngan hang"),
        (r"r|rui|roi[io]+", "roi"),
        (r"j", "gi"),
        (r"ntn", "the nao"),
        (r"bn", "ban"),
        (r"mn", "moi nguoi"),
        (r"dt", "dien thoai"),
        (r"qa", "qua"),
        (r"stk", "so tai khoan"),
    ):
        clean = rx(a).sub(b, clean)
    return clean


def named_events(raw):
    # Bind ASCII identifiers in an event phrase, without converting Vietnamese ạ to A.
    # A positional tail ("với B") also counts in a follow-up without a noun.
    words = re.findall(r"\w+", unicodedata.normalize("NFC", raw))
    tokens = list(map(fold, words))
    keys = set()
    for i, x in enumerate(words):
        if x not in ("A", "B", "C", "a", "b", "c"):
            continue
        prefix = " ".join(tokens[max(0, i - 4) : i])
        if has(
            prefix,
            (
                rf"(?:{MARK}|con|voi|rieng|ve|tinh|o|tro lai|quay lai|nhac lai|cap nhat|chuyen lai"
                r"|doi sang|quay sang|ben|xet)$"
            ),
        ) or (i == 0 and x.isupper() and len(words) > 1):
            keys.add(x.upper())
    return keys


class Cues:
    """Only literal, normalized KB phrases. No regex or actions from data files."""

    def __init__(self, data):
        if data["edition"] != "VN-SCOPE-7" or data["status"] != "DRAFT_LOCAL":
            raise ValueError("untrusted lexicon")
        self.domain = {}
        self.role = {}
        for category, sink in (("domains", self.domain), ("cues", self.role)):
            for k, values in data[category].items():
                phrases = {fold(v) for v in values}
                if not phrases or "" in phrases or any(len(v) > 80 for v in phrases):
                    raise ValueError("invalid phrase")
                sink[k] = rx(
                    "|".join(
                        map(re.escape, sorted(phrases, key=lambda s: (-len(s), s)))
                    )
                )

    def mentions(self, k, n):
        return self.role[k].search(n) is not None

    def domains(self, n):
        candidates = {t for t, pattern in self.domain.items() if pattern.search(n)}
        # A loss plus a separate service takes precedence over the primary loss.
        service = has(
            n,
            (
                r"(?:doi|lay|tim|go|vot|keo|cua|ho tro lay|truy|kiem|cuu) (?:lai|tien|khoan|phi|vet|coc"
                r"|von|ho)|thu hoi|nhom (?:ho tro|giup|hua|nhan)"
            ),
        )
        loss = has(
            n,
            (
                r"bi (?:lua|gat|du|chiem doat|mat)|lua mat|lua dao|tien mat|da mat|mat tien|tien oan"
                r"|tien that thoat"
            ),
        )
        access = self.mentions("controller", n)
        if (
            loss
            and service
            or "RECOVERY" in candidates
            and (access or loss or self.mentions("fee", n))
            or access
            and has(n, r"doi ho|lay lai|doi lai|vot|truy vet|ho tro thu hoi")
        ) and not has(n, r"thu hoi (?:quyen|giay|dat|thu)|thu hoi email"):
            return "RECOVERY"
        if (
            (
                "INVEST" in candidates
                or has(
                    n,
                    (
                        r"(?:goi|san|quy|von|lai|gop|hun|sinh loi|uy thac|co phieu|co tuc) .{0,52}(?:rut|thoai"
                        r"|tien ve|phi rut)|rut (?:tien |tu |phan )*(?:lai|von|loi|goi|san|quy|co tuc)"
                    ),
                )
            )
            and has(
                n, r"rut|phi|thue|lai|loi|tien ve|khoan ve|co tuc|xuat tien|ngan hang"
            )
            and not has(
                n,
                (
                    r"rut (?:y|cau|phan|tien mat)|atm|tiet kiem|rut lai (?:y|cau|viec|chuyen|loi)"
                    r"|ngan hang so du phong"
                ),
            )
        ):
            return "INVEST"
        if (
            (
                "JOB" in candidates
                or has(
                    n,
                    (
                        r"viet bai thue|viec|tuyen|giu ca|thue nguoi|xin lam|cong viec|xin vao|cho thue"
                        r"|dang tuyen|nhan do ve|nhan hang ve|job|viec tai nha|lam thue|nhan lam|nhan ca"
                        r"|thue (?:toi|tui|em|minh)"
                    ),
                )
            )
            and has(
                n,
                r"ung|giu ca|tien giu|coc|dat truoc|tien dam bao|dam bao|giu cho|ung truoc",
            )
            and not has(
                n, r"nhan luong|tra luong|ung luong|coc tro|coc phong|dat phong"
            )
        ):
            return "JOB"
        if "REWARD" in candidates or has(
            n,
            (
                r"(?:giai|thi) .{0,45}(?:thuong|mua them|nhan qua|truong|dong phi)|thong bao trung"
                r"|bao .*trung|giai .*thi|thi .*giai"
            ),
        ):
            return "REWARD"
        if (
            "LOAN" in candidates
            or has(n, r"vay")
            and has(n, r"dung ten|tien ve|duyet|da nhan|giai ngan")
        ):
            return "LOAN"
        if (
            "EDU" in candidates
            or has(n, r"lop|hoc|tuyen sinh")
            and has(n, r"ho so|giay to|dung ten|anh can cuoc|dang ky|nop ho|lam ho")
        ):
            return "EDU"
        if (
            "PUBLIC" in candidates
            or has(
                n,
                (
                    r"tu xung|mao danh|gia danh|tu nhan|cong dich vu|ung dung cong|cua quan|cua huyen"
                    r"|cua phuong|ho tro thu tuc|ho khau|dan cu|cong thong tin|khai bao|cap doi"
                ),
            )
        ) and has(n, r"cai|app|phan mem|tep|quyen|ung dung|file|cap phep"):
            return "PUBLIC"
        if (
            "SOCIAL" in candidates
            or has(
                n,
                r"(?:tin nhan|tin chat|tin cua|trong tin|loi nho|qua mang|nhan tin|tin tren mang|goi lai)",
            )
            and has(n, r"nho|phu nhan|xac nhan|quet ma|cho phep dang")
        ):
            return "SOCIAL"
        if (
            "DELIVERY" in candidates
            or has(n, r"kien|ma (?:trung|khop|sai)|so van don|phieu giao")
            and has(
                n,
                r"don|giao|nguoi giao|nhan|chuyen hang|gui|ship|buu ta|chia|tach|nhieu kien|may kien",
            )
        ):
            return "DELIVERY"
        if (
            "SHOP" in candidates
            or has(n, r"don|shop|mua hang|hang tra|hoan du|hoan mot|nhan lai mot phan")
            and has(n, r"tra mot phan|tra du|tra lai|hoan|ben ban nhan rieng|trong don")
        ):
            return "SHOP"
        if (
            "TRAVEL" in candidates
            or has(
                n,
                (
                    r"dat di|dat di choi|dat xe|dat cho|dat phong|dat .{1,22} di |dat san|tham quan"
                    r"|da ngoai|cam trai|trai he|chuyen ngu|chuyen ngam|chuyen di|tren tau|dat ve|ve do"
                    r"|nha do|da thay cho|thay cho .*dat"
                ),
            )
        ) and has(n, r"coc|tra|co cho|ten|thay|dat|phong|tim|kiem|xac nhan"):
            return "TRAVEL"
        if (
            "BANK" in candidates
            or not has(
                n, r"noi nhan|vi nhan|tai khoan nhan|nguoi nhan tien coc|coc|ho so vay"
            )
            and has(n, r"tien|chuyen|lenh|tai khoan|ngan hang")
            and has(
                n,
                (
                    r"bi tru|da tru|dang cho|treo|chua toi|chua nhan|da nhan|chua thay|nhan duoc|chua ve"
                    r"|treo cho|dang doi|cho ngan hang|chua co vo|nhan tien"
                ),
            )
        ):
            return "BANK"
        return None

    def outsider(self, raw, n, topic):
        # An informant can speak about our transaction. Find the owner first.
        if topic == "REWARD" and has(
            n,
            (
                rf"(?:tin|ho|phia .{{0,14}}) (?:dau |sau |vua )?(?:bao|keu|bat|nhan"
                rf"|yeu cau) {SELF} (?:mua|nop|dong|chuyen)"
            ),
        ):
            return False
        if (
            topic == "SOCIAL"
            and has(n, rf"{SELF} (?:da |vua )?(?:hoi tan|goi|hoi lai)")
            and has(n, rf"nho (?:gi )?{SELF}|loi nho")
            and not has(n, r"viec rieng|chuyen khac|cua (?:ban|anh|chi) ay")
        ):
            return False
        if has(
            n,
            (
                r"(?:ke|bao|khoe|noi|chia se|ke rang) .{0,44}(?:em|bac|anh|chi|chu|co|di|cau|ong|ba|ban"
                r"|nguoi|khach|me|con) (?:ay|do) (?:da|vua|moi|chua|bi|co|lo|trot|cung|duoc|dang|thi"
                r"|nhan|chap nhan|nop|tra|ung)|(?:ho|no) gui (?:them )?doan chat|canh nha (?:ke|bao"
                r"|noi)|(?:dong nghiep|nhan vien|ung vien|nguoi|cong tac vien) khac (?:ke|bao|noi|khoe)"
            ),
        ) and not has(
            n,
            (
                rf"(?:tien|khoan|tai khoan|may|vu|don|goi|phi|ho so) (?:cua )?{SELF} (?:gui|chuyen|tra"
                rf"|nop|thi|vua|da)|chinh {SELF} (?:da|vua|moi|chua)|(?:nhung|con|rieng) {SELF}"
            ),
        ):
            return True
        if has(
            n,
            (
                r"^(?:hay |nhac |giup |cho |ban |xin |chi |vui long |nho |bac |mi )*(?:tom tat|tom gon"
                r"|chot lai|nhac lai|noi rieng|tu van|huong dan|nhac giup|chi toi|chi em|xem rieng"
                r"|xem dum)|^(?:o|trong) (?:doan chat|tin nhan) (?:moi|vua)|^ban dau|sua (?:giup|gium"
                r"|lai)|(?:toi|tui|em|minh) (?:da |vua )?(?:phe duyet|bam|xac nhan da|duyet cho"
                r"|dinh chinh|xem lai doan chat)|(?:^voi|^ve|^rieng|^quay lai|^tro lai) (?:tin|nick"
                r"|viec|don|vu|may|khoan) [abc]"
            ),
        ) and not has(n, r"chi dang ke|chi ke lai|noi lai loi|ban ay|cua ho|may rieng"):
            return False
        if has(
            n,
            (
                rf"^{SELF} (?:vua |da |moi |cung |tu )*(?:kiem|xac nhan|goi|thay|duoc bao|nhan tin"
                r"|dung ten|go|doc|nho|tu dung|tu tay|bi|ung|chuyen|gui|cap|bat|khong|chua)"
            ),
        ) and not has(
            n,
            r"noi ho|ke lai|chuyen khac|chuyen cua|chi la|cua (?:anh ay|ban ay|co ay)|cua nguoi khac",
        ):
            return False
        if (
            topic == "LOAN"
            and has(n, r"nguoi di vay|hd vay|dung ten|nguoi vay|vay [abc]")
            and not has(
                n,
                r"cua ho|cua no|vu khac|khoan (?:rieng|khac)|ban ay|don rieng|cua (?:chi|anh) ay|ho ke",
            )
        ):
            return False
        if has(
            n,
            (
                r"nguoi mua khac|thanh vien khac|nguoi ngoi canh|khac trong doan|khach dot truoc"
                r"|cung ngo|canh nha (?:noi|ke|khoe)|dua chung xom|ban ke|b tui mua|b cua tui|anh ho ke"
                r"|chu ay ke|chi ho .*ke|chi ho noi|ban hoc .* noi|nhan xet cua|danh gia cua"
                r"|nh[o] ban tui|nho em tui|co ay .{0,12}ke|ban cho tui ke|co trong khu|trong (?:clip"
                r"|video|doan) huong dan|noi .* (?:chi ay|anh ay|co ay) (?:duoc|phai)|huong dan vien ke"
                r"|cau ban ke|ke chuyen cua|tren mang khoe|cung co quan (?:bao|ke|noi)|ke hoi (?:no|chi"
                r"|anh)|kien cua cau ay|trong tai khoan no|may ong thoi"
            ),
        ) and not has(
            n,
            (
                rf"chinh {SELF} (?:da|vua|chua)|khoan {SELF} (?:chuyen|gui)|{SELF} hoi lai"
                rf"|cua {SELF} (?:da|vua|chua)"
            ),
        ):
            return True
        if has(
            n,
            (
                r"^(?:bo|rut|go|xoa) (?:rieng|y|lai|giup|ho|phan|cau|loi)|^o ca|^o cho|^o viec"
                r"|^ho (?:giu|bieu|yeu cau|bao|gui|doi|keu|bat|thong bao)|chua chac|khong chac"
                r"|khong dam chac|chua ro|chua biet|^ben (?:no|do) (?:gui|bao|keu|xin|noi)|^ben tuyen"
                r"|phong van|rieng tai khoan|^ben (?:thu|nhan) coc|^b[i]en lai"
            ),
        ):
            return False
        if has(
            n,
            (
                r"chat gui kem|chat rieng cua|cua ban (?:e|minh|tui|toi)|no noi no|ban hoc ke"
                r"|nguoi cung gop|nguoi tren nhom|trong (?:nhom|lop|binh luan|nhan xet) (?:co |mot "
                r"|nguoi |noi |ke |khoe |chia se |bao )|o (?:lop|nhom) khac|nguoi .{0,15}chia se"
                r"|hom truoc ban|trong phan binh luan|dua .{0,12}xem .{0,24}cua (?:chu|co|anh|chi)"
                r"|khach ke|ke (?:co|chi|anh|bac|ho|no) (?:da|bi|cung|vua|duoc)|doan chat gui"
                r"|anh hoc chung|bac di cung|phan bac ay"
            ),
        ) and not has(
            n,
            (
                rf"rieng {SELF}|(?:khoan|tien) {SELF} (?:chuyen|gui)|tien cua {SELF} (?:ve|toi)"
                rf"|chinh {SELF} (?:chuyen|gui)"
            ),
        ):
            return True
        if has(
            n,
            (
                rf"(?:con|rieng|ve phan|chinh) (?:phan |vu |don |may |khoan )?(?:cua )?{SELF} (?:da|thi"
                r"|vua|moi|chua|co|duoc|lai|xac nhan)"
            ),
        ) and not has(n, rf"(?:anh|chi|cau|chu|me|bo|ba|di|ong) {SELF} (?:noi|ke)"):
            return False
        if has(
            n,
            (
                r"(?:lop khac|nguoi khac|don khac|giai khac|tour khac|viec khac"
                r"|nguoi quen) .{0,70}(?:cua ho|cua nguoi do)|(?:nguoi ban|nguoi quen) cua (?:ban ay"
                r"|anh ay|chi ay)"
            ),
        ):
            return True
        if (
            topic == "SOCIAL"
            and has(
                n,
                rf"(?:tui|toi|em|minh) goi|nho gi {SELF}|nho (?:chinh )?{SELF}|phu nhan (?:loi nho|viec nho)",
            )
            and not has(n, r"viec rieng|viec khac|don rieng|cua ban ay|nguoi quen cua")
        ):
            return False
        if (
            topic == "BANK"
            and has(
                n,
                (
                    rf"(?:tien|khoan|lenh|tien chuyen) (?:mua \w+ )?(?:cua )?{SELF} (?:da |vua )?(?:gui|tra"
                    rf"|chuyen)|tien chuyen cua {SELF}|(?:ben nhan|nguoi nhan|thu ngan|ben ban|nha in"
                    r"|giao dich vien) (?:vua |moi )?(?:noi|nhan|bao|goi|xac nhan)"
                ),
            )
            and not has(
                n, r"vu rieng|khoan khac|cua ban ay|tien rieng|cua no|khoan cua ho"
            )
        ):
            return False
        report = self.mentions("reported", n)
        if (
            has(
                n,
                r"^(?:tui|toi|em|minh|t|e) (?:da |lo |trot |vua |moi )+(?:cho|mo|cap|dong y|tu choi)",
            )
            and "bên nớ" in raw.casefold()
        ):
            return False
        if has(n, r"^co con (?:moi |vua )?(?:nhan|noi|bao)") and topic == "BANK":
            return False
        person = has(
            n,
            (
                rf"^(?:mot |con |ong |ba |thang |dua |ben nha )?(?:{KIN}|chi gai|anh trai|chu ho|anh re"
                r"|ban|chi ho|me|o|nguoi|phu huynh|ban cung|ba con|van dong vien|khach|ban cung phong"
                rf"|nho ban) (?:\w+ ){{0,6}}(?:ke|khoe|noi|bao|than|tam su|cho biet)|^(?:ong anh|chi ban"
                r"|chi ben|chi o|ban cua|con o|ben nha|o hang xom|chi lam chung|me ke|mot nguoi"
                r"|chi duoi|chi cua)"
            ),
        )
        if (
            person
            and (
                has(
                    n,
                    (
                        r"rieng|khac|ho (?:cai|da|thu|vua)|cua (?:no|ho|chi|ong|anh|me|con|co|o|cau|ba|ban|di"
                        r"|gia dinh)|ben (?:no|kia|do)|nguoi quen cua|may (?:chi|ong|o|ho|anh|no)|ho so cua"
                        r"|ben xom|cua nha|cua me|phan ban|khoe|cung (?:nop|dua|tra|dat|bi)|cung ban"
                        r"|doi lai tien chi|ben canh|chi ay|anh ay|tai khoan chi|cung xom|anh ay|tien chi"
                        r"|vua ung|lo dat|lo ung"
                    ),
                )
                or self.mentions("possessive", n)
            )
            and not has(
                n,
                (
                    rf"vu (?:cua )?{SELF}|khoan {SELF} (?:chuyen|gui)|tien (?:cua )?{SELF} (?:chuyen|gui)"
                    rf"|ve (?:khoan|vu|don) cua {SELF}|bao {SELF}|nhan ho {SELF}|cho {SELF} biet|{SELF} da goi"
                ),
            )
        ):
            return True
        if (
            self.mentions("possessive", n)
            and has(
                n,
                r"cua ba|cua ong|cua no|cua anh ay|cua chi ay|cua ban ay|phan ban ay|ben ban ay|ben no|ben ong",
            )
            and not has(n, r"tien chuyen cua toi|tien tui gui|cho ben no|tren may tui")
        ):
            return True
        relative = self.mentions("kin", n) or has(
            n,
            (
                rf"^(?:con |co |chi |mot |dua |thang |ong |ba |cu )?{KIN} (?:cua )?{SELF} (?:cung |thi "
                r"|vua |moi |lai |di |lam |da |bao |ke |noi |tu |khoe |co |nhan |lo |gui |chuyen |chi "
                r"|dang |chua |o |cong |bi |viet |nho |ung )"
            ),
        )
        outsider = self.mentions("possessive", n) or has(
            n,
            (
                r"(?:phan|don|viec|so|may|tien|ca|vay|vu|ho so|phong|giai|cuoc thi|tour|chuyen"
                r"|dat cho) (?:cua |ben )(?:chi|anh|o|cau|co|ba|ong|me|chu|ban|bac|di|no|ho|anh ay"
                r"|chi ay|nguoi do) (?:ay|do|vua|roi|moi|da|duoc|bi|thi|dang|cung|van|khac|tu|cua|tren"
                r"|co|khoan|chua|khong|nhan|gui|duyet|thu|thay|di|nha)|(?:ben|cho|may|nick|don|khoan"
                r"|ho so|chuyen|tour|vu|cuoc thi|giai|phan) (?:rieng|khac) (?:cua|thi|da|lai|cung|ben"
                r"|bi|tai|van|cho|o|bao)"
            ),
        )
        if (
            topic == "LOAN"
            and has(n, r"dung (?:ra )?(?:ten vay|ten)|nguoi vay")
            and not (
                outsider
                or self.mentions("peers", n)
                or has(n, r"khoan (?:khac|rieng)|viec rieng")
            )
        ):
            return False
        if (
            report
            and (relative or self.mentions("peers", n))
            and not has(
                n,
                (
                    rf"cua (?:chinh )?{SELF}|cho (?:chinh )?{SELF} (?:thay|biet)|lenh {SELF} gui"
                    rf"|giu ho {SELF}|{SELF} (?:da|vua) goi"
                ),
            )
        ):
            return True
        if (
            outsider
            and (
                report
                or has(
                    n,
                    (
                        r"tai khoan rieng|viec rieng|may rieng|don rieng|phan cua|cua (?:no|co ay|anh ay|ba ay"
                        r"|chi ay|ban ay)|ben (?:no|anh ay|ban ay)"
                    ),
                )
            )
            and not has(
                n,
                (
                    r"cua (?:toi|tui|minh) (?:roi|do|nha)|cua ho thu|cua ho gui cho|cap quyen (?:cho|tren)"
                    r"|tien (?:vao|vo) tai khoan cua ho"
                ),
            )
        ):
            return True
        if re.search(
            r"^(?:ảnh|bả|ổng|cổ) (?:cũng|thì|vừa|mới|đã|có|bảo|kể|nói)", raw.casefold()
        ):
            return True
        return (
            relative
            and not has(
                n,
                rf"(?:cho|cua) {SELF}|tien {SELF} (?:gui|chuyen)|nguoi nhan|xac nhan co nho",
            )
            and has(
                n,
                r"rieng|viec khac|noi khac|ngan hang khac|tien cua|may cua|biet la|no (?:da|moi|vua)",
            )
        )

    def money(self, n, *, service):
        # Identify transfers from the caller, avoiding "paid back to me" and requests.
        if has(
            n,
            (
                r"luong|ung luong|tra cong cho|cho toi tien|ho tra (?:phi|tien) cho|ho chuyen (?:tien "
                r"|mot phan )?cho|tien anh the|tien com|giu xe|thu hoi quyen|chua doi phi|tien thua"
                r"|tien an|chup hinh|tien xang"
            ),
        ):
            return None
        if service:
            if not self.mentions("fee", n):
                return None
        elif not has(
            n,
            (
                r"ung|coc|dat truoc|giu (?:ca|cho|suat)|tien|bao dam|dam bao|nhan viec|nhan do|phi"
                r"|giu viec|xin viec|nop truoc"
            ),
        ):
            return None
        part = self.mentions("partial", n)
        if has(
            n,
            (
                rf"chua (?:he |co )?{PAY} (?:not|phan (?:sau|con lai)|them|du|tiep)|con phai (?:nop|gui"
                r"|tra) tiep|chua hoan tat|chua xong|chua du|chua het"
            ),
        ):
            return None
        if has(
            n,
            (
                rf"{NEGATIVE} (?:duoc |he |tung |co |thuc su |tu |bi |kip |h[e] |gui di "
                rf"|dong y ){{0,2}}(?:{SELF} )?(?:{PAY}|thanh toan|thu (?:tien|phi)|mat (?:tien|dong nao))"
            ),
        ) or has(
            n,
            (
                r"chua (?:mot|co mot|co) dong|chua toi tay|chua den tay|khong (?:gui |dua "
                r"|nop )?dong nao|van nam trong (?:vi|tui)"
            ),
        ):
            if has(
                n,
                (
                    r"chua dong y|chua ai yeu cau|chua tra loi|chua gui (?:hinh|anh|file|ho so)"
                    r"|chua duoc ho (?:tra|chuyen)|khong phai (?:la )?(?:tien|chuyen|nop|tra|phi)"
                ),
            ):
                return None
            return "FEE_UNPAID" if service else "UNPAID"
        if has(
            n,
            (
                r"(?:doi|keu|bao|nhac|bat|yeu cau|nhan la|thuc|thuc giuc|khuyen|hong|de nghi|chi thi"
                rf"|xac nhan la) (?:{SELF} )?(?:phai |can |nen |da |moi |hay )?{PAY}|phai {PAY}"
                rf"|can {PAY}|doi {FEE}|hoi {SELF} da|chua (?:ung|chi)|loi nhan|thu phi sau|hoan lai"
                r"|bao gia|se (?:thu|tra|nop)|(?:chua|khong) (?:duoc )?(?:tiep nhan|nhan|thu tien|thu phi)"
            ),
        ) and not has(
            n,
            rf"(?:nhung|sau do|roi|cuoi cung|rieng|truoc|nua|coc|voi) {SELF} (?:da|vua|lo|trot) {PAY}",
        ):
            return None
        outgoing = has(
            n,
            (
                rf"{SELF} (?:{AUX} |thi |thuc te |lai |cung |van |tu ){{0,4}}{PAY}|(?:da|lo|vua|trot"
                rf"|moi) (?:co |tu |thuc su )?{PAY}"
            ),
        ) or near(n, PAY, r"roi|xong|that", 7)
        # "Đã thu phí của tôi" is different from "đòi tôi đóng phí".
        paid_service = service and (
            near(
                n,
                rf"(?:da|vua|moi|co) (?:thu|nhan)|(?:thu|nhan) {FEE}|(?:ho|nhom) thu",
                rf"(?:tu |cua |chinh |ben ){{1,2}}{SELF}",
                6,
            )
            or near(n, r"(?:da|vua|moi) (?:thu|nhan)", FEE, 2)
            and near(n, SELF, r"thu|nhan", 4)
        )
        if (
            paid_service or outgoing and service and either(n, PAY, FEE, 7)
        ) and not has(
            n,
            (
                r"chuyen (?:tien )?(?:bi lua|cho (?:ke lua|shop|nguoi ban)|luc dau)|(?:da|vua"
                r"|lo) (?:gui|dua) (?:anh|hinh|file|thong tin|ma)|(?:duoc|ho|ben ho) (?:tra|chuyen"
                rf"|gui) (?:cho )?{SELF}|khoan (?:goc|tien ban dau)|(?:phi|cong) (?:chua|thi chua)"
                r"|phi .* (?:chua|con doi)|chua duoc|da tra loi"
            ),
        ):
            return "FEE_SENT"
        if (
            not service
            and part
            and outgoing
            and not has(
                n,
                (
                    r"nhan lai|ho (?:gui|tra|chuyen)|dang yeu cau|ho doi|doi (?:tui|em|toi|minh)"
                    r"|duoc (?:tra|chuyen|nhan|gui)|(?:cho|bat) (?:nop|ung|tra|gui|chuyen)|gui (?:anh|hinh)"
                    r"|dang cho|van cho"
                ),
            )
        ):
            return "PART_PAID"
        return None

    def device(self, n):
        if not self.mentions("controller", n) and not has(
            n, r"(?:cap|mo|bat|cho|tu choi) (?:ho )?quyen"
        ):
            return None
        if has(
            n,
            (
                r"thu hoi quyen|tat (?:quyen|dieu khien)|tu bam duoc|rut lai quyen|tu vao duoc"
                r"|nhung ho van|ho cu noi|tu mo|tu dieu khien|thu hoi truy cap|tu truy cap"
                r"|xem man hinh thoi|may cua ho|len may ho|dieu khien (?:tivi|xe|may lanh|dieu hoa)"
            ),
        ):
            return None
        if has(
            n,
            (
                rf"chua duoc {SELF} (?:cho|cap|bat|mo|chap nhan)|(?:{DENY}|khong co|chua co) (?:he "
                rf"|chap nhan |dong y |cho phep |chiu |duoc |bam |co ){{0,3}}(?:cho|dong y|chap nhan|cap"
                rf"|bat|mo|de|duyet|trao|cho phep|dieu khien)|tu choi|(?:bi|da) {SELF} tu choi"
                r"|khong dong y|chua dong y|khong chiu cho"
            ),
        ):
            return "ACCESS_DENIED"
        if has(
            n,
            (
                r"hoi (?:toi|tui|em|minh)|muon (?:cho|dieu khien|bat|mo)|xin (?:cap|dieu khien|phep|mo)"
                r"|doi (?:cap|quyen|mo|dieu khien)|bao (?:toi|tui|em|minh)|yeu cau|thu (?:bam|cho)"
                r"|loi moi|hoi quyen"
            ),
        ) and not has(
            n, rf"{SELF} (?:vua |da |lo |trot )+(?:bam|cho|chap nhan|cap|de|mo|bat)"
        ):
            return None
        if has(
            n,
            (
                rf"{SELF} (?:{AUX} |thi |lai ){{0,5}}(?:bam |dong y |chap nhan |bam dong y |bam cho "
                r"|tung )?(?:cho|cap|mo|bat|de|chap nhan|dong y|trao|phe duyet|dong y de)|(?:da|lo|vua"
                rf"|trot) (?:bam |dong y |bam cho |chap nhan ){{0,2}}(?:cho|cap|mo|bat|de|cho phep"
                rf"|chap nhan|phe duyet|dong y)|(?:cho|cap|bat|de) .{{0,40}}(?:dieu khien"
                rf"|tu xa) .{{0,15}}roi"
            ),
        ) and not has(
            n, r"khong cho|chi cho xem|chi (?:mo|cho ho xem)|chua (?:co )?cho"
        ):
            return "ACCESS_GIVEN"
        return None

    def destination(self, n, trip=False):
        cash = has(
            n, r"coc|ung|tien|phi|giu (?:suat|cho|ca)|thu|dat truoc|ung truoc|nop"
        )
        if not cash or has(
            n,
            (
                r"nguoi (?:lien he|goi dien|nhan tin)|doi (?:mau|lich|gio|ca|viec|dia diem lam"
                r"|nguoi tu van|thong tin lien he)|tai khoan nhan luong|noi nhan hang|dia chi giao"
            ),
        ):
            return None
        target = self.mentions("payment_target", n) or has(
            n,
            (
                r"tai khoan|vi nhan|vi thu|nguoi dung ra|thu (?:tien )?(?:ung|coc)|nop (?:ung|coc) ve"
                r"|giu coc|thu tien|thu phi|thu khoan coc|noi gui|nop ve|nop vao|nop tai|noi cu|cho cu"
                r"|nop cho|thu nhu|dung thu|chuyen coc"
            ),
        )
        if not target:
            return None
        stable = self.mentions("stable", n) or has(
            n,
            (
                r"van (?:o |la |tai |dung |thu |thu coc |cho )*(?:cho|nguoi|noi|ben|tai khoan|vi) (?:cu"
                r"|ban dau)|(?:chua|khong) (?:he |co )?(?:thay|doi)|van .{0,32}(?:h[o]i dau|luc dau"
                r"|ban dau|h[o]i ho gui)|giong (?:het |nhu )?(?:hoi|luc|hom|buoi) dau"
                r"|khong co gi (?:thay doi|doi)|van .{0,38}(?:thu|nhan|phi|cho|noi) cu|giu nhu cu"
                r"|dung nhu truoc|van thu .*cung mot cho"
            ),
        )
        changed = has(
            n,
            (
                r"doi|thay|khac|chuyen sang|chuyen qua|chuyen ve|moi thay|doi sang|thay cho|sang nguoi"
                r"|qua nguoi|khong con|khong giong|chuyen toi"
            ),
        ) or near(
            n,
            r"tai khoan|cho thu|nguoi thu|noi thu|dia chi|noi nhan|nguoi nhan",
            "moi",
            3,
        )
        if has(
            n,
            (
                r"chua (?:co |he )?(?:thay|doi)|khong (?:he |co )?(?:thay|doi)|khong chuyen|khong doi"
                r"|giu nguyen|ve (?:dung )?(?:noi|cho|nguoi|tai khoan) cu|van nhu|y nhu|tro lai|quay ve"
                r"|khoi doi"
            ),
        ):
            changed = False
        if changed and not has(
            n,
            (
                r"doi chieu|muon doi|dinh doi|sap doi|se doi|co doi khong|co thay khong|khong thay doi"
                r"|chua thay doi"
            ),
        ):
            return "SWITCHED" if trip else "CHANGED"
        if stable:
            return "UNCHANGED" if trip else "SAME"
        return None

    def investment(self, n):
        fee = None
        if self.mentions("fee", n) or has(
            n,
            r"tien mo (?:lenh|linh)|tien mo khoa|tien go khoa|thu rieng .*tru|tru .*tien rut",
        ):
            deduct = has(
                n,
                (
                    r"khau tru|cat phi|can (?:luon |tru |thang )?(?:phi|vao|trong|thang|tu)|tru (?:di |phi "
                    r"|luon |san |thang |ngay |truc tiep |tai |tu |vo |vao |tren |trong |mat )|(?:phi"
                    r"|thue) .{0,28}(?:tru|cat|can tru)|tru tren|da tru phi"
                ),
            )
            extra = has(
                n,
                (
                    r"rieng|nop them|chuyen them|them rieng|dong them|gui them|nop ngoai|chuyen ngoai"
                    r"|nop truoc|chuyen truoc|gui truoc|ung truoc|chuyen sang|chuyen qua|ra ngoai"
                    r"|mot mon khac|nop roi ra|roi ra|luot khac|ngoai khoan|tu dong phi|dong truoc"
                ),
            )
            if has(
                n,
                (
                    r"khong (?:phai |can |yeu cau |doi )?(?:dong|nop|chuyen|thu|tra|gui) (?:phi )?(?:rieng"
                    r"|them)|thay vi (?:chuyen|nop|dong|gui)"
                ),
            ):
                extra = False
            if has(
                n,
                r"thay vi (?:khau |bi )?(?:tru|can)|khong (?:khau |bi |can )?tru|khong (?:can|tru) vao",
            ):
                deduct = False
            if deduct and not extra and has(n, r"rut|lai|goc|khoan|phi|tien ve"):
                fee = "FEE_DEDUCT"
            elif (
                extra
                and not deduct
                and has(
                    n, rf"{PAY}|doi|bat|yeu cau|thu|bao|keu|bieu|nhac|huong dan|chi phi"
                )
            ):
                fee = "FEE_EXTRA"
        payment = None
        if has(
            n,
            (
                r"tien rut|tien lai|lenh rut|khoan rut|tai khoan|ngan hang|so du|tien ve|tien vo"
                r"|tien vao|tien da|khoan cua|rut tien|rut von|rut loi|hien lai|tren san|so phu|sao ke"
                r"|lai rut"
            ),
        ) and not has(
            n,
            (
                r"so tai khoan de|yeu cau (?:ghi|dien|nhap)|noi la tien|anh chup|nhan tien ho"
                r"|dia chi nhan tien|tai khoan thu phi|tien phi da|khong phai (?:tien|khoan) rut"
            ),
        ):
            missing = near(
                n,
                NEG_MONEY,
                r"ve|co|cong|vo|vao|nhan|thay|noi|noi co|bien dong|bao co|tang",
                4,
            ) or near(
                n,
                CREDIT,
                (
                    r"trong tron|trong khong|im re|im ru|im lim|khong nhuc nhich|dung yen|chua|trong khong"
                    r"|van khong|chang thay"
                ),
                4,
            )
            screen = has(
                n,
                (
                    r"hien|tren app|tren san|man hinh|hien thi|bang lai|bang hien|bao (?:da |thanh cong"
                    r"|xong)|ung dung|thong bao|da chi|bao rut|dot rut|lenh rut|rut tien|rut lai|rut von"
                ),
            )
            real = (
                near(
                    n,
                    CREDIT,
                    (
                        r"(?:ghi|bao|noi) co|da cong|da nhan|tien ve|cong (?:tien|khoan)|da co|co tien"
                        r"|c[o] khoan|thay tien|thay khoan|nhan duoc|thay dung|da vao|tien da|vua cong"
                    ),
                    6,
                )
                or near(
                    n,
                    (
                        r"da ve|vo|vao|da co|duoc ve|thuc ve|ghi co|noi co|cong|vo toi|ve toi|co trong|da toi"
                        r"|nhan duoc|da nhan|tien ve"
                    ),
                    CREDIT,
                    5,
                )
                or near(
                    n,
                    MONEY,
                    r"ve that|vo roi|ve roi|vao roi|da cong|ve thiet|nhan that|da ve|vao that|vo thiet",
                    6,
                )
            )
            if (
                missing
                and (screen or has(n, CREDIT))
                and not has(
                    n, r"chua (?:gui|tra|dong|chuyen|nop) (?:them |tien )?(?:phi|thue)"
                )
            ):
                payment = "DISPLAY"
            elif (
                real
                and not missing
                and not has(
                    n,
                    (
                        r"chi (?:hien|thay|bao)|ho noi|san (?:bao|hien)|se ve|phi .{0,16}(?:tru|dong|chuyen|gui"
                        r"|nop) .{0,12}tai khoan|chua chac|doi tien ve"
                    ),
                )
            ):
                payment = "CREDITED"
            elif (
                screen
                and has(
                    n,
                    r"(?:moi|chi|van) (?:chi |nam |thay |co |bao |hien |o )*(?:tren|hien thi|bao|hien)",
                )
                and not fee
            ):
                payment = "DISPLAY"
        return payment, fee

    def assertions(self, topic, n):
        """Concrete assertions, by slot. Empty results are not negative assertions."""
        left = right = None
        if topic == "JOB":
            left = self.money(n, service=False)
            right = self.destination(n)
        elif topic == "RECOVERY":
            left = self.money(n, service=True)
            right = self.device(n)
        elif topic == "INVEST":
            left, right = self.investment(n)
        elif topic == "BANK":
            if has(
                n,
                (
                    r"(?:lenh|giao dich|chuyen|bi|van|con|dang) .{0,42}(?:treo|cho xu ly|dang cho|cho duyet"
                    r"|doi xu ly|cho ngan hang)|bi treo|van treo|van cho xu ly|lenh (?:con |van )?cho"
                ),
            ) and not has(
                n,
                r"cho tien|cho ben|cho ho|cho tra loi|cho (?:toi|tui|minh|em)|chua duoc tao",
            ):
                left = "PENDING"
            if has(
                n,
                (
                    r"bi tru|da tru|vua tru|tru mat|tru trong|tru khoi|tru tien|tai khoan .{0,23}tru (?:so"
                    r"|khoan|tien)|ghi no"
                ),
            ) and not has(
                n, r"chua (?:bi |co |he )?tru|khong tru|khong bi tru|tru phi"
            ):
                left = "DEBITED"
            if has(
                n,
                (
                    r"bao|noi|goi|nhan|xac nhan|ben kia|nguoi nhan|ben nhan|tra loi|gui den|gui toi"
                    r"|kiem tra|chuyen|hoi lai"
                ),
            ):
                if near(
                    n, NEGATIVE, r"nhan|thay|co|ve|vao|vo|toi|den|thay tien|bao co", 4
                ):
                    right = "NOT_RECEIVED"
                elif has(
                    n,
                    (
                        r"da nhan|nhan duoc|da (?:vao|vo|ve|toi|den)|tien (?:da |vua )?(?:vao|ve|vo|toi|den)"
                        r"|nhan (?:tien|du|khoan)|da co tien|da co khoan|co tien (?:roi|vo|vao)"
                    ),
                ) and not has(
                    n,
                    r"toi da nhan|tai khoan nhan|ben nhan tien|nguoi nhan tien|ngan hang da nhan lenh|nhan tin nhan",
                ):
                    right = "RECEIVED"
        elif topic == "SHOP":
            if has(n, r"tra|hoan|nhan (?:du|lai)|tien ve|bu not|ve du"):
                if has(
                    n,
                    (
                        r"tra du|tra het|hoan (?:lai )?(?:du|het|tat|toan bo)|nhan (?:lai )?(?:du|het|ca khoan)"
                        r"|ve du|du tien|du ca|du roi|hoan not|bu not|ve het"
                    ),
                ) and not has(
                    n,
                    r"chua (?:ve |tra |hoan )?du|khong du|doi du|se (?:hoan|tra)|hua (?:tra|hoan)",
                ):
                    left = "FULL_REFUND"
                elif self.mentions("partial", n) or has(
                    n, r"ve mot|vai phan|ve nua|duoc mot|tra truoc mot it"
                ):
                    left = "PART_REFUND"
            if has(
                n,
                (
                    r"ngoai san|ngoai (?:don|ung dung)|qua kenh rieng|nhan rieng|nhom rieng|qua (?:zalo"
                    r"|tin nhan rieng)|chat rieng"
                ),
            ) and not has(n, r"khong (?:qua |o |con )?(?:ben )?ngoai|bo kenh rieng"):
                right = "OUTSIDE"
            elif has(
                n,
                r"trong (?:muc|don|ho so|san|ung dung)|tren (?:don|san)|tai don|ngay o don|qua san",
            ):
                right = "IN_APP"
        elif topic == "EDU":
            if has(
                n,
                (
                    r"(?:nop|lam|gui|dang ky|nhan|dien) (?:thay|dum|gium|ho cho|ho nguoi|ho ban|ho con"
                    r"|ho em|ho chi)|(?:nop|lam|dang ky|ho so|lop|hoc) .{0,42}(?:gium|dum|thay cho"
                    r"|ho (?:cau|con|nguoi|dua|em|chi|anh|ban|bo|me|cho|chau))"
                ),
            ) and not has(n, r"khong (?:nop|lam) (?:thay|gium|ho)"):
                left = "PROXY"
            elif has(
                n,
                (
                    rf"{SELF} .{{0,28}}dung ten|tu dung ten|dung ten .{{0,30}}(?:chinh )?{SELF}"
                    rf"|nguoi .{{0,24}}hoc .{{0,20}}la (?:chinh )?{SELF}"
                ),
            ):
                left = "SELF"
            if has(n, r"anh|hinh|chup|giay to|can cuoc|ban chup"):
                if has(
                    n,
                    (
                        r"chua (?:he |co )?(?:chuyen|gui|nop)|chi (?:luu|chup|co)|van chua di|chua (?:di"
                        r"|gui) dau|chup .{0,15}(?:cat|luu|de)|van .{0,14}trong may|moi (?:chup|luu)|o may thoi"
                    ),
                ):
                    right = "DOC_LOCAL"
                elif near(n, r"gui|chuyen|nop", r"anh|hinh|ban chup", 4) or near(
                    n, r"hinh|anh", r"da (?:gui|nop|chuyen)|gui .{0,26}roi", 6
                ):
                    right = "DOC_SENT"
        elif topic == "DELIVERY":
            if has(n, r"kien|goi hang|thung hang"):
                if has(
                    n,
                    r"nhieu kien|may kien|hai kien|ba kien|bon kien|hon mot kien|moi kien|chia ra|chia lam|tach lam",
                ):
                    left = "MULTIPLE"
                elif has(
                    n,
                    r"mot kien|kien duy nhat|mot goi hang|kien doc nhat|mot thung hang",
                ):
                    left = "ONE"
            if has(n, r"ma|phieu|so (?:ghi|in)|doi chieu|so sanh"):
                if has(
                    n,
                    (
                        r"khong (?:an |dung |giong |co )?(?:khop|trung|phai|giong|dung)|khac|lech|trat|sai"
                        r"|chang (?:giong|khop|trung)|cha (?:giong|khop|trung)"
                    ),
                ):
                    right = "MISMATCH"
                elif has(n, r"trung|khop|dung voi|giong het|dung ma|y chang"):
                    right = "MATCH"
        elif topic == "SOCIAL":
            if has(n, r"quet|dang nhap|duyet|ma qr|xac nhan phien"):
                if has(n, r"quet") and has(
                    n, r"chi|moi|chua|khong (?:duyet|cho)|thoi|tu choi duyet"
                ):
                    left = "SCANNED"
                elif has(
                    n, r"duyet|chap nhan|chap thuan|cho phep|dong y|xac nhan dang nhap"
                ) and not has(n, r"chua|khong|tu choi|de nghi|yeu cau|nho .* duyet"):
                    left = "APPROVED"
            if has(n, r"nho|phu nhan|xac nhan") and not has(
                n, r"quen mat|khong nho (?:co |da |minh )?(?:bam|quet|duyet|mo)"
            ):
                if has(
                    n,
                    (
                        r"phu nhan|khong (?:he |co |co he )?nho|dau (?:co )?nho|chang (?:he |co )?nho"
                        r"|cha (?:he |co )?nho"
                    ),
                ):
                    right = "DENIED"
                elif has(
                    n,
                    r"co (?:loi |viec can )?nho|thuc su nho|nho .* (?:thiet|that)|xac nhan .{0,24}(?:da |dung )?nho",
                ):
                    right = "AGREED"
        elif topic == "TRAVEL":
            if has(
                n,
                (
                    r"(?:tim|tra|kiem|kiem tra|doi so|do|danh sach|le tan|dat cho|dat phong|thay|xac nhan"
                    r"|co cho|dat leu|phong|bao|ben do)"
                ),
            ) and not has(
                n,
                (
                    r"doi noi nhan|doi dia chi|khong thay doi|doi nguoi|noi nhan tien coc|chua thay doi"
                    r"|thay cho thu|n[oa]i thu coc|doi cho thu"
                ),
            ):
                if has(
                    n,
                    (
                        r"khong (?:he |co |tim |kiem |tim ra )?(?:thay|ra|co|tim ra|ten)|chua (?:tim "
                        r"|kiem )?(?:thay|co|ra)|chang (?:tim |kiem )?thay|khong tim duoc|khong ton tai"
                        r"|khong co ten|khong tim ra"
                    ),
                ):
                    left = "ABSENT"
                elif has(
                    n,
                    (
                        r"tim (?:duoc|thay|ra)|tra (?:ra|thay|duoc)|co (?:cho|phong|ten|luot dat|dat cho)"
                        r"|thay (?:cho|phong|dat|dung|ten|luot|em dat|toi dat)|co trong (?:so|danh sach)"
                    ),
                ):
                    left = "FOUND"
            right = self.destination(n, trip=True)
        elif topic == "LOAN":
            if has(
                n,
                (
                    r"chi (?:moi |nhan )*(?:co |duoc )?(?:tin |thong bao |bao |da )*duyet|moi (?:co "
                    r"|nhan )?(?:tin |thong bao |bao |duoc )*(?:phe )?duyet|chua (?:co tien|thay tien|nhan"
                    r"|ve|giai ngan|duoc giai ngan)|tien chua"
                ),
            ):
                left = "NOTICE"
            elif has(
                n,
                (
                    r"da (?:nhan |duoc |co )?(?:tien|giai ngan)|tien .{0,24}(?:ve|vo|vao|den"
                    r"|toi) .{0,25}(?:tai khoan|ngan hang|that|thiet|roi)|giai ngan .{0,24}(?:that|thuc|roi"
                    r"|tai khoan)|nhan (?:du |duoc )?tien (?:vay|giai ngan)"
                ),
            ):
                left = "DISBURSED"
            if has(n, r"dung ten|nguoi vay|dung vay|ten nguoi vay|dung ra vay"):
                relative = has(
                    n,
                    (
                        rf"{KIN} (?:ruot |trai |gai |ho |hai |ut )?{SELF}|(?:la|do|cho) (?:nguoi nha|nguoi than"
                        rf"|ba|me|ma|bo|ong xa|ba xa|chi|anh|cau|vo|chong) {SELF}|nguoi nha dung"
                    ),
                )
                if relative and not has(n, rf"(?:chinh|la) {SELF} (?:tu )?dung ten"):
                    right = "RELATIVE"
                elif has(n, rf"{SELF}|tu dung ten|chinh chu"):
                    right = "OWN"
        elif topic == "PUBLIC":
            if has(
                n,
                r"quyen|cap|vi tri|ghi am|truy cap|tin nhan|tro nang|thong bao|doc tin",
            ):
                if has(
                    n,
                    (
                        r"chua (?:co |he |chiu )?(?:cap|chap nhan|dong y|cho|mo|bam)|khong (?:cap|chiu|cho"
                        r"|dong y)|tu choi|moi (?:chi )?(?:hoi|xin) quyen"
                    ),
                ):
                    left = "REQUESTED"
                elif has(
                    n,
                    (
                        r"(?:da|lo|vua|trot) (?:dong y |bam |cho phep |mo |cap )*(?:cap|cho|quyen|chap nhan"
                        r"|dong y)|bam cap|cho (?:phep|app|ung dung|no) .{0,18}(?:truy cap|doc|ghi am|quyen)"
                    ),
                ):
                    left = "GRANTED"
            if has(n, r"chua cai|moi tai|chi tai|tai .{0,22}thoi|tep chua|khong cai"):
                right = "DOWNLOADED"
            elif has(
                n,
                r"(?:da|vua|lo|trot|co) cai|cai (?:xong|dat|vao|tren|len|vo)|cai .{0,35}(?:roi|xong)|cai roi",
            ) and not has(n, r"tep cai dat|file cai dat|yeu cau cai"):
                right = "INSTALLED"
        elif topic == "REWARD":
            if has(n, r"thi|tham (?:du|gia)|gui bai|nop bai|du thuong|ghi danh"):
                if near(
                    n,
                    NEGATIVE,
                    r"tham gia|thi|tham du|du thi|gui bai|nop bai|di thi|ghi danh",
                    3,
                ):
                    left = "NO_ENTRY"
                elif has(
                    n,
                    (
                        r"(?:co|da|truc tiep|thuc su) .{0,32}(?:tham du|du thi|ghi danh|di thi|tham gia|gui bai"
                        r"|nop bai|thi|gui anh|nop anh)|tham gia .{0,28}(?:that|roi)|thi roi|gui bai du thi"
                    ),
                ):
                    left = "ENTERED"
            if has(
                n,
                r"mua them|mua .{0,24}moi (?:duoc |co |cho )?(?:phat|lay|nhan|trao|thuong|giai)|bat mua|doi mua",
            ) and not has(n, r"khong (?:bat |phai |can |doi )?mua|thay vi mua|tu mua"):
                right = "BUY_MORE"
            elif has(
                n,
                (
                    r"nop (?:khoan |tien )?phi|tra phi|thu phi|dong phi|dong tien phi|doi phi|chuyen phi"
                    r"|yeu cau phi|phi (?:gui|nhan|van chuyen|trao|chuyen)"
                ),
            ) and not has(
                n, r"khong (?:phai |can |bat |doi )?(?:nop|thu|dong|tra)|thay vi .*phi"
            ):
                right = "PAY_FEE"
        return {k: v for k, v in enumerate((left, right)) if v}


FIELD_HINTS = {
    "INVEST": (
        (
            r"tien ve|tien vo|tien vao|rut duoc|tien rut|khoan rut|phan rut|lenh rut|ve hay chua"
            r"|ngan hang|so phu|so du|sao ke|nhan tien|thuc nhan|man hinh|so tien|hien tren|tien da"
            r"|tien chua|bao ve|viec rut|tien that"
        ),
        (
            r"phi|thue|tru|thu rieng|khau tru|nop them|thu them|chuyen them|chuyen ngoai|dong them"
            r"|yeu cau nop|cach thu|nop rieng"
        ),
    ),
    "RECOVERY": (
        (
            r"phi|tien cong|khoan nop|tien da tra|dong tien|chuyen tien|tien ho tro|tra cong|da nop"
            r"|tra tien|nop tien|tien dich vu|tien da chuyen|tra hay chua"
        ),
        r"may|dieu khien|thiet bi|quyen|truy cap|tu xa|dien thoai|bam ho|cho vao",
    ),
    "JOB": (
        (
            r"tien ung|viec ung|phan ung|ung hay|khoan ung|da ung|chua ung|chuyen tien|da chuyen"
            r"|nop hay|da nop|nop tien|ung truoc|nop truoc|da gui|dat truoc|da dua|ung mot|ung it"
            r"|ung tien|da coc|nop coc|chua nop|chua dua|chua chuyen|chua gui|tien da|tien coc"
            r"|tien da ung|so tien|tui ung|em ung|minh ung|toi ung"
        ),
        (
            r"noi nhan|cho nhan|nguoi nhan|nguoi thu|dia chi|dich nhan|tai khoan|noi thu|cho thu"
            r"|ben thu|ben nhan|noi nop|dung thu|ai thu|thu coc|doi cho|doi noi|thay nguoi"
            r"|giu nguyen noi|noi gui|doi vi|vi nhan|chu vi|ten thu huong"
        ),
    ),
    "BANK": (
        r"lenh|tru tien|bi tru|treo|ghi no|cho xu ly|tai khoan gui",
        (
            r"ben nhan|nguoi nhan|nhan hay|nhan chua|nhan duoc|bao nhan|bao co|ho nhan|thay tien"
            r"|da nhan|co nhan|ben kia|co tien|tien den|tien toi|nhan tien"
        ),
    ),
    "DELIVERY": (
        r"kien|so luong|bao nhieu goi|so goi|nhieu hay it|may goi",
        r"ma|trung|khop|lech|van don|day so",
    ),
    "PUBLIC": (
        r"quyen|cho phep|da cap|truy cap|ghi am|chap nhan|phan cap",
        r"tai|cai|tep|file|goi cai|ung dung da",
    ),
    "SHOP": (
        r"du tien|tra du|tra mot|hoan|tien|nhan du|tra bao nhieu|mot phan",
        (
            r"kenh|trao doi|tren san|ngoai san|trong don|o dau|tin nhan|nhan rieng|chat"
            r"|noi noi chuyen|nhom rieng|noi giai quyet"
        ),
    ),
    "SOCIAL": (
        r"quet|ma qr|duyet|phien|dang nhap|cho phep|bam",
        r"co nho|loi nho|nho hay|phu nhan|khong nho|tra loi|xay ra loi nho|nhan la co|xac nhan nho",
    ),
    "EDU": (
        r"dung ten|di hoc|hoc vien|nguoi hoc|ai hoc|nop ho|nop thay|nop gium|lam giup|lam ho|tu hoc",
        r"anh|hinh|giay to|chup|gui hay|gui di|da gui|gui chua|da nop anh|luu may|trong may",
    ),
    "LOAN": (
        r"duyet|giai ngan|tien ve|nhan tien|tien vay|tin bao|tien vao|tien da|tien chua",
        r"ai vay|dung ten|nguoi vay|ten nguoi|vay ho|ten vay|nguoi than vay|ai la nguoi",
    ),
    "REWARD": (
        r"du thi|di thi|tham gia|tham du|gui bai|co thi|thi hay|chua thi|khong thi|nop bai",
        r"dieu kien|yeu cau|mua|nop|phi|cach nhan|dong them",
    ),
    "TRAVEL": (
        (
            r"dat cho|dat phong|tim duoc|co cho|co ten|tra thay|tim thay|co dat|giu phong"
            r"|xac nhan cho|le tan|co phong|ben luu tru|kiem ra|kiem duoc"
        ),
        r"coc|noi thu|tai khoan|noi nhan|nguoi thu|nguoi nhan|noi gui|vi nhan|dia chi|so nhan",
    ),
}
REMOVE = (
    r"(?:bo|xoa|go|rut)(?: (?:di|lai|giup|dum|gium|ho|dung|rieng|cho|cau|em|tui|toi|minh"
    r"|voi|het|tu|truoc|chi)){0,5} (?:y|cau|noi dung|viec|phan|cho|loi|thong tin|chi tiet"
    r"|chuyen|vu|khoan|khuc|doan|du kien|diem|muc|noi|tinh trang|so)"
)
KEEP = (
    r"(?:giu|van giu|cu giu|chi giu|chi tinh|cu tinh|chi de|con tinh|de lai|giu lai"
    r"|van tinh|giu nguyen|chi nho|chi nhac|chi con|van de|chi xet|giu dum|van de lai"
    r"|van giu nguyen)"
)
SKIP_REMOVAL = (
    r"(?:khong|khoan|chua|dung|chang|khong he|khoan hay) (?:muon |dinh |nen |can |giup "
    r"|bao )?(?:rut|go|xoa|bo)|khoan da|khong phai rut|thu hoi quyen|rut (?:lai )?quyen"
    r"|theo yeu cau|ca hai|dong thoi|ca doi|lan y|bo qua|rut lai tien|rut tien"
    r"|khong duoc bo|xoa het|go het|bo het|ca phan|va sua|dinh chinh|thay bang|co nen"
    r"|hay khong vay|anh tu van|nguoi tu van|ho yeu cau|ho bao|thay vi"
)


def field(topic, n):
    first, second = FIELD_HINTS[topic]
    indices = {s for s, hint in enumerate((first, second)) if has(n, hint)}
    if (
        topic == "JOB"
        and 1 in indices
        and has(
            n, r"(?:thu|nhan|nop|gui|thu tien|nhan tien) (?:ung|coc|tien coc|tien ung)"
        )
        and not has(n, r"da|chua|mot phan|va")
    ):
        return {1}
    if (
        topic == "INVEST"
        and 1 in indices
        and has(n, r"phi (?:rut|tren|trong|tu)|khau tru trong|tru trong")
        and not has(n, r"ngan hang|va")
    ):
        return {1}
    return indices


def withdrawal(topic, n, state, lexicon):
    """A named drop plus a consistent kept field. Never infer a positive from a drop."""
    trigger = rx(REMOVE).search(n)
    if (
        not trigger
        and has(
            n,
            (
                r"^(?:phan|chi tiet|vu|chuyen|cau|thong tin) .{1,50}(?:cho |xin )?(?:tui |em |toi "
                r"|minh )?(?:rut lai|bo|go|xoa) (?:chi tinh|giu|van giu)"
            ),
        )
        and not has(n, r"khong bo|chua muon|dung|khoan|ca hai|khong rut")
    ):
        reverse = rx(r"(?:rut lai|bo|go|xoa)").search(n)
        if reverse:
            n = "rut lai y " + n[: reverse.start()] + n[reverse.end() :]
            trigger = rx(REMOVE).search(n)
    if not trigger or len(state) != 2 or has(n, SKIP_REMOVAL):
        return None
    keep = rx(KEEP).search(n)
    if not keep:
        return None
    if keep.start() < trigger.start():
        saved = n[keep.end() : trigger.start()].strip()
        deleted = n[trigger.end() :].strip()
    else:
        saved = n[keep.end() :].strip()
        deleted = n[trigger.end() : keep.start()].strip()
    if not saved and deleted and has(deleted, r"phan|con y|con viec|con chuyen"):
        chunks = rx(r"(?:phan|con y|con viec|con chuyen)").split(deleted, maxsplit=1)
        if len(chunks) == 2 and all(chunks):
            deleted, saved = map(str.strip, chunks)
    if not saved and deleted and has(deleted, r"con (?:y|phan|chuyen|viec|cau)"):
        deleted, saved = rx(r"con (?:y|phan|chuyen|viec|cau)").split(
            deleted, maxsplit=1
        )
    if (
        not saved
        or not deleted
        or has(deleted, r"va|tat ca|toan bo|lan ca|them y|ca y")
    ):
        return None
    removed = field(topic, deleted)
    retained = field(topic, saved)
    if len(removed) > 1 or len(retained) > 1 or removed & retained:
        return None
    if not removed and not retained:
        return None
    if not removed and (
        len(deleted.split()) < 2
        or has(
            deleted,
            (
                r"khong ro|khac|linh tinh|vua roi|hom qua|cau sau|luc nay|dau tien|truoc do|chuyen kia"
                r"|dau do|hom truoc"
            ),
        )
    ):
        return None
    target = next(iter(removed)) if removed else 1 - next(iter(retained))
    if retained and target in retained:
        return None
    for section in (deleted, saved):
        if has(
            section,
            r"hay chua|hay khong|hoac|hay van|hay da|hay la|co hay|hay chi|co khong|chua hay",
        ):
            continue
        for slot, code in lexicon.assertions(topic, section).items():
            if code != state[slot]:
                return None
    return target


def recap(raw, n):
    """An instruction to restate or advise must not fabricate a new event."""
    if has(
        n,
        (
            r"gia su|neu|hoi ho|bo qua|dang suy nghi|khong chac|khong ro|khong biet|chua biet"
            r"|khong nho|co le|co nen (?:nop|chuyen|dong)|hay chua|rut lai y|xin rut|xin bo"
            r"|muon xoa|xoa y|bo y|hay chi|da nhan chua|da ve chua|dung xoa|chua ro|dung rut|chi la"
            r"|toi khong"
        ),
    ):
        return False
    advice = has(
        n,
        (
            r"can lam ro|con dung|y nao dung|can kiem lai|coi chung|chuyen chi|nen check|lam gi"
            r"|lam chi|man chi|man rang|lam rang|tinh sao|tinh rang|tinh gi|phai sao|ra sao|the nao"
            r"|ra rang|sao day|sao cho|sao nua|lam sao|nen (?:lam|kiem|coi|the|tiep|xu|uu tien|hoi"
            r"|tinh|bat dau)|buoc (?:gi|ke|nao|tiep|dau|toi|xu ly)|can (?:kiem|lam|hoi|de phong|luu"
            r"|doi chieu|coi|xa[c] minh|chu y|gi)|cho (?:toi|em|tui|minh) (?:loi khuyen|huong"
            r"|goi y)|huong (?:xu ly|giai quyet)|uu tien (?:viec|gi)|huong dan|tu van|goi y|toi dau"
            r"|chuyen gi|lo chi|can them|co can|xu ly sao|xu sao|tinh huong .{0,32}gio|co gi can"
        ),
    )
    summary = has(
        n,
        (
            r"^(?:(?:bay gio|luc nay|roi|vay|the|rua|chu|gio|vay thi|the thi|con|nhu vay|cho|thi"
            r"|giup|dum|xin|nho|h|muon|can|em|tui|minh|toi|ban|bac|mi|anh|chi|hay|mong|vui long"
            r"|thoi|gium|lai|voi|lam on) )*(?:nhac|chot|tom|ke lai|xem (?:rieng|riegn)|coi rieng"
            r"|ghi lai|nhan lai dung y|gom|chi giup|chi dum|chi tui|chi em|chi minh|chi t|noi lai"
            r"|noi gon|noi dung|noi ro|xem lai|nhin lai|huong dan|cho biet|tu van|liet ke|de xuat"
            r"|nhin dum|bao lai|tong hop|goi y|nhin giup)|nhac (?:dung|lai|dum|giup|ho|cho|rieng"
            r"|gon|phan)|tom tat|tom gon|cho loi khuyen|cho minh biet|dung (?:vu|chuyen|viec|phan|y"
            r"|don|job|khoan|tinh trang|tinh hinh) .{0,22}vua (?:noi|hoi|nhac|ke)|chi huong"
            r"|cho tui nghe|goi lai y|huong xu ly|theo (?:y|thong tin) (?:cuoi|chot|con|moi)|can luu y"
        ),
    )
    if has(
        n,
        (
            r"nhan vien gui|nhac lai la|da duoc .*cho thao tac|chi (?:dang )?ke lai|bao toi|ho hen"
            r"|em dang xem|toi chi ke|tui chi ke|ke chuyen|chua chac|nguoi khac noi|chuyen (?:cua"
            r"|ve) ho|khoe|mau|thuc hanh|tai lieu|can lam ro la|xac nhan la|da (?:duoc )?hoan"
        ),
    ):
        return False
    if has(
        n,
        (
            r"^(?:ho|truong|nhan vien|cong ty|b[u]a ni truong|thu kho|ben (?:giao|ban|mua|ho tro"
            r"|tu van)) .{0,30}(?:nho|bao|nhan|yeu cau|nhac|huong dan)|ben tu van .{0,22}(?:giuc"
            r"|keu|bao)|trong (?:video|clip|bai|doan)"
        ),
    ):
        return False
    if not (advice or summary):
        return False
    # In "tôi vừa chuyển, cần làm gì?", the first clause still changes the state.
    if has(
        n,
        (
            rf"(?:da|lo|vua|moi|chua|trot) (?:he |co |bi |duoc |tu |cho |chi )?(?:{PAY}|cho phep|cap"
            r"|bat|mo|bam|chap nhan|dong y|doi|chuyen|nhan|gui|co tien|tru|ve|thay tien|vo|cai|quet"
            r"|dang nhap|giai ngan|gui anh|thay doi|duyet)|doi (?:phi|nguoi|noi|cho)|ho (?:doi|bat"
            r"|yeu cau|bao|keu|noi)|bi (?:tru|doi|bat)|toi (?:chuyen|tra|gui|dong|nop|mo|ung)"
            r"|xin sua|sua (?:lai|cho|giup|thanh)|dinh chinh (?:la|lai)|tien (?:ve|vao|vo) roi"
            r"|vua (?:mo|gui|cho|ung|nop)|nham roi|doi sang|phi (?:khau |bi )?tru|toi (?:rut|bo"
            r"|xoa) (?:y|cau|loi)"
        ),
    ):
        return False
    return not (
        has(n, r"^nhac lai (?:viec|vu|khoan|chuyen|goi|don|ben) [abc]")
        and ("," in raw or has(n, r"van|doi|truoc|roi|mat"))
    )


def nonfactual(n, topic):
    """Veto untrusted advice or narration even if a tentative pass matched a fact."""
    own = has(
        n,
        (
            r"(?:nhung|tuy nhien|thuc te|con|rieng|chinh|song|thuc ra|sau do) (?:phan |viec "
            rf"|khoan )?(?:cua )?{SELF} (?:da|chua|vua|lo|trot|moi|bam|khong|tu choi)"
        ),
    )
    if own or (
        has(n, r"bao gia|nghe bao")
        and has(n, r"chua (?:dua|tra|nop|gui|chuyen|dong)|khong tra")
    ):
        return None
    if has(
        n,
        (
            rf"(?:ho|ben .{{0,20}}|doi tuong|nguoi .{{0,18}}|nhan vien) (?:muon|yeu cau|de nghi|bat"
            rf"|keu|nhac|nhan|bao|khuyen|chi|huong dan|xui) {SELF} (?:phai |nen |hay |cu "
            r"|thu )?(?:noi|sua|ghi|nhan la|khai|xac nhan|viet|tra loi|go|nhan tin|dien la)|(?:nghe"
            r"|thay) (?:ho|ben kia|nguoi ta) (?:ke|noi|bao|khoe)|(?:noi|bao|ke|nhan) (?:rang "
            rf"|la ){SELF} (?:vua|da|moi|chua)|(?:anh|vi du|video|clip|hinh) minh hoa|(?:tin|hoa don"
            r"|cau|noi dung|cach tra loi) mau|anh chup (?:ghi|cho thay)|chup man hinh (?:ghi"
            rf"|cho thay)|(?:dung|khoan|chua) (?:ghi|ket luan|bao rang|xem nhu|noi la|xac nhan) {SELF}"
        ),
    ):
        return "reported_instruction"
    if topic == "JOB" and has(
        n,
        (
            r"khong phai (?:la )?(?:tien )?(?:coc|phi nhan viec|ung cho viec)|phi di lai"
            r"|tra tien xe|nop tien xang|tra tien com|tra tien phong|nop (?:tien )?hoc phi"
        ),
    ):
        return "other_payment"
    if has(
        n,
        (
            r"(?:du dinh|tinh|dinh|tinh la|muon|se|co the se|dang dinh|dang tinh|du kien|chuan bi"
            r"|sap) (?:den |ngay |hom |sau |nay |mai |kia |mot |chut |toi |chieu |sang |nua |luc "
            rf"|mat |thi |bam |dong y |cho |chon |cho phep |kiem tra |di |tiep tuc ){{0,4}}(?:{PAY}"
            r"|thay doi|doi (?:noi|cho|tai khoan|nguoi)|thay (?:noi|cho|tai khoan|nguoi)|cap quyen"
            r"|dieu khien|mo quyen|cho dieu khien|bam dong y)|(?:chua|khong) (?:he |co )?(?:noi|bao"
            rf"|khang dinh|xac nhan|biet chac) (?:la |rang |chinh )?(?:{SELF} |da )|co nen (?:gui"
            r"|chuyen|mo|cap|cho|ung|nop)|du dinh mai|chua bam dau|chi moi tinh|chua quyet dinh"
            r"|con luong lu"
        ),
    ):
        # A reported requirement for a separate fee is itself a fact,
        # but an intention to pay or grant access cannot be treated as completed.
        if (
            topic == "INVEST"
            and has(n, r"(?:ho|ben .{0,12}) (?:bao|bat|doi|yeu cau|bieu|muon)")
            and not has(n, r"chua (?:khang dinh|xac nhan|noi)")
        ):
            return None
        if not has(
            n,
            (
                rf"{SELF} (?:lo |da |trot |vua )+(?:{PAY}|cho|cap|bat|mo|chap nhan)|(?:da|chua) (?:dong"
                r"|chuyen|gui|tra) (?:tien |phi )?(?:dot dau|phan dau|mot phan|mot it|nua)"
            ),
        ):
            return "future_or_question"
    return None


def own_clause(raw):
    """Narrow a contrast to the caller, never concatenate data across owners.

    Both sides must explicitly identify different owners with a concrete user predicate.
    If there is any control instruction or scoped uncertainty, leave the complete
    message to the normal interpretation. No new text is synthesized.
    """
    if not isinstance(raw, str) or len(raw) > 500:
        return None
    n = normalized(raw)
    if (
        named_events(raw)
        or has(n, REMOVE)
        or has(n, IGNORE)
        or has(
            n,
            (
                r"duoc khong|chua chac|chua biet|chua kiem|chua ro|khong ro|khong chac|khong nho"
                r"|khong biet|sua lai|go nham|noi nham|vi du|chua xac nhan|doi y|co the|chua dong y"
                r"|dung ghi|bo qua|rut lai loi|chi ke lai"
            ),
        )
        or any(c in raw for c in '?“”"«»\n<>')
    ):
        return None
    sections = re.split(
        r"[,;，]\s*(?=(?:riêng|rieng|còn|con|trong khi|nhưng|nhung)\s)",
        raw,
        flags=re.IGNORECASE,
    )
    if len(sections) != 2:
        return None

    def owner(section):
        clause = normalized(section)
        clause = rx(r"^(?:rieng|con|trong khi|nhung)").sub("", clause).strip()
        agent = has(
            clause,
            (
                rf"^(?:{KIN} (?:{SELF}|cung|cua|ben|trong|ho|toi|gai|trai|ay|cung phong|dong nghiep|lam"
                r"|di|ke|khac|hoc|khac|hang xom)|anh ay|chi ay|ban ay|bac ay|cau ay|co ay|ong ay"
                r"|nguoi khac|mot nguoi|nguoi cung|ban toi|dong nghiep|nguoi quen|mot (?:ban|anh|chi|co"
                r"|chu))|(?:may|phi|viec|khoan|phan|tien|don) (?:cua |ben )(?:chi|anh|di|chu|ong|ba|ban"
                rf"|co|em gai|nguoi khac) (?:ay|do|{SELF})"
            ),
        )
        first = has(
            clause,
            (
                rf"^(?:{SELF}|(?:phi|may|tien|khoan|phan|viec|don|khoan rut|tien rut|tai khoan"
                rf"|dien thoai|tien coc|quyen|hop dong|ca lam|phi ho tro) (?:cua )?{SELF})\b"
            ),
        )
        if agent and (not first or has(clause, rf"^em (?:gai|trai|ho|ruot) {SELF}")):
            return "OUTSIDE"
        if (
            first
            and not agent
            and not has(
                clause,
                (
                    rf"^{SELF} (?:nghe|hoi ho|ke lai|noi gium|noi ho|noi la)|{SELF} (?:trai|gai|ho"
                    r"|ruot) (?:toi|minh|tui)|cua (?:anh|chi|ong|co|ban) ay"
                ),
            )
        ):
            return "SELF"
        return None

    owners = list(map(owner, sections))
    if set(owners) != {"OUTSIDE", "SELF"}:
        return None
    mine = sections[owners.index("SELF")].strip()
    if not has(
        normalized(mine),
        r"da|chua|doi|yeu cau|tu choi|van|khau tru|dong y|khong|vua|lo|moi|bi|thay|nhan",
    ):
        return None
    return mine
