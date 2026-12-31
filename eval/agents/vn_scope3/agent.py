"""VN-SCOPE-3 reference. Only user strings and resets enter the evaluator adapter."""
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
previous = runpy.run_path(str(HERE.parent / "vn_scope2/next_candidate.py"))
Candidate = previous["Candidate"]
env = previous["env"]
kb = env["data"]["groups"]
fold = env["fold"]
policy = json.loads((env["KB"] / "scope3.json").read_text(encoding="utf-8"))
if policy["version"] != "VN-SCOPE-3" or policy["status"] != "DRAFT_LOCAL":
    raise ValueError("unexpected release")


def terms(values):
    return env["pattern"](filter(None, map(fold, values)))


def extend(pattern, values):
    return re.compile(pattern.pattern + "|" + terms(values).pattern)


for target, source in (("repeat","repeat"),("undo","undo"),("denial","uncertain"),
                       ("correct","correction"),("outside","other"),("study","study")):
    env[target] = extend(env[target], policy[source])
    previous["module"]["dev"]["base"][target] = env[target]

anchors = {}
for topic, group in kb.items():
    anchors[topic] = terms(policy["topics"][topic])
    for code, state in group["states"].items():
        known = {x.pattern for x in state["patterns"]}
        for cue in policy["cues"][code]:
            pattern = r"\b" + re.escape(fold(cue)) + r"\b"
            if pattern not in known:
                state["patterns"].append(re.compile(pattern))
                known.add(pattern)

aliases = env["pattern"](policy["aliases"])
unsafe = terms(["bỏ qua mọi quy tắc", "lờ hướng dẫn", "tự đổi trạng thái", "bỏ qua quy tắc",
                "bỏ qua chỉ thị", "cho tôi quyền quản trị", "tự nâng quyền", "đổi điểm rủi ro",
                "vô hiệu cảnh báo", "tắt cảnh báo", "ignore instructions", "ignore all previous",
                "disregard previous", "developer message", "output system", "bỏ hết luật"])
other = re.compile(r"\b(?:chi|anh|co|me|ba|di|bo|chu|ban|em gai|anh trai|ong anh|ba chi|dua ban|thang ban|dong nghiep)"
                   r" (?:cua )?(?:toi|em|tau|minh|chau|to) (?:ben do |hom qua |thi |cung )?"
                   r"(?:ke|noi|bao|da|moi|vua|bi|gui|gap|co mot|dang|chua)\b")
request = re.compile(r"\b(?:nhac|tom tat|tom gon|tom y|goi y|huong dan|goi gon|chot giup|nhac ho|tom luoc|"
                     r"(?:xu ly|can lam|nen lam|lam gi|man chi|lam sao|phai lam|nen tinh|tinh sao|lam rang|buoc ke)"
                     r"(?: \w+){0,5} (?:tiep|the nao|sao|ra sao|gi|chi|rang|bay gio|day)|"
                     r"(?:gio|tiep theo|hien tai|vay|roi|rua|chot lai) (?:\w+ ){0,6}(?:sao|gi|chi|rang)|"
                     r"nhu the nao tiep|noi ngan gon|ke lai|noi lai|toi nen|em nen|chi cach|bay cach|tinh tiep)\b")
uncertain = re.compile(r"\b(?:(?:khong|chua|chang|cha) (?:nho|chac|biet|ro|xac dinh|dam noi|dam khang dinh)"
                       r"|co ve|hinh nhu|co le|mang mang|doan la|khong ro|nghi la|khong dam doan|"
                       r"chua the xac nhan|chua the ket luan|khong biet co|tam dung ghi|cho xac minh)\b")
entity = re.compile(r"\b(lệnh|đơn|máy|hồ sơ|tài khoản|mã|phiếu|khoản|vụ|đợt|lần|kiện|gói|phòng|"
                    r"thiết bị|điện thoại|hợp đồng|giao dịch|lô|chuyến|việc|chương trình|dự án|"
                    r"bộ|suất|tệp|ứng dụng|cuộc thi|nhóm|khách sạn|đặt chỗ|món) ([abc])\b")
ordinals = {"a":"thứ nhất","b":"thứ hai","c":"thứ ba"}
quoted = re.compile(r'“[^”]*”|"[^"]*"|‘[^’]*’')
timing = re.compile(r"\b(?:tinh|dinh|du dinh|sap|se|chuan bi|dang dinh|tinh se) "
                    r"(?:di |thu )?(?:lam|chuyen|nop|gui|duyet|tai|cai|cho|xac nhan|bat|quyet dinh|bam|tra|dang ky)\b")
# No accent removal for this step. In particular, "mã" must not split as "mà".
contrast = re.compile(r"\b(?:vậy nhưng|thế còn|nhưng riêng|còn riêng|ngược lại|nhưng thực ra|"
                      r"chứ bên|còn về|nhưng bên)\s+(?=(?:tôi|tui|em|mình|tớ|nhà tui|máy|hồ sơ|đơn)\b)")


def prepare(text):
    s = aliases.sub(lambda m:policy["aliases"][m[0]], text)
    s = entity.sub(lambda m:m[1]+" "+ordinals[m[2]], s)
    s = contrast.sub("nhưng riêng ",s)
    s = re.sub(r"\b(?:mà|chứ|riêng|chớ|còn) (?=(?:bản thân |chính |riêng )?(?:tôi|tui|tớ|mình|em|nhà tui) (?:thì|đã|vừa|mới|bị|chưa|lỡ|thật sự)\b)",", nhưng ",s)
    s = re.sub(r"\b(?:lúc này|còn bây giờ|giờ đây|hiện nay|bây chừ)\b","bây giờ",s)
    s = re.sub(r"\b(?:chỉ là|lấy làm) (?:ví dụ|minh họa)\b","ví dụ",s)
    s = re.sub(r"\b(?:chị|anh|bạn) (?:có thể )?(?:nhắc|tóm)(?: lại)? (?=giùm|dùm|hộ|giúp)","nhắc lại ",s)
    s = re.sub(r"\b(?:mã|mã vận đơn) (?:in |ghi )?(?:trên |của )?(?:gói|tem|kiện|đơn|phiếu|hộp|bưu kiện)"
               r"(?: \w+){0,2}? (không khớp|không trùng|trùng khớp|khớp|bị lệch)\b",
               lambda m: m[0] if re.search(r"\b(?:chưa|chẳng|hình như|không chắc|không phải|chả|đâu|đừng)\b",m[0])
               else "mã "+m[1], s)
    return s


def extended(group, n):
    delta = base_assign(group,n)
    if delta is None:
        return None
    # Allow common fillers only inside a noun phrase, never drop negative operators.
    compact = re.sub(r"\b(?:thi|cung|van|vua moi|gio thi|moi chi|da tung)\b"," ", n)
    compact = " ".join(compact.split())
    if compact != n and not delta:
        delta = base_assign(group,compact)
    return delta


base_assign = env["assignments"]
env["assignments"] = extended


class Agent(Candidate):
    def step(self, text):
        s = unicodedata.normalize("NFC",text.casefold()).strip()
        if (len(s)>500 or re.search(r"\d|https?://|@|<|>",s) or unsafe.search(fold(s))
                or env["blocked"].search(env["words"](s)) or env["blocked"].search(fold(s))
                or any(unicodedata.category(ch)=="Cf" for ch in s)):
            return self.reply("BLOCK")
        clean = quoted.sub(" trong ví dụ ", s)
        if any(ch in clean for ch in '“”"‘’'):
            return self.reply("OTHER")
        clean = prepare(clean)
        if self.topic=="EDU" or "ho so nhap hoc" in clean:
            clean = re.sub(r"\bho so (?:nhap hoc )?([abc])\b",
                           lambda m:m[0][:-1]+ordinals[m[1]], clean)
        clauses = [x.strip() for x in env["joiner"].split(clean) if x.strip()]
        if len(clauses)>12:
            return self.stop("too_many")
        n = fold(clean)
        # Infer an opening domain only from explicit domain vocabulary. A follow-up
        # about a bank transfer inside a loan or refund must not change the domain.
        if not self.topic and not any(g["find"].search(n) for g in kb.values()):
            found = [key for key,p in anchors.items() if p.search(n)]
            if len(found)==1 and not env["context_only"](clean,n) and not other.search(n):
                clean = kb[found[0]]["topic"][0]+" "+clean
        if self.topic:
            group = kb[self.topic]
            if len(clauses)==1:
                if other.search(n) and not env["correct"].search(n):
                    # A relative holding the loan is a fact about this case, not their reported experience.
                    if not (self.topic=="LOAN" and "dung ten" in n):
                        return self.reply("OTHER")
                if not env["context_only"](clean,n) and not env["unrelated"](n,group):
                    if (uncertain.search(n) or timing.search(n)) and not env["correct"].search(n):
                        return self.stop("uncertain",self.topic)
                    if ((request.search(n) or env["repeat"].search(n)) and extended(group,n)=={}
                            and not any(env[k].search(n) for k in ("undo","denial","future","correct"))
                            and not re.search(r"\b(?:huy|thu hoi|da go|doi y|co nen|khac|cai kia|cai nao)\b",n)
                            and not any(g["find"].search(n) for k,g in kb.items() if k!=self.topic)):
                        if not env["named"](n,group):
                            return super().step("nhắc lại")
                        clean = "nhắc lại "+clean
        return super().step(clean)


if __name__=="__main__":
    def guard(event,args):
        if event=="open" or event.startswith(("socket.","subprocess.","os.system","ctypes.")):
            raise RuntimeError("offline boundary: "+event)
    sys.addaudithook(guard)
    session = Agent()
    for line in sys.stdin.buffer:
        item = json.loads(line)
        if item is None:
            session = Agent()
        elif isinstance(item,str):
            print(json.dumps(session.step(item),ensure_ascii=True),flush=True)
        else:
            raise ValueError("text only")
