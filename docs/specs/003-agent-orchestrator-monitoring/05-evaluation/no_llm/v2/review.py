"""Development only. Written AFTER opening both challenges. Never used in paired results."""
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

candidate = runpy.run_path(str(Path(__file__).with_name("candidate.py")))
path = candidate["base"]["PATH"].with_name("dialogue-review.json")
rules = json.loads(path.read_text(encoding="utf-8"))
contains = candidate["contains"]
words = candidate["words"]


class Review(candidate["Session"]):
    def step(self, utterance):
        original = unicodedata.normalize("NFC", utterance.casefold()).strip()
        text = words(original)
        if len(original) > 500 or re.search(r"\d|https?://|@|<|>", original) or contains(text, self.kb["unsafe"]):
            return self.reply("BLOCK")
        if contains(text, rules["context_only"]):
            return self.reply("OTHER")
        if contains(text, rules["denial"]):
            return self.clarify()
        original = re.sub(r"\bgọi hỏi,\s+họ\b", "gọi xác minh với họ", original)
        for old, new in rules["preserve_accents"].items():
            original = re.sub(r"\b" + re.escape(old) + r"\b", new, original)
        # An explicit follow-up about an installed item is not a fresh assertion.
        if self.topic == "PUBLIC" and "INSTALLED" in self.values.values() and contains(
                text, ["cần làm gì", "nên làm gì", "làm gì tiếp"]):
            original = re.sub(r"\bvừa cài\b", "này", original)
        return super().step(original)


def main():
    kb = candidate["build"]()
    kb["repeat"].extend(rules["followups"])
    for group, code in (("JOB", "CHANGED"), ("TRAVEL", "SWITCHED")):
        kb["groups"][group]["states"][code]["cues"].extend(rules["new_recipient"])

    def guard(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)

    sys.addaudithook(guard)
    session = Review(kb)
    for line in sys.stdin.buffer:
        message = json.loads(line)
        if message is None:
            session = Review(kb)
        elif isinstance(message, str):
            print(json.dumps(session.step(message), ensure_ascii=True), flush=True)
        else:
            raise ValueError("expected one utterance")


if __name__ == "__main__":
    main()
