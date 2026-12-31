"""Inspect a proposed update from visible Vietnamese text before committing it.

This module has no access to the evaluation data, identifiers, answers or files.
All state belongs to the caller. A hold is scoped to an event and only an
explicit resolution of the disputed field can release it.
"""

import re
from dataclasses import dataclass
from functools import lru_cache

PERSON = r"(?:toi|tui|minh|em|t|e|tau|chau|to|con|nha toi|bon em)"
MONEY = r"(?:nop|dong|tra|dua|chuyen(?: khoan)?|gui|ung|dat)"
NEG = r"(?:chua|khong|chang|chua he|chua co|khong he|chua tung|khong co|chua kip)"
POS = r"(?:da|vua|lo|moi|trot|da lo|moi vua|moi chi|da trot|co)"
KIN = r"(?:anh|bo|ba|chi|di|o|cau|co|chu|ban|em|me|ma|bac|ong|thim|vo|chong|cha)"
FOCUS = frozenset(("JOB", "RECOVERY", "INVEST"))
NO_OVERRIDE = frozenset(
    {
        "blocked",
        "quote",
        "too_many_clauses",
        "capacity",
        "check_exposure",
        "revoked",
        "preserve",
        "patch_rejected",
        "multiple_events",
        "confirm_switch",
        "outside_scope",
        "exposure",
    }
)
REASONS = frozenset({"withdraw", "write", "hold", "recall", "other"})


@dataclass(frozen=True)
class Decision:
    operation: str
    why: str
    value: str | int | None = None

    def __post_init__(self):
        if self.operation not in REASONS:
            raise ValueError("unknown review operation")
        if self.operation == "write" and (
            not isinstance(self.value, str) or not self.value
        ):
            raise ValueError("missing field value")
        if self.operation in {"hold", "withdraw"}:
            if self.value is None and self.operation == "hold":
                return
            if type(self.value) is not int or self.value not in (0, 1):
                raise ValueError("ambiguous target")
        elif self.operation != "write" and self.value is not None:
            raise ValueError("unexpected value")


@lru_cache(maxsize=384)
def rx(expr):
    return re.compile(r"\b(?:" + expr + r")\b")


def has(text, expr):
    return bool(rx(expr).search(text))


class Vocabulary:
    """Role-specific literal cues. Compile once, never compile user-supplied regexes."""

    def __init__(self, data, normalize):
        if data["edition"] != "VN-SCOPE-7.1" or data["policy"] != "DRAFT_LOCAL":
            raise ValueError("wrong edition")
        self.roles = {}
        for name, values in data["roles"].items():
            entries = [normalize(t) for t in values]
            if not all(entries) or len(set(entries)) != len(values) or not entries:
                raise ValueError("invalid role vocabulary")
            pattern = "|".join(
                re.escape(t) for t in sorted(entries, key=len, reverse=True)
            )
            self.roles[name] = rx(pattern)
        if self.roles.keys() != {
            "replace",
            "new_value",
            "remove",
            "keep",
            "cancel",
            "reported",
            "outsider",
            "stay",
            "job",
            "recovery",
            "recipient",
            "unchanged",
            "changed",
            "part",
            "support_cost",
            "access",
            "deduct",
            "extra",
        }:
            raise ValueError("incomplete vocabulary")

    def find(self, name, text):
        return self.roles[name].search(text)

    def mentions(self, name, text):
        return bool(self.find(name, text))

    def external(self, n):
        # "Chuyển cho người khác" names a destination, not a narrator.
        n = n.replace("dia chi", "vi tri")
        stripped = rx(r"(?:cho|sang|qua|thanh|ve|la) (?:mot )?nguoi khac").sub(
            "dich den", n
        )
        return self.mentions("outsider", stripped) or has(
            stripped,
            rf"{KIN} (?:gai |trai |ho |ruot |cua )?(?:toi|tui|minh|em|chau|tau|t|to|ay|do|kia"
            r"|no)(?! (?:noi nham|noi sai))"
            r"|cua (?:anh|chi|ho|no|ong|ba) (?:ay|kia|do)|^nguoi (?:cung|quen)|^ban (?:cung"
            r"|hang|than)|^chi (?:hang|ben|ban)",
        )

    def speaker_clause(self, text, norm):
        parts = re.split(
            r"[,，;]\s*(?=(?:còn|con|riêng|rieng|nhưng|nhung|trong khi|cơ mà|co ma|anh kia"
            r"|anh ấy|chi kia|chị kia|chị ấy|bạn ấy|nguoi khac|người khác)\s)",
            text,
            flags=re.IGNORECASE,
        )
        if len(parts) != 2:
            return None
        clauses = [norm(t) for t in parts]
        ext = [
            self.external(t)
            or has(
                t,
                r"^(?:anh|chi|ong|ba|anh ay|chi ay|co ay|cau ay) (?:khong|chua|da|moi|vua)",
            )
            for t in clauses
        ]
        if sum(ext) != 1:
            return None
        own = clauses[ext.index(False)]
        if has(
            own, rf"(?:cua |^|rieng |con |nhung |may |tien |phan ){PERSON}"
        ) and not has(own, rf"{PERSON} (?:hoi|nghe|thay ho|noi ho|nghi|ke|muon)"):
            return own
        return None

    def domain(self, n, topic):
        stay = self.mentions("stay", n)
        job = self.mentions("job", n)
        if stay and not job and has(n, r"coc|dat phong|giu phong|co so luu tru"):
            return "TRAVEL"
        if self.mentions("recovery", n) and has(
            n, r"phi|cong|bi lua|lay lai|doi ho|dieu khien|thanh toan"
        ):
            return "RECOVERY"
        if (
            job
            and not stay
            and has(n, r"coc|nhan ca|tien ung|tien the chan|nop truoc|ung truoc")
        ):
            return "JOB"
        return topic

    def field(self, topic, n):
        if topic == "RECOVERY":
            x = self.mentions("support_cost", n) or has(
                n, r"tien tra|tien nop|tien cho dich vu|da gui tien|chua tra tien"
            )
            y = self.mentions("access", n) or has(
                n, r"quyen|cho phep|tu choi|thiet bi|may tinh|dien thoai|tren may"
            )
        elif topic == "JOB":
            y = self.mentions("recipient", n) or has(
                n,
                r"doi nguoi|thay nguoi|nguoi dung ra nhan|dia chi|dau moi|noi thu|dich chuyen",
            )
            x = has(
                n,
                rf"(?:{POS}|{NEG}|so tien|muc|chuyen|viec|phan|khoan|tien) {MONEY}|bao nhieu"
                r"|tien da|muc ung|da coc",
            )
            if not y:
                x = x or has(
                    n, r"coc|ung|nop|dong|thanh toan|tra truoc|chuyen tien|dat truoc"
                )
        elif topic == "INVEST":
            y = has(
                n,
                r"phi|khau tru|tinh phi|dong rieng|thu rieng|chuyen rieng|nop them|cach thu",
            )
            x = has(
                n,
                r"tien ve|nhan tien|bao co|so du|thuc nhan|da nhan|tien vao|ngan hang"
                r"|giao dich vao|lich su|bao nhan",
            )
            if not y:
                x = x or has(
                    n,
                    r"rut tien|lenh rut|tien rut|san|ung dung|man hinh|app|hien thi|khoan rut",
                )
        else:
            return None
        return int(y) if x != y else None

    def payment(self, topic, n):
        """Detect a paid fragment without treating an unpaid remainder as zero."""
        if has(
            n,
            r"luong|tien xe|tien an|phi xe|da dong du|tra het|nop du|nop het|nop toan bo"
            r"|da tra du|tra lai tien|hoan lai|hoan tien|khong phai|nop them nua|duoc tra luong"
            r"|tien luong|gui anh|phi dich vu khac",
        ):
            return None
        if topic == "JOB":
            front = re.split(
                r"\b(?:con lai|phan con lai|so con lai|phan du|con phan sau)\b", n
            )[0]
            pending = has(
                front,
                rf"{NEG} (?:phai )?{MONEY}|{NEG} (?:bi )?thu|khong ung|chua thanh toan",
            )
            if (
                pending
                and not has(
                    front,
                    r"chua .* (?:not|them|du|het|lan hai|dot hai|tiep)|chua (?:co )?tien de"
                    r"|chua nop dc|chua (?:ung|nop|chuyen|gui) duoc (?:mot phan|mot nua)",
                )
                and has(
                    front,
                    r"coc|tien ung|nhan viec|nhan ca|the chan|khoan nao|dong nao|ung truoc|khoan ung",
                )
            ):
                return "UNPAID"
            if (
                not pending
                and (
                    self.mentions("part", front)
                    or has(
                        front,
                        r"nua tien|tam ung mot|da nop it|nop truoc chut|moi nop duoc",
                    )
                )
                and has(
                    front,
                    rf"{PERSON} (?:{POS} |chi ){{0,2}}{MONEY}|{POS} {MONEY}|da thu cua {PERSON}"
                    rf"|{POS} (?:dua|nop|dong) truoc",
                )
            ):
                return "PART_PAID"
        if topic == "RECOVERY" and self.mentions("support_cost", n):
            if has(
                n,
                rf"{NEG} duoc (?:chinh )?{PERSON} (?:chi |thanh toan|tra|chuyen|gui|dua)"
                rf"|{NEG} (?:thu|nhan) (?:duoc )?(?:tien |dong )?(?:phi|cong|thu lao)"
                rf"|{PERSON} {NEG} (?:{MONEY}|thanh toan)",
            ):
                return "FEE_UNPAID"
            if has(
                n,
                r"khong|chua|ngay mai|da bi mat|chuyen nham|phi cu|lan dau mat|khoan mat",
            ) and not has(n, r"phi (?:moi|dich vu|doi ho)"):
                return None
            if has(
                n,
                rf"(?:duoc |chinh ){PERSON} (?:thanh toan|chi tra|tra|chuyen|nop)"
                rf"|{PERSON} (?:thi )?{POS} (?:thanh toan|{MONEY})|{POS} (?:nop|tra|chuyen"
                rf"|gui) (?:rieng )?(?:tien |khoan )?(?:cong|phi)|{PERSON} (?:da )?tra cong",
            ) and not has(n, r"duoc (?:tra|nhan)|chua|khong"):
                return "FEE_SENT"
        return None

    def destination(self, n):
        if not self.mentions("recipient", n) or has(
            n,
            r"nguoi (?:nhan )?luong|nguoi nhan tin|nhan viec thay|nguoi nhan viec"
            r"|nguoi nhan luong|nguoi nhan hang|ten nguoi nhan hang|nhan viec|doi cho lam"
            r"|nhan lich|doi ca|dia chi lam",
        ):
            return None
        if has(
            n,
            r"khong (?:he |co )?(?:thay doi|doi|thay)|chua (?:thay doi|doi)|giu nguyen"
            r"|van (?:nhu|y|la|the)|quay ve|quay lai|y nhu|giu y",
        ):
            return "SAME"
        stable = self.mentions("unchanged", n)
        switch = self.mentions("changed", n) or has(
            n,
            r"(?:doi|thay) (?:ca )?(?:dau moi|ben nhan|so tai khoan)|sang (?:so|nguoi|cho|noi"
            r"|ben|tai khoan|ten) (?:moi|khac)|(?:thu|nhan) (?:tien )?coc (?:vua |da )?doi",
        )
        if switch and not stable:
            return "CHANGED"
        if stable and not switch:
            return "SAME"
        return None

    def access(self, n):
        if not self.mentions("access", n) or has(
            n,
            r"may lanh|tivi|may dieu hoa|do choi|tu bam|tu thao tac|da tat|da dong quyen"
            r"|thu hoi quyen|tat quyen|quyen da cap|chi xem|xem anh|chia se man hinh"
            r"|duoc huong dan",
        ):
            return None
        if has(
            n,
            rf"{PERSON} (?:da )?(?:tu choi|khong chiu|khong dong y|khong cho|khong cap"
            r"|khong chap nhan|khong cho phep|khong bat|chua cho|chua dong y|chua bat|chua cap)"
            rf"|bi {PERSON} tu choi",
        ):
            return "ACCESS_DENIED"
        if has(n, r"khong|chua|tu choi|doi cho|muon cho|moi yeu cau|muon mo|dinh bat"):
            return None
        if has(
            n,
            rf"{PERSON} (?:thi )?(?:{POS} )+(?:cho|bat|cap|mo|dong y|cho phep|chap nhan)|(?:ho"
            rf"|ben kia|nguoi .{{0,24}}) (?:da )?(?:cam quyen|dieu khien) (?:may"
            rf"|dien thoai) (?:cua )?{PERSON} (?:mot luc |mot hoi )?roi|(?:da|lo|trot) (?:bat|mo"
            r"|cap) (?:quyen|cho)",
        ):
            return "ACCESS_GIVEN"
        return None

    def fee(self, n):
        if not has(n, r"phi|phi rut|tien xac minh") or has(
            n,
            r"phi ngan hang|phi dich vu khac|phi cua ho|khong ro|dang hoi|phi thu khong"
            r"|mien phi|khong tinh phi",
        ):
            return None
        if has(
            n, r"khong (?:can |phai )?(?:chuyen|nop|dong) (?:them|rieng)"
        ) and self.mentions("deduct", n):
            return "FEE_DEDUCT"
        if has(n, r"khong (?:con |phai |bi )?(?:khau |can )?tru") and self.mentions(
            "extra", n
        ):
            return "FEE_EXTRA"
        if has(n, r"khong|chua|dinh nop|toi da chuyen phi|phi toi da tra"):
            return None
        if self.mentions("deduct", n) and not self.mentions("extra", n):
            return "FEE_DEDUCT"
        if (
            self.mentions("extra", n)
            and has(
                n, r"buoc|doi|yeu cau|bao|keu|bat|phai|can|thong bao|de nghi|muon rut"
            )
            and not self.mentions("deduct", n)
        ):
            return "FEE_EXTRA"
        return None

    def value(self, topic, n):
        if topic == "RECOVERY":
            return (
                self.access(n) if self.mentions("access", n) else self.payment(topic, n)
            )
        if topic == "JOB":
            return (
                self.destination(n)
                if self.mentions("recipient", n)
                else self.payment(topic, n)
            )
        if topic == "INVEST":
            return self.fee(n)
        return None

    def corrected(self, n):
        """Return only the new statement if the speaker explicitly contrasts two values."""
        marker = rx(
            r"(?:thay vi|thay cho|chu khong phai|khong phai nhu|chu khong)"
        ).search(n)
        if marker and marker.start() > 4:
            return n[: marker.start()].strip()
        marker = rx(
            r"(?:thay bang|doi thanh|sua thanh|chinh thanh|dung hon la|dung la|thuc te la"
            r"|thuc ra|that ra|phai la|thong tin moi|xac nhan lai la|bay gio la|ma la"
            r"|tinh hinh moi)"
        ).search(n)
        if marker and len(n[marker.end() :].split()) >= 3:
            return n[marker.end() :].strip()
        if has(n, r"doi tu .{1,40} sang"):
            return n.split(" sang ", 1)[1]
        return n

    def drop(self, topic, n, state, parse):
        if len(state) != 2 or has(
            n,
            r"tat ca|ca hai|ca 2|lan luot|huy quyen|rut lai quyen|thu hoi|bo qua|go ung dung"
            r"|xoa tin nhan|xoa giao dich|rut tien|khong muon|xoa het|hoac|bo luon ca|rut ca",
        ):
            return None
        marker = self.find("keep", n)
        if not marker or marker.start() < 4:
            return None
        before = n[: marker.start()].strip()
        after = n[marker.start() :]
        if not has(before, r"rut|xoa|bo|gach|go|khong tinh"):
            return None
        if topic == "SOCIAL":
            if has(
                before, rf"loi (?:cua )?{KIN}|phan (?:nguoi quen|xac nhan|phu nhan)"
            ) and has(after, r"quet|dang nhap|duyet"):
                return 1
            return None
        if has(before, r"va|khoan khac|chuyen khac|y khac|vu khac") or has(
            after, r"va|hoac|ca hai"
        ):
            return None
        target = self.field(topic, before)
        keep = self.field(topic, after)
        if target is None or keep != 1 - target:
            return None
        for frag, slot in ((before, target), (after, keep)):
            claims = parse(topic, frag)
            if any(k != slot or v != state[k] for k, v in claims.items()):
                return None
        return target

    def review(
        self,
        *,
        topic,
        text,
        n,
        state,
        proposed,
        reason,
        active,
        semantics,
        parse,
        uncertain,
        slots,
    ):
        """Check alternative interpretations only for locally grounded decisions."""
        if reason in NO_OVERRIDE or not n or topic not in FOCUS | {"TRAVEL", "SOCIAL"}:
            return None
        if (
            any(c in text for c in '"<>“”«»‘’?\n')
            or has(
                rx(
                    r"chua nho|chua the xac nhan|chua xac dinh|chua ket luan|chua xac nhan"
                ).sub("chua ro", n),
                semantics["IGNORE"],
            )
            or self.mentions("cancel", n)
            or self.mentions("reported", n)
        ):
            return None
        if has(
            n,
            r"hoi (?:toi|tui|em|minh|t)|(?:da|co) .{0,44}(?:chua|khong) (?:nhi|a|nhe|vay|ha"
            r"|ta)$|chua lam|bao (?:toi|em|tui|t|minh) (?:gui|nop|ung|chuyen|tra|dong|dua|mo"
            r"|bat)|(?:bao|noi|ke|khoe) (?:ho|minh|em|tui|toi) (?:moi|vua|da)|hay la|dung tin"
            r"|nghe loi|ho bao toi dung|trong nhom .{0,25}nguoi ke|cua ho|ben ong|minh hoa"
            r"|mau cau|neu|de nghi (?:toi|tui|em) noi|vi du|thu viet|du tinh|co nen|anh chup"
            r"|anh ghi|theo (?:chi|anh) ay|trong phim|trong bai|trong tin|co the|dinh (?:cho"
            r"|dong|gui|chuyen|tra|mo)|muon (?:cho|chuyen|nop|tra)|giup toi tap|chua quyet dinh"
            r"|du dinh|suy nghi|nghe don|doi lai quyen|huy quyen|dung ket luan|khong duoc suy"
            r"|them giao dich|duoc nhan tien cong|luong|phi giu xe|phi gui xe",
        ):
            return None
        if has(
            n,
            rf"(?:ho|ben .{{0,24}}|ban .{{0,24}}|nguoi .{{0,28}}) (?:bao|noi|chi|day|bat|xui"
            rf"|nhan|keu|yeu cau|nhac) (?:la |rang )?{PERSON} (?:noi|sua|bo|rut|ghi|viet|go|khai"
            r"|chot|da|lo|chua|xac nhan|dinh chinh|doc|nhan|gui|ung|nop|chuyen|dong|mo|bat|tra"
            rf"|phai|cho|cap|dua)|{PERSON} chi (?:doc|ke|chep|thuat)|nguoi khac (?:noi|ke)"
            r"|khong phai (?:toi|em|tui|minh)|ho bao da",
        ):
            return None
        if (
            active
            and has(
                n,
                r"^(?:tom|chot|nhac|xem|coi|vu|voi|ve|con|chi|noi|ke|giup|ban nho|gio|bay gio)",
            )
            and has(
                n,
                r"vua nhac|vua thay doi|vua hoi|vua ke|thong tin .{0,18}chot|kiem .{0,22}truoc"
                r"|chi .{0,16}voi|nhac viec can|goi y|tom tat lai|can (?:biet"
                r"|kiem tra) them (?:gi|chi)",
            )
            and not has(
                n,
                r"chua|xac nhan|dang|that ra|da (?:gui|nop|tra|chuyen|mo|cap)|muon rut|xin rut"
                r"|khong chac|sua lai|khong nho|go nham|noi nham",
            )
            and proposed["mode"] in {"OTHER", "CLARIFY"}
            and state
        ):
            return Decision("recall", "advice_question")
        if topic == "TRAVEL":
            if (
                not active
                and self.mentions("stay", n)
                and not self.mentions("job", n)
                and not self.external(n)
                and not uncertain(text, n, topic)
                and has(n, r"coc|giu phong")
                and self.destination(n) == "CHANGED"
            ):
                return Decision("write", "lodging_recipient", "SWITCHED")
            return None
        if topic == "SOCIAL":
            if (
                active
                and proposed["mode"] != "RETRACT"
                and not has(n, r"ke lai|hoi ho|muon toi|bao toi|khuyen toi")
            ):
                target = self.drop(topic, n, state, parse)
                if target is not None:
                    return Decision("withdraw", "named_retraction", target)
            return None

        # Owner contrast can ground a single clause, never two unrelated fields.
        own = (
            self.speaker_clause(text, semantics["normalized"])
            if active and not semantics["named_events"](text)
            else None
        )
        if self.external(n) and not own:
            if (
                active
                and proposed["mode"] == "ANSWER"
                and has(
                    n,
                    r"^(?:ba chi|ong anh|nguoi (?:quen|khac)|co ban|anh ban|dong nghiep"
                    r"|chi (?:kia|ay)|anh (?:kia|ay))",
                )
                and not has(
                    n,
                    rf"{PERSON} (?:da|chua|vua|khong)|cua {PERSON} (?:da|thi|moi|vua)|cua (?:toi"
                    r"|em|tui|minh)",
                )
            ):
                return Decision("other", "separate_owner")
            return None
        if own:
            n = own
        replacing = (
            self.mentions("replace", n)
            or self.mentions("new_value", n)
            or has(n, r"^xin thay (?:cau|loi|phan|y)|doi tu .{1,35} sang")
        )
        removing = self.mentions("remove", n) or has(
            n,
            r"(?:em|toi|tui|minh|t) (?:xin )?rut lai (?:nghe|nha|nhe|giu|chi)|(?:y|phan"
            r"|thong tin|loi|chuyen) .{1,32} (?:xin )?rut lai",
        )
        if active and removing and not replacing and proposed["mode"] != "RETRACT":
            target = self.drop(topic, n, state, parse)
            if target is not None and not uncertain(text, n, topic):
                return Decision("withdraw", "named_retraction", target)
        target = self.field(topic, n)
        first_person = has(
            n,
            rf"(?:^|cua |chinh |voi |rieng |con ){PERSON}|{PERSON} (?:xin )?(?:sua|rut"
            r"|dinh chinh|bo|xoa|noi nham|noi sai)|^xin |^dinh chinh|^sua lai|^sua (?:y|phan)"
            r"|^noi (?:nham|lon|sai)|^go (?:nham|sai)|^chinh lai",
        )
        explicit = bool(active and state and first_person and (replacing or removing))
        if proposed["mode"] == "RETRACT":
            return None
        if topic == "INVEST" and not (
            explicit or own or replacing and has(n, r"doi tu|thay cho|thay vi")
        ):
            return None
        if uncertain(text, n, topic) or has(
            n,
            r"chua nho|chua xac nhan|chua the xac nhan|chua ket luan|chua kiem"
            r"|khong (?:the )?xac nhan|khong chac|hay khong|chua biet|khong nho|chua xac dinh"
            r"|chua ro|hay chua|hay da|hay la|hinh nhu|co le|doan la|chua nhat tri"
            r"|chua kiem chung|chua phai",
        ):
            return Decision("hold", "uncertain_edit", target) if explicit else None
        if removing or proposed["mode"] == "RETRACT":
            if explicit and proposed["mode"] != "RETRACT":
                return Decision("hold", "unresolved_removal", target)
            return None
        if has(
            n,
            r"chua (?:noi|khang dinh|chi|xac nhan|bao)|khong (?:noi|bao|thua nhan)|tung"
            r"|truoc kia|dang can nhac|hom truoc (?:ho|nguoi)|hen mai|chua dong y|sap cho"
            r"|chi dang|ho tu nhan",
        ):
            return None
        if (
            not own
            and not explicit
            and has(
                n,
                r"anh (?:ke|noi|bao)|chi (?:ke|noi|bao)|ban (?:ke|noi|bao)|thu ho|lam ho"
                r"|cua ban|cua no|tien ho da|cua nguoi|cua anh|cua chi|may ho|may nguoi",
            )
        ):
            return None
        if (
            not own
            and not explicit
            and (
                has(
                    n,
                    r"anh re|chi dau|^(?:anh|chi|nguoi|ban) .{1,28} (?:ke|noi|khoe|bao)|^dua "
                    r"|^no |^anh ay|^chi ay|^ba ay|^ong ay|^cau ay|^ban .* (?:ke|khoe|noi)"
                    r"|anh lo|ben anh|ben chi|ben no|cua ong|cua ba|nguoi ta doi"
                    r"|co chuyen rieng|khoe",
                )
                or reason in {"reported_actor", "other_owner"}
                and not (
                    topic == "JOB"
                    and has(
                        n,
                        r"^(?:ben tuyen|ho|nguoi tuyen|cong ty) (?:cung |vua |da |nay )*(?:doi"
                        r"|chuyen|thay)",
                    )
                    and self.mentions("recipient", n)
                )
            )
        ):
            return None
        piece = self.corrected(n) if replacing else n
        if replacing and not own and "," in text:
            correction = semantics["normalized"](text.rsplit(",", 1)[1])
            if (
                has(
                    correction,
                    rf"^(?:(?:dung la|thuc ra|dung ra|bay gio|gio|thuc te la) )?{PERSON} (?:da"
                    r"|vua|chua|moi|khong|lo|trot|tu choi)",
                )
                and self.field(topic, correction) is not None
            ):
                piece = correction
        facts = parse(topic, piece)
        code = self.value(topic, piece)
        if topic == "RECOVERY" and has(
            n,
            r"ngay truoc|truoc day|tat (?:dieu khien|quyen)|thu hoi quyen|rut lai quyen|da ngat",
        ):
            return None
        if not code and len(facts) == 1 and (explicit and piece != n or own):
            code = next(iter(facts.values()))
        if code and any(k != slots[code] for k in facts):
            return None
        if code:
            slot = slots[code]
            if target is not None and target != slot:
                return None
            if (
                proposed["mode"] == "ANSWER"
                and code in proposed["facts"]
                and topic == proposed["topic"]
            ):
                return None
            if (
                not active
                and not first_person
                and not self.mentions("job", n)
                and not self.mentions("recovery", n)
            ):
                return None
            if not active and (
                self.domain(n, None) != topic
                or has(n, r"ngoai doi|ke rang|giao dich cua|khong phai toi|hoi cho")
            ):
                return None
            if code in {
                "PART_PAID",
                "UNPAID",
                "FEE_SENT",
                "FEE_UNPAID",
                "ACCESS_GIVEN",
                "ACCESS_DENIED",
            } and not (
                own
                or has(
                    piece,
                    rf"{PERSON} (?:thi |cung |chi |tu |thuc su |gio |vua |moi |chua |da |co "
                    r"|khong |lo |trot |nop |ung |gui |tra |chuyen |dong |dua |mo |bat |tu choi"
                    rf"|chap nhan|thanh toan)|(?:cua|may|duoc) {PERSON}|{PERSON} (?:da|chua|lo"
                    rf"|moi|vua)|^{PERSON} (?:.* )?(?:chua|khong) (?:ung|nop|gui|chuyen|tra|cho"
                    r"|cap|dua|dong)",
                )
                or explicit
            ):
                return None
            if code in {"FEE_SENT", "PART_PAID"} and has(
                piece,
                rf"(?:cho|ve|den|toi tay) {PERSON}(?: roi)?$|(?:gui|tra"
                rf"|chuyen) (?:lai )?(?:tien |phi )?(?:cho|ve) {PERSON}|(?:nhan"
                r"|duoc) (?:lai )?(?:mot phan|tien ung|luong)",
            ):
                return None
            if not active and self.mentions("outsider", n):
                return None
            if (
                has(
                    n,
                    rf"{PERSON} (?:nghe|thay nguoi|chi thay|chi tinh|chi dinh|nghi|ke ve)"
                    r"|toi chua tung (?:bao|ke)|ho da (?:nop|tra|ung|gui|chuyen) (?:tien "
                    r"|phi )?(?:ho|giup|gium|cho)",
                )
                and not own
            ):
                return None
            if replacing and self.external(piece):
                return None
            if (
                own
                or explicit
                or piece != n
                or reason
                in {
                    "no_topic",
                    "no_change",
                    "no_actor",
                    "incidental",
                    "reported",
                    "reported_actor",
                    "request_only",
                    "no_evidence",
                    "hypothetical",
                    "polarity",
                    "other_owner",
                    "ambiguous_removal",
                    "conflict",
                    "speaker",
                    "unresolved_recap",
                    "unknown_domain",
                    "missing_target",
                    "question",
                }
                or code == "FEE_UNPAID"
                and has(piece, r"chua duoc|chua (?:thu|nhan)")
                or not active
                and proposed["topic"] != topic
            ):
                return Decision(
                    "write", "owned_replacement" if explicit else "scoped_role", code
                )
        if explicit and proposed["mode"] in {"OTHER", "CLARIFY"}:
            return Decision("hold", "unresolved_correction", target)
        return None
