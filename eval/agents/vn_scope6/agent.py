"""VN-SCOPE-6. Test-only Vietnamese event revisions. Does not import an evaluation set."""

import copy
import hashlib
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = runpy.run_path(str(HERE.parent / "vn_scope5_1/agent.py"))
P = runpy.run_path(str(ROOT / "src/phisinglenai/knowledge/embedding_provider.py"))
R = runpy.run_path(str(ROOT / "src/phisinglenai/agents/revision_reducer.py"))
V = runpy.run_path(str(HERE / "revision_vi.py"))
F = runpy.run_path(str(HERE / "facts_vi.py"))
BASE, env, kb, words, ctx, FOCUS = (
    OLD[key] for key in ("BASE", "env", "kb", "words", "ctx", "FOCUS")
)
rx, has, Revision, Patch = V["rx"], V["has"], R["Revision"], R["Patch"]
KB = BASE["KB"].parent / "scope6"
meta = json.loads((KB / "provider.json").read_text(encoding="utf8"))
catalog = P["corpus"](BASE["KB"])
space, bundle = P["gemini"](BASE["KB"])
if (
    meta["mode"] != "OFFLINE_PROFILE_ONLY"
    or meta["space"] != P["asdict"](space)
    or meta["corpus"] != P["CORPUS_PIN"]
    or meta["schema"] != P["VERSION"]
):
    raise ValueError("provider identity mismatch")
raw_edits = (KB / "edits.json").read_text(encoding="utf-8-sig")
if (
    hashlib.sha256(raw_edits.encode()).hexdigest()
    != "4cd6bd92b661fb1e1c1681318f78be105e785d41909ea2b60ae5302eb734f033"
):
    raise ValueError("unapproved revision vocabulary")
raw_prompts = (KB / "clarification.json").read_text(encoding="utf-8-sig")
if (
    hashlib.sha256(raw_prompts.encode()).hexdigest()
    != "0d1904789981276ea082fc39d248e8f7d85db8404d959b26fb930f2ed8dbf0a7"
):
    raise ValueError("unapproved clarification bank")
prompts = json.loads(raw_prompts)
lex = json.loads(raw_edits)
if (
    lex["edition"] != "VN-SCOPE-6"
    or lex["status"] != "DRAFT_LOCAL"
    or lex["fields"].keys() != kb.keys()
    or lex["signals"].keys() != OLD["index"].cards.keys()
):
    raise ValueError("wrong KB scope")
resolver = V["Resolver"](lex, words)
schema = {t: {k: v["slot"] for k, v in cfg["states"].items()} for t, cfg in kb.items()}
fields = {
    code: V["vocabulary"](map(words, phrases))
    for code, phrases in lex["signals"].items()
}
progress = BASE["V4"]["progress"]
D = OLD["D"]
incompatible = (("GRANTED", "DOWNLOADED"),)
SELF = V["PERSON"]


def make_index(selected, snapshot, pin):
    index = P["mount"](OLD["index"], catalog, selected, snapshot, pin=pin)
    for code, phrases in lex["signals"].items():
        ids = OLD["questions"].signals[code]["profiles"]
        for phrase in phrases:
            index.aliases[tuple(BASE["engine"]["fold"](phrase).split())].update(ids)
    index.longest = max(map(len, index.aliases))
    return index


INDEX = make_index(space, bundle, meta["pin"])


def explicit_self(n):
    return has(
        n,
        rf"(?:rieng|con|ve phan|con ve|nhung|tuy nhien|chu|con cua|trong khi|phan cua|thuc te|chinh) {SELF}|(?:don|khoan|ho so|viec|giao dich|may) (?:nay )?cua {SELF}",
    )


def alias_text(text):
    raw = unicodedata.normalize("NFC", text.casefold()).strip()
    raw = re.sub(r"\brút (?:lãi|lợi)\b", "rút vốn", raw)
    raw = re.sub(r"\bkhoản rút\b", "lệnh rút", raw)
    for source, replacement in (
        ("bộ phận", "phòng ban"),
        ("bộ hồ sơ", "bản hồ sơ"),
        ("bộ máy", "dàn máy"),
        ("chiếc dù", "chiếc ô"),
        ("mặc dù", "tuy"),
        ("được nêu", "được nhắc"),
    ):
        raw = raw.replace(source, replacement)
    raw = re.sub(r"\b(?:nuôi|chăn) bò\b", "chăn gia súc", raw)
    raw = re.sub(
        r"^nhờ bạn (?=(?:nói|nhắc|tóm|xem|kể|tư vấn|đánh giá|giúp|cho|xét|đọc|chốt) )",
        "xin bạn ",
        raw,
    )
    expanded = BASE["expand"](raw)
    return expanded, words(expanded)


def time_change(n):
    return bool(
        OLD["TIME"].search(n)
        or ctx["NOW"].search(n)
        or has(
            n,
            r"ve sau|sang hom sau|tinh den|sau (?:mot|vai)|hien gio|toi qua|sang ra|qua (?:sang|chieu|toi)|den (?:sang|trua|chieu|toi)|buoi (?:trua|toi)|hom sau|luc sau|tiep theo|vua doi|tu bay gio|sang ngay|sang ni|trua ni|gio da|gio thi|luc nay|tinh toi",
        )
    )


def hearsay(n):
    n = n.replace("ngoai hoi", "tien te")
    if has(
        n,
        r"^(?:nghe|nghe tu|nghe thay|tui nghe|toi nghe|em nghe) (?:mot |co |chu )?(?:anh|chi|bac|co|chu|ban|ong|ba|nguoi) (?:\w+ ){0,5}(?:ke|khoe|noi|bao|tam su)",
    ) and not explicit_self(n):
        return True
    if has(
        n,
        r"(?:cho|dua|gui) (?:em |toi |tui |minh |xem ){0,3}(?:phieu|chung tu|hoa don|hinh chup|anh chup) (?:\w+ ){0,5}cua (?:chu|anh ay|chi ay|ho|no|co ay|chi do|ban ay)",
    ) and not has(n, rf"(?:rieng|con|nhung) {SELF} (?:thi |lai )?(?:da|chua|khong)"):
        return True
    if has(
        n, r"^co nguoi nhan (?:lay lai|truy tim|tim lai|ho tro|thu hoi|doi lai)"
    ) and has(n, rf"{SELF} (?:chua|da|bi|khong|vua)"):
        return False
    if has(n, r"(?:tai khoan|vi|noi nhan) .{0,24}dung ten nguoi khac") and not has(
        n, r"nguoi khac (?:ke|khoe|noi)|cua (?:ban|anh|chi|no|ho)"
    ):
        return False
    if has(
        n,
        r"(?:trong|xem|coi|doc|tren) (?:mot |doan |cai )?(?:bai chia se|tin chia se|bai ke|bai huong dan|binh luan|dien dan|bai review)|(?:nhan vien|thanh vien|ban|ung vien|chu ho) khac (?:noi|ke|cho xem)|(?:no|co ay|anh ay|chi ay|ban ay|ban toi|ban em|ong ay|chu|anh|chi) (?:con |vua |moi )?(?:dua|gui|cho) (?:them |em |toi |tui |minh |xem ){0,4}(?:doan chat|tin nhan cua|anh chup cua|phieu .* cua|hoa don .* cua)|(?:ben|ke|gan|canh|chung cho voi|cung cho voi) (?:toi|tui|em|minh|to) (?:bao|ke|noi|khoe)|(?:quan ly|nguoi tuyen|anh chu|chu quan) (?:co |vua |moi )?(?:nhan|nhac|doi) (?:em|toi|tui|minh|to) (?:vu |chuyen |ve )?(?:nop|dua|chuyen|tra) (?:them|tiep|not)",
    ) and not explicit_self(n):
        return True
    if has(
        n,
        rf"(?:ban|anh|chi|di|chu|dong nghiep|nguoi quen) {SELF} (?:nho|bao|keu|yeu cau|noi)|(?:nguoi trong nhom|dong nghiep|ban cung|ban ben|ban toi|ban em|nguoi khac|ben do|ho) (?:\w+ ){{0,4}}(?:ke|khoe|noi|bao) (?:la |rang )?(?:chinh )?{SELF} (?:da|chua|vua)",
    ):
        return True
    if has(
        n,
        r"(?:tai khoan|vi|cho|nguoi thu|nguoi nhan|dau nhan|chuyen cho) (?:cua )?nguoi khac",
    ) and not has(n, r"nguoi khac (?:ke|noi|khoe|bao)"):
        return False
    if has(
        n,
        r"(?:toi|em|tui|minh|to|con|chau) (?:hoi|noi|ke) (?:ho|giup|thay) (?:ong|chi|anh|ba|chau|cau|ban|em|di|chu|me|bo|nguoi)",
    ):
        return True
    if has(n, r"(?:tai khoan cua ho|vi cua ho)") and has(
        n, r"tien (?:toi|em|minh|tui) (?:da )?chuyen|nguoi nhan|ben nhan"
    ):
        return False
    if has(
        n,
        r"trong tin (?:tuyen|nhan) mau|co doan ung vien|ke ve khach|vi du thoi|nguoi trong nhom noi|^nguoi ta yeu cau|^ho hen mai|mau tin|chi la minh hoa|dang doc lai|phan danh gia|o phan binh luan",
    ):
        return True
    if has(
        n,
        r"^(?:nho ban|dua ban|dua chung|chi|co|anh|mot nguoi|mot chi|mot anh|ba|ong|nguoi) (?:\w+ ){0,6}(?:ke|khoe)|(?:day tro|ngoi canh|chung xom|ben canh|nho ban|nguoi khac|ben nha ho) (?:\w+ ){0,3}(?:noi|ke|khoe)|co nguoi (?:khac )?(?:noi|ke|khoe)",
    ) and not explicit_self(n):
        return True
    if has(n, V["REPORT"]) and not explicit_self(n):
        return True
    if has(
        n,
        r"^co nguoi (?:tren|o|trong|nhan|noi|ke|dang)|^(?:mot |may |moi )?nguoi (?:tren|trong|o) (?:hoi|nhom|dien dan|lop|to)|^(?:anh|chi|di|chung|co|o|ong|chu|cau) (?:cung|canh|ben|trong|o|di cung) (?:\w+ ){0,4}(?:ke|khoe|noi|chia se)|^noi ho|giup nguoi khac|hoi ho|vi du thoi|tin mau|doan vi du",
    ):
        return not explicit_self(n)
    return False


def question(n):
    return has(n, V["SUMMARY"]) or has(
        n,
        r"chi (?:muon )?(?:nghe|noi|xem|hoi) lai|tinh hinh (?:hien tai|sau khi|toi nay)|co gi (?:can|dang)|khuyen (?:toi|em|to|minh|tui)|con (?:nhung )?(?:gi|y nao)|cho (?:em|minh|toi|to|tui) (?:loi khuyen|y kien)|noi sao|sao (?:day|ta|roi|ban)|ra rang|nhu ri|may y|tinh sao|tinh den .{1,20} sao|can chu y|can lo|gio the nao|huong xu ly|buoc tiep|tinh tiep|can lam|tinh sao|nen lam|xu ly sao|dang o dau|ra sao|gio tinh|lam sao|xem lai .* voi|huong dan|giup .{1,45} voi$|danh gia .* the nao",
    )


def flag(n, topic, edit):
    if topic not in FOCUS:
        return False
    if topic in {"JOB", "RECOVERY"}:
        if has(
            n,
            rf"(?:ho|ben (?:do|tuyen|thu|dich vu|ho tro)|nguoi tuyen|chu viec) (?:da |moi |vua |co |se )*(?:gui|tra|chuyen|hoan|ung) (?:\w+ ){{0,6}}(?:cho|ve) (?:tai khoan |vi |cho )?(?:cua )?{SELF}",
        ) and not has(n, rf"(?:nhung|con|rieng|song) {SELF} (?:da|lo|chua|khong)"):
            return True
        if has(
            n,
            rf"(?:ho|ben tuyen|nguoi tuyen|ben do|ben ho tro|nhom do|ben dich vu) (?:chi |moi |vua |nhan )*(?:bat|yeu cau|bao|keu|doi|nhac|hoi|de nghi|nho|xin) (?:phai |can |nen |la |se |hay |mau )*(?:{F['PAY']}|bat|mo|cap|cho phep|dong y)",
        ) and not has(
            n,
            rf"(?:{SELF}|nhung|song|con|tuy nhien) (?:van |da |moi |lo |trot )*(?:chua|khong|tu choi|{F['PAY']}|dong y|bam|cap|bat|mo|cho|chap nhan)",
        ):
            return True
        if has(
            n,
            rf"{SELF} (?:khong|chua) (?:he |co )?(?:dong y|quyet dinh|cam ket) (?:de |la |se )?{F['PAY']}",
        ):
            return True
    if (
        topic == "JOB"
        and has(
            n,
            rf"{F['PAY']} (?:du|het|toan bo|tron) (?:tien |so |khoan )?(?:ung|coc|giu cho|giu ca)",
        )
        and not has(n, r"chua (?:ung|chuyen|nop|gui) (?:du|het)")
    ):
        return True
    if (
        topic in {"JOB", "RECOVERY"}
        and has(
            n,
            rf"(?:co )?(?:tin nhan|loi nhan|tin tuyen|tin gui|huong dan|thong bao) (?:chi |vua |ghi |co |moi )*(?:bao|keu|doi|yeu cau|nhac|can|bat) (?:{SELF} )?(?:phai |nen |can )?(?:{F['PAY']}|cap|bat|mo|bam|cho|dong y|chap nhan|de)",
        )
        and not has(n, rf"(?:nhung|con|song|va) {SELF} (?:da|lo|chua|khong|tu choi)")
    ):
        return True
    if (
        topic in {"JOB", "RECOVERY"}
        and has(
            n,
            rf"(?:ho|nguoi tuyen|nguoi do|ben (?:do|tuyen|kia|ho tro)|nhom do|nhan vien) (?:vua |moi |chi |nhan )*(?:goi y|yeu cau|bao|keu|nhac|noi|de nghi|xin|muon|bat|doi|nho|nhan|hoi|huong dan) (?:phai |la |rang |cho |chinh |doi )*{SELF} (?:nen |can |hay |mau |phai |se |da |vua )*(?:{F['PAY']}|cap|bat|mo|bam|cho|dong y|chap nhan|de)",
        )
        and not has(
            n,
            rf"(?:nhung|chu|ma|con|rieng|song|tuy nhien) {SELF} (?:da|lo|chua|khong|tu choi)|{SELF} (?:tu choi|khong cho|chua cho|chua nop|chua chuyen)",
        )
    ):
        return True
    if has(n, r"anh chup|xem anh") and has(n, r"chua kiem tra|chua doi chieu"):
        return True
    if has(
        n,
        r"^neu|gia su|dang dinh|trong vi du|chua (?:xac nhan|phan hoi|ra quyet dinh)|chi du kien|chua tung noi|khong he noi|chua he noi|khoan se",
    ):
        return True
    if has(
        n,
        rf"{SELF} (?:dang |moi |chi |chi moi )?(?:dinh|tinh|se|sap|chuan bi) (?:di |se )?(?:{F['PAY']}|cap|bat|mo|bam|cho(?: phep| ho)?|dong y|de ho)",
    ):
        return True
    if has(
        n,
        rf"(?:ho|nhom do|ben tuyen|nguoi tuyen|ben ho tro|san|ben do) (?:bao|noi|khai|khang dinh|hoi|yeu cau) (?:rang |chinh |la )*{SELF} (?:da|vua|tung|chua)",
    ):
        return True
    if has(
        n,
        r"^ho (?:gui|chuyen|tra|hoan) (?:lai |tien |phi |cong )*(?:cho|ve) (?:toi|tui|em|minh|to)|^ben dich vu .* (?:ve|cho) (?:toi|tui|em|minh|to)",
    ):
        return True
    return bool(
        has(
            n,
            r"(?:chua|khong|chang) (?:he |co |tung )?(?:gui|dong|tra|chuyen|ung|nop|dua) (?:them|tiep|not|dot sau)",
        )
        and not edit
    )


def segment_value(s, edit):
    """Resolve corrected value after a discourse boundary. Ignore quoted old proposition."""
    parts = [words(p) for p in re.split(r"[,;:…\n.!?]+", s) if words(p)]
    n = words(s)
    if not parts:
        return n
    if edit and len(parts) > 1:
        i = next((i for i, x in enumerate(parts) if has(x, V["EDIT"])), 0)
        if (
            i < len(parts) - 1
            and has(parts[i], r"khong phai .* dau$")
            or i < len(parts) - 1
            and not has(
                parts[i],
                r"khong doi|giu nguyen|van nhu|da chuyen|da gui|moi gui|khong chuyen|thuc nhan",
            )
            and len(parts[i].split()) <= 11
            and not has(parts[i], r"thuc ra .{4,}|chinh xac la .{3,}")
        ):
            n = " ".join(parts[i + 1 :])
    if "khong phai" in n and " ma " in n:
        tail = n.rsplit(" ma ", 1)[-1]
        if len(tail.split()) >= 3:
            n = tail
    if has(
        n,
        r"(?:chu |ch[o] )?khong phai (?:tu |la |da )?(?:chuyen|nop|tru|rut|gui|mua|dong|tra|cap|bat|cho|khau tru|thu|da|chua)",
    ):
        before = n.split("khong phai", 1)[0]
        if len(before.split()) >= 4:
            n = before
    if edit:
        for keyword in (
            "thuc ra",
            "dung ra",
            "that ra",
            "dung la",
            "thuc te",
            "chinh xac la",
            "hoa ra",
            "phai la",
        ):
            if (
                keyword in n
                and (tail := n.rpartition(keyword)[-1].strip())
                and len(tail.split()) >= 3
            ):
                n = tail
    return n


def positive_support(topic, n):
    if topic == "JOB" and F["paid"](n) and has(n, F["HALF"]):
        return True
    if topic == "RECOVERY" and (
        has(
            n,
            rf"{F['NEG']} (?:\w+ ){{0,3}}(?:cho|mo|bat|dong y|cap)|tu choi|bam huy|noi khong|khong cho",
        )
        or has(
            n,
            rf"{SELF} (?:da |trot |vua |lo |co )+(?:dong y|bam|cho|cap|bat|mo |tra phi|chuyen phi)",
        )
    ):
        return True
    return has(
        n,
        r"(?:tui|em|toi|to|t|m|minh|anh) (?:van )?chua (?:he |tung |co )?(?:chuyen|dua|gui|tra|ung|dat|coc|nop)",
    )


def facts(topic, n):
    if topic in FOCUS:
        return F["FOCUS"][topic](n)
    return F["controls"](topic, n)


def safe_weak(n, topic, hints, known):
    matches = OLD["validate_weak"](topic, n, hints, known) if topic in FOCUS else set()
    if topic in FOCUS and hints:
        _, weak = BASE["extract"](topic, n, BASE["V4"]["collect"](n)[3], hints)
        matches.update(code for code in weak if schema[topic][code] not in known)
    for code in hints:
        slot = schema[topic][code]
        if slot in known or not fields[code].search(n):
            continue
        if has(n, r"chua chac|se |gia su|vi du|co le|dinh|sap|chuan bi"):
            continue
        if code not in OLD["NEGATIVE"] and has(
            n, r"khong|chua|chang|cha|dau co|tu choi"
        ):
            continue
        if code in {"PART_PAID", "FEE_SENT", "ACCESS_GIVEN", "CREDITED"} and has(
            n,
            r"yeu cau|bao toi|keu toi|doi toi|hoi toi|ho noi|anh chup|chup man hinh|ho khang dinh|minh hoa",
        ):
            continue
        matches.add(code)
    return matches


class Agent:
    def __init__(self, strategy="hybrid", *, index=None):
        if strategy not in BASE["engine"]["STRATEGIES"]:
            raise ValueError("bad strategy")
        self.strategy = strategy
        self.index = INDEX if index is None else index
        self.core = OLD["Agent"]("rules")
        self.revisions = {}
        self.gaps = {}
        self.awaiting_drop = None
        self.unknown = False
        self.reason = "new"
        self.trace = OLD["empty"]()
        self.preview_args = None
        self.followup = None
        self.preview_bank = copy.copy(OLD["questions"])
        self.preview_bank.index = self.index

    @property
    def events(self):
        return self.core.events

    def rank(self, n, topic):
        rank = self.index.rank(n, strategy=self.strategy)
        hints = self.index.hints(rank, topic, current=True, authorized=True)
        self.trace.update(
            top=list(rank.codes),
            dense=list(rank.dense),
            sparse=list(rank.sparse),
            profiles=len(rank.profiles),
            eligible=list(hints),
            status=rank.status,
        )
        return rank, hints

    def preview(self, *, authorized=False, current=False, variant=0):
        if not self.preview_args:
            return None
        event, revision, slot, rank = self.preview_args
        state = self.revisions.get(event)
        if (
            not state
            or state.number != revision
            or self.gaps.get(event) != slot
            or event != (self.core.topic, self.core.active)
        ):
            return None
        return self.preview_bank.preview(
            rank,
            event[0],
            slot,
            state.slots(),
            authorized=authorized,
            current=current,
            variant=variant,
        )

    def other(self, why, topic=None):
        self.reason = why
        return self.core.reply("OTHER", topic)

    def ask(self, why, event, n="", target=None):
        self.reason = why
        topic = event[0]
        if topic and event in self.revisions:
            candidates = resolver.targets(topic, n)
            if target is None and len(candidates) == 1:
                target = next(iter(candidates))
            old = self.gaps.get(event)
            if why in {"ambiguous_removal", "unexplained_drop"} and old is None:
                self.awaiting_drop = event
            elif why not in {
                "unresolved_recap",
                "ambiguous_removal",
                "unexplained_drop",
            }:
                self.awaiting_drop = None
            if old is not None and target != old:
                target = old
            self.gaps[event] = target if target in (0, 1) else -1
            if (
                target in (0, 1)
                and topic in FOCUS
                and event == (self.core.topic, self.core.active)
            ):
                rank, _ = self.rank(n, topic)
                self.preview_args = (event, self.revisions[event].number, target, rank)
            if event != (self.core.topic, self.core.active):
                self.unknown = True
        else:
            self.unknown = True
        self.prepare_question(why, event, target)
        return self.core.reply("CLARIFY", topic)

    def prepare_question(self, why, event, target=None):
        """Local reviewed-preview path, separate from the signed fallback text."""
        topic = event[0]
        question_text = None
        if why in {"multiple_events", "confirm_switch", "capacity"}:
            question_text = prompts["generic"]["event"]
        elif why == "preserve":
            question_text = prompts["generic"]["cancel"]
        elif (
            why == "unresolved_recap"
            and event in self.revisions
            and not self.revisions[event].slots()
        ):
            question_text = prompts["generic"]["empty"]
        elif topic in FOCUS and event == (self.core.topic, self.core.active):
            bank = prompts["topics"][topic]
            if why in {"ambiguous_removal", "unexplained_drop"}:
                question_text = bank["withdraw"]
            elif target in (0, 1) and why != "unresolved_recap":
                choice = (
                    1
                    if why in {"conflict", "missing_target", "polarity"}
                    else (2 if why in {"hypothetical", "request_only"} else 0)
                )
                question_text = bank["slots"][target][choice]
        if (
            question_text
            and topic in FOCUS
            and event == (self.core.topic, self.core.active)
        ):
            self.followup = (
                event,
                self.revisions.get(event),
                self.index.epoch,
                question_text,
            )

    def preview_edit(self, *, authorized=False, current=False):
        if not self.followup or authorized is not True or current is not True:
            return None
        event, revision, epoch, text = self.followup
        if (
            not revision
            or self.revisions.get(event) != revision
            or event != (self.core.topic, self.core.active)
            or self.index.epoch != epoch
            or not self.index.enabled
            or set(schema[event[0]]) & set(self.index.revoked)
        ):
            return None
        return text

    def remember(self, proposal, n, reason, old=False):
        event = proposal.event
        topic, key = event
        current = self.revisions.get(event, Revision(event))
        if event not in self.revisions and len(self.events) >= 6:
            return self.ask("capacity", event)
        try:
            changed = R["apply"](
                current, proposal, schema[topic], incompatible=incompatible
            )
        except ValueError:
            return self.ask("patch_rejected", event)
        self.revisions[event] = changed
        self.core.events[event] = {
            "slots": changed.slots(),
            "last": changed.last,
            "past": old,
            "initial_stage": False,
        }
        self.core.objects.remember(topic, key, n)
        self.core.topic, self.core.active, self.core.pending = topic, key, False
        self.gaps.pop(event, None)
        if self.awaiting_drop == event:
            self.awaiting_drop = None
        self.unknown = False
        self.reason = reason
        return self.core.reply("RETRACT" if proposal.drop is not None else "ANSWER")

    def recall(self, event, explicit=False):
        state = self.revisions.get(event)
        if (
            event in self.gaps
            or (self.unknown and not explicit)
            or not state
            or not state.slots()
        ):
            return self.ask("unresolved_recap", event)
        self.core.topic, self.core.active = event
        self.unknown = False
        self.reason = "recall"
        return self.core.reply("ANSWER")

    def step(self, text):
        self.trace = OLD["empty"]()
        self.preview_args = None
        self.followup = None
        # Read proposals only. Even if a previous rule consumed text, it cannot
        # commit to the live state, select a source, or undo a retraction.
        trial = copy.deepcopy(self.core)
        prior = trial.step(text)
        if prior["mode"] == "BLOCK":
            self.reason = "blocked"
            return prior
        if any(c in text for c in '“”"‘’«»'):
            return self.other("quote")
        active = (self.core.topic, self.core.active)
        if len(re.findall(r"[,;.!…\n]+", text)) > 12:
            return self.ask("too_many_clauses", active)
        s, n = alias_text(text)
        edit = has(n, V["EDIT"]) or bool(ctx["FIX"].search(n))
        explicit = V["explicit_event"](s, n) or OLD["marks"](s, n)
        if has(
            n,
            r"lan rut sau|truoc .* rut sau|dot sau|lan sau|lan rut tiep|cho lan rut ke|cho lan toi",
        ) and not has(n, r"quay lai|noi ve|con ve"):
            explicit = set()
        if len(explicit) > 1:
            return self.ask("multiple_events", active)
        if has(
            n,
            r"(?:doi|chuyen|so|tai khoan|nhan|ung|tra) (?:\w+ ){0,3}(?:nhan luong|tien luong|ung luong|tra luong)|so tiet kiem|rut tien mat|rut .* atm|phi (?:rut )?(?:o |tai )?cay atm|dieu khien (?:tivi|ti vi|dieu hoa|may lanh)|thu hoi (?:thu dien tu|email|giay phep|dat|thu|tin nhan)|coc (?:phong tro|tro)|tra lai tien thua|dieu khien do choi",
        ) and not has(n, r"nhan viec|viec lam|thu hoi tien|tuyen dung|cong viec"):
            return self.other("outside_scope")
        topic = F["domain"](n, self.core.topic, prior["topic"])
        key = next(iter(explicit), self.core.active)
        if (
            not explicit
            and prior["topic"] == topic
            and prior["mode"] == "ANSWER"
            and trial.active != key
            and not edit
            and not has(
                n,
                r"lan rut sau|truoc .* rut sau|dot sau|lan sau|lan rut tiep|cho lan rut ke|cho lan toi",
            )
        ):
            key = trial.active
        event = topic, key
        state = self.revisions.get(event, Revision(event))
        old = state.slots()
        foreign = hearsay(n)
        if foreign and not (
            topic == "SOCIAL"
            and has(n, r"nho|phu nhan|dang nhap")
            and not has(n, "ke|cua ho|cua no|cua chi ay|cua ban ay|nguoi khac")
        ):
            return self.other("speaker", self.core.topic or topic)
        if (
            not topic
            and not active[0]
            and self.strategy != "rules"
            and has(
                n,
                r"mo rut|lenh rut|rut von|phi san|tien ung|ung truoc|giu ca|thu hoi tien|lay lai tien|tu xa|xin viec|phan viec",
            )
        ):
            rank, _ = self.rank(n, None)
            topic = BASE["identify"](n, None, BASE["V4"]["collect"](s), rank)
            event = topic, key
            state = self.revisions.get(event, Revision(event))
        if not topic:
            if prior["mode"] == "OTHER":
                return self.other("no_actor")
            return self.ask("no_topic", event)
        if (
            prior["topic"]
            and active[0]
            and prior["topic"] != active[0]
            and prior["mode"] == "ANSWER"
            and not edit
        ):
            if not has(
                n,
                r"doi chu de|chuyen chu de|doi sang chuyen|chuyen sang vu|gio hoi (?:ve )?viec khac|qua viec khac|ve chuyen khac",
            ):
                return self.ask("confirm_switch", active)
            topic = prior["topic"]
            key = next(iter(explicit), "A")
            event = topic, key
            state = self.revisions.get(event, Revision(event))
            old = state.slots()
        part = V["segmented"](s, words)
        if topic == "RECOVERY" and (
            has(
                n,
                r"(?:rut lai|rut|go|huy|xoa|thu hoi|ngat|tat|khoa) (?:quyen|ket noi|dieu khien|truy cap)",
            )
            and not has(
                n,
                r"(?:da|vua|trot|lo) (?:cap|bat|dong y|cho|mo) .{0,60}(?:roi|sau do|xong|gio moi)",
            )
            or has(
                n,
                r"(?:khong|chua) (?:cho|cap|bat|dong y) .{0,50}(?:nhung|ma|van) .{0,60}(?:tu bam|thao tac|dieu khien|vao duoc|truy cap)",
            )
        ):
            return self.ask("check_exposure", event, n, 1)
        if V["keep_only"](part):
            if self.awaiting_drop == event:
                self.gaps.pop(event, None)
                self.awaiting_drop = None
            self.reason = "preserve"
            self.prepare_question("preserve", event)
            return self.core.reply("CLARIFY", topic)
        drop = (
            resolver.drop(topic, part, state)
            if active[0] or has(n, r"^xin (?:rut|go|bo)|^bo y|^xoa y|^rut lai y")
            else None
        )
        if has(
            n,
            r"ho noi bo|ho bao bo|bi toi rut di|phan loai|ho bo vu|rut loi duoc|rut loi nhuan|tien lai rut|phi rut (?:cho|cua|tien|tren|ngoai|khi|lai|von)",
        ):
            drop = None
        if drop is not None:
            if (
                drop < 0
                or V["removal_conflict"](topic, part, old)
                or "?" in text
                or has(
                    n,
                    r"co nen|co the bo|chi hoi|bao toi xoa|ho noi|(?:ho|ben do) nhan toi|gia su|^neu|ho keu|thay toi|thich thi|dinh xoa|dinh bo|inh bo",
                )
                or (event in self.gaps and self.gaps[event] not in (-1, drop))
            ):
                return self.ask("ambiguous_removal", event)
            missing = set(old) - {drop}
            keep = tuple(old[x] for x in sorted(missing))
            return self.remember(
                Patch(event, state.number, drop=drop, preserved=keep), n, "withdraw"
            )
        if prior["mode"] == "RETRACT":
            return self.ask("unexplained_drop", event)
        if flag(n, topic, edit):
            # An instruction to pay the balance can contain independent
            # evidence about the recipient. Never infer a remittance from it.
            if (
                topic == "JOB"
                and has(
                    n,
                    r"(?:gui|chuyen|nop|tra) (?:not|tiep|them|phan con lai|phan sau)|tai khoan .* (?:tai khoan cu|so cu|khac ten)|(?:bao|yeu cau|keu|nhac) (?:gui|chuyen|nop|tra) (?:tien |tien ung |truoc |coc )?(?:qua|sang|den|ve|cho)",
                )
                and not has(n, V["UNCERTAIN"])
                and "?" not in s
            ):
                name = F["employment"](n).get(1)
                if (
                    name
                    and self.gaps.get(event) in (None, 1)
                    and (
                        1 not in old
                        or old[1] == name
                        or name == "CHANGED"
                        or edit
                        or time_change(n)
                    )
                ):
                    return self.remember(
                        Patch(event, state.number, write=(name,)), n, "recipient_only"
                    )
            return self.ask("hypothetical", event, n)
        if (
            has(n, r"quen (?:coi|kiem tra|mat|co|minh|da|roi)|khong xac dinh duoc")
            or has(words(re.sub(r"\bnhờ\b", "giup", s)), V["UNCERTAIN"])
            and not (
                topic == "SOCIAL"
                and has(n, r"khong (?:he )?nho (?:tui|toi|em|to|minh)|phu nhan")
                and not has(n, "khong nho co|khong nho da")
            )
            and not (edit and has(n, r"nham.*(?:thuc te|thuc ra|dung la|that ra)"))
        ):
            return self.ask("uncertain", event, n)
        recall = question(n) or has(
            n,
            r"can luu y|can de y|can coi gi|con chi|thu lam sao|nhac rieng|^nho .* (?:xem|tom|ke|nhac)|the nao$|xin cho y kien|^gio .{1,65} sao|goi y|xin nhan xet|tu day sao",
        )
        if (
            not recall
            and "?" in s
            and prior["mode"] == "ANSWER"
            and prior["facts"]
            and not has(
                n,
                r"hay|phai khong|khong nhi|dung khong|chua vay|khong a|hay sao|co phai|chua nhi",
            )
        ):
            recall = True
        new_fact = has(
            n,
            r"bi tru|ghi co|bao co|tu choi|khop|tru phi|khau tru|gi[u] nguyen (?:tai khoan|noi nhan|nguoi nhan)|(?:doi|thay) (?:ca )?(?:chu|tai khoan|so tai khoan|noi nhan)|da dua|(?:thu tien|nhan coc) van|tien dung ten|nop them phi|chuyen rieng phi|tai xuong|luu ban|chi gui|co tham gia|bao ho|bao da|nhan duoc|cai roi|da nhan|noi ho|xu ly xong|da phe duyet|co ten|da cai",
        ) or has(
            n,
            r"(?:da|vua|lo|trot|moi|chua|khong) (?:he |duoc |co )?(?:chuyen|ung|gui|nop|nhan|tra|dong|bat|cho|mo|cap|doi|tru|ve|vao|vo|co|thay|bam|duyet|tham gia|tang|tai|cai|goi|quyet dinh)",
        )
        if (
            active[0]
            and recall
            and not new_fact
            and (
                prior["mode"] != "OTHER"
                or has(
                    n,
                    r"^xin ban (?:nhac|noi|tom|xem|ke|tu van|cho|chot|danh gia|doc|xet)",
                )
            )
            and (
                not edit
                or has(
                    n,
                    r"theo|sau|nhac|chot|tom|tong ket|vua sua|vua chinh|nhung gi|con lai",
                )
            )
        ):
            return self.recall(event, bool(explicit))
        if has(n, r"hay (?:la )?(?:chua|khong)$|chua xac dinh|dang hoi thu") or (
            "?" in s and not recall
        ):
            return self.ask("question", event, n)
        if (
            not edit
            and not new_fact
            and active[0]
            and recall
            and prior["mode"] != "ANSWER"
            and (
                has(n, r"^nho .* (?:xem|tom|ke|nhac)|the nao$")
                or "?" in s
                or has(
                    n,
                    r"^(?:nhac|chot|tom |tong ket|ke lai|chi tui|xin nhac)|tinh sao|giup .* voi$|chot lai|muon nghe lai",
                )
            )
        ):
            return self.recall(event, bool(explicit))
        if not active[0] and recall and not new_fact and not prior["facts"]:
            return self.ask("no_event", event, n)
        if has(
            n,
            r"vi du|toi dang ke ho|nguoi ta noi la|tinh huong mau|mau tin|chi la loi ke",
        ):
            return self.other("example", topic)
        if (
            D["qualifying_risk"](n, topic)
            and not positive_support(topic, n)
            and not (topic == "JOB" and 1 in F["employment"](n))
        ):
            if prior["mode"] == "OTHER":
                return self.other("reported", topic)
            if prior["mode"] != "ANSWER":
                return self.ask("request_only", event, n)
        if D["uncertain"](n, topic) and not edit and prior["mode"] != "ANSWER":
            return self.ask("uncertain", event, n)
        return self.evaluate(s, n, prior, event, state, edit, bool(explicit))

    def evaluate(self, s, n, prior, event, state, edit, explicit):
        topic, _key = event
        old = state.slots()
        content = segment_value(s, edit)
        proposal = facts(topic, content)
        rank, hints = self.rank(content, topic)
        if proposal is None:
            return self.ask("polarity", event, n)
        from_old = {
            schema[topic][code]: code
            for code in prior["facts"]
            if prior["topic"] == topic
            and code in schema[topic]
            and old.get(schema[topic][code]) != code
        }
        if (
            prior["mode"] == "OTHER"
            and not explicit
            and not edit
            and (
                not proposal
                or (
                    topic not in FOCUS
                    and old
                    and topic
                    not in {
                        "EDU",
                        "LOAN",
                        "DELIVERY",
                        "SOCIAL",
                        "TRAVEL",
                        "BANK",
                        "PUBLIC",
                    }
                    and not explicit_self(n)
                )
                or has(
                    n,
                    r"nguoi khac (?:noi|ke)|khoe|vi du|cua ho|cua no|chuyen cua|anh ho|chi toi|me toi ke|ban trong nhom|hang xom|ho hang|anh ay|chi ay|co ay",
                )
            )
        ):
            return self.other("reported", topic)
        if (
            topic == "SHOP"
            and "dù" in s
            and not has(n, r"du tien|hoan (?:du|het)|tra du|toan bo|hoan tron")
        ):
            from_old.pop(0, None)
            proposal.pop(0, None)
        if (
            topic == "EDU"
            and 1 in proposal
            and not has(
                n,
                r"dung ten|lam ho|hoc ho|nop thay|nop ho|tu dang ky|lam thay|nop giup|hoc la|tu nop",
            )
        ):
            from_old.pop(0, None)
        changes = {}
        changes.update(
            {i: code for i, code in from_old.items() if i not in state.withdrawn}
        )
        if (
            topic not in FOCUS
            and topic not in {"EDU", "LOAN"}
            and prior["mode"] == "ANSWER"
            and not edit
        ):
            proposal.update(from_old)
        changes.update(proposal)
        if edit:
            targets = resolver.targets(topic, content)
            if not targets:
                targets = resolver.targets(topic, n)
            if len(targets) == 1 and not (
                len(proposal) == 2
                and has(
                    content, r"nhung|dong thoi|va |song|nhung van|con phi|tuy nhien"
                )
            ):
                changes = {i: c for i, c in changes.items() if i in targets}
        weak = safe_weak(content, topic, hints, changes)
        for code in sorted(weak):
            slot = schema[topic][code]
            if slot in changes and changes[slot] != code:
                return self.ask("contradictory_hint", event, n)
            changes[slot] = code
        if not changes:
            if old and (
                (
                    question(n)
                    and (
                        prior["mode"] != "OTHER"
                        or "?" in s
                        or has(
                            n,
                            r"nhac|tom tat|tong ket|chot lai|giup .* voi$|tinh sao|toi muon nghe|lam sao|huong xu ly",
                        )
                    )
                )
                or (
                    prior["mode"] == "ANSWER"
                    and not edit
                    and set(prior["facts"]) == set(old.values())
                )
            ):
                return self.recall(event, explicit)
            if prior["mode"] == "OTHER":
                return self.other("incidental", topic)
            return self.ask("no_change", event, n)
        if event in self.gaps and self.gaps[event] not in (-1, *changes):
            return self.ask("missing_target", event, n)
        t = time_change(n)
        past = bool(ctx["PAST"].search(n) and not t)
        for i, code in changes.items():
            if (
                i in old
                and code != old[i]
                and not (
                    edit
                    or t
                    or (old[i], code) in progress
                    or self.events[event].get("past")
                )
            ):
                if past:
                    return self.other("history", topic)
                return self.ask("conflict", event, n, i)
        eligible = self.index.grounded(
            rank, topic, set(changes.values()), current=True, authorized=True
        )
        if not weak <= set(eligible):
            return self.ask("revoked", event, n)
        out = self.remember(
            Patch(event, state.number, write=tuple(changes.values())),
            n,
            "correct" if edit else "asserted",
            past,
        )
        if out["mode"] == "ANSWER":
            self.trace.update(grounded=list(eligible), used=sorted(weak))
            if weak:
                self.reason = "supported_hint"
        return out


def boundary(event, args):
    if event == "open" or event.startswith(
        ("socket.", "subprocess.", "ctypes.", "os.system")
    ):
        raise RuntimeError("offline boundary: " + event)


if __name__ == "__main__":
    route = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
    diagnostic = sys.argv[2:3] == ["--trace"]
    selected = INDEX
    if sys.argv[3:] == ["--local-control"] and diagnostic:
        selected = runpy.run_path(str(HERE / "provider_demo.py"))["select"]("local")
    elif sys.argv[3:]:
        raise ValueError("unexpected parameter")
    sys.addaudithook(boundary)
    bot = Agent(route, index=selected)
    for line in sys.stdin.buffer:
        item = json.loads(line)
        if item is None:
            bot = Agent(route, index=selected)
        elif isinstance(item, str):
            out = bot.step(item)
            print(
                json.dumps([out, bot.trace] if diagnostic else out, ensure_ascii=True),
                flush=True,
            )
        else:
            raise ValueError("user text only")
