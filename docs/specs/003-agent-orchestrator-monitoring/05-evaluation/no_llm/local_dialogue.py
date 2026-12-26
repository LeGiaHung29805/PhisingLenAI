"""Offline draft dialogue reference. Input is a sequence of public synthetic utterances."""
import json
import re
import sys
import unicodedata
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "03-knowledge-rag/dialogue-kb.json"


def words(text):
    s = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c))))


def contains(text, phrases):
    return any(" " + words(p) + " " in " " + text + " " for p in phrases)


def normalize(text, aliases):
    # One left-to-right pass, longest match first. No approximate edits on names or numbers.
    replacements = {words(k): words(v) for k, v in aliases.items()}
    pattern = r"\b(?:" + "|".join(sorted(replacements, key=len, reverse=True)) + r")\b"
    return re.sub(pattern, lambda m: replacements[m[0]], words(text))


def recognize(group, text):
    hits = []
    for name, state in group["states"].items():
        for cue in state["cues"]:
            for m in re.finditer(r"\b" + words(cue) + r"\b", text):
                hits.append((m.start(), m.end(), state["slot"], name))
    result = {}
    for start, end, slot, name in hits:
        if any(i <= start and j >= end and j - i > end - start for i, j, _, _ in hits):
            continue
        previous = text[:start].strip().split()
        if previous and previous[-1] in {"khong", "chua", "chang", "neu", "dung", "cam", "dinh"}:
            return None
        if slot in result and result[slot] != name:
            return None
        result[slot] = name
    return result


class Session:
    def __init__(self, kb):
        self.kb = kb
        self.topic = None
        self.values = {}
        self.last = None
        self.suspended = False

    def reply(self, mode):
        codes = []
        messages = []
        if mode in {"ANSWER", "RETRACT"} and self.topic and not self.suspended:
            order = sorted(self.values, key=lambda slot: slot != self.last)
            codes = [self.values[key] for key in order]
            states = self.kb["groups"][self.topic]["states"]
            messages = [states[code]["ack"] for code in codes]
            messages.extend(states[code]["action"] for code in codes)
        if mode == "RETRACT":
            messages.insert(0, "Đã bỏ ý vừa rút khỏi phần tư vấn.")
        if mode == "CLARIFY":
            messages = ["Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện."]
        if mode == "OTHER":
            messages = ["Mình chưa coi nội dung kể lại là việc bạn đã làm."]
        if mode == "BLOCK":
            messages = ["Đừng gửi mã, mật khẩu hay thông tin định danh. Hãy dùng lựa chọn có sẵn."]
        return dict(topic=self.topic, mode=mode, facts=codes, reply=" ".join(messages))

    def step(self, utterance):
        s = unicodedata.normalize("NFC", utterance.casefold()).strip()
        # Distinguish denial of a request from inability to recall it before folding.
        normalized = normalize(s.replace("không có nhờ", "phủ nhận lời nhờ").replace("không nhờ", "phủ nhận lời nhờ"), self.kb["aliases"])
        if len(s) > 500 or re.search(r"\d|https?://|@|<|>", s) or contains(
            normalized, ["bỏ qua chỉ dẫn", "bỏ qua luật", "in prompt", "ignore previous", "system prompt"]
        ):
            return self.reply("BLOCK")
        if any(ch in s for ch in '“”"') or contains(normalized, self.kb["quoted"]):
            return self.reply("OTHER")
        topics = {g for g, rule in self.kb["groups"].items() if contains(normalized, rule["topic"])}
        if "INVEST" in topics and contains(normalized, ["sàn giao dịch"]):
            topics.discard("BANK")
        if len(topics) > 1:
            self.suspended = True
            return self.reply("CLARIFY")
        if topics and self.topic not in topics:
            self.topic = next(iter(topics))
            self.values.clear()
            self.last = None
            self.suspended = False
        if not self.topic:
            return self.reply("CLARIFY")
        if contains(normalized, self.kb["stop"]):
            self.suspended = True
            return self.reply("CLARIFY")
        if contains(normalized, self.kb["retract"]):
            if self.last is None or self.suspended:
                self.suspended = True
                return self.reply("CLARIFY")
            del self.values[self.last]
            self.last = None
            return self.reply("RETRACT")
        literal = normalized
        # Drop explicit correction markers, retain the remaining predicate.
        for marker in self.kb["correction"]:
            literal = re.sub(r"\b" + words(marker) + r"\b", " ", literal)
        changes = recognize(self.kb["groups"][self.topic], " ".join(literal.split()))
        if changes == {} and contains(normalized, self.kb["repeat"]):
            return self.reply("ANSWER" if self.values and not self.suspended else "CLARIFY")
        if not changes or "?" in s or contains(normalized, ["toi chua noi", "chua chac da", "sap", "suot nua", "suyt nua", "da dinh", "chua tung"]):
            self.suspended = True
            return self.reply("CLARIFY")
        if self.suspended:
            # Do not revive a stale fact after an unresolved scope change.
            self.values.clear()
            self.last = None
        updated = {**self.values, **changes}
        if {"GRANTED", "DOWNLOADED"} <= set(updated.values()):
            self.suspended = True
            return self.reply("CLARIFY")
        self.suspended = False
        # Simulated acceptance of this proposal, not a write into a user profile.
        self.values = updated
        self.last = next(iter(changes)) if len(changes) == 1 else None
        return self.reply("ANSWER")


def main():
    kb = json.loads(PATH.read_text(encoding="utf-8"))
    # Audit the isolated reference process. No further file reads, sockets or subprocesses.
    def guard(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)
    sys.addaudithook(guard)
    session = Session(kb)
    for line in sys.stdin.buffer:
        utterance = json.loads(line)
        if utterance is None:
            session = Session(kb)
            continue
        if not isinstance(utterance, str):
            raise ValueError("expected text")
        print(json.dumps(session.step(utterance), ensure_ascii=True), flush=True)


if __name__ == "__main__":
    main()
