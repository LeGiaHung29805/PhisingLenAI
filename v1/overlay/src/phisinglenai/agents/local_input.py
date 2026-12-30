"""One local utterance, read-only snapshot. Never render QA content or call a provider."""

import re

from .vn_scope8 import language as vi
from .vn_scope8.evidence import SLOTS
from .vn_scope81.frames import FUTURE, OTHER
from .vn_scope82 import SWITCH, THIRD, Agent, domain

# A negation can govern the *claim* rather than the payment/access event.
# A remaining installment says nothing conclusive about the initial amount.
UNCERTAIN = (
    r"(?:chua|khong|chang) (?:he )?(?:xac nhan|khang dinh|ro|biet|chac|nho|the noi|noi la)"
    r"|chua the (?:xac nhan|khang dinh)|khong phai la|khong dam chac|chua kiem chung"
    r"|(?:gia su|neu nhu|gia nhu|hinh nhu|nghe noi|chac la|co le|khong biet lieu)"
)
BALANCE = r"(?:chua|khong) (?:he )?(?:nop|tra|dong|chuyen|gui|dua|coc)(?: khoan)? (?:not|het|du|them|phan con|dot sau|lan hai|tiep)"
# Abbreviated replies are only meaningful for an open slot with its sibling
# confirmed. Bare yes/no, unknown, quotes and guesses never change a fact.
SHORT = {
    "JOB": [
        (r"(?:chua (?:nop|dong|chuyen|dua)(?: dong nao)?|chua coc)", "UNPAID"),
        (r"(?:(?:moi |da )?(?:nop|dong|chuyen|dua|coc) (?:co )?(?:mot |phan )?nua)", "PART_PAID"),
        (r"(?:van )?(?:y )?nhu cu|(?:van )?(?:khong|chua) doi", "SAME"),
        (r"(?:ho |ben tuyen )?(?:da )?doi (?:noi nhan|nguoi nhan|tai khoan)", "CHANGED"),
    ],
    "INVEST": [
        (r"(?:chi |moi )?(?:thay |hien )?(?:tien )?tren (?:san|ung dung) thoi", "DISPLAY"),
        (r"ngan hang da ghi co", "CREDITED"),
        (r"(?:ho )?(?:yeu cau |bao |bat )?(?:nop|dong) (?:them |phi )?rieng", "FEE_EXTRA"),
        (r"(?:ho )?(?:khau )?tru (?:phi )?(?:thang |luon )?vao (?:khoan|tien) rut", "FEE_DEDUCT"),
    ],
    "RECOVERY": [
        (r"chua (?:tra|dong|chuyen) phi", "FEE_UNPAID"),
        (r"da (?:tra|dong|chuyen) phi", "FEE_SENT"),
        (r"chua (?:cap quyen|cho dieu khien)", "ACCESS_DENIED"),
        (r"da (?:cap quyen|cho dieu khien)", "ACCESS_GIVEN"),
    ],
}


def shorthand(n, topic, prior, question):
    if len(prior) != 1:
        return None
    slot = 1 - next(iter(prior))
    if question != f"v1-{topic}-{slot}":
        return None
    for pattern, code in SHORT[topic]:
        if code in SLOTS[topic][slot] and re.fullmatch(
            r"(?:(?:toi|em|minh|tui|tau) )?(?:" + pattern + r")(?: roi)?(?: a| nhe| nha| mo)?", n
        ):
            return {"topic": topic, "code": code, "retract": False, "previous": None}
    return None


def _single(line, topic, facts, question=None):
    if topic not in SLOTS or not isinstance(line, str) or not 0 < len(line) <= 500:
        return None
    if any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in line) or vi.PRIVATE.search(line):
        return None
    normalized = vi.norm(line)
    detected = domain(normalized)
    if vi.hit(normalized, vi.INJECT) or (detected and detected != topic):
        return None
    if vi.hit(normalized, UNCERTAIN):
        return None
    if topic in {"JOB", "RECOVERY"} and vi.hit(normalized, BALANCE):
        return None
    # Parsing has no dependency on an index. A non-null sentinel prevents opening any review corpus.
    agent = Agent(object())
    agent.topic = topic
    slots = SLOTS[topic]
    prior = {}
    for fact in facts:
        if fact["topic"] != topic or fact["object_key"] != "A":
            return None
        slot = next((i for i, codes in enumerate(slots) if fact["code"] in codes), None)
        if slot is None or slot in prior:
            return None
        prior[slot] = fact["code"]
    short = shorthand(normalized, topic, prior, question)
    if short:
        return short
    agent.facts.update(prior)
    result = agent.ingest(line)
    slot = agent.last_slot
    if (
        result not in {"ANSWER", "RETRACT"}
        or slot is None
        or agent.topic != topic
        or agent.hold
        or agent.pending
        or agent.disputed
        or agent.expect is not None
        or agent.new_case
    ):
        return None
    changed = {i for i in set(prior) | set(agent.facts) if prior.get(i) != agent.facts.get(i)}
    remove = result == "RETRACT"
    code = prior.get(slot) if remove else agent.facts.get(slot)
    if changed != {slot} or code not in slots[slot] or (remove and slot in agent.facts):
        return None
    return {"topic": topic, "code": code, "retract": remove, "previous": prior.get(slot)}


# Strict local frames run before the inherited event reader. "Chưa gửi"
# requires a payment object or the actual open payment question.
ME = r"(?:toi|em|minh|tui|tau|chau|con)"
PAY = r"(?:chuyen(?: khoan)?|nop|gui|dong|dua|ung|tra|dat coc|coc)"
DEPOSIT = r"(?:(?:khoan |tien |tien dat |phan |phi )?coc|khoan ung|tien ung)"
HALF = r"(?:(?:mot |phan )?nua|mot phan|dot dau|ky dau)"
PAYEE = r"(?:(?:so )?tai khoan|ten (?:nguoi )?thu huong|(?:ben|cho|noi|nguoi) nhan|dau moi nhan)"
SAME = r"(?:van )?(?:y (?:vay|chang|nhu (?:cu|ban dau|hom truoc))|nhu (?:cu|ban dau|truoc)|khong (?:he )?(?:thay )?doi|giu nguyen)"
OTHER_OBJECT = (
    r"cv|ho so|anh|can cuoc|cccd|cmnd|giay to|otp|ma xac thuc|mat khau|tep|tai lieu|hop dong|link|"
    r"phong van|tin nhan|nhan tin|dien thoai|dang nhap|phi (?:ship|giao hang|van chuyen|bao hiem|dao tao)|"
    r"tien (?:nha|tro|hoc|hang|luong)|hoc phi|phi dich vu|van don|don hang|nguoi giao|tai khoan (?:cua )?"
    + ME
)
NOT_ASSERTED = (
    r"(?:noi|ke|bao|nhan(?! coc)|bat|bieu|doi(?! (?:dong|nop) not)|yeu cau|kieu|keu|thuc|giuc|ep|de nghi|nhac|bao la|nhan la) "
    rf"(?:rang |la )?(?:{ME} |phai |minh phai |nen |da |chua ){{0,3}}{PAY}|"
    rf"(?:dinh|se|sap|tinh|muon|can|nen|phai|du kien|tinh se|chac se|hay) {PAY}|"
    r"hay chua|co phai|lieu co|bao la|nguoi khac|ben kia noi|ho noi|ben tuyen noi|"
    r"chua (?:duoc |the )?(?:xac minh|kiem tra)|khong chac|nghe dau|vi du|gia su|"
    r"(?:viec|vu|cong ty|cong viec) (?:khac|kia|thu hai)|dau tu|lay lai tien|rut tien"
)
CORRECTION = r"dinh chinh|sua lai|noi nham|nham roi|xin sua|cap nhat|xac nhan lai"
TAIL = r"(?: roi| a| nha| nhe| nghen| thoi| thui| ha| mo| het| het tron| ca| day| ne| do){0,3}"


def _job_clause(clause, open_slot):
    # Only full clauses. This prevents third-party, negative or conditional
    # tails from being accidentally dropped when interpreting two facts.
    clause = re.sub(r"^(?:gio |bay gio |chu |hien tai |van )", "", clause)
    text = re.sub(rf"^(?:{ME} )", "", clause)
    if open_slot == 0 or vi.hit(text, DEPOSIT + r"|coc"):
        negative = (
            rf"(?:van )?(?:chua|khong|dau co|mo co)(?: he| co| tung| kip)? {PAY}"
            rf"(?: {DEPOSIT})?(?: (?:mot )?(?:(?:xu|dong|khoan) (?:nao|mo)|mo|chi))?"
            rf"|co {PAY}(?: {DEPOSIT})? (?:dong|xu) nao dau"
        )
        if re.fullmatch(rf"(?:{negative}){TAIL}", text):
            return "UNPAID"
        if re.fullmatch(
            rf"(?:(?:vua|da|lo|trot|moi|chi|co) ){{0,3}}{PAY}(?: {DEPOSIT})?"
            rf"(?: duoc| co| truoc)? {HALF}(?: {DEPOSIT})?{TAIL}",
            text,
        ):
            return "PART_PAID"
    # A bare "không đổi" is legal only when the open question is the beneficiary.
    payee = rf"(?:cai )?{PAYEE}(?: (?:ben nhan|nhan))?(?: (?:tien|coc|tien coc))?"
    actor = r"(?:(?:ho|ben tuyen|nha tuyen dung|ben do) )?"
    if re.fullmatch(
        rf"(?:{payee} {SAME}|{actor}(?:khong|chua) (?:he )?(?:thay )?doi {payee}|{payee} cu){TAIL}",
        clause,
    ) or (open_slot == 1 and re.fullmatch(SAME + TAIL, clause)):
        return "SAME"
    if re.fullmatch(
        rf"(?:{actor}(?:da |vua |lai )?(?:thay|doi|thay doi) (?:sang )?{payee}"
        rf"|{payee} (?:da |vua )?(?:thay doi|doi|khac(?: (?:voi )?ban dau)?)"
        rf"|{actor}(?:gui|dua|cho) {payee} khac(?: de {PAY} {DEPOSIT})?){TAIL}",
        clause,
    ):
        return "CHANGED"
    return None


# Edit the named field only. A noun phrase inside "rút ý ... hay chưa"
# names an observation and is not a question about the user's balance.
REMOVE = (
    r"(?:rut lai|go|bo|xoa|gach|khong tinh|dung tinh|khong con xac nhan)"
    rf"(?: rieng| giup {ME})? (?:loi khai|thong tin|chi tiet|y|phan|du kien)"
)
PAYMENT_NOUN = (
    r"tien (?:coc|ung|dat coc|giu cho)|khoan (?:ung|giu viec|giu cho)|dat coc|dong tien|ung tien|coc"
)
RECIPIENT_NOUN = PAYEE + r"|(?:nguoi|ben|cho|dau moi) thu|thu huong|dung ten|ma nhan"
REVISION = (
    CORRECTION
    + r"|sua (?:mot|chi tiet)|chinh lai|noi lai cho dung|noi sai|ke nguoc|(?:go|nho) nham|moi biet .{0,9}nham"
)


def _job_revision(n, prior):
    if not prior or not vi.hit(n, REMOVE + "|" + REVISION):
        return None
    # Keep modifiers outside the object scope. A different named payee
    # is not a third party making an assertion about the speaker.
    n = re.sub(r"\b(?:y kia khong rut|dung doi y kia|dung xoa y con lai)\b", "", n)
    actor = re.sub(r"\b(?:mot nguoi dung ten|dung ten nguoi khac)\b", "thu huong", n)
    if (
        vi.hit(actor, vi.FOREIGN)
        or any(vi.hit(n, rx) for rx in (OTHER, THIRD, SWITCH, FUTURE))
        or vi.hit(
            n,
            r"\d+|ho (?:bao|noi|ke|kieu|yeu cau|bat)|(?:ben tuyen|quan ly) (?:bao|noi|bat|keu)"
            r"|cv|ho so|cccd|can cuoc|otp|ma xac thuc|tai khoan dang nhap|dien thoai|phi van chuyen"
            r"|(?:chua|khong) (?:muon |dinh |can )?(?:xoa|rut|bo|go|gach|sua)|dung (?:xoa|rut|bo|sua) (?!y con lai)"
            r"|rut lai tien|hoan tien|ca hai|tat ca|viec khac|dau tu|lay lai tien",
        )
    ):
        return "unclear", []
    removal = vi.rx(REMOVE).search(n)
    if removal:
        scope = n[removal.end() :].strip()
        # Limit the target before a contrasting clause or keep instruction.
        scope = re.split(r"\b(?:giu nguyen|chua lai|de nguyen|dung xoa|con (?!lai)|chi go)\b", scope)[0]
        if vi.hit(scope, r"va|hoac|lan|dong thoi|ca hai|cung nhu|rut lai|go|xoa|thay|sua"):
            return "unclear", []
        receiver = vi.hit(scope, RECIPIENT_NOUN)
        if receiver and vi.hit(scope, rf"{ME} (?:da |chua )?{PAY}|coc da (?:nop|tra)"):
            return "unclear", []
        if not receiver and not vi.hit(scope, PAYMENT_NOUN):
            return "unclear", []
        code = prior.get(int(receiver))
        if not code:
            return "unclear", []
        return "preview", [{"topic": "JOB", "code": code, "previous": code, "retract": True}]

    # A named correction may use a wider vocabulary than a new assertion.
    # Require evidence of just one field before proposing its replacement.
    if vi.hit(
        n,
        BALANCE
        + r"|chua tra het|chua tra not|khong phai|khong chac|hay chua|khong dung|chua xong|chua ro|khong doi .{0,15}khac",
    ):
        return "unclear", []
    signals = {
        "PART_PAID": rf"{ME} (?:lo |trot |da |moi |vua ){{0,2}}{PAY} (?:gan |duoc )?(?:{HALF}|mot it)(?: tien| roi| coc|$)",
        "UNPAID": rf"{ME} (?:van )?chua (?:he |co )?(?:dat coc|quet tra tien coc|chuyen khoan giu (?:viec|cho)|{PAY} (?:tien )?coc)"
        rf"|(?:cho tuyen|ben tuyen) chua (?:lay|nhan) duoc dong nao cua {ME}"
        rf"|tien (?:coc|ung) con nguyen .{{0,24}}{ME} chua gui di",
        "SAME": r"(?:ben thu|ben nhan|tai khoan|nguoi nhan) .{0,32}(?:giong het|y nhu|giong nhu) (?:lan dau|ban dau|cu)"
        r"|(?:truoc sau|tu tin dau) .{0,18}(?:cung|van) mot (?:dau moi|nguoi dung ten)",
        "CHANGED": r"(?:doi|thay) (?:so tai khoan|nguoi nhan tien)|(?:qua|sang) tai khoan khac"
        r"|(?:nguoi thu|ben nhan) .{0,28}khong con la ben cu|ma nhan .{0,25}dung ten nguoi khac",
    }
    candidates = [code for code, pattern in signals.items() if vi.hit(n, pattern)]
    if len(candidates) > 1:
        return "unclear", []
    if candidates:
        code = candidates[0]
        slot = int(code in SLOTS["JOB"][1])
        if slot == 1 and vi.hit(
            n, r"(?:khong|chua|dung) (?:he |co )?(?:doi|thay|chuyen qua|chuyen sang)|khong (?:he )?giong"
        ):
            return "unclear", []
        if slot == 0 and vi.hit(
            n,
            rf"{PAY}(?: {DEPOSIT})? (?:het|du|not|con lai|toan bo|lan|dot|tiep|them|lai|xong)|(?:sau do|gio da)",
        ):
            return "unclear", []
        if code == prior.get(slot):
            return "known", []
        return "preview", [{"topic": "JOB", "code": code, "previous": prior.get(slot), "retract": False}]
    return None


def _job(line, prior, question):
    # Preserve the unit before normalisation. 50 thousand is not 50 percent.
    clean = re.sub(r"(?<![\d.,/])(?:50\s*%|1\s*/\s*2(?![\d/]))", " mot nua ", line)
    clean = re.sub(r"\bdù\b", "nhưng", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\bchừ\b", "giờ", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\by chang\b", "y như cũ", clean, flags=re.IGNORECASE)
    n = vi.norm(clean)
    operation = _job_revision(n, prior)
    if operation:
        return operation
    guards = [OTHER, THIRD, SWITCH, FUTURE, vi.FOREIGN, OTHER_OBJECT, NOT_ASSERTED]
    if any(vi.hit(n, pattern) for pattern in guards) or vi.hit(n, r"\d+"):
        return "unclear", []
    if vi.hit(
        n,
        rf"(?:ben kia|ho|ben do|ben tuyen|nguoi tuyen|nha tuyen dung|cong ty|ban ay) (?:van |da |chua |moi |vua |khong )*{PAY} (?:{HALF}|{DEPOSIT}|tien)"
        rf"|(?:chua|khong|chang) (?:he )?{PAY}(?: {DEPOSIT})? (?:lai|them|nua|mot nua|phan con|dot|lan|tiep)"
        r"|chu khong phai|khong phai chua|khong phai da|khong con|van con thieu",
    ):
        return "unclear", []
    if vi.hit(n, rf"{PAY}(?: {DEPOSIT})? (?:het|du|tron|toan bo|day du|xong|tat ca)"):
        if vi.hit(n, r"chua|khong|chang|dau co|mo co|thieu|con no|con lai"):
            return "unclear", []
        return "unsupported", []
    slot = 1 - next(iter(prior)) if len(prior) == 1 else None
    if question != f"v1-JOB-{slot}":
        slot = None
    if (
        slot != 0
        and 0 not in prior
        and re.fullmatch(rf"(?:{ME} )?(?:moi |da )?coc (?:co )?{HALF}{TAIL}", n)
    ):
        return "unclear", []
    # Do not guess the initial amount from an outstanding balance. A separate
    # positive statement about the first payment can stand on its own.
    clauses = [
        c
        for c in re.split(r"\s+(?:va|nhung|ma)\s+", vi.norm(re.sub(r"[,;.!]+", " va ", clean)))
        if c and c != "va"
    ]
    clauses = [re.sub(r"(?: va)+$", "", c).strip() for c in clauses]
    clauses = [c for c in clauses if c and not re.fullmatch(CORRECTION, c)]
    if 1 <= len(clauses) <= 2:
        intent = {}
        for part in clauses:
            code = _job_clause(part, slot)
            if not code:
                if intent.get(0) == "PART_PAID" and re.fullmatch(
                    rf"(?:(?:{ME} )?chua {PAY} not(?: phan con lai)?|(?:gio |chu )?ho doi {PAY} not){TAIL}",
                    part,
                ):
                    continue
                break
            key = int(code in SLOTS["JOB"][1])
            if key in intent and intent[key] != code:
                return "unclear", []
            intent[key] = code
        else:
            edits = []
            for i, code in sorted(intent.items()):
                if prior.get(i) == code:
                    continue
                if i in prior and not vi.hit(n, CORRECTION):
                    return "conflict", []
                edits.append({"topic": "JOB", "code": code, "previous": prior.get(i), "retract": False})
            return ("preview" if edits else "known"), edits
    if vi.hit(n, BALANCE + rf"|{PAY} (?:khoan )?(?:mot )?nua con lai|chua tra phan|chua xong"):
        return "unclear", []
    # Reject unrelated transfers before the general parser sees a payment verb.
    if (
        vi.hit(n, PAY)
        and not vi.hit(n, DEPOSIT + r"|coc|khoan ung|tien|dong nao|dong mo|xu nao")
        and not vi.hit(n, PAYEE)
        and (slot != 0 or not re.fullmatch(rf"(?:{ME} )?(?:chua |moi |da )?{PAY}(?: {HALF})?{TAIL}", n))
    ):
        return "unclear", []
    return None, []


# Resolve speech acts before classifying "rút" as a transfer. For a
# retraction the noun is the field, never a value inferred from the noun.
_DROP_FACT = (
    r"rut lai (?:rieng )?(?:chi tiet|y|loi khai|du kien|thong tin|phan|noi dung|xac nhan|viec|chuyen)"
)
_ACCESS_FIELD = r"quyen (?:vao|bam|dieu khien|truy cap)|cho (?:phep |nguoi ta |ho )?(?:truy cap|dieu khien|thao tac)|dieu khien tu xa"
_SERVICE_FIELD = r"(?:khoan |tien )?phi|tien (?:cong|dich vu|ho tro)|thu lao"
_NEGATE_EDIT = r"(?:dung|khoan|khoi|chua|khong)(?: he| muon| dinh| can| nen| yeu cau| co y){0,3} (?:rut lai (?:y|chi tiet|thong tin|loi khai|phan|du kien)|xoa|sua|doi|dinh chinh|bo|go|chinh lai)"
_KEEP_TAIL = r"dung (?:doi y kia|xoa y con lai)|chi go mot y do|cac chi tiet khac de nguyen"


def _recovery_field(phrase):
    money, access = vi.hit(phrase, _SERVICE_FIELD), vi.hit(phrase, _ACCESS_FIELD)
    if money == access or vi.hit(
        phrase, r"va|lan|ca hai|hay la|hoac|cung nhu|tai khoan ngan hang|du lieu"
    ):
        return None
    return int(access)


def _recovery_drop(text, match, prior):
    prefix, tail = text[: match.start()].strip(), text[match.end() :].strip()
    if vi.hit(prefix, _NEGATE_EDIT + r"|rut lai|(?:ho|nhom|ben do) (?:bao|nhac|keu)|(?:ho|anh ay) xin"):
        return None
    # The only supported second instruction is a guard naming the sibling.
    prefix = re.sub(rf"(?:^| )(?:{ME} )?(?:xin |muon )?$", "", prefix + " ").strip()
    keep = re.match(r"^(?:cu )?giu (?:(?:nguyen|lai) )?(?:y |phan )?(?:ve )?(.+)$", prefix)
    if prefix and not keep:
        return None
    parts = re.split(r"\b(?:con (?!lai)|giu nguyen|giu lai|giu phan|giu y)\b", tail, maxsplit=1)
    target = parts[0].strip()
    if vi.hit(target, vi.FOREIGN) or vi.hit(
        target, r"rut lai|xoa|go|sua|bo|khong phai|khong rut|giu|thay doi|toan bo|tat ca"
    ):
        return None
    slot = _recovery_field(target)
    if slot not in prior:
        return None
    guards = ([keep[1]] if keep else []) + parts[1:]
    for guard in guards:
        if vi.hit(guard, r"rut lai|xoa|bo|go|sua|doi|va|hoac"):
            return None
        if vi.hit(guard, _SERVICE_FIELD + "|" + _ACCESS_FIELD):
            if _recovery_field(guard) != 1 - slot:
                return None
        elif not vi.hit(guard, r"kia|khac|con lai"):
            return None
    return prior[slot]


# Each rule needs both the event and evidence of its meaning. In particular,
# a UI balance alone does not prove credit and an access request is not a grant.
_INVEST_EVENTS = {
    "CREDITED": (
        rf"{ME} (?:that su |da |vua |thuc su ){{0,2}}(?:linh|nhan) (?:duoc )?(?:tien|khoan|so tien) (?:da )?rut",
        r"(?:ngan hang|sao ke) (?:da |vua )?(?:xac nhan|bao co|ghi co)",
    ),
    "DISPLAY": (
        r"(?:lai|tien|so du) (?:da |chi |van )?(?:hien|tang|nhay) (?:trong |tren )?(?:ung dung|san)",
        r"(?:tai khoan (?:that|ngan hang)|so du ngan hang|sao ke) (?:thi |van )*(?:dung yen|khong doi|chua tang|chua thay doi)",
    ),
    "FEE_EXTRA": (
        r"(?:ho|san|ben do|ben san) (?:keu|bao|yeu cau|bat|doi) (?:(?:em|toi|tui|minh) |phai )*(?:chuyen(?: khoan)?|nop|dong|gui) (?:them |mot |khoan |tien |phi )*(?:bao chung|bao dam|ky quy|the chap)",
        r"(?:(?:tien|lenh|khoan) rut (?:moi|se)|moi (?:duoc |cho |cho phep )?rut|de (?:duoc )?rut)",
    ),
    "FEE_DEDUCT": (
        r"(?:so|khoan|tien|so tien) (?:da )?rut (?:bi |da )?(?:bot|giam|tru|cat) (?:di )?(?:dung )?(?:bang )?(?:khoan |tien )?phi",
        rf"(?:{ME} )?(?:dau|khong|khoi) (?:co |can |phai )*(?:nop|dong|tra|chuyen) (?:them |phi )*rieng",
    ),
}
_RECOVERY_EVENTS = {
    "ACCESS_DENIED": (
        rf"{ME} (?:da|vua) (?:bam |nhan )?(?:chan|tu choi|bac bo) (?:loi moi|yeu cau|de nghi) (?:xin |quyen |duoc )*(?:dieu khien|truy cap)",
        r"tu xa|may tinh|thiet bi|dien thoai|vao may",
    ),
    "FEE_UNPAID": (
        rf"(?:ben|nhom|dich vu) (?:giup |ho tro )?(?:thu hoi|lay lai|doi lai) (?:tien )?(?:van )?chua (?:he )?(?:nhan|thu) (?:duoc )?(?:dong|xu|khoan phi) (?:nao|mo) (?:tu|cua) {ME}",
    ),
}


def _financial_edit(n, topic, prior):
    reject = ("unclear", [])
    text = vi.rx(_KEEP_TAIL).sub("", n).strip()
    if vi.hit(
        n,
        r"phi (?:bao hiem|giao hang|van chuyen|dao tao|tuyen dung|giu cho|ship)|hoc phi|tien coc|tra gop|hop dong cu",
    ):
        return reject
    drop = vi.rx(_DROP_FACT).search(text) if topic == "RECOVERY" else None
    if not drop and not (vi.hit(n, REVISION + r"|bi lon|ke sai|noi nguoc") or vi.revision(n)):
        return None
    if vi.hit(
        text, _NEGATE_EDIT + r"|hay chua|tat ca|ca hai|tuong la|vu khac|rut lai tien|khong phai la"
    ):
        return reject
    reported = any(vi.hit(text, rx) for rx in (OTHER, THIRD, SWITCH, FUTURE, vi.NONFACT))
    if drop and reported:
        return reject
    if drop:
        if vi.hit(
            text, r"dau tu|san|tien rut|phi rut|tuyen dung|coc|tien vay|hoc phi|phi van chuyen|tru tien"
        ):
            return reject
        code = _recovery_drop(text, drop, prior)
        if not code:
            return reject
        return "preview", [{"topic": topic, "previous": code, "code": code, "retract": True}]
    if vi.hit(n, REMOVE):
        return None
    events = _INVEST_EVENTS if topic == "INVEST" else _RECOVERY_EVENTS
    detected = [code for code, rules in events.items() if all(vi.hit(n, rx) for rx in rules)]
    if not detected:
        return None
    if (
        reported
        or len(detected) != 1
        or vi.hit(
            n,
            vi.FOREIGN
            + r"|ho (?:noi|ke|hua|khang dinh)|khong phai|chua chac|chua xac nhan|tin nhan gia|luc truoc|nhung|hoac|neu|se tra|chua kiem|da cap quyen|da cho (?:truy cap|dieu khien)|da (?:nop|tra|chuyen|dong) (?:tien |khoan )?phi",
        )
    ):
        return reject
    code = detected[0]
    if code == "FEE_EXTRA" and vi.hit(
        n, r"khong can|khong phai|tru (?:phi|vao|thang)|tu choi|khong (?:keu|bat|yeu cau)|khong nop"
    ):
        return reject
    if code == "FEE_DEDUCT" and vi.hit(
        n, r"van (?:can|phai)|(?:yeu cau|bat) (?:nop|chuyen)|khong bi tru"
    ):
        return reject
    if code == "CREDITED" and vi.hit(n, r"chua|khong|doi soat|anh chup"):
        return reject
    if code == "DISPLAY" and vi.hit(n, r"da (?:nhan|ve|vao)|ghi co"):
        return reject
    if code == "FEE_UNPAID" and vi.hit(
        n, rf"{ME} (?:vua|moi|da|lo|trot) (?:gui|chuyen|tra|nop|dong)|giao dich (?:tre|cho|dang)"
    ):
        return reject
    slot = int(code in SLOTS[topic][1])
    if prior.get(slot) == code:
        return "known", []
    return "preview", [{"topic": topic, "previous": prior.get(slot), "code": code, "retract": False}]


def interpret(line, topic, facts, question=None):
    blank = {"status": "unclear", "changes": []}
    if topic not in SLOTS or not isinstance(line, str) or not 0 < len(line) <= 500:
        return blank
    if any(ord(c) < 32 or c in '«»“”"<>‘’`?' for c in line) or vi.PRIVATE.search(line):
        return blank
    n = vi.norm(line)
    if vi.hit(n, vi.INJECT) or vi.hit(n, UNCERTAIN):
        return blank
    # "Rút lại ý" in a named job correction is not an investment withdrawal.
    detected = domain(n)
    if (
        topic == "JOB"
        and detected == "INVEST"
        and vi.hit(n, REMOVE)
        and vi.hit(n, r"coc|giu viec|tuyen|tien ung|nguoi thu huong|giu cho|tai khoan thu")
        and not vi.hit(n, r"dau tu|san|lai suat|rut tien|phi rut|gop von")
    ):
        detected = topic
    drop = topic == "RECOVERY" and vi.hit(n, _DROP_FACT)
    if detected not in (None, topic) and not (drop and detected == "INVEST"):
        return blank
    if topic in SLOTS:
        prior = {}
        for fact in facts:
            if fact["topic"] != topic or fact["object_key"] != "A":
                return blank
            slot = next((i for i, codes in enumerate(SLOTS[topic]) if fact["code"] in codes), None)
            if slot is None or slot in prior:
                return blank
            prior[slot] = fact["code"]
        if topic == "JOB":
            status, changes = _job(line, prior, question)
        else:
            status, changes = _financial_edit(n, topic, prior) or (None, [])
        if status:
            return {"status": status, "changes": changes}
    one = _single(line, topic, facts, question)
    return {"status": "preview", "changes": [one]} if one else blank


def propose(line, topic, facts, question=None):
    """A single-write caller must never silently discard the second intent."""
    edits = interpret(line, topic, facts, question)["changes"]
    return edits[0] if len(edits) == 1 else None
