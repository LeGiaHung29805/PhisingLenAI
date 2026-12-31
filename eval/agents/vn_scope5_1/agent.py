"""VN5.1 offline experiment. Isolate a proposed update, then validate its discourse scope."""

import copy
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE.parent / "vn_scope5/agent.py"))
contrast = runpy.run_path(str(HERE / "contrast.py"))
labels_for = runpy.run_path(str(HERE.parent / "vn_scope5/objects.py"))["labels"]
C = contrast["C"]
D = C["d"]
env = BASE["env"]
ctx = BASE["ctx"]
kb = BASE["kb"]
FOCUS = BASE["FOCUS"]
index = BASE["index"]
words = BASE["words"]
has = D["has"]
ME = D["ME"]
questions_module = runpy.run_path(
    str(BASE["ROOT"] / "src/phisinglenai/knowledge/draft_questions.py")
)
slot_map = {
    code: kb[card["topic"]]["states"][code]["slot"]
    for code, card in index.cards.items()
}
questions = questions_module["Questions"](
    BASE["KB"].parent / "scope5_1", index, slot_map, BASE["engine"]["fold"]
)
HINTS = {
    c: env["pattern"](map(words, v["phrases"])) for c, v in questions.signals.items()
}
NEEDS = {
    "CREDITED": rf"{C['BANK']}|thuc nhan",
    "DISPLAY": r"app|san|web|nen tang|rut|ngan hang|so du|vi ao|bank",
    "FEE_EXTRA": r"phi|thue|lenh|doi ung|nop|rut",
    "FEE_DEDUCT": r"phi|thue|lai|loi|goc|menh gia|tien rut",
    "PART_PAID": rf"{ME}|da|vua|roi|xong",
    "UNPAID": r"dong|coc|ung|tien|tui|xu",
    "CHANGED": C["DEST"],
    "SAME": C["DEST"],
    "FEE_UNPAID": C["FEE"],
    "FEE_SENT": C["FEE"],
    "ACCESS_GIVEN": C["CONTROL"],
    "ACCESS_DENIED": C["CONTROL"],
}
NEGATIVE = {"FEE_UNPAID", "ACCESS_DENIED", "DISPLAY", "UNPAID", "SAME"}
RETRACT = D["phrase"](
    r"(?:bo|go|xoa|rut|thu lai) (?:lai |rieng |giup |dum |gium |ho |cho |minh |em |toi |tui |to |m |t |e |cai |phan |luon |dung cai ){0,6}"
    r"(?:y|cau|thong tin|chi tiet|khuc|doan|phan|du kien|chuyen|tin|muc|khang dinh|xac nhan|noi dung|viec|loi vua noi)"
)
TIME = D["phrase"](
    r"(?:bay gio|hien tai|hien nay|hom nay|sang nay|toi nay|chieu nay|buoi nay|buoi sang|nay gio|moi day|den nay|sang ni|chieu ni|trua ni|trua nay|hien gio|luc nay|luc sau|tiep do|sau do|lan nay|tu luc do)"
)
ORIGIN = {
    "INVEST": r"chung chi quy|gop von|san (?:ngoai hoi|co phieu|dau tu|giao dich)|quy dau tu|chung khoan|von dau tu|dau tu|lenh rut|rut lai tu",
    "JOB": r"ung vien|xin viec|ben tuyen|nhan viec|tuyen dung|cong tac vien|tuyen nguoi|tien giu viec|viec lam|tien ung|coc nhan ca",
    "RECOVERY": r"doi lai tien|doi tien ho|thu hoi tien|doi lai khoan|thu hoi khoan (?:tien|bi)|lay lai tien|go tien|tien bi (?:lua|gat)|truy tim (?:khoan )?tien",
}


def trimmed(s):
    """Do not mix a correction's explanation into its target."""
    clauses = re.split(r"[,.;]", s)
    if len(clauses) > 1 and ctx["FIX"].search(words(clauses[0])):
        tail = " ".join(clauses[1:]).strip()
        if tail and has(
            words(tail),
            r"da|vua|chua|thuc ra|moi|khong|van|doi|thay|tru|nhan|nguoi thu|bi",
        ):
            return tail
    return s


def disambiguate(phrase, topic):
    return (
        topic in FOCUS
        and not BASE["exclude"][topic].search(phrase)
        and has(phrase, ORIGIN[topic])
    )


def validate_weak(topic, n, ranked, known):
    matches = set()
    for code in ranked:
        pattern = HINTS[code]
        if (
            code not in kb[topic]["states"]
            or not pattern.search(n)
            or not has(n, NEEDS[code])
        ):
            continue
        if code not in NEGATIVE and not C["proof"](n, pattern.pattern):
            continue
        if code.startswith("ACCESS") and has(
            n, "tivi|dieu hoa|may lanh|may anh|sieu thi|thi thu"
        ):
            continue
        if code in {"FEE_SENT", "FEE_UNPAID"} and has(
            n, "tra lai|luc dau|tien hang|giao hang|phi giao"
        ):
            continue
        if code in {"CHANGED", "SAME", "UNPAID", "PART_PAID"} and has(
            n, "nhan luong|thu tien phong|luong|dat phong"
        ):
            continue
        if code == "CREDITED" and has(
            n,
            r"(?:ho|san|ben kia|nhan vien) (?:bao|noi|khoe)|anh chup|se ve|chua|khong",
        ):
            continue
        if code in {"FEE_EXTRA", "PART_PAID", "FEE_SENT"} and has(
            n, r"chua|khong|se|sap|dinh|neu"
        ):
            continue
        if kb[topic]["states"][code]["slot"] not in known:
            matches.add(code)
    return matches


def mapped(topic, codes):
    slots = {kb[topic]["states"][c]["slot"]: c for c in codes}
    if len(slots) != len(set(codes)):
        return None
    return slots


def marks(s, n):
    selected = ctx["objects"](n, s)
    for match in D["ORDINAL"].finditer(n):
        if match[1] not in ("a", "b", "c") or has(s, match[1]):
            selected.add(ctx["KEY"][match[1]])
    return selected


def needs_pause(n, topic):
    if has(
        n,
        r"^neu\b|da (?:ngat ket noi|thu hoi quyen|go quyen|tat quyen)|khong con (?:cho|cap)|lenh bi huy",
    ):
        return True
    if topic not in FOCUS:
        return False
    if has(
        n,
        rf"(?:nguoi tuyen|ben tuyen|ho|nguoi do|ben do|nhom do|san) (?:noi|bao|khang dinh|cho rang) (?:rang |la )?{ME} (?:da|vua|chua)",
    ):
        return True
    n = n.replace("chut dinh", "chut it")
    return bool(
        has(
            n,
            rf"(?:nghe noi|chi la vi du|tinh huong gia dinh|du kien|dinh|tinh|sap|chi moi tinh|mong muon) (?:se )?(?:{C['PAY']}|cho|cap|bat|mo|dong y|truy cap|bam)",
        )
    )


def empty():
    return {
        "status": "SKIP",
        "top": [],
        "dense": [],
        "sparse": [],
        "eligible": [],
        "grounded": [],
        "used": [],
        "profiles": 0,
    }


class Agent(BASE["Agent"]):
    def __init__(self, strategy="hybrid"):
        super().__init__(strategy)
        self.reason = "new"
        self.questions_due = {}

    def preview(self, *, authorized=False, current=False, variant=0):
        if not self.pending or self.missing is None or self.topic != self.missing[0]:
            return None
        topic, slot, rank = self.missing
        current_event = self.events.get((topic, self.active))
        if not current_event:
            return None
        return questions.preview(
            rank,
            topic,
            slot,
            current_event["slots"],
            authorized=authorized,
            current=current,
            variant=variant,
        )

    def disambiguate(self, n, topic, keys, reason):
        if topic in FOCUS and self.topic == topic:
            rank, _ = self.rank(n, topic)
            slots = [i for i, rx in enumerate(BASE["fields"][topic]) if rx.search(n)]
            target = slots[0] if len(slots) == 1 else None
            if (
                topic == "JOB"
                and has(
                    n,
                    r"doi (?:chu|noi|vi|tai khoan)|noi (?:thu|nhan)|nguoi (?:thu|nhan)|so vi|dia chi vi|tai khoan (?:thu|nhan)",
                )
                and not has(n, rf"{ME} (?:da|vua|co|chua) {C['PAY']}")
            ):
                target = 1
            if topic == "RECOVERY" and has(n, C["CONTROL"]) and not has(n, C["FEE"]):
                target = 1
            if (
                topic == "INVEST"
                and has(n, r"phi|thue")
                and not has(n, r"tien (?:ve|vao|vo)|ghi co|thuc nhan")
            ):
                target = 1
            key = next(iter(keys), self.active)
            if target is not None and key != self.active:
                self.questions_due[topic, key] = target
                return self.pause(reason, topic)
            return self.pause(reason, topic, target, rank)
        return self.pause(reason, topic)

    def pause(self, reason, topic=None, slot=None, rank=None):
        self.reason = reason
        if topic and slot is not None:
            self.questions_due[topic, self.active] = slot
        if rank and slot is not None:
            self.missing = (topic, slot, rank)
        return self.ask(topic)

    def ignore(self, reason):
        self.reason = reason
        self.trace = empty()
        return self.reply("OTHER")

    def accept(self, trial, result):
        if (
            result["mode"] in {"ANSWER", "RETRACT"}
            and (trial.topic, trial.active) in self.questions_due
        ):
            return self.pause("missing_target", trial.topic)
        self.__dict__.update(trial.__dict__)
        self.reason = "base_" + result["mode"].lower()
        return result

    def rank(self, n, topic):
        rank = index.rank(n, strategy=self.strategy)
        hints = index.hints(rank, topic, authorized=True, current=True)
        self.trace.update(
            status=rank.status,
            top=list(rank.codes),
            sparse=list(rank.sparse),
            dense=list(rank.dense),
            eligible=list(hints),
            profiles=len(rank.profiles),
        )
        return rank, hints

    def summary(self, keys):
        key = next(iter(keys), self.active)
        if (self.topic, key) in self.questions_due or (
            self.pending and (not keys or not self.questions_due)
        ):
            return self.pause("pending")
        event = self.events.get((self.topic, key))
        if not event or not event["slots"]:
            return self.pause("unknown_event")
        self.active = key
        self.pending = False
        self.reason = "recall"
        return self.reply("ANSWER")

    def neighbor(self, n, topic, keys, trial, result):
        if result["mode"] == "RETRACT" or has(
            n,
            r"^neu|gia su|tinh huong|chi la vi du|toi hoi ho|dua (?:toi|em) xem|khong dam noi|dinh|chuan bi|sap (?:nop|gui|cai|chuyen|dong)|chi la du dinh",
        ):
            return self.accept(trial, result)
        if has(
            n,
            r"chua xac nhan (?:duoc|nguoi|ai|ten|la|co|may|khoan|tinh trang)|(?:la|cua) (?:\w+ ){1,3}hay (?:anh|chi|me|bo|toi|tui|em|minh|ai)$",
        ):
            return self.pause("unconfirmed_actor", topic)
        if has(
            n,
            r"^(?:mot |nhieu |co |may |ban |anh |chi )?(?:phu huynh|dong nghiep|nguoi ben canh|ban cung|dua di cung|ong di cung|nguoi di cung|dua ban|hang xom)(?: \w+){0,5} (?:bao|ke|khoe|gui|cho xem|nhan|noi)|(?:ke|bao|noi) (?:co lan khac|hom truoc no|cua nha khac)",
        ):
            return self.ignore("other_example")
        if result["mode"] == "OTHER" and has(
            n,
            r"(?:hang xom|dong nghiep|nguoi trong|ban ben|co ben|cau ben|nguoi khac|khach khac|cua no|cua ban|cua anh|cua chi|cua co|cua bac|ben canh)(?: \w+){0,6} (?:ke|noi|khoe|bao|co|da|nhan)|^(?:con|em|me|bo|chi|anh|di|co|bac|ban) (?:tui|toi|em|minh|to) (?:da|moi|vua|tung|lam|cung)",
        ):
            return self.accept(trial, result)
        subject, codes = contrast["infer"](n, topic)
        if not codes or not subject or (self.topic and self.topic != subject):
            return self.accept(trial, result)
        key = next(iter(keys), self.active)
        if result["mode"] == "ANSWER":
            if result["topic"] != subject:
                return self.accept(trial, result)
            key = trial.active
        event = self.events.get((subject, key))
        if not event and len(self.events) >= 6:
            return self.pause("capacity", subject)
        old = event["slots"] if event else {}
        update = mapped(subject, codes)
        if not update:
            return self.pause("contrast_conflict", subject)
        proposed = old.copy()
        if result["mode"] == "ANSWER":
            proposed.update(trial.events[subject, key]["slots"])
        past = bool(ctx["PAST"].search(n) and not ctx["NOW"].search(n))
        for slot, code in update.items():
            previous = old.get(slot)
            if (
                previous
                and previous != code
                and not (
                    ctx["FIX"].search(n)
                    or TIME.search(n)
                    or ctx["NOW"].search(n)
                    or event["past"]
                    or (previous, code) in BASE["V4"]["progress"]
                )
            ):
                return self.accept(trial, result)
            if proposed.get(slot) not in {code, None, previous} and (
                subject,
                code,
            ) not in {
                ("TRAVEL", "UNCHANGED"),
                ("SOCIAL", "DENIED"),
                ("DELIVERY", "MISMATCH"),
            }:
                return self.accept(trial, result)
            proposed[slot] = code
        if (
            subject == "EDU"
            and "PROXY" in proposed.values()
            and not old.get(0)
            and has(n, "lam ho so|nop ho so")
            and not has(
                n,
                r"lam (?:giup|thay)|(?:giup|ho|thay) (?:con|em|chau|anh|chi|ban)|cho (?:con|em trai|em gai|chau|anh|chi)",
            )
        ):
            del proposed[0]
        if {"DOWNLOADED", "GRANTED"} <= set(proposed.values()):
            return self.pause("contrast_conflict", subject)
        if result["mode"] == "ANSWER" and set(proposed.values()) == set(
            result["facts"]
        ):
            return self.accept(trial, result)
        changed = [k for k in proposed if proposed[k] != old.get(k)]
        if not changed and not result["facts"]:
            return self.accept(trial, result)
        self.events[subject, key] = {
            "slots": proposed,
            "last": changed[0] if len(changed) == 1 else None,
            "past": past,
        }
        self.objects.remember(subject, key, n)
        self.topic, self.active, self.pending = subject, key, False
        self.trace = trial.trace
        self.reason = "contrast"
        return self.reply("ANSWER")

    def step(self, text):
        self.missing = None
        self.trace = empty()
        trial = copy.deepcopy(self)
        result = super(Agent, trial).step(text)
        mode = result["mode"]
        if mode == "BLOCK":
            self.reason = "blocked"
            return result
        raw = unicodedata.normalize("NFC", text.casefold()).strip()
        if (
            any(ch in raw for ch in '“”"‘’«»')
            or len(re.findall(r"[,;.!…\n]+", raw)) > 12
        ):
            return self.accept(trial, result)
        s = BASE["expand"](raw)
        n = words(s)
        keys = marks(s, n)
        if len(keys) > 1:
            return self.pause("conflicting_events")
        topic = self.topic or result["topic"]
        if topic in FOCUS or topic is None:
            guard = D["qualifying_risk"](n, topic)
            if guard in {"incoming", "reported"}:
                return self.ignore(guard)
            if guard:
                return self.disambiguate(n, topic, keys, guard)
        speaker_n = words(re.sub(r"\b(?:chứ|đưa|có chứ)\b", "xx", s))
        foreign = D["THIRD"].search(speaker_n) or D["INCIDENTAL"].search(n)
        if (
            foreign
            and has(
                n,
                r"(?:phu nhan|co nho|khong (?:he )?nho) (?:toi|tui|to|em|minh|t|e|m|nho|chuyen)",
            )
            and (self.topic == "SOCIAL" or has(n, "dang nhap|binh chon|quet|qr"))
        ):
            foreign = None
        if foreign and has(n, rf"{ME} (?:khong|chua) (?:chac|ro|biet|nho)"):
            return self.pause("personal_doubt", topic)
        if foreign:
            pivot = D["PIVOT"].search(n, foreign.start())
            if not pivot:
                return self.ignore("reported_speech")
            # The frozen agent already separates an explicit return to the user.
            return self.accept(trial, result)
        if mode == "RETRACT":
            return self.accept(trial, result)
        retract = RETRACT.search(n)
        if ctx["CANCEL"].search(n) or (
            retract
            and has(
                n,
                "dung bo|khoan xoa|khoan rut lai|dung rut|dung xoa|chua muon|khong muon",
            )
        ):
            return self.pause("cancel")
        if retract:
            if mode == "RETRACT" or self.pending or "?" in s:
                return self.accept(trial, result)
            new_text = RETRACT.sub("xin bỏ ý", s, count=1) if s.isascii() else None
            if not new_text:
                new_text = re.sub(
                    r"\b(bỏ|gỡ|xoá|xóa|rút) (?:hộ|giùm|dùm|giúp) (?:tớ|tui|mình|em|tôi|cháu) (?:phần|ý|câu|thông tin)\b",
                    "xin bỏ ý",
                    s,
                    count=1,
                )
            if new_text != s and new_text:
                alt = copy.deepcopy(self)
                response = super(Agent, alt).step(new_text)
                if response["mode"] == "RETRACT":
                    return self.accept(alt, response)
            return (
                self.accept(trial, result)
                if mode != "ANSWER"
                else self.pause("unclear_removal")
            )
        role_text = BASE["scope_text"](D["actor_view"](s))
        if topic == "JOB":
            role_text = re.sub(
                r"\b(?:dang |dung )?ten (?:mot )?nguoi khac\b|\btai khoan cua (?:mot )?nguoi khac\b",
                "nguoi nhan moi",
                role_text,
            )
        if (
            ctx["foreign"](role_text, topic)
            and not D["PIVOT"].search(n)
            and not (
                topic in {"LOAN", "EDU", "SOCIAL", "BANK"}
                and has(
                    n,
                    r"(?:xac nhan|co nho|phu nhan|giai ngan|dung ten|nguoi hoc|nop ho|nop giup|thay mat|dang nhap|bao ho nhan|thay tien)",
                )
                and not has(
                    n, r"ke|ke rang|khoe|cua no|vi du|dong nghiep|chuyen cua|nguoi khac"
                )
            )
        ):
            return self.accept(trial, result)
        if D["uncertain"](n, topic) or needs_pause(n, topic):
            return self.disambiguate(n, topic, keys, "uncertain")
        if (
            self.topic
            and (
                D["question"](n, s)
                or has(
                    n,
                    r"^(?:bay gio |gio |vay |tiep theo )?(?:xu ly gi|phai lam gi) tiep",
                )
            )
            and not has(
                n,
                r"(?:da|vua|lo|trot|moi|thuc su) (?:thay|co|duoc|gui|cap|chuyen|ung|nap|bam|tra|dong|cho) (?:tien|khoan|quyen|ho|phi|nop|mot|nua|uy quyen)|tien (?:da |vua )?(?:ve|vo|vao) (?:tai khoan|ngan hang|bank)",
            )
            and not has(
                n,
                r"(?:nguoi vay|nguoi hoc|nguoi nop) (?:la|dung ten)|toi tu dung ten|nguoi dung ten (?:la|chinh)",
            )
        ):
            if has(
                n,
                r"mot trong hai|cua nguoi khac|khong nho|doi chu de|nguoi nao|khoan nao|ghi chu giup",
            ):
                return self.pause("unclear_summary")
            return self.summary(keys)
        if "?" in s and not has(
            n,
            r"gio sao|lam sao|lam gi|nen lam chi|nen xu ly|nen lam the nao|can lam gi",
        ):
            return self.accept(trial, result)
        if self.topic and result["topic"] and self.topic != result["topic"]:
            return self.accept(trial, result)
        if not self.topic and not topic:
            possible = [t for t in sorted(FOCUS) if disambiguate(n, t)]
            if len(possible) == 1:
                topic = possible[0]
        if topic not in FOCUS or BASE["exclude"][topic].search(n):
            return self.neighbor(n, topic, keys, trial, result)
        if not self.topic and not disambiguate(n, topic) and mode != "ANSWER":
            return self.accept(trial, result)
        if has(
            n,
            rf"^(?:chu|bac|co|anh|chi|di|ba|me|bo|ong|cau|chi gai|anh trai|em trai|em gai) {ME} ",
        ) and not D["PIVOT"].search(n):
            return self.ignore("relative")
        if has(
            n,
            r"bo qua|dung cap|hay cap|xin ban|xin hay|khong phai toi|chua tung noi|chua he noi|khong noi la|da noi dau|thu hoi quyen",
        ):
            return (
                self.accept(trial, result)
                if not result["facts"]
                else self.pause("unattributed")
            )
        if (
            self.topic
            and not keys
            and has(n, r"(?:viec|du an|may|vu|nhom|lenh|dot|lan) (?:khac|kia)\b")
        ):
            return self.accept(trial, result)
        if (
            not keys
            and topic == "INVEST"
            and self.events
            and has(
                n,
                r"^(?:tien |khoan )?(?:toi |tui |minh |em |to )?rut (?:tu |cua )(?:khoan |du an )?(?:dau tu|gop von)",
            )
        ):
            labels = labels_for(n)
            others = [
                refs
                for (group, _), refs in self.objects.known.items()
                if group == topic
            ]
            if labels and any(others) and all(not (labels & refs) for refs in others):
                free = next(
                    (key for key in ("A", "B", "C") if (topic, key) not in self.events),
                    None,
                )
                if not free:
                    return self.pause("capacity", topic)
                keys = {free}
        key = self.objects.resolve(
            topic, n, self.active if self.topic == topic else "A", keys
        )
        if key is None:
            return self.pause("event_lookup", topic)
        before = self.events.get((topic, key))
        if not before and len(self.events) >= 6:
            return self.pause("capacity", topic)
        rank, hints = self.rank(n, topic)
        tail = trimmed(s)
        content = words(tail)
        extra = C["RULES"][topic](content)
        if (
            tail != s
            and not extra
            and topic == "RECOVERY"
            and has(n, "khoan gui phi|phi ho tro|tien cong|khoan phi")
            and has(content, r"chua (?:chuyen|gui|nop|tra)(?! them| tiep| not)")
        ):
            extra.add("FEE_UNPAID")
        base, used = BASE["extract"](
            topic, content, BASE["V4"]["collect"](tail)[3], hints
        )
        if (
            topic == "JOB"
            and has(
                content,
                r"(?:khong|chua|chang) (?:thay|doi|thay doi) (?:nguoi thu|nguoi nhan|chu vi|chu tai khoan|vi thu|vi nhan|tai khoan nhan|noi thu)",
            )
            and not has(
                content, r"nhung (?:da )?(?:doi|thay)|thuc ra (?:da )?(?:doi|thay)"
            )
        ):
            extra.discard("CHANGED")
            extra.add("SAME")
            if base is not None and base.get(1) == "CHANGED":
                del base[1]
                used = tuple(c for c in used if c != "CHANGED")
        if base is None:
            return self.pause("conflicting_claim", topic)
        proposed = mapped(topic, extra | set(base.values()))
        if proposed is None:
            return self.pause("polarity", topic)
        weak = validate_weak(topic, content, hints, proposed)
        proposed = mapped(topic, set(proposed.values()) | weak)
        if proposed is None:
            return self.pause("weak_conflict", topic)
        if not proposed:
            return self.accept(trial, result)
        # Respect older abstentions unless an explicit assertion resolves them.
        if (
            mode in ("OTHER", "CLARIFY")
            and not extra
            and not weak
            and not keys
            and not (
                disambiguate(n, topic)
                or D["ASSERTION"].search(content)
                or TIME.search(n)
            )
        ):
            return self.accept(trial, result)
        if (topic, key) in self.questions_due and self.questions_due[
            topic, key
        ] not in proposed:
            return self.pause("missing_target", topic)
        old = before["slots"] if before else {}
        slots = old.copy()
        past = bool(ctx["PAST"].search(n) and not ctx["NOW"].search(n))
        correction = ctx["FIX"].search(n) or BASE["V4"]["correct"].search(n)
        current = TIME.search(n) or ctx["NOW"].search(n)
        for slot, code in proposed.items():
            prev = old.get(slot)
            if prev and prev != code:
                if (
                    past
                    and not before["past"]
                    and not correction
                    and not before.get("initial_stage")
                ):
                    return self.ignore("historical")
                if not (
                    correction
                    or current
                    or before["past"]
                    or (prev, code) in BASE["V4"]["progress"]
                ):
                    if key != self.active:
                        self.questions_due[topic, key] = slot
                        return self.pause("inconsistent", topic)
                    return self.pause("inconsistent", topic, slot, rank)
            slots[slot] = code
        eligible = index.grounded(
            rank, topic, set(proposed.values()), current=True, authorized=True
        )
        chosen = weak | set(used)
        if not chosen <= set(eligible):
            return self.pause("hint_revoked", topic)
        changed = [k for k in proposed if proposed[k] != old.get(k)]
        self.trace.update(grounded=list(eligible), used=sorted(chosen))
        self.objects.remember(topic, key, n)
        self.events[topic, key] = {
            "slots": slots,
            "last": changed[0] if len(changed) == 1 else None,
            "past": past,
            "initial_stage": has(
                n,
                r"(?:luc|hoi|hom|khi) (?:xin viec|nop ho so|nhan viec|dang ky|bat dau|nhan ca|di xin viec)|ban dau|luc moi (?:nhan|xin)|dau tuan",
            ),
        }
        self.questions_due.pop((topic, key), None)
        self.topic, self.active, self.pending = topic, key, False
        self.reason = "guarded_hint" if chosen else "asserted"
        return self.reply("ANSWER")


if __name__ == "__main__":
    strategy = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
    diagnostic = sys.argv[2:] == ["--trace"]

    def boundary(event, args):
        if event == "open" or event.startswith(
            ("socket.", "os.system", "subprocess.", "ctypes.")
        ):
            raise RuntimeError("offline boundary: " + event)

    sys.addaudithook(boundary)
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
