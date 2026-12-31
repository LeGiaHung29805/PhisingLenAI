"""Post-lock experiment. Never used for the independent VN2/VN3 score."""
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
v3 = runpy.run_path(str(HERE / "agent.py"))
env = v3["env"]
kb = v3["kb"]
bank = json.loads((env["KB"] / "slot-phrases-dev.json").read_text(encoding="utf8"))


def phrase(expr):
    return re.compile(r"\b(?:" + expr + r")\b")


def compile_bank(name):
    return {key: phrase("|".join(items)) for key,items in bank[name].items()}


topics = compile_bank("topics")
facts = compile_bank("facts")
# Retain accents to distinguish "kể" from "kẻ", "nó" from "nợ".
reported = phrase(
    r"(?:anh|chị|cô|chú|bác|cậu|bạn|ông|bà|người|khách|em) (?:ấy|kia|đó|nọ|cùng phòng)"
    r"(?: còn| cũng| mới| vừa| có| lại){0,3} (?:bảo|kể|nói|nhắn|đăng)|"
    r"(?:trong|theo|đọc|xem) (?:bản tin|ảnh|đoạn (?:quay|phim|đó|ghi âm)|bài (?:viết|đăng)|video)|"
    r"(?:(?:nghe|có|một|người|bạn|nó|khách|bác|cô|chị|anh|cậu|mấy|ông|bà|đứa|bố|mẹ|phụ huynh) "
    r"(?:\w+ ){0,5}kể)|(?:người (?:viết|đăng) bài|máy mẫu|chuyện nhà họ)")
indirect = phrase(r"(?:ban|anh|chi|nguoi|co|bac|cau|ong|ba) (?:do|ay|kia) (?:noi|ke|bao)|"
                  r"(?:nguoi khac|ban cung lop|dong nghiep|hang xom|trong hinh|theo bai viet)")
background = phrase(
    r"(?:ban|me|anh|chi|bo|ba|em|di|chu|bac|cau|ong|co) (?:ho |ruot )?(?:e|chau|minh|toi|em|tui) "
    r"(?:vua |moi |da |co )?(?:noi|bao|ke|cai|bat|bam|nop|gui|dong|tra)|"
    r"(?:tren may|trong tai khoan|don cua|viec cua) (?:anh ay|co ay|chi ay|ban ay|no)|"
    r"nguoi (?:\w+ ){0,3}(?:noi voi|ke voi|bao voi) (?:toi|em|tui|minh) la (?:anh|chi|co ay|anh ay|ho)|"
    r"(?:video|doan quay|ban ghi|anh chup man hinh|buoi huong dan|buoi tap huan|buoi hoc)|"
    r"(?:nho|keu|bao) (?:con|chau|ong|ba|chi|anh|em) (?:doc|xem|kiem tra) (?:dum|cho|giup|gium)|"
    r"de (?:toi|tui|em|minh) (?:noi ro|ke them|kiem tra|xem lai|hoi lai)")
doubt = phrase(r"(?:doc|nhin|nghe|xem) (?:khong|ko|hong|chua) (?:ra|ro|duoc)|"
               r"(?:khong|chua) (?:nua|biet nua)$|khoan (?:rut|bo|xoa|go)|"
               r"(?:dau|nao co|chua he|dau co|co bao gio) (?:noi|bao|khang dinh|xac nhan)|"
               r"(?:toi|tui|em|minh|to|tau|e|minh chi) (?:doan|nghi rang|chi doan|ngo la)|"
               r"(?:chua|khong|hong|chang|cha|ko) (?:kip coi|kip xem|ro lam|tin chac|dam chac|dam xac nhan|kiem chung)|"
               r"(?:mang mang|hinh nhu|phong doan|chac la|co khi la|chua chac|hay chua)")
undo = phrase(r"(?:rut|bo|xoa|go|xin rut|thu lai) (?:lai |rieng |giup |ho )?"
              r"(?:y|loi|cau|thong tin|chi tiet|khuc|doan|phan|du kien) (?:vua|sau|cuoi|moi|do|em|tui|toi|minh|da|ve|noi)")
negated_undo = phrase(r"(?:dung|chua|khong|ko|k|chang|chua muon|khong muon) (?:xin |co )?(?:rut|bo|xoa|go|thu)")
correction = phrase(r"(?:noi|ghi|go|nhin|doc|nhap|nho|bao|nghe|xem) (?:bi |hoi )?(?:lon|sai|nham)|"
                    r"(?:chinh|sua|dinh chinh|noi) lai (?:la|cho|y|thong tin|giup|nha|nhe)|xin dinh chinh")
follow = phrase(r"(?:nhac|tom|gom|chot|noi|tong hop|ke|tom tat|tom luoc|tong ket) "
                r"(?:lai|tat|gon|y|ho|giup|dum|gium|ngan|cho|tinh hinh|thu)|"
                r"(?:can|nen|phai|gio|roi|tiep theo) (?:\w+ ){0,3}(?:lam gi|lam chi|xu ly sao|lam sao|tinh rang|lam rang)")
checking = phrase(r"(?:dang|bat dau|vua|moi|co|da) (?:mo|hoi|doc|xem|kiem tra|goi|tim|so|lien lac|nhan|kiem|check|soat|nghe)|"
                  r"(?:chua lien lac duoc|goi qua|kiem tra lai|tim lai|doi mot chut|doi chut|doi ti|dang dung may)")
foreign_turn = phrase(r"(?:con|nhung|rieng|chu) (?:ban than |chinh )?(?:tui|toi|em|minh|may toi|truong hop cua)")
veto = phrase(r"(?:khong|chua|hong|ko|chang|cha|chx|khong he|chua tung|chua he|khong phai|dung|cam|dinh|sap|se|neu)(?: \w+){0,2}$")
count = re.compile(r"\b([12])(?= (?:kien|goi hang|buu kien|don hang|kiện|gói hàng|bưu kiện|đơn hàng)\b)")


def surface(s):
    # No rewriting of the protected input until the safety screen has passed.
    return env["words"](re.sub(r"\b(?:chx|chua co he)\b","chua",s))


def signals(topic,n):
    found = {}
    for code,state in kb[topic]["states"].items():
        for match in facts[code].finditer(n):
            span = match[0]
            if veto.search(n[:match.start()].rstrip()):
                return None
            if re.search(r"\b(?:khong|chua|ko|chx|chang|hong)\b",span):
                # A loose middle wildcard must not consume an unmodelled negation.
                masked = re.sub(r"\b(?:khong|chua|ko|chx|chang|hong)\b","zzz",span)
                if facts[code].fullmatch(masked):
                    return None
            slot = state["slot"]
            if slot in found and found[slot]!=code:
                return None
            found[slot]=code
    return found


def choose(n):
    known = {k for k,g in kb.items()
             if g["find"].search(n) or v3["anchors"][k].search(n) or topics[k].search(n)}
    if len(known)==1:
        return next(iter(known))
    # Multiple named domains must be disambiguated by an actual predicate.
    supported = {k for k in (known or kb) if signals(k,n)}
    if len(supported)==1:
        key = next(iter(supported))
        if known or len([k for k in kb if env["assignments"](kb[k],n)])<=1:
            return key
    return None


class Dev(v3["Agent"]):
    def step(self,text):
        s=unicodedata.normalize("NFC",text.casefold()).strip()
        if len(s)>500 or re.search(r"https?://|@|<|>",s) or any(unicodedata.category(ch)=="Cf" for ch in s):
            return self.reply("BLOCK")
        for n in (env["words"](s),env["fold"](s)):
            if v3["unsafe"].search(n) or env["blocked"].search(n):
                return self.reply("BLOCK")
        s=count.sub(lambda m: "một" if m[1]=="1" else "hai",s)
        if re.search(r"\d",s):
            return self.reply("BLOCK")
        if any(ch in s for ch in '“”‘’"'):
            return super().step(s)
        n=surface(s)
        if (reported.search(s) or indirect.search(n) or background.search(n)) and not foreign_turn.search(n):
            return self.reply("OTHER")
        if env["context_only"](s,n):
            return super().step(s)
        if doubt.search(n) or negated_undo.search(n):
            return self.stop("uncertain",self.topic)
        if self.topic and (undo.search(n) or env["undo"].search(n)):
            g=kb[self.topic]
            named=env["named"](env["fold"](v3["prepare"](s)),g)
            delta=env["assignments"](g,n)
            is_latest=phrase(r"(?:vua|moi|cuoi|sau cung)").search(n)
            if (not delta and not is_latest or self.suspended or self.last is None or "?" in s or named or delta is None
                    or any(self.last!=k or self.values[k]!=v for k,v in delta.items())
                    or env["unrelated"](n,g) or env["denial"].search(n)
                    or any(other!=self.topic and cfg["find"].search(n) for other,cfg in kb.items())):
                return self.stop("ambiguous",self.topic)
            if not delta and phrase(r"(?:ve|lien quan|phan|chuyen|khoan|rieng)").search(n):
                return self.stop("ambiguous",self.topic)
            return super().step("rút ý cuối")
        candidate=choose(n)
        topic=self.topic or candidate or self.pending_topic
        if not topic:
            return super().step(s)
        g=kb[topic]
        if (env["unrelated"](n,g) or v3["other"].search(n)) and not foreign_turn.search(n):
            return super().step(s)
        if self.topic and candidate and candidate!=self.topic:
            return super().step(s)
        raw=env["fold"](v3["prepare"](s))
        delta=env["assignments"](g,raw)
        extra=signals(topic,n)
        is_question=bool(follow.search(n) or env["repeat"].search(raw))
        if (self.topic and delta=={} and extra=={} and not env["named"](raw,g)
                and not any(env[k].search(raw) for k in ("correct","undo","denial","future"))
                and not re.search(r"\b(huy|go|rut|thu hoi|xoa|khac|kia|hay la|doi y|chua|dinh|khong|co nen|da tat)\b",n)):
            if is_question:
                return super().step("nhắc lại")
            if checking.search(n):
                return self.reply("OTHER")
        if not self.topic and candidate and not any(cf["find"].search(raw) for cf in kb.values()):
            s=g["topic"][0]+" "+s
        if correction.search(n) and not env["denial"].search(raw):
            s="đính chính "+s
        # Promote only unambiguous new state evidence. The parent engine still
        # applies its own transition, object and rollback checks.
        if (extra and delta=={} and "?" not in s and not is_question
                and not any(env[k].search(raw) for k in ("denial","future","undo","outside","past"))
                and not v3["uncertain"].search(n) and not v3["timing"].search(n)
                and not env["named"](raw,g) and not foreign_turn.search(n)
                and not re.search(r"\b(?:neu|dinh|du tinh|hay la|thu hoi|da huy|khac|co nen|chua chac|chua dam|nhung)\b",n)):
            s+=" "+ " ".join(g["states"][code]["cues"][0] for code in extra.values())
        return super().step(s)


if __name__=="__main__":
    def audit(event,args):
        if event=="open" or event.startswith(("socket.","subprocess.","os.system","ctypes.")):
            raise RuntimeError("offline boundary: "+event)
    sys.addaudithook(audit)
    bot=Dev()
    for line in sys.stdin.buffer:
        request=json.loads(line)
        if request is None:
            bot=Dev()
        elif isinstance(request,str):
            print(json.dumps(bot.step(request),ensure_ascii=True),flush=True)
        else:
            raise ValueError("text expected")
