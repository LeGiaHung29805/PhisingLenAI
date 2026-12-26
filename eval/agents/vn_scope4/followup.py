"""Post-freeze experiment only. Never import from the locked benchmark."""
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
import re
import runpy
import unicodedata

HERE=Path(__file__).resolve().parent
v4=runpy.run_path(str(HERE/"agent.py"))
plan=runpy.run_path(str(HERE.parent/"vn_scope3/clarify.py"))["plan"]
fields=v4["attributes"]
kb=v4["kb"]


phrase=v4["rx"]
speaker=phrase(
    r"(?:dua|ong|ba|di|o|co|anh|chi|chu|bac|ban|con|cau|chu bac|tiem|nguoi) "
    r"(?:\w+ ){0,5}(?:ke|khoe|noi them|khoe them) (?:\w+ ){0,10}"
    r"(?:ho|no|ong|ba|di|o|co|chu|anh|chi|ban ay|ngay do|lan do|vu|ben|may|phi|tung)|"
    r"(?:anh|chi|bac|chu|co|o|di|ong|ba|cau|dua|ban|con|em) (?:\w+ ){0,5}(?:noi|bao|ke|khoe) "
    r"(?:\w+ ){0,4}(?:nha bac|no|co chua|anh ay|chi ay|bac ay|nguoi ta doi chi)|"
    r"(?:cua nha|lan cua|phieu (?:\w+ ){0,2}cua|may cua|don cua|ho so cua|phan cua|giao dich cua) "
    r"(?:ong|ba|bac|chu|co|di|nguoi ay|anh ay|chi ay|ban ay|no|o)|"
    r"(?:con em (?:tui|toi|minh)|(?:em|anh|chi) ho (?:noi|ke|khoe|bao)|ban be (?:cua|di cung)|ngan hang cua no|ben tuyen no|no gui them|no con noi)|"
    r"(?:ho|nguoi ta|ben do) (?:co |vua )?nhac (?:den|toi)|"
    r"trong (?:tin|anh|bai|doan phim) (?:con |cung )?co (?:cai |mot )?(?:ma|qr|duong dan|tin nhan)")
personal_uncertainty=phrase(
    r"(?:toi|tui|minh|m|em|e|to|chau|tau|con) (?:thi |van |con |dang )?"
    r"(?:khong|chua|hong|ko|chang|cha|k|chx) (?:nho|ro|chac|dam chac|biet|kiem chung|xac dinh|hieu|phan biet)|"
    r"(?:toi|tui|minh|em|e|to|tau) (?:dang |moi )?(?:tinh|dinh) (?:goi|hoi|mo|chuyen|nop|cap|cho)|"
    r"chua dam chac|chua biet co phai|khong nho ro|khong biet co phai")
recap=phrase(
    r"(?:nhac|tom|chot|gom|diem|tong hop|viet|ke|noi) (?:gon|lai|dum|gium|giup|tat|luoc|ho|dung)|"
    r"(?:goi y|huong dan|tu van|xem lai) (?:m|em|e|tui|toi|minh)|"
    r"(?:nen|can|phai) (?:\w+ ){0,3}(?:lam gi|lam j|lam chi|kiem tra gi|lam sao|tinh sao)")
correct_target=phrase(r"(?:xin |cho |em |toi |tui )?(?:rut|bo|go|xoa) (?:lai |rieng |giup |tui |em |toi ){0,3}"
                      r"(?:cau|y|thong tin|chi tiet|khuc|loi|phan|chuyen|vu)")
# Prefer the target stated before an explanation ("vì …", "chỉ giữ …").
targets={
    "JOB":(r"(?:tien ung|da ung|nop truoc|tra truoc|chua ung|coc)",r"(?:noi nhan|cho nhan|cho cu|nguoi nhan|vi nhan|tai khoan|doi cho|nhan ung)"),
    "INVEST":(r"(?:da nhan|nhan tien|tien ve|da ve|hien tren|so du)",r"(?:phi|khau tru|nop them)"),
    "RECOVERY":(r"(?:phi|chuyen tien|tien cong)",r"(?:truy cap|dieu khien|may|dien thoai|thiet bi|cap quyen)"),
    "SOCIAL":(r"(?:duyet|quet|dang nhap)",r"(?:loi (?:anh|chi|ban|nguoi|nhan)|nhan ho|nhan dum|co nho|phu nhan)"),
}


def normalize(s,topic):
    fixed=re.sub(r"\b(?:đính chính|dinh chinh)\b","xin sửa",s)
    n=v4["words"](fixed)
    uncertain=personal_uncertainty.search(n)
    if uncertain or "?" in fixed or any(x in fixed for x in "“”‘’\"«»"):
        return fixed
    if (not topic and phrase("tra (?:bo|hang|don|mon|cai)").search(n) and
            phrase("tien ve vi (?:moi |chi )?(?:duoc |co ){0,2}(?:phan nua|mot nua)").search(n)
            and not phrase("chua|khong|ko|chx|nghe noi").search(n)):
        return "đơn mua đang đổi trả, đã hoàn một nửa"
    if topic=="RECOVERY" or phrase(r"thu hoi|lay lai tien|doi lai khoan|doi tien|hua lay tien|lay tien (?:\w+ ){0,2}ve (?:gium|dum)").search(n):
        fixed=re.sub(r"\b(?:hứa |hua )?lấy tiền (?:\w+ ){0,2}về (?:giùm|dùm)\b","hứa lấy lại tiền",fixed)
        fixed=re.sub(r"\b(?:đòi công|đòi tiền công|đòi thù lao)\b","đòi phí",fixed)
        fixed=re.sub(r"\b(chưa|chua) (?:đưa|dua) (?:đồng|dong) (?:nào|nao|mô|mo)\b",r"\1 trả phí",fixed)
        fixed=re.sub(r"\bchưa được (?:tôi|em|tui|mình) cho điều khiển\b","tôi chưa cho điều khiển",fixed)
        fixed=re.sub(r"\b(chuyen|tra|gui|nop|dong) xong phi\b",r"da \1 phi",fixed)
        if phrase(r"dieu khien|truy cap (?:may|dt|dien thoai)").search(n):
            fixed=re.sub(r"\b(?:chua cho|chưa cho|chưa bấm cho phép)\s*[.!]*$","chưa cho điều khiển",fixed)
        if "xin sửa" in fixed:
            fixed=re.sub(r"\b(?:tôi|tui|em|mình) đã cho (?:họ|bên hỗ trợ) điều khiển\b",
                         "tôi đã cấp quyền điều khiển",fixed)
    elif topic=="JOB" or phrase(r"tuyen|nhan ca|tien ung|viec lam|ben thue").search(n):
        fixed=re.sub(r"\b(?:địa chỉ ví|chỗ ví|ví) nhận tiền\b","tài khoản nhận tiền",fixed)
        fixed=re.sub(r"\b(?:vẫn dùng đúng|vẫn là|vẫn giữ) (?:tài khoản|chỗ|nơi) nhận (?:tiền )?(?:ứng )?như (?:lúc đăng tin|hồi đầu|lần đầu)\b","vẫn tài khoản cũ",fixed)
        fixed=re.sub(r"\b(?:chỗ|nơi) nhận tiền ứng (?:họ )?vẫn (?:để |giữ )?nguyên như lần đầu\b","vẫn tài khoản cũ",fixed)
        fixed=re.sub(r"\bđịa chỉ ví vẫn như cũ\b","vẫn tài khoản cũ",fixed)
    elif topic=="INVEST" or phrase(r"dau tu|rut von|gop von|lenh rut").search(n):
        fixed=re.sub(r"\b(?:đã về thật trong|đã vào thật trong|vô tài khoản (?:tui|tôi|em) thiệt rồi|da ve that trong) (?:tài khoản|tk)\b","đã về tài khoản",fixed)
        fixed=re.sub(r"\b(?:tiền|khoản rút) vô tài khoản (?:tui|tôi|em) thiệt rồi\b","tiền đã về tài khoản",fixed)
    return fixed


class Revised(v4["Agent"]):
    """Separate post-lock development path. No label, retrieval or dataset access."""
    def step(self,text):
        s=unicodedata.normalize("NFC",text.casefold()).strip()
        probe=deepcopy(self)
        initial=v4["Agent"].step(probe,s)
        if initial["mode"]=="BLOCK":
            self.pending=probe.pending
            return initial
        n=v4["words"](s)
        visible=v4["words"](v4["quoted"].sub(" ",s))
        if v4["negative_withdraw"].search(n) and ("khoan rut" not in n or "khoan rút" in s):
            return self.ask()
        if self.topic and personal_uncertainty.search(visible) and not correct_target.search(visible):
            return self.ask()
        if any(c in s for c in "“”‘’\"«»"):
            return super().step(s)
        personal=v4["contrast"].search(s)
        if speaker.search(n) and (not personal or re.match(r"^con em (?:tui|toi|minh)\b",n)):
            return self.reply("OTHER")
        if self.topic in targets and correct_target.search(n) and not self.pending and "?" not in s:
            tail=next((x for x in re.split(r"[,.;]",s) if correct_target.search(v4["words"](x))),s)
            body=v4["words"](tail)
            body=body[correct_target.search(body).start():]
            target=re.split(r"[,.;]|\b(?:vi|chi giu|giu lai|con lai|boi vi|chi con)\b",body)[0]
            # Separate goals, not a guess based on the last updated slot.
            cue=targets[self.topic]
            choices=[i for i,p in enumerate(cue) if phrase(p).search(target)]
            if self.topic=="JOB" and 1 in choices and phrase("noi nhan|cho nhan|tai khoan|vi nhan|doi cho").search(target):
                choices=[1]
            owner=self.events.get((self.topic,self.active))
            if (len(choices)==1 and owner and choices[0] in owner["slots"]
                    and not v4["event"].search(n) and not v4["other"].search(n)
                    and not phrase("khoan (?:rut|bo)|dung (?:rut|bo)|khong (?:rut|bo)|khong muon").search(n)
                    and not v4["dev"]["reported"].search(s)
                    and not phrase("vi du|khong muon|dung|khoan bo|cho khac|khong rut|khong bo").search(target)):
                explicit=v4["collect"](target)[3][self.topic]
                if explicit and not explicit<=set(owner["slots"].values()):
                    return self.ask()
                del owner["slots"][choices[0]]
                owner["last"]=None
                return self.reply("RETRACT")
            if choices:
                return self.ask()
        fixed=normalize(s,self.topic)
        if (self.topic=="SOCIAL" and not self.pending and not v4["other"].search(n)
                and phrase("noi dung (?:la )?(?:anh|chi|ban ay|co ay) nho (?:toi|em|minh|tui|to)").search(n)
                and not phrase("khong|chua|ko|hong|k|co le|hinh nhu|gia su").search(n) and "?" not in s):
            fixed="người quen xác nhận đúng là nhờ"
        if self.topic and recap.search(n) and not self.pending and not v4["event"].search(n):
            if not v4["collect"](s)[3][self.topic] and not v4["doubt"].search(n) and not correct_target.search(n):
                if not v4["other"].search(n) and not phrase("khac|kia|huy|thu hoi quyen").search(n):
                    return super().step("nhắc lại")
        return super().step(fixed)


@dataclass(frozen=True)
class Scope:
    """Test-only snapshot of server-side identity, object and confirmed head."""
    owner:str
    session:str
    assessment:str
    release:str
    revision:int
    topic:str
    object_key:str
    confirmed:tuple[str,...]

    def valid(self):
        return (all(isinstance(x,str) and x.strip() for x in
                    (self.owner,self.session,self.assessment,self.release,self.topic,self.object_key))
                and type(self.revision) is int and self.revision>=0 and self.topic in fields
                and self.object_key in {"A","B","C"} and type(self.confirmed) is tuple
                and len(self.confirmed)<=2 and all(type(x) is str and x in kb[self.topic]["states"]
                                                  for x in self.confirmed))


def clarify(agent,text,*,snapshot,current,authorized=False,live=False):
    """Read-only simulation against a confirmed head. No change, no proposal, no logging."""
    denied=dict(keep=[],reply="",choices=[],status="DENY")
    if (authorized is not True or live is not True or not isinstance(snapshot,Scope) or not snapshot.valid()
            or not isinstance(current,Scope) or not current.valid() or current!=snapshot
            or (agent.topic,agent.active)!=(current.topic,current.object_key)
            or not isinstance(text,str) or len(text)>500):
        return denied
    record=agent.events.get((current.topic,current.object_key))
    if record is None or sorted(record["slots"].values())!=sorted(current.confirmed):
        return denied
    probe=deepcopy(agent)
    response=probe.step(text)
    if response["mode"]!="CLARIFY" or response["topic"]!=current.topic:
        return denied
    source=unicodedata.normalize("NFC",text.casefold()).strip()
    n,topics,reliable,ev=v4["collect"](source)
    # Bind the question to the unresolved dimension only. Never repeat a
    # previous assertion when actor, object or withdrawal target is uncertain.
    fallback=dict(plan(None,[],None),status="GENERIC")
    if (v4["other"].search(n) or v4["withdraw"].search(n) or v4["negative_withdraw"].search(n)
            or v4["event"].search(n) or re.search(r"\b(?:khac|kia|ai|cai nao|su kien nao)\b",n)
            or (topics and current.topic not in topics and not ev[current.topic])
            or reliable-{current.topic} or not v4["doubt"].search(n)):
        return fallback
    matches={i for i,expr in enumerate(fields[current.topic]) if expr.search(n)}
    matches.update(kb[current.topic]["states"][x]["slot"] for x in ev[current.topic])
    if len(matches)!=1:
        return fallback
    result=plan(current.topic,current.confirmed,next(iter(matches)),owner_verified=True,
                current=True,same_event=True)
    if not result["choices"]:
        return fallback
    return dict(result,status="DRAFT_ONLY")
