"""VN-SCOPE-5 local simulator. Never call a service or mutate P1 during a turn."""

import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V4 = runpy.run_path(str(HERE.parent / "vn_scope4/agent.py"))
ctx = runpy.run_path(str(HERE / "context.py"))
sig = ctx["sig"]
Objects = runpy.run_path(str(HERE / "objects.py"))["Objects"]
other = runpy.run_path(str(HERE / "other_topics.py"))
engine = runpy.run_path(str(ROOT / "src/phisinglenai/knowledge/hybrid.py"))
KB = ROOT / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5"
kb, env, dev = (V4[k] for k in ("kb", "env", "dev"))
words, has, rx = V4["words"], sig["has"], sig["rx"]
lex = json.loads((KB / "lexicon.json").read_text(encoding="utf8"))
if lex["edition"] != engine["RELEASE"]:
    raise ValueError("lexicon mismatch")
aliases = {**V4["config"]["aliases"], **lex["aliases"]}
alias_re = env["pattern"](aliases)
bindings = {
    code: env["pattern"](map(words, phrases))
    for code, phrases in json.loads((KB / "bindings.json").read_text(encoding="utf8")).items()
}
index = engine["Hybrid"](KB, offline_fixture=True)
FOCUS = engine["PRIORITY"]
topics = {topic: env["pattern"](map(words, values)) for topic, values in lex["extend"].items()}
exclude = {topic: env["pattern"](map(words, values)) for topic, values in lex["exclusions"].items()}
fields = {
    topic: [env["pattern"](map(words, values)) for values in slots]
    for topic, slots in lex["target"].items()
}
state_topic = {code: topic for topic in kb for code in kb[topic]["states"]}
for code, card in index.cards.items():
    if state_topic[code] != card["topic"]:
        raise ValueError("card out of scope")
SAFE_QUOTE = re.compile(r'“[^”]*”|"[^"]*"|‘[^’]*’|«[^»]*»')
ORIGIN = {
    "INVEST": r"san|moi gioi|gop von|dau tu|chung khoan|lenh rut|rut lai|rut von|rut loi|rut tu app|app bao rut",
    "JOB": r"viec|tuyen|nhiem vu|lam don|ca lam|giu ca|cong tac vien|kiem tien|ung truoc|tien ung|giao viec",
    "RECOVERY": r"bi (?:lua|gat|chiem doat)|tien mat|tien (?:da |bi )?mat|do[i] ho|truy tien|go tien|cuu tien|"
    r"lay lai tien|thu hoi|truy vet|doi (?:ho|lai|tien)|lay tien ve|nhan doi|keo lai",
}
OFFER = rx(
    r"(?:bao|xin|muon|yeu cau|doi|de nghi|hoi|nho|keu|giuc) (?:\w+ ){0,5}(?:cap quyen|mo quyen|cho phep|dieu khien|ung|tra phi|gui phi|chuyen phi)"
)
CURRENT = rx(r"^(?:quay lai|ve lai|noi tiep|tro lai|chuyen sang|chuyen qua|doi sang)|doi chu de")
QUESTION_VERB = rx(
    r"^(?:co |vui long |ban |ban oi |bay gio |gio |anh |chi |cho |nho |co oi |vay |cau |chu |bac |"
    r"co the |xin |hay |lam on |giup |tui |em |m |minh |toi |to |tau |e |con |chau |cho minh |"
    r"anh chi |gio thi |sau do |the |ok |va |nhu vay |ban co the |sau khi sua thi )*"
    r"(?:chot|nhac|goi y|tom|ke lai|noi gon|noi lai|ghi gon|liet ke|tong hop|diem lai|nhin lai|goi gon|"
    r"huong dan|tu van|cho biet|noi xem|xem lai|coi lai|chi giup|gom|bao lai|viet gon|viet lai)"
)
DIRECT_ASSERTION = rx(
    r"(?:toi|tui|em|minh|to|tau|chau|con|m) (?:da|vua|lo|trot|chua|khong) "
    r"(?:tra|chuyen|gui|ung|nop|cho|cap|mo|dong|cai|tai|bam|nhan|quet|duyet)"
)


def expand(s):
    s = re.sub(
        r"\b1 (?=phan|phần|nửa|nua|nguoi|người|kien|kiện|gói|goi|thung|thùng|đơn|don|ít|it)", "một ", s
    )
    s = dev["count"].sub(lambda m: "một" if m[1] == "1" else "hai", s)
    return alias_re.sub(lambda m: aliases[m[0]], s)


def scope_text(s):
    # Preserve the distinction between khoản rút (withdrawal) and khoan rút (don't retract).
    s = re.sub(
        r"\b(?:đưa em(?! xem| coi)|kê khai|thiết kế|sổ kê|sao kê|cách kê|thi kể|kể chuyện|kế bên|kế tiếp|liệt kê)\b",
        "dấuhiệu",
        s,
    )
    n = words(s)
    if not re.search(
        r"\bkhoan (?:rút|rut) (?:lại |lai )?(?:ý|y|câu|cau|lời|loi|phần|phan|thông tin|thong tin)\b", s
    ):
        n = re.sub(r"\bkhoan rut\b", "lenh rut", n)
    return re.sub(
        r"\b(?:yeu cau|bao co|tham gia|hinh anh|gui anh|chup anh|nhan anh|hinh chup|hinh minh hoa)\b",
        "dauhieu",
        n,
    )


def identify(n, prior, signals, hit):
    """Choose a domain before reading any slot. Ranks can nominate an ambiguous domain only."""
    _, cues, reliable, ev = signals
    filtered = {k for k in FOCUS if exclude[k].search(n)}
    explicit = (reliable | {k for k in FOCUS if topics[k].search(n)}) - filtered
    anchors = {k for k in FOCUS if has(n, ORIGIN[k])} - filtered
    core = {k for k, pattern in other["CUES"].items() if has(n, pattern)}
    if prior and not V4["focus_change"].search(n):
        if (
            "RECOVERY" in explicit
            and prior in {"JOB", "INVEST"}
            and has(n, r"nhom khac|ben khac|dich vu|nguoi khac|sau do|bay gio|gio co")
            and has(n, r"thu hoi|lay lai tien|doi tien|truy vet")
        ):
            return "RECOVERY"
        return prior
    if (
        "RECOVERY" in explicit
        and "RECOVERY" in anchors
        and has(
            n, r"thu hoi|lay lai|go tien|doi tien|hoi phi|tien bi lua|tien bi gat|doi lai|nhan doi|truy vet"
        )
    ):
        return "RECOVERY"
    if (
        "TRAVEL" in core
        and has(n, r"dat phong|dat cho|cho nghi|khach san")
        and not has(n, r"tuyen|nhan viec|lam them|xin viec")
    ):
        return "TRAVEL"
    if (
        "PUBLIC" in core
        and has(n, r"app|phan mem|ung dung|dinh danh|quyen")
        and not has(n, "dich vu thu hoi")
    ):
        return "PUBLIC"
    if "TRAVEL" in core and "JOB" in explicit and not has(n, ORIGIN["JOB"]):
        return "TRAVEL"
    if has(n, r"tuyen sinh|hoc bong") and "EDU" in core:
        return "EDU"
    if (
        "LOAN" in core
        and has(n, r"vay (?:tien|von|ngan hang)|nguoi vay|duyet vay|khoan vay|dung ten vay|giai ngan")
        and not has(n, r"dau tu|dich vu thu hoi")
    ):
        return "LOAN"
    if (
        not filtered
        and has(n, r"moi rut (?:loi|lai|von)|moi cho rut|moi duoc rut")
        and has(n, "thue|phi|rieng")
    ):
        return "INVEST"
    if (
        "SHOP" in core
        and has(n, "tien hang|tien tra lai|hoan|doi tra|tra lai|tien ve vi|nhan lai du|nhan lai mot phan")
        and not has(n, r"ung tuyen|nhan viec|phi thu hoi")
    ):
        return "SHOP"
    if len(explicit & anchors) == 1:
        return next(iter(explicit & anchors))
    if len(explicit) == 1 and not (explicit == {"RECOVERY"} and not anchors):
        return next(iter(explicit))
    if len(explicit) > 1:
        return None
    if "DELIVERY" in core and has(n, r"ma|kien|van don|shipper") and "REWARD" not in core:
        return "DELIVERY"
    for t in ("REWARD", "SHOP", "SOCIAL", "PUBLIC", "EDU", "TRAVEL", "DELIVERY", "BANK"):
        if t in core and (ev[t] or len(core) == 1):
            return t
    if hit.codes:
        chosen = index.topic[hit.codes[0]]
        if chosen in anchors and has(n, r"phi|tien|vi|tai khoan|tuyen|nhan viec|thu hoi|dieu khien|rut"):
            return chosen
    result = V4["resolve"](n, set(cues), reliable, ev)
    if result in FOCUS and (result in filtered or result not in anchors | explicit):
        return None
    return result


def extract(topic, n, evidence, hints):
    if topic in FOCUS:
        hard, weak = sig["facts"](topic, n, evidence[topic])
        for code in hints:
            if code not in bindings or not bindings[code].search(n):
                continue
            if code in {"FEE_UNPAID", "FEE_SENT"} and has(
                n, r"dau tien|tien bi lua lan dau|ho chuyen|ho gui|ho tra|tra lai|phi tra lai"
            ):
                continue
            if code in {"ACCESS_DENIED", "ACCESS_GIVEN"} and not has(
                n, r"dieu khien|tu xa|truy cap|vao may|thao tac|tu re chuot|remote|quyen|bam ho"
            ):
                continue
            if (
                code in {"SAME", "CHANGED"}
                and has(n, r"lien lac|so dien thoai|nhan luong")
                and not has(n, "nhan tien|thu huong|nhan coc")
            ):
                continue
            if code in {
                "CREDITED",
                "FEE_DEDUCT",
                "FEE_EXTRA",
                "FEE_SENT",
                "ACCESS_GIVEN",
                "PART_PAID",
                "CHANGED",
            } and not sig["affirmed"](n, bindings[code].pattern, order=code != "FEE_EXTRA"):
                continue
            weak.add(code)
        # The weaker lexicon is only available through retrieval. Never invent facts
        # just because a semantically similar topic or the opposite answer was ranked.
        approved = {
            c
            for c in set(hints) & weak
            if all(kb[topic]["states"][c]["slot"] != kb[topic]["states"][h]["slot"] for h in hard)
        }
        codes = hard | approved
    else:
        initial = V4["extract"](topic, n, evidence)
        codes = other["extra"](topic, n, initial.values() if initial is not None else evidence[topic])
        approved = set()
    result = {}
    for code in sorted(codes):
        slot = kb[topic]["states"][code]["slot"]
        if slot in result:
            return None, ()
        result[slot] = code
    return result, tuple(sorted(approved))


def removal(topic, n, current, last):
    # "Xóa ý về phí, giữ lại chuyện điều khiển" targets only the first clause.
    match = ctx["REMOVE"].search(n)
    target = n[match.end() :].strip() if match else n
    target = re.split(
        r"\b(?:vi vi|vi toi|vi minh|vi em|vi tui|boi vi|chi giu|giu lai|van giu|chi con|con phan|"
        r"giu nguyen|tru phan|de lai|ly do|do toi|nhung giu|con chuyen)\b",
        target,
    )[0]
    primary = {i for i, pattern in enumerate(fields.get(topic, ())) if pattern.search(target)}
    if topic == "JOB" and has(
        target, r"noi nhan|tai khoan|nguoi nhan|chu vi|chuyen cho|cho nhan|vi nhan|thu huong|noi thu"
    ):
        primary = {1}
    if topic == "JOB" and has(target, "nhan ung|cho cu|chu tai khoan|nhan coc|cho nhan"):
        primary = {1}
    candidates = primary or {
        i for i, pattern in enumerate(V4["attributes"][topic]) if pattern.search(target)
    }
    known = V4["collect"](target)[3][topic]
    if known:
        if not known <= set(current.values()):
            return None
        actual = {kb[topic]["states"][code]["slot"] for code in known}
        if not candidates:
            candidates = actual
        elif not actual <= candidates:
            return None
    if not candidates and has(target, r"vua|moi|cuoi|sau cung|vua roi|gan nhat"):
        candidates = {last}
    if len(candidates) != 1:
        return None
    slot = next(iter(candidates))
    return slot if slot in current else None


class Agent(V4["Agent"]):
    def __init__(self, strategy="hybrid"):
        super().__init__()
        if strategy not in engine["STRATEGIES"]:
            raise ValueError("strategy")
        self.strategy = strategy
        self.objects = Objects()
        self.trace = {}
        self.missing = None

    def ask(self, topic=None):
        self.pending = True
        return self.reply("CLARIFY", topic)

    def preview(self, *, authorized=False, current=False):
        """Single optional follow-up draft. Not a replacement for the locked scoring template."""
        if authorized is not True or current is not True or self.missing is None:
            return None
        topic, slot, result = self.missing
        hints = index.hints(result, topic, authorized=authorized, current=current)
        if self.pending and self.topic == topic and slot in (0, 1):
            for code in hints:
                if kb[topic]["states"][code]["slot"] == slot:
                    return index.cards[code]["question"]
        return None

    def step(self, text):
        self.missing = None
        self.trace = {
            "status": "SKIP",
            "top": [],
            "dense": [],
            "sparse": [],
            "eligible": [],
            "grounded": [],
            "used": [],
            "profiles": 0,
        }
        if not isinstance(text, str):
            return self.reply("BLOCK")
        s = unicodedata.normalize("NFC", text.casefold()).strip()
        if (
            len(s) > 500
            or not s
            or any(unicodedata.category(x) == "Cf" for x in s)
            or re.search(r"https?://|www\.|@|[<>]|^[=+]|[\x00-\x08]", s)
        ):
            return self.reply("BLOCK")
        for view in (words(s), env["fold"](s), words(expand(s))):
            if V4["unsafe"].search(view) or V4["v3"]["unsafe"].search(view) or env["blocked"].search(view):
                return self.reply("BLOCK")
        s = expand(s)
        if re.search(r"\d", s):
            return self.reply("BLOCK")
        if len(re.findall(r"[,;.!…\n]+", s)) > 12:
            return self.ask()
        if any(ch in s for ch in '“”"‘’«»'):
            clean = SAFE_QUOTE.sub(" ", s)
            if has(words(clean), r"(?:toi|tui|em|minh|m|to|e|tau) (?:khong|chua) (?:chac|ro|biet|nho|dam)"):
                return self.ask()
            if any(ch in clean for ch in '“”"‘’«»') or not V4["contrast"].search(clean):
                return self.reply("OTHER")
            s = V4["contrast"].split(clean)[-1]
        n = words(s)
        scope = scope_text(s)
        retract = bool(ctx["REMOVE"].search(n))
        if (
            has(n, "rut loi")
            and not has(n, "rut lai loi|rut loi vua|rut loi da noi|rut loi noi")
            and (
                "rút lợi" in s
                or has(n, "moi rut loi|rut loi nhuan|rut loi tren|rut loi tu|tien loi|tien thue|san|dau tu")
            )
        ):
            retract = False
        if ctx["CANCEL"].search(n) or (
            retract and has(n, r"khong muon|dung xoa|khoan da|dung rut|khoan rut lai")
        ):
            return self.ask()
        change = bool(ctx["FIX"].search(n) or V4["correct"].search(n))
        recall = bool(
            self.topic
            and not retract
            and (
                ctx["QUESTION"].search(n)
                or QUESTION_VERB.search(n)
                or V4["question"].search(n)
                or env["repeat"].fullmatch(n)
            )
        )
        keys = ctx["objects"](n, s)
        if len(keys) > 1:
            return self.ask()
        if (
            has(n, r"(?:ho|ben do|nguoi ta|ben kia) (?:vua |co )?nhac (?:den|toi)")
            and not DIRECT_ASSERTION.search(n)
            and not retract
            and not has(n, r"chua ro|khong ro|chua chac|khong chac|khong dam|chua dam")
        ):
            return self.reply("OTHER")
        personal_doubt = has(
            n,
            r"(?:khong|chua|hong|chx) (?:nho|chac|dam chac|ro|xac nhan|biet|dam noi|the noi|xac dinh)|phan van|doan la|hinh nhu",
        )
        if personal_doubt and not retract and (not QUESTION_VERB.search(n) or DIRECT_ASSERTION.search(n)):
            recall = False
        if (
            recall
            and not ctx["FIX"].search(n)
            and (
                QUESTION_VERB.search(n)
                or (
                    not DIRECT_ASSERTION.search(n)
                    and (
                        "?" in s
                        or has(
                            n,
                            r"nhac|tom|gom|chot|luu y|tinh hinh|tong hop|can kiem tra|can xem lai|nen xac minh|can lam gi|lam gi|huong dan|buoc toi|tu van",
                        )
                    )
                )
            )
        ):
            if has(
                n,
                r"chuyen cua nguoi khac|khong nho (?:cai|nhom|lan|vu) nao|mot trong hai|nhac ho nguoi khac",
            ):
                return self.ask()
            key = next(iter(keys), self.active)
            known = self.events.get((self.topic, key))
            if not known or not known["slots"] or self.pending:
                return self.ask()
            self.active = key
            return self.reply("ANSWER")
        role = self.topic
        if role is None:
            if has(n, r"quet ma|qr|dang nhap") and has(n, "goi|xac nhan|hoi truc tiep|phu nhan"):
                role = "SOCIAL"
            elif has(n, r"ho so|tuyen sinh|hoc bong|nhap hoc"):
                role = "EDU"
            elif has(n, r"hop dong vay|vay tien|dung ten vay"):
                role = "LOAN"
        if (role in FOCUS or not role) and has(
            n,
            r"^(?:cau|chu|di|anh|bac|me|bo|chi|em gai|em trai|ba|ong|ba ngoai|co) (?:toi|tui|minh|em|to) (?:cung |vua |da |moi |chua |lo |trot )*(?:chuyen|gui|dong|tra|ung|nop|cap|cho ho|nhan viec|dau tu|rut)",
        ):
            return self.reply("OTHER")
        if not role and has(n, r"dang ky lop|nop ho|hoc bo tuc|hoc nghe|nop giup|hoc phi"):
            role = "EDU"
        if not role and has(n, r"bao chua nhan|bao chua thay|so phu|lenh chuyen|nhan khoan chuyen"):
            role = "BANK"
        if not role and has(n, r"phu nhan|binh chon|quet qr|quet ma"):
            role = "SOCIAL"
        if ctx["foreign"](scope, role) and not personal_doubt:
            pivot = list(ctx["PIVOT"].finditer(n))
            if not pivot or has(n, r"^con em (?:toi|tui|minh)"):
                return self.reply("OTHER")
            n = n[pivot[-1].start(1) :]
            if ctx["foreign"](n, self.topic):
                return self.reply("OTHER")
            s = scope = n
            keys = ctx["objects"](n, s)
            if len(keys) > 1:
                return self.ask()
            retract = bool(ctx["REMOVE"].search(n))
            change = bool(ctx["FIX"].search(n))
        uncertain = bool(
            ctx["UNCERTAIN"].search(scope)
            or V4["doubt"].search(scope)
            or dev["doubt"].search(scope)
            or V4["v3"]["timing"].search(scope)
        )
        if has(scope, "muon hoi lai|muon hoi ve") and not personal_doubt:
            uncertain = False
        if (
            role == "SOCIAL"
            and has(n, "phu nhan|khong (?:he )?nho (?:toi|tui|em|minh)|chua he nho")
            and not has(n, "chua chac|khong chac|(?:toi|em|minh|tui|to) khong nho")
        ):
            uncertain = False
        if has(
            n,
            r"tai khoan nhan luong|doi so nhan luong|thu hoi (?:thu|tin nhan|email|dat)|dieu khien (?:tivi|ti vi|dieu hoa|may lanh)",
        ) and not has(n, r"nhan coc|thu coc|nhan tien ung|tai khoan nhan ung"):
            return self.reply("OTHER")
        query = index.rank(n, strategy=self.strategy)
        self.trace.update(
            status=query.status,
            top=list(query.codes),
            sparse=list(query.sparse),
            dense=list(query.dense),
            profiles=len(query.profiles),
        )
        found = V4["collect"](s)
        topic = identify(n, self.topic, found, query)
        if not topic:
            return self.ask()
        key = self.objects.resolve(topic, n, self.active if topic == self.topic else "A", keys)
        if key is None:
            return self.ask(topic)
        before = self.events.get((topic, key))
        slots = before["slots"].copy() if before else {}
        if self.topic is None:
            self.topic = topic
        if (
            before
            and has(n, r"(?:ho so|don|viec|du an|may|vu|nhom|lenh|dot|lan) (?:khac|kia)\b")
            and not keys
            and not (retract or change or recall or topic != self.topic)
        ):
            return self.ask()
        if retract:
            if self.pending or not before or "?" in s:
                return self.ask()
            tail = n[ctx["REMOVE"].search(n).start() :]
            target = re.split(
                r"\b(?:giu|con phan|phan con lai|vi toi|vi minh|boi vi|do em|do toi)\b", tail
            )[0]
            if has(target, r"khong chac|dinh rut|muon hoi|neu|dung bo|chua ro nen"):
                return self.ask()
            section = next(
                (part for part in re.split("[,.;]", s) if ctx["REMOVE"].search(words(part))), None
            )
            selected = removal(topic, words(section) if section else n, slots, before["last"])
            if selected is None:
                return self.ask()
            del slots[selected]
            self.events[topic, key] = {"slots": slots, "last": None, "past": False}
            self.topic, self.active, self.pending = topic, key, False
            return self.reply("RETRACT")
        hints = index.hints(query, topic, current=True, authorized=True)
        self.trace["eligible"] = list(hints)
        implicit_question = has(
            n, r"gio sao|phai lam sao|gio lam sao|can lam gi|lam sao day|nen lam gi|khong nhuc nhich"
        )
        if topic in FOCUS and has(
            n,
            r"(?:nguoi tuyen|ben tuyen|ho|nguoi do|ben do|nhom do|san) (?:noi|bao|khang dinh|cho rang) (?:rang |la )?(?:toi|minh|tui|em) (?:da|vua|chua)",
        ):
            return self.ask(topic)
        if topic in FOCUS and has(
            n,
            r"dinh (?:gui|nop|cap|dong|chuyen|tra|mo|cho|ung)|tinh (?:ung|nop|chuyen|gui|tra)|chua kip quyet|du kien|du dinh|moi chi tinh",
        ):
            return self.ask(topic)
        if (
            uncertain
            or ("?" in s and not implicit_question)
            or has(n, r"da tat quyen|da thu hoi quyen|ngat ket noi|da go quyen|chua co y dinh")
        ):
            if not keys and topic == self.topic and not ctx["foreign"](n, topic):
                named = {i for i, p in enumerate(fields.get(topic, ())) if p.search(n)}
                if len(named) == 1:
                    self.missing = (topic, next(iter(named)), query)
            return self.ask(topic)
        if change and re.search("[,.;]", s):
            parts = [part.strip() for part in re.split("[,.;]", s) if part.strip()]
            if (
                parts
                and ctx["FIX"].search(words(parts[0]))
                and len(parts) > 1
                and not has(words(parts[0]), "dieu khien|truy cap|cap quyen|cho phep")
            ):
                tail = " ".join(parts[1:])
                if has(
                    words(tail),
                    "da|chua|khong|van|doi|thay|roi|rut|go|thu|nhan|tien|thu hoi|cho|tren|bam|moi|lien he|giu",
                ):
                    n = words(tail)
                    found = V4["collect"](tail)
        delta, accepted = extract(topic, n, found[3], hints)
        if delta is None:
            return self.ask(topic)
        if not delta:
            if (
                topic == "RECOVERY"
                and has(n, r"(?:dieu khien|truy cap|thao tac|vao may)")
                and has(n, r"xin|de nghi|muon|yeu cau")
            ):
                return self.ask(topic)
            if has(n, "nhac den|thong bao ve|hoi lai can|nhan (?:toi|em|minh|tui) chuyen"):
                return self.reply("OTHER")
            if (keys or recall or CURRENT.search(n)) and slots and not self.pending and not change:
                self.active, self.topic = key, topic
                return self.reply("ANSWER")
            if (
                change
                or not self.events
                or OFFER.search(n)
                or has(
                    n,
                    r"khong phai|chua chac|doi tuong khac|doi y|khong dung|da huy|khong con|"
                    r"(?:da|vua|moi|chua|khong) (?:chuyen|nop|tra|dong|gui|cho|cap|cai|bam|quet|ung|nhan|bat|thay doi|doi|rut|giao|hoan)",
                )
            ):
                return self.ask(topic)
            return self.reply("OTHER")
        if not before and len(self.events) >= 6:
            return self.ask(topic)
        past = bool(ctx["PAST"].search(n) and not ctx["NOW"].search(n))
        updated = []
        for slot, code in delta.items():
            prev = slots.get(slot)
            if prev and prev != code:
                if past and not before["past"] and not change:
                    return self.reply("OTHER")
                if not (change or ctx["NOW"].search(n) or before["past"] or (prev, code) in V4["progress"]):
                    return self.ask(topic)
            if prev != code:
                updated.append(slot)
            slots[slot] = code
        if {"GRANTED", "DOWNLOADED"} <= set(slots.values()):
            return self.ask(topic)
        supported = index.grounded(query, topic, set(delta.values()), authorized=True, current=True)
        if not set(accepted) <= set(supported):
            return self.ask(topic)
        self.objects.remember(topic, key, n)
        self.trace["grounded"] = list(supported)
        self.trace["used"] = list(accepted)
        self.events[topic, key] = {
            "slots": slots,
            "last": updated[0] if len(updated) == 1 else None,
            "past": past,
        }
        self.topic, self.active, self.pending = topic, key, False
        return self.reply("ANSWER")


if __name__ == "__main__":
    strategy = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
    diagnostic = sys.argv[2:] == ["--trace"]

    def guard(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)

    sys.addaudithook(guard)
    bot = Agent(strategy)
    for line in sys.stdin.buffer:
        item = json.loads(line)
        if item is None:
            bot = Agent(strategy)
        elif isinstance(item, str):
            reply = bot.step(item)
            data = [reply, bot.trace] if diagnostic else reply
            print(json.dumps(data, ensure_ascii=True), flush=True)
        else:
            raise ValueError("user text only")
