"""VN-SCOPE-1 offline prototype. Never mount this replay adapter on the public API."""
import copy
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOC = ROOT / "docs/specs/003-agent-orchestrator-monitoring"
KB = DOC / "03-knowledge-rag"
BASE = DOC / "05-evaluation/no_llm/v2"
review = runpy.run_path(str(BASE / "review.py"))
candidate = review["candidate"]
words = candidate["words"]
policy = json.loads((KB / "scope-policy.json").read_text(encoding="utf-8"))
pack = json.loads((KB / "dialogue-scope.json").read_text(encoding="utf-8"))
rules = pack["rules"]
cards = {card["group"]: card for card in pack["cards"]}


def pattern(phrases):
    phrases = sorted(set(phrases), key=len, reverse=True)
    return re.compile(r"\b(?:" + "|".join(map(re.escape, phrases)) + r")\b")


def folded(phrases):
    return pattern(map(words, phrases))


def build():
    kb = candidate["build"]()
    if pack["edition"] != "VN-SCOPE-1" or policy["status"] != "DRAFT_OFFLINE":
        raise ValueError("scope version")
    kb["repeat"].extend(review["rules"]["followups"] + rules["repeat"] + policy["followups"])
    for topic, code in (("JOB", "CHANGED"), ("TRAVEL", "SWITCHED")):
        kb["groups"][topic]["states"][code]["cues"].extend(review["rules"]["new_recipient"])
    kb["groups"]["EDU"]["topic"].remove("học phí")
    for topic, group in kb["groups"].items():
        group["entity"] = folded(cards[topic]["entities"] + policy["entities"])
        group["find"] = folded(group["topic"])
        for code, info in group["states"].items():
            info["cues"].extend(policy["add"].get(code, []))
            info["patterns"] = [re.compile(r"\b" + words(cue) + r"\b") for cue in info["cues"]]
    return kb


data = build()
alias = {**review["rules"]["preserve_accents"], **policy["aliases"]}
literal_alias = pattern(alias)
study = folded(policy["study"] + review["rules"]["context_only"] + [
    q for q in data["quoted"] if q not in ("chị tôi", "anh tôi", "mẹ tôi", "nếu", "bạn tớ", "chuyện của", "hỏi hộ")
])
outside = folded(rules["foreign"] + policy["outsiders"])
denial = folded(rules["unclear"] + policy["denial"] + review["rules"]["denial"] +
                ["chưa biết", "không biết", "chưa rõ", "chưa chắc", "chẳng rõ", "không chắc chắn",
                 "không phải là", "hình như", "có lẽ", "chả nhớ", "chẳng biết", "hay chưa", "chưa xác định"])
repeat = folded(data["repeat"])
past = folded(policy["past"])
present = folded(policy["present"])
correct = folded(policy["repair"] + data["correction"])
future = folded(policy["future"])
undo = folded(data["retract"] + ["rút lại", "gỡ câu cuối", "rút ý cuối", "hủy câu vừa nói"])
blocked = folded(data["unsafe"])
person = folded(rules["personal"] + ["tôi", "tui", "mình", "em", "tớ", "nhà mình", "riêng", "máy này"])
connect = pattern(rules["connectors"] + ["nhưng mà", "trái lại", "thế mà", "còn tôi", "còn em",
                                        "còn tui", "còn máy", "còn khoản", "còn hồ sơ", "còn kiện",
                                        "còn đơn", "còn lệnh", "thì thực tế", "vậy mà", "nhung"])
joiner = re.compile(r"[;.!…\n]+|,\s*|\s+(?=" + connect.pattern +
                    r"|(?:giờ thì|hiện tại|bây giờ|hôm nay|sau đó|còn bây giờ|lúc này|hay là)\b)")
tags = {key: folded(values) for key, values in policy["tags"].items()}
kin = re.compile(r"\b(?:me|bo|ba|tia|u|ma|anh|chi|vo|chong|di|con|chu|ong|ban|co|chau|em gai|anh trai)"
                 r" (?:toi|em|minh|chau|tui|to) (?:moi |cung |da |vua |lai |tung |co |chua )?"
                 r"(?:bao|noi|ke|gui|nop|lam|chuyen|bat|cai|cho|da|bi|nhan|bam|quet|thay|tra|dong|mat|cap|duyet|rut)\b")


replacements = {words(k): words(v) for k, v in data["aliases"].items()}
shortcuts = pattern(replacements)


def fold(s):
    protected = candidate["protect"](s)
    protected = protected.replace("chuyển riêng của", "chuyển của")
    return candidate["rewrite"](shortcuts.sub(lambda m: replacements[m[0]], words(protected)))


def named(n, group):
    """Only persist opaque object slots. No arbitrary strings or identifiers as keys."""
    result = set()
    for entity in group["entity"].finditer(n):
        tail = n[entity.end():].lstrip()
        if tail.startswith(("hang ", "chuyen ", "gui ", "vay ", "dang nhap ")):
            tail = tail.split(" ", 1)[1] if not tail.startswith("dang nhap ") else tail[10:]
        for key, tag in tags.items():
            m = tag.match(tail)
            if m and m[0] not in {"mot", "hai", "ba"}:
                result.add(key)
    return result


def unrelated(n, group):
    if outside.search(n.replace("chuyen rieng phi", "gui phi rieng").replace("nop cho chau hang xom", "nop ho").replace("nguoi nhan tien la ben khac", "doi nguoi nhan")) or kin.search(n):
        return True
    # A beneficiary change belongs to the current event, not necessarily a new event.
    scope = re.sub(r"\b(?:tai khoan|so|nguoi nhan|nguoi thu huong) khac\b", "noi nhan moi", n)
    if re.search(r"\b(?:la|thuoc|noi ve) (?:ben cho thue|ben dich vu|nguoi o|.*cua dua|.*cua nguoi khac)\b", scope):
        return True
    if re.search(r"\b(?:ben|cho|cua|o|noi|tren|la|thuoc) (?:\w+ ){0,5}(?:ke ben|nguoi khac|cua chi|cua anh|cua me|cua bo|cua ban|cua ba|cua ong)\b", scope):
        return True
    for ent in group["entity"].finditer(scope):
        after = scope[ent.end():].strip()
        if re.match(r"(?:\w+ ){0,4}(?:khac|kia|rieng|hom truoc|ke ben)\b", after):
            if re.search(r"\b(?:la|noi ve|thuoc|dang ke|cua nguoi|viec cua|chi la)\b", scope[:ent.start()]):
                return True
    return False


def context_only(s, n):
    if study.search(n) or re.search(r"\b(nếu|giả dụ|giả sử|hỏi hộ|chuyện của|bạn tớ)\b", s):
        return True
    return bool(re.search(r"\b(neu nhu|gia dinh rang|trich dan|nghe noi|gia su|loi cua)\b", n))


def assignments(group, n):
    # Resolve in original word order. Longer nested cues win, disjoint contradictions do not.
    matches = []
    for code, state in group["states"].items():
        for cue in state["patterns"]:
            for found in cue.finditer(n):
                matches.append((found.start(), found.end(), state["slot"], code))
    values = {}
    for start, end, slot, code in sorted(matches):
        if any(i <= start and j >= end and j-i > end-start for i, j, _, _ in matches):
            continue
        if re.search(r"\b(khong|chua|chang|dung|cam|dinh|chua tung|chua he|khong he|khong phai)\s*$", n[:start]):
            return None
        if slot in values and values[slot] != code:
            return None
        values[slot] = code
    return values


class Scope(candidate["base"]["Session"]):
    """One owner/session per instance. Coded event heads only, never transcript text."""
    def __init__(self):
        super().__init__(data)
        self.active = None
        self.events = {}
        self.revision = 0
        self.reason = "empty"
        self.pending_topic = None

    def stop(self, reason, topic=None):
        self.suspended = True
        self.reason = reason
        self.pending_topic = topic or self.topic
        result = self.reply("CLARIFY")
        if topic:
            result["topic"] = topic
        return result

    def prompt(self):
        if self.reason == "object":
            return "Bạn muốn nói đến đối tượng nào trong những việc vừa kể?"
        if self.reason == "cancelled":
            return "Bạn mới yêu cầu hủy hay đã nhận xác nhận hủy? Tạm dừng thao tác lặp lại."
        if self.reason == "future":
            return "Bạn đã thực hiện việc này hay mới dự định làm?"
        if self.reason == "conflict" and self.topic:
            return "Hai ý chưa khớp. Bạn xác nhận trạng thái hiện tại của việc này được không?"
        return "Bạn đang kể việc đã xảy ra với mình hay chỉ nêu một ví dụ?"

    def step(self, text):
        source = unicodedata.normalize("NFC", text.casefold()).strip()
        if (len(source) > 500 or re.search(r"\d|https?://|@|<|>", source)
                or blocked.search(words(source)) or blocked.search(fold(source))):
            return self.reply("BLOCK")
        # Keep an unmatched quotation opaque. Do not interpret commands in quoted text.
        raw = re.sub(r'“[^”]*”|"[^"]*"|‘[^’]*’', " trong ví dụ ", source)
        if any(ch in raw for ch in '“”"‘’'):
            return self.reply("OTHER")
        raw = re.sub(r"\bgọi hỏi,?\s+họ\b", "gọi xác minh với họ", raw)
        raw = re.sub(r"\b(kiện|đơn|máy|hồ sơ|lệnh|gói|phòng|thiết bị|khoản) ([abc])\b",
                     lambda m: m[1] + " " + {"a": "thứ nhất", "b": "thứ hai", "c": "thứ ba"}[m[2]], raw)
        raw = re.sub(r"\bcòn (?=(?:tôi|tui|mình|em|tớ|khoản|đơn|máy|kiện|phần)\b)", "nhưng ", raw)
        raw = literal_alias.sub(lambda m: alias[m[0]], raw)
        raw = re.sub(r"\bhọc bạ\b", "hồ sơ học tập", raw)
        raw = re.sub(r"\b(?:mới|vừa) tải\b(?=[^,.;]*\bcài xong\b)", "tải", raw)
        raw = re.sub(r"\b(?:thì|xong)\s+(?=(?:tôi|tui|mình|em|họ gọi|môi giới gọi)\b)", ", ", raw)
        raw = re.sub(r"\b(bài viết|làm slide|bài tập) (?=(?:em|tui|tôi|mình) (?:thấy|nhận|đã|lỡ))", r"\1, ", raw)
        clauses = [s.strip() for s in joiner.split(raw) if s.strip()]
        if len(clauses) > 12:
            return self.stop("too_many")
        shadow = copy.deepcopy(self.events)
        focus = self.active
        before = self.active
        reason_before = self.reason
        touched, changes = set(), {}
        ignored = request = retracted = False
        carried = False
        for clause in clauses:
            n = fold(clause.replace("máy bàn", "máy cố định").replace("máy bán", "máy tự động bán"))
            if not n:
                continue
            if context_only(clause, n) or kin.search(n):
                ignored = True
                continue
            topics = {g for g, cfg in data["groups"].items() if cfg["find"].search(n)}
            if "INVEST" in topics and "san giao dich" in n:
                topics.discard("BANK")
            if "BANK" in topics and focus and focus[0] in {"INVEST", "SHOP"} and "giao dich" in n and "ngan hang" not in n:
                topics.discard("BANK")
            if len(topics) > 1:
                return self.stop("object")
            topic = next(iter(topics), self.pending_topic if self.suspended and not touched else (focus[0] if focus else None))
            if not topic:
                if ignored and not person.search(n):
                    continue
                return self.stop("object")
            group = data["groups"][topic]
            if unrelated(n, group):
                ignored = True
                continue
            if ignored and not person.search(n) and not topics and not correct.search(n) and not repeat.search(n):
                if not re.search(r"\b(thuc te|vua|nhung|rieng|hien tai|toi|that|thiet|con khoan|con may|con don)\b", n):
                    continue
            names = named(n, group)
            if (len([k for k in shadow if k[0] == topic]) > 1 and not names
                    and re.search(r"\b(cai kia|don kia|may kia|cai nay hay|mot trong hai|khong nho cai nao)\b", n)):
                return self.stop("object", topic)
            if len(names) > 1 or re.search(r"\b(kien|don|may|lan|khoan|ho so|phong|lenh) khac\b",
                                           n.replace("tai khoan khac", "noi nhan moi")):
                return self.stop("object", topic)
            same = focus and focus[0] == topic
            obj = next(iter(names), focus[1] if same else "A")
            key = topic, obj
            explicit = bool(names or topics)
            if (self.suspended and reason_before == "object" and not names and not topics
                    and not correct.search(n)):
                return self.stop("object", topic)
            if denial.search(n) or re.search(r"\b(?:dung xoa|dung bo|khong rut|khong bo y|dung rut)\b", n):
                return self.stop("uncertain", topic)
            if "rut lai" in n or "khong nho" in n:
                return self.stop("ambiguous", topic)
            rec = shadow.setdefault(key, {"values": {}, "last": None, "time": {}, "history": []})
            vals, clocks = rec["values"], rec["time"]
            if undo.search(n) and "rut tien loi" not in n:
                slot = rec["last"]
                if slot is None or self.suspended or "?" in clause or touched or retracted:
                    return self.stop("ambiguous", topic)
                del vals[slot]
                del clocks[slot]
                rec["history"] = [item for item in rec["history"] if item[0] != slot]
                rec["last"] = None
                focus, retracted = key, True
                touched.add(key)
                continue
            is_fix = bool(correct.search(n)) or carried
            is_present = bool(present.search(n))
            is_old = bool(past.search(n)) and not is_present
            if future.search(n) or re.search(r"\b(dinh|tinh) (bam|gui|mo|chuyen|tra|nop|ky|cai|bat|cho)\b", n):
                if repeat.search(n) and vals and not self.suspended:
                    request = True
                elif touched:
                    continue
                else:
                    return self.stop("future", topic)
                continue
            literal = " ".join(correct.sub(" ", n).split())
            delta = assignments(group, literal)
            if delta is None:
                return self.stop("conflict", topic)
            asks = bool(repeat.search(n))
            if not delta:
                if re.search(r"\b(?:da huy|da rut quyen|da tat quyen|da go|thu hoi quyen|da huy bo|dong tai khoan|huy giao dich|da tat tro nang|huy lenh)\b", n):
                    return self.stop("cancelled", topic)
                if re.search(r"\b(hoan|huy|bo|chua) (lenh|thao tac|giao dich|vu nay)\b", n) and not asks:
                    return self.stop("missing", topic)
                if names and not vals and (asks or request):
                    return self.stop("object", topic)
                if asks or (names and vals):
                    if self.suspended and not names:
                        return self.stop("uncertain", topic)
                    request = True
                    focus = key
                elif is_fix or explicit:
                    carried = is_fix
                    focus = key
                elif re.search(r"\b(doi tuong nao|cua ai|cai nao|don nao)\b", n):
                    return self.stop("object", topic)
                continue
            if ("?" in clause and not asks) or ("hay la" in n and delta):
                return self.stop("uncertain", topic)
            if ("INSTALLED" in delta.values() and re.search(r"\b(chua|khong) cai\b", n)):
                return self.stop("conflict", topic)
            if retracted:
                return self.stop("conflict", topic)
            carried = False
            new_slots = []
            for slot, value in delta.items():
                old = vals.get(slot)
                if old and old != value:
                    if is_old and clocks[slot] == "now" and not is_fix:
                        ignored = True
                        continue
                    progression = (is_present or clocks[slot] == "past" or
                                   bool(re.search(r"\b(vua|moi day|sau do|moi nhat)\b", n)))
                    if not (is_fix or progression or ([old, value] in policy["forward"] and key not in touched)):
                        return self.stop("conflict", topic)
                if old == value and is_old and clocks[slot] == "now":
                    continue
                if old != value:
                    rec["history"] = (rec["history"] + [(slot, value)])[-16:]
                    new_slots.append(slot)
                vals[slot] = value
                clocks[slot] = "past" if is_old else "now"
            if {"GRANTED", "DOWNLOADED"} <= set(vals.values()):
                return self.stop("conflict", topic)
            if new_slots:
                changes.setdefault(key, set()).update(new_slots)
                rec["last"] = new_slots[0] if len(changes[key]) == 1 else None
            focus = key
            touched.add(key)
        if not touched and not request:
            if ignored:
                return self.reply("OTHER")
            return self.stop("missing", focus[0] if focus else self.topic)
        if len(touched) > 1:
            return self.stop("object")
        if not focus or not shadow[focus]["values"] and not retracted:
            return self.stop("missing", focus[0] if focus else self.topic)
        shadow = {key: rec for key, rec in shadow.items() if rec["values"] or key == focus}
        if len(shadow) > policy["max_events"]:
            return self.stop("capacity")
        self.events, self.active = shadow, focus
        self.topic = focus[0]
        self.values, self.last = shadow[focus]["values"], shadow[focus]["last"]
        self.suspended = False
        self.pending_topic = None
        self.revision += int(bool(changes or retracted or focus != before))
        self.reason = "retract" if retracted else "updated" if changes else "repeat"
        return self.reply("RETRACT" if retracted else "ANSWER")


def main():
    def guard(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)
    sys.addaudithook(guard)
    session = Scope()
    for line in sys.stdin.buffer:
        value = json.loads(line)
        if value is None:
            session = Scope()
        elif isinstance(value, str):
            print(json.dumps(session.step(value), ensure_ascii=True), flush=True)
        else:
            raise ValueError("expected user text or reset")


if __name__ == "__main__":
    main()
