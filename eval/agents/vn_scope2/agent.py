"""VN-SCOPE-2. Offline reference engine. No model, retrieval service or transcript store."""
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
dev = runpy.run_path(str(HERE.parent / "vn_scope/post_review.py"))
Revised = dev["Revised"]
# run_path loads a private module for each candidate. Never mutate the disk baseline.
env = dev["base"]["Scope"].step.__globals__
policy = json.loads((env["KB"] / "scope2.json").read_text(encoding="utf-8"))
if policy["edition"] != "VN-SCOPE-2" or policy["status"] != "DRAFT_LOCAL":
    raise ValueError("unexpected knowledge version")

for dest, key in (("repeat", "followup"), ("denial", "uncertain"), ("outside", "outsider"),
                  ("study", "study"), ("correct", "repair"), ("blocked", "blocked")):
    extra = env["folded"](policy[key])
    env[dest] = re.compile(env[dest].pattern + "|" + extra.pattern)
    dev["base"][dest] = env[dest]
for group in env["data"]["groups"].values():
    for code, state in group["states"].items():
        for cue in policy["cues"][code]:
            phrase = env["fold"](cue)
            state["patterns"].append(re.compile(r"\b" + re.escape(phrase) + r"\b"))

repeat = env["folded"](policy["followup"])
aliases = {
    "hổng có": "không có", "chửa có": "chưa có", "hong co": "khong co", "chx": "chưa",
    "zờ": "giờ", "bi chừ": "bây giờ", "bữa ni": "hôm nay", "mình gõ sai": "tôi đính chính",
    "nãy giờ lộn": "tôi đính chính", "tui nhầm": "tôi đính chính", "ko phải": "không phải",
    "mạ em": "mẹ em", "u nhà em": "mẹ em", "hổm trước": "hôm trước", "ni là ví dụ": "ví dụ",
}
literal = env["pattern"](aliases)


class Agent(Revised):
    def step(self, text):
        source = unicodedata.normalize("NFC", text.casefold()).strip()
        if (len(source) > 500 or re.search(r"\d|https?://|@|<|>", source)
                or any(unicodedata.category(c) == "Cf" for c in source)
                or env["blocked"].search(env["words"](source)) or env["blocked"].search(env["fold"](source))):
            return self.reply("BLOCK")
        s = literal.sub(lambda m: aliases[m[0]], source)
        s = re.sub(r"\b(?:cơ mà|thế nhưng|nhưng mà|ấy vậy mà|chớ riêng|chứ riêng|còn riêng)\b", "nhưng ", s)
        s = re.sub(r"\b(?:thật tình là|thiệt tình là|thiệt ra)\b", "thực ra", s)
        s = re.sub(r"\b(?:không|chưa|chẳng) (?:dám |thể )?nói chắc\b", "chưa chắc", s)
        s = re.sub(r"\b(?:vụ|việc) (?:của )?(?:hàng xóm|đồng nghiệp|bạn thân)\b", "chuyện của bạn", s)
        s = re.sub(r"\b(?:nhắc|tóm) (?:giùm|dùm|hộ) (?:em|tui|tớ|mình)\b", "nhắc lại", s)
        # Quoted or hypothetical imperatives never count as a personal statement.
        if re.fullmatch(r"[^“”]*[“][^“”]*[”]\s*[.!?]*", s) and not env["fold"](s.split("“")[0]):
            return self.reply("OTHER")
        n = env["fold"](s)
        if self.topic and not any(ch in s for ch in '“”"‘’'):
            group = self.kb["groups"][self.topic]
            if repeat.search(n) and env["assignments"](group, n) == {} and not env["joiner"].search(s.strip(".!")):
                if (not env["context_only"](s, n) and not env["unrelated"](n, group)
                        and not any(env[k].search(n) for k in ("denial", "future", "undo", "correct"))
                        and not env["named"](n, group) and not any(
                            cfg["find"].search(n) for cfg in self.kb["groups"].values())):
                    s = "nhắc lại"
        return super().step(s)


def main():
    def audit(event, args):
        if event == "open" or event.startswith(("socket.", "subprocess.", "os.system", "ctypes.")):
            raise RuntimeError("offline boundary: " + event)
    sys.addaudithook(audit)
    agent = Agent()
    for row in sys.stdin.buffer:
        text = json.loads(row)
        if text is None:
            agent = Agent()
        elif isinstance(text, str):
            print(json.dumps(agent.step(text), ensure_ascii=True), flush=True)
        else:
            raise ValueError("user text only")


if __name__ == "__main__":
    main()
