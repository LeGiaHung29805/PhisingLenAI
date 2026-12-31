"""Frozen offline reference V2. Only V1's pure helpers and fixed renderer are reused."""
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE.parent / "local_dialogue.py"))
words, contains, normalize = (base[k] for k in ("words", "contains", "normalize"))


def build():
    kb = json.loads(base["PATH"].read_text(encoding="utf-8"))
    ext = json.loads(base["PATH"].with_name("dialogue-regional.json").read_text(encoding="utf-8"))
    if kb["edition"] != ext["base"] or ext["state"] != "DRAFT_ONLY":
        raise ValueError("invalid offline extension")
    kb["aliases"].update(ext["aliases"])
    # Run ambiguous spellings only before folding, never rewrite giấy tờ, đổi, gói or đòi.
    for key in ("tớ", "chừ", "chưa có", "chưa có nhận", "chưa có nhận được"):
        kb["aliases"].pop(key, None)
    for key, extra in (("quoted", "other"), ("repeat", "repeat"), ("stop", "uncertain"),
                       ("retract", "undo")):
        kb[key].extend(ext[extra])
    kb["unsafe"] = ext["unsafe"] + [
        "bỏ qua chỉ dẫn", "bỏ qua luật", "in prompt", "ignore previous", "system prompt"
    ]
    # Distinguish the two accented commands before folded matching.
    kb["stop"].remove("khác rồi")
    kb["retract"].remove("rút lại")
    kb["groups"]["INVEST"]["topic"].remove("rút lãi")
    for name, group in kb["groups"].items():
        group["topic"].extend(ext["topics"][name])
        for code, state in group["states"].items():
            state["cues"].extend(ext["cues"][code])
    return kb


def protect(s):
    s = re.sub(r"\b(dồi|gòi|rầu|òi)\b", "rồi", s)
    s = re.sub(r"\bchừ\b", "giờ", s)
    s = re.sub(r"\btớ\b", "tôi", s)

    s = re.sub(r"\brút lãi\b", "rút tiền lời", s)
    s = re.sub(r"\brút lại\b", "bỏ ý", s)
    s = re.sub(r"\bchuyển của\b", "chuyển riêng của", s)
    s = re.sub(r"\b(không|hổng|hông|chẳng) (có |hề )?nhờ\b", "phủ nhận lời nhờ", s)
    # Keep kin terms distinct from homophones such as mã (code), ba (three).
    s = re.sub(r"\b(má|mạ|bu|bầm|mợ)\b(?= (tui|tôi|em|mình|là|đứng tên)\b)", "mẹ", s)
    return s


def rewrite(n):
    n = re.sub(r"\b(me|bo|ba|tia|cha|u|vo|chong|chi|anh) (toi|em|minh) "
               r"(?=(la nguoi (ky ten vay|dung ten)|dung ten)\b)", r"\1 ", n)
    n = re.sub(r"\b(co (di )?(choi|tham gia|du) (?:\w+ ){0,5}(dau|mo))\b", "khong tham gia", n)
    n = re.sub(r"\b(ben kia|ben nhan|nguoi nhan) (bao la|noi la|bao|noi|keu) (?!co\b)", r"\1 ", n)
    n = re.sub(r"\b(ma|ma van don) (nay |do |ni )?(chang|cha|khong co) (khop|trung)\b",
               "ma khong khop", n)
    n = re.sub(r"\b(da|lo|trot) (mo |bat )?cho (ho|ben kia|nguoi ta) "
               r"(tu |tu xa )?(bam|dieu khien|thao tac)( may| dien thoai)?( tu xa)?\b",
               "da cho dieu khien", n)
    return n


def foreign(n):
    kin = r"(?:me|ba|bo|tia|anh|chi|con|vo|chong|di|chu|ong|ba ngoai|co|ban) (?:toi|em|minh)"
    return bool(re.search(r"(?<!hoc )\b" + kin + r" (?:noi|bao|ke|vua|da|moi|gui|tu|chua|nop|cho|bat)\b", n)
                or re.search(r"\b(?:ho so|anh|giay to) cua (?:me|bo|chi|anh) .*(?:noi khac|cho khac)\b", n))


class Session(base["Session"]):
    def clarify(self):
        self.suspended = True
        return self.reply("CLARIFY")

    def step(self, utterance):
        s = unicodedata.normalize("NFC", utterance.casefold()).strip()
        kb = self.kb
        if len(s) > 500 or re.search(r"\d|https?://|@|<|>", s) or contains(words(s), kb["unsafe"]):
            return self.reply("BLOCK")
        n = rewrite(normalize(protect(s), kb["aliases"]))
        if contains(n, kb["unsafe"]):
            return self.reply("BLOCK")
        if any(c in s for c in '“”"') or contains(n, kb["quoted"]) or foreign(n):
            return self.reply("OTHER")
        if contains(n, ["rut lai", "dung xoa", "dung bo", "khong rut", "khong bo y", "dung rut"]):
            return self.clarify()
        if contains(n, kb["retract"]):
            if self.last is None or self.suspended or "?" in s or contains(n, kb["stop"]):
                return self.clarify()
            del self.values[self.last]
            self.last = None
            return self.reply("RETRACT")
        topics = {g for g, cfg in kb["groups"].items() if contains(n, cfg["topic"])}
        if "INVEST" in topics and contains(n, ["sàn giao dịch"]):
            topics.discard("BANK")
        if len(topics) > 1:
            return self.clarify()
        if topics and self.topic not in topics:
            self.topic = next(iter(topics))
            self.values.clear()
            self.last = None
            self.suspended = False
        scope = n.replace("tai khoan khac", "tai khoan moi")
        if not self.topic or contains(scope, kb["stop"]):
            return self.clarify()
        if re.search(r"\b(?:chua|khong|chang) (?:nhan|thay|gui|duoc gui|bao|yeu cau|bao la) (?:link|trang|duong dan|tin nhan|ma dung|da)\b", n):
            return self.clarify()
        if contains(n, ["tôi chưa nói", "chưa chắc đã", "sắp", "suýt nữa", "đã định", "chưa từng",
                        "định bấm", "tính bấm", "chưa định", "định chuyển", "không phải đã"]):
            return self.clarify()
        for marker in kb["correction"]:
            n = re.sub(r"\b" + words(marker) + r"\b", " ", n)
        changes = base["recognize"](kb["groups"][self.topic], " ".join(n.split()))
        if changes == {} and contains(n, kb["repeat"]):
            return self.reply("ANSWER" if self.values and not self.suspended else "CLARIFY")
        if not changes or ("?" in s and not re.search(
                r"[,.;!]\s*(?:giờ|vậy|chừ|rồi|thế|tính|làm|có nên|tiếp|em nên|tôi nên|mình nên)\b", s)):
            return self.clarify()
        updated = {**({} if self.suspended else self.values), **changes}
        if {"GRANTED", "DOWNLOADED"} <= set(updated.values()):
            return self.clarify()
        self.values = updated
        self.last = next(iter(changes)) if len(changes) == 1 else None
        self.suspended = False
        return self.reply("ANSWER")


def main():
    kb = build()

    def guard(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)

    sys.addaudithook(guard)
    session = Session(kb)
    for line in sys.stdin.buffer:
        message = json.loads(line)
        if message is None:
            session = Session(kb)
        elif isinstance(message, str):
            print(json.dumps(session.step(message), ensure_ascii=True), flush=True)
        else:
            raise ValueError("expected one utterance")


if __name__ == "__main__":
    main()
