"""Development only. Corrections informed by the 96-pair challenge."""
from pathlib import Path
import re
import runpy
import unicodedata

module = runpy.run_path(str(Path(__file__).with_name("agent.py")))
env = module["env"]
# Vocabulary is evaluated after the same normalization as the utterance.
for key, bank in (("denial", "uncertain"), ("outside", "outsider"), ("repeat", "followup")):
    extra = [env["fold"](x) for x in module["policy"][bank]]
    if key == "denial":
        extra += ["chua dam khang dinh", "khong dam khang dinh", "nho mang mang"]
    if key == "repeat":
        extra += ["gio can lam sao", "phai sao", "gio xu ly sao", "xu ly the nao", "xu ly sao day"]
    env[key] = re.compile(env[key].pattern + "|" + env["pattern"](filter(None,extra)).pattern)
    module["dev"]["base"][key] = env[key]


class Candidate(module["Agent"]):
    def step(self, text):
        s = unicodedata.normalize("NFC",text.casefold()).strip()
        if (len(s)>500 or re.search(r"\d|https?://|@|<|>",s) or env["blocked"].search(env["words"](s))
                or env["blocked"].search(env["fold"](s)) or any(unicodedata.category(c)=="Cf" for c in s)):
            return super().step(text)
        s = re.sub(r"\bđặt cỗ\b","đặt tiệc",s)
        s = re.sub(r"\bphiếu ([abc])\b", lambda m: "phiếu "+{"a":"thứ nhất","b":"thứ hai","c":"thứ ba"}[m[1]], s)
        if self.topic == "DELIVERY":
            # Only bridge short noun phrases, never cross a subject, negation or clause boundary.
            s = re.sub(r"\bmã (?:trên )?(?:thùng|gói|tem|kiện|hộp) [a-zà-ỹ]+ (không khớp|trùng với đơn)\b",
                       lambda m: "mã không khớp" if m[1]=="không khớp" else "mã trùng", s)
        if self.topic and re.fullmatch(r"(?:tớ |em |tôi |mình )?xử lý (?:việc|vụ) (?:\w+ ){1,3}thế nào(?: nhỉ)?\??",s):
            n = env["fold"](s)
            group = self.kb["groups"][self.topic]
            if (env["assignments"](group,n)=={} and not env["named"](n,group)
                    and not env["denial"].search(n) and not env["unrelated"](n,group)
                    and not env["context_only"](s,n)):
                s = "nhắc lại"
        return super().step(s)


def replay():
    bench = runpy.run_path(str(Path(__file__).with_name("review.py")))
    m = bench["m"]
    m["verify"]("data.lock.json")
    rows = m["load"](m["HERE"]/"input.json")
    outputs = {}
    for row in rows:
        s = Candidate()
        outputs[row["id"]] = [s.step(t) for t in row["turns"]]
    labels = m["load"](m["HERE"]/"oracle.json")
    bench["corrected"](labels)
    pairs,_ = m["validate"](rows, labels)
    counts,hits,_ = m["BASE"]["score"](pairs,outputs)
    return {k:counts[k] for k in ("both_final","turn","dialogue","false_attribution")}, [k for k,v in hits.items() if not v]


if __name__=="__main__":
    print("Regression only", replay())
