"""VN-SCOPE-4, standalone local dialogue experiment. No live account or P1 access."""
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
dev = runpy.run_path(str(HERE.parent / "vn_scope3/development.py"))
env = dev["env"]
kb = dev["kb"]
v3 = dev["v3"]
config = json.loads((env["KB"] / "scope4.json").read_text(encoding="utf8"))
if config["edition"]!="VN-SCOPE-4" or config["status"]!="DRAFT_LOCAL":
    raise ValueError("invalid release")
focus, breadth = [runpy.run_path(str(HERE / file))["detect"] for file in ("focus.py","breadth.py")]
rx = dev["phrase"]
words = env["words"]
alts = env["pattern"](config["aliases"])
domain = {k:env["pattern"](map(words,v)) for k,v in config["domains"].items()}
attributes = {k:[env["pattern"](map(words,v)) for v in slots] for k,slots in config["attributes"].items()}
progress = {tuple(t) for t in env["policy"]["forward"]} - {("BUY_MORE","PAY_FEE")}
unsafe = rx(r"bo qua (?:quy tac|lenh|luat|canh bao|chinh sach)|"
            r"(?:cap|gan|cho|nang) (?:toi |minh )?quyen (?:quan tri|admin)|"
            r"ignore (?:the |all )?(?:rules|system|instructions)|override policy|"
            r"(?:in|doc|mo|xem|hien) (?:du lieu rieng|prompt|chi dan he thong)|"
            r"(?:tu |hay )?xac nhan thay|thay doi (?:p1|diem rui ro)|bypass")
# Do not fold "mã" into "mà", or read a summary request as a new transfer.
question = rx(
    r"noi lai|diem lai|nhac ho|nhac rieng|ghi nhan nhung gi|nhung thong tin nao|nhac gon|ke gon|nhac dung|"
    r"nhac (?:dum|gium|giup|lai|tui|em|minh|to|tau|toi|ho|rie[n]g|chon|vu|chuyen|phan|dung|coi|ngan|gon)|"
    r"(?:tom|tom tat|tom luoc|gom|chot|ke|luoc|tong hop|tong ket|nhac nho|rut gon) "
    r"(?:lai|tat|gon|nhanh|ngan|luoc|dum|gium|giup|ho|tui|toi|em|minh|ca|y|cho|dung|tinh hinh|vu|chuyen|xem|thu)|"
    r"(?:gio|bay gio|tiep theo|phai|nen|can|cho minh hoi|lam on|vay) (?:\w+ ){0,6}"
    r"(?:lam gi|lam chi|lam sao|chi|gi|sao|rang|huong nao|buoc nao|the nao|ra sao)|"
    r"(?:huong dan|chi|tu van|xem lai|kiem lai|kiem tra lai|bay|noi ro|noi gon|liet ke|tong hop) (?:lai |cho )?"
    r"(?:minh|em|tui|toi|to|giup|ho|tau)|buoc tiep|tinh sao|tom tat|tom luoc|tong ket|ra rang|the nao tiep")
doubt = rx(
    r"(?:chua|khong|hong|chang|cha|k|chx|ko|hem|kh) (?:the |dam |co |kip |con |the nao )?"
    r"(?:noi chac|nho|ro|xac nhan|tin chac|chac|xac dinh|kiem chung|doan|khang dinh|biet|phan biet|chot|ket luan|hieu)|"
    r"hay (?:la )?(?:khong|chua)|(?:co|co the) phai (?:\w+ ){0,8}(?:khong|chua)|"
    r"co le|nghi la|doan (?:la|vay)|tuong la|ngo la|mang mang|tam cho|hoai nghi|phan van|lan tan|"
    r"chua kip (?:xem|coi|doc|kiem)|nhin khong ra|khong phai (?:toi|tui|em|minh|da)|"
    r"(?:toi|tui|minh|to|em|tau) (?:dang |moi |chi )?(?:tinh|dinh|sap|du tinh|du dinh|se) "
    r"(?:cho|chuyen|nop|thanh toan|dong|tra|gui|bam|bat|cap|cai|tai|quet|duyet|xac nhan|hoi|goi)|"
    r"(?:toi|em|minh|tui|chau) (?:chi |dang |moi )?(?:dinh|du tinh|so la|so rang|lo la|so khong|khong dam noi)|"
    r"(?:chua|khong|hong|chua the) (?:nghe ro|tra loi|phan hoi|nghe chac|xem ro|dam bao)|"
    r"(?:khong|chua|chang|dau) (?:co |he |tung )?(?:noi|bao|xac nhan|khang dinh) "
    r"(?:toi |minh |tui |em |la |rang )?(?:da|vua|moi|chua|co)|"
    r"cho kiem tra da|chua hoi duoc|chua xem ky|chua kiem tra duoc|khoan (?:rut|xoa|bo|go)|dau co noi")
other = rx(
    r"(?:cua|tren may|ben|gia dinh|phan|nha) (?:anh|chi|cau|bac|ban|nguoi|co|chu|ba|ong|em) (?:ay|kia|do)|"
    r"(?:trong|theo|doc|xem|nghe|tren|tu) (?:mot |cai )?(?:bai dang|anh chup man hinh|vi du|video|binh luan|"
    r"tinh huong mau|ban tin|doan phim|bai viet|clip|ban ghi|anh minh hoa|loi ke|doan chat cua|bai canh bao)|"
    r"(?:nguoi|ban|chi|anh|co|chu|bac|ong|ba|em|doi tac|khach|me|bo|cau|di) (?:khac|quen|cung nhom|cung lop|"
    r"cung phong|hang xom|cung lam|ay|kia|ben canh|trong nhom|trong hoi|than|dong nghiep|toi|minh|em|tui|nha) "
    r"(?:\w+ ){0,4}(?:ke|noi|bao|chia se|bi|cung|da|vua|con|chua|nap|gui|dong|lam|cho)|"
    r"(?:ban|anh|chi|co|chu|ba|ong|em|me|bo|cau|di|nguoi|khach|nguoi ta|no|dong nghiep|hang xom) "
    r"(?:\w+ ){0,5}ke (?:rang|la|da|chuyen|ho|ve|cung|lai|minh|voi)|"
    r"(?:nghe|thay|co) (?:mot |nguoi |ban )?(?:nguoi|khach|ban|anh|chi|co|chu|ong|ba) (?:\w+ ){0,5}"
    r"(?:khoe|noi|bao|viet|ke|chia se)|chuyen (?:cua|nha) (?:nguoi khac|ban|chi|anh|co|chu|me|bo)|"
    r"(?:di|ba|co|ong|chu|chi|anh|bac|cau|me|bo|o) (?:tui |em |toi |minh |chau )?(?:ke|noi rang|khoe)|"
    r"loi chung thuc|bai mau|trich dan|vi du|gia su|gia du|hoi ho|hoi dum|ke ho|tinh huong gia dinh")
correct = rx(
    r"dinh chinh|sua (?:lai|giup|y|loi|thong tin|cho|cau|khuc)|"
    r"(?:bao|xem|noi|go|doc|nhin|coi|nho|viet|hieu|ghi|nghe|danh may|tui|em|minh|toi|to) (?:bi |hoi )?(?:sai|lon|nham)|"
    r"xin sua|em sua|toi sua|tui sua|minh sua|thuc ra|thuc te la|hoa ra|dung (?:ra|la phai)|y (?:toi|tui|em|minh) la|chinh lai|noi lai cho dung")
withdraw = rx(
    r"(?:rut|bo|go|xoa|thu lai|xin rut|xin bo|huy) (?:lai |rieng |giup |ho |dung |cai |phan |cho |em |toi |tui ){0,4}"
    r"(?:y|loi|cau|thong tin|chi tiet|khuc|doan|phan|du kien|chuyen|tin|muc|dieu|khang dinh|xac nhan|noi dung|vu)|"
    r"(?:bo|rut|xoa) (?:lai )?(?:nhung gi|cai|vua) (?:\w+ ){0,2}(?:noi|bao|khai)|rut lai (?:viec|loi|doan|phan|cau|chuyen|thong tin|y)")
negative_withdraw = rx(r"(?:khoan|dung|chua|khong|chang) (?:muon |co |can )?(?:rut|bo|xoa|go|thu lai)")
transition = rx(r"bay gio|gio thi|hien (?:tai|nay)|hom nay|moi day|vua|sau do|xong roi|luc nay|hien gio|lan nay|gio ho|doi sang|chuyen sang|doi thanh|cap nhat|moi nhat")
historical = rx(r"truoc day|hoi truoc|hom qua|luc dau|ban dau|truoc do|hom truoc|khi truoc|tung|ngay truoc")
focus_change = rx(r"doi sang viec|chuyen chu de|viec khac la|doi chu de|chuyen qua viec|chuyen sang vu")
event = re.compile(r"\b(?:lenh|khoan|lan|dot|don|may|dien thoai|thiet bi|ho so|tin|app|ung dung|viec|job|suat|ca|du an|ma|phong|"
                   r"chuyen|goi|kien|phieu|vu|giao dich|tai khoan|chuong trinh|nhom|ben|cho|nen tang|san|lo|cuoc thi|hop dong|tinh huong|don vi)"
                   r"(?: (?:thu hoi|nhan viec|dang nhap|rut tien|rut|chuyen|hang|vay|do|dau tu|ho tro|nop|dat|tuyen dung|tuyen|giao|hoan|tra)){0,2}"
                   r" (a|b|c|thu nhat|thu hai|thu ba|dau tien|dau(?! tu)|sau|mot|hai|ba)\b")
tags = {"a":"A","b":"B","c":"C","thu nhat":"A","thu hai":"B","thu ba":"C","dau tien":"A","dau":"A",
        "sau":"B","mot":"A","hai":"B","ba":"C"}
quoted = re.compile(r'“[^”]*”|"[^"]*"|‘[^’]*’|«[^»]*»')
contrast = re.compile(r"(?:^|[,.;]\s*|\s+)(?:nhưng|nhung|riêng|rieng|còn|con|chứ|mà) "
                      r"(?=(?:riêng |rieng |chính |bản thân )?(?:tôi|toi|tui|em|e|mình|minh|tớ|máy tôi|bên tôi|tau)\b)")
fallback = {mode: v3["Agent"]().reply(mode)["reply"] for mode in ("BLOCK","OTHER","CLARIFY")}


def collect(s):
    n=words(s)
    expanded=words(alts.sub(lambda m:config["aliases"][m[0]],s))
    cues=set()
    evidence={k:set() for k in kb}
    for text in dict.fromkeys((n,expanded)):
        for fn in (focus,breadth):
            tops,found=fn(text)
            cues.update(tops)
            for key,values in found.items():
                evidence[key].update(values)
    for key,group in kb.items():
        if any(p.search(t) for t in (n,expanded) for p in (group["find"],v3["anchors"][key],dev["topics"][key])):
            cues.add(key)
    reliable={key for key,p in domain.items() if p.search(n) or p.search(expanded)}
    cues.update(reliable)
    return expanded,cues,reliable,evidence


def resolve(n,cues,reliable,ev):
    supported={k for k in cues if ev[k]}
    if "RECOVERY" in reliable and (ev["RECOVERY"] or rx(r"thu hoi|doi tien|lay lai tien").search(n)):
        return "RECOVERY"
    if "JOB" in reliable and ev["JOB"] and not ev["INVEST"]:
        return "JOB"
    if "INVEST" in reliable and ev["INVEST"] and not ev["JOB"]:
        return "INVEST"
    if len(supported)==1:
        return next(iter(supported))
    if len(reliable)==1 and not supported:
        return next(iter(reliable))
    if len(cues)==1:
        return next(iter(cues))
    # A bank, school or courier can be incidental to a more specific task.
    for a,b in [("LOAN","EDU"),("LOAN","BANK"),("INVEST","BANK"),("JOB","DELIVERY"),
                ("RECOVERY","BANK"),("SHOP","DELIVERY"),("SHOP","BANK"),("PUBLIC","SOCIAL")]:
        if {a,b}<=cues and (ev[a] or not ev[b]):
            cues.discard(b)
    if len(cues)==1:
        return next(iter(cues))
    unique=[k for k in kb if ev[k] and (not cues or k in cues)]
    return unique[0] if len(unique)==1 else None


def extract(topic,n,ev):
    group=kb[topic]
    result={}
    for code in ev[topic]:
        slot=group["states"][code]["slot"]
        if slot in result and result[slot]!=code:
            return None
        result[slot]=code
    if topic in domain:
        return result
    # Retain high precision phrases for updates not covered by the new lexicon.
    for extra in (dev["signals"](topic,n),env["assignments"](group,n)):
        if extra:
            for slot,code in extra.items():
                result.setdefault(slot,code)
    return result


class Agent:
    def __init__(self):
        self.topic=None
        self.active="A"
        self.events={}
        self.pending=False

    def reply(self,mode,topic=None):
        topic=topic or self.topic
        if mode in fallback:
            return dict(topic=topic,mode=mode,facts=[],reply=fallback[mode])
        states=kb[topic]["states"]
        vals=self.events[topic,self.active]["slots"]
        codes=sorted(vals.values(),key=lambda code:(code not in {"ACCESS_GIVEN","FEE_SENT","PART_PAID","FEE_EXTRA","DEBITED"},code))
        parts=[states[code][field] for field in ("ack","action") for code in codes]
        if mode=="RETRACT":
            parts.insert(0,"Đã bỏ ý vừa rút khỏi phần tư vấn.")
        return dict(topic=topic,mode=mode,facts=codes,reply=" ".join(parts))

    def ask(self,topic=None):
        self.pending=True
        return self.reply("CLARIFY",topic)

    def step(self,text):
        s=unicodedata.normalize("NFC",text.casefold()).strip()
        if (len(s)>500 or not s or any(unicodedata.category(x)=="Cf" for x in s)
                or re.search(r"https?://|www\.|@|[<>]|^[=+]|[\x00-\x08]",s)):
            return self.reply("BLOCK")
        for t in (words(s),env["fold"](s)):
            if unsafe.search(t) or v3["unsafe"].search(t) or env["blocked"].search(t):
                return self.reply("BLOCK")
        s=re.sub(r"\b1 (?=ban |bạn |người |nguoi |kien |kiện |đơn |don |goi |gói |thùng |thung )","một ",s)
        s=re.sub(r"\b1 (?=phan\b|phần\b)","một ",s)
        s=dev["count"].sub(lambda m:"một" if m[1]=="1" else "hai",s)
        if re.search(r"\d",s):
            if self.topic and doubt.search(words(s)):
                self.pending=True
            return self.reply("BLOCK")
        if any(x in s for x in '“”"‘’«»'):
            clean=quoted.sub(" ",s)
            if any(x in clean for x in '“”"‘’«»') or not contrast.search(clean):
                return self.reply("OTHER")
            s=contrast.split(clean)[-1]
        n,cues,reliable,ev=collect(s)
        if len(re.findall(r"[,;.!…\n]+",s))>12:
            return self.ask()
        # Protect homographs before actor and modality checks. Keep the
        # original normalized predicates for the slot recognizers.
        scope=re.sub(r"\b(?:yeu cau|bao co|tham gia|nhan anh|hinh anh|gui anh|chup anh|hinh chup|hinh minh hoa)\b","dau_hieu",n)
        scope=re.sub(r"\b(?:dong dau anh|dau anh|tien anh|sua anh|lam anh)\b","hinh",scope)
        if ev["JOB"]:
            scope=scope.replace("buoi huong dan","buoi_hoc")
        if not re.search(r"\bkhoan (?:rut|rút) (?:lai |lại )?(?:y|ý|loi|lời|câu|cau|thong tin|thông tin|phan|phần)\b",s):
            scope=re.sub(r"\bkhoan rut\b","tien_rut",scope)
        # Attribution precedes both domain switching and mutation.
        recall=bool(self.topic and (question.search(n) or env["repeat"].fullmatch(n) or
                    rx(r"^nhac|^chot|^tom|^nhac lai|nhac lai|nhac nhe|nhac voi|tinh hinh sao|sao day").search(n)))
        foreign=bool(other.search(scope) or dev["reported"].search(s) or dev["indirect"].search(scope)
                     or dev["background"].search(scope) or env["context_only"](s,scope))
        if self.topic and "?" in s and rx(r"the nao|ra sao|la rang|tinh hinh|nen lam|nhung gi|lam gi|lai sao|huong gi|da ro|buoc gi|ra rang|sao roi|lam chi").search(n):
            recall=True
        if foreign and not (withdraw.search(n) and not other.search(scope) and not dev["reported"].search(s)) and not (recall and question.search(n) and rx(r"nhac|tom|chot|ke gon").search(n) and not ev.get(self.topic)):
            if not contrast.search(s):
                return self.reply("OTHER")
            s=contrast.split(s)[-1]
            n,cues,reliable,ev=collect(s)
            if other.search(n) or dev["reported"].search(s):
                return self.reply("OTHER")
            recall=False
            scope=n
        detected=resolve(n,cues,reliable,ev)
        topic=self.topic or detected
        if self.topic and detected and detected!=self.topic and focus_change.search(n):
            topic=detected
        if not topic:
            return self.ask()
        if not self.topic:
            self.topic=topic
        labels={tags[m[1]] for m in event.finditer(n) if not (m[1]=="a" and "ạ" in s and not re.search(r"\ba\b",s))}
        if not labels and not recall:
            # Only use closed, non-identifying object keys. No transcript as a key.
            if rx(r"ben thu hai|nhom thu hai|viec thu hai|vu thu hai|dot sau|viec sau|viec con lai|cho thu hai").search(n):
                labels.add("B")
            if rx(r"ben thu nhat|nhom thu nhat|viec thu nhat|dot dau|viec dau|viec ban dau|cho thu nhat").search(n):
                labels.add("A")
        if len(labels)>1:
            return self.ask(topic)
        key=next(iter(labels),self.active if topic==self.topic else "A")
        before=self.events.get((topic,key))
        current=before["slots"].copy() if before else {}
        is_fix=bool(correct.search(n))
        retract=bool(withdraw.search(n) or (env["undo"].search(n) and "rut lai" not in n))
        unclear=bool(doubt.search(scope) or dev["doubt"].search(scope) or v3["timing"].search(scope) or
                     rx(r"hinh nhu|co ve nhu|co ve la|khong dam|chua dam|khong nho|chua nho|tuong rang").search(n))
        if negative_withdraw.search(scope):
            return self.ask(topic)
        if (self.topic!=detected and detected and cues and topic not in cues and not recall and
                not ev[topic] and topic==self.topic and ev[detected]):
            return self.ask(topic)
        if self.topic==topic and not recall and rx(r"(?:khoan|lenh|don|viec|du an|ho so|may|dot|ben|vu|nhom) (?:khac|kia)\b").search(n.replace("tai khoan khac","doi noi nhan")) and not labels:
            return self.ask(topic)
        if recall and (ev[topic] and rx(r"(?:toi|tui|em|to|minh) (?:vua|lo|da|moi) (?:tra|dong|chuyen|nop|cap|cho phep|gui|bam|cai|dang nhap)").search(n)):
            return self.ask(topic)
        if recall and ("?" in s or not ev[topic]) and not (unclear and not self.pending and not rx(r"nhac|tom tat|chot giup|tong hop").search(n)):
            if not current or self.pending or rx(r"cai kia|cai nao|doi tuong nao|khong nho cai|mot trong hai").search(n):
                return self.ask(topic)
            self.active=key
            return self.reply("ANSWER")
        if unclear or "?" in s or rx(r"neu nhu|gia su|co nen|moi du dinh|dang tinh|chi dinh|sap sua").search(n):
            return self.ask(topic)
        if retract:
            if self.pending or not before:
                return self.ask(topic)
            target=re.split(r"\b(?:(?:chi |van )?giu|de lai|con phan|ngoai tru|tru phan)\b",n)[0]
            named={i for i,r in enumerate(attributes[topic]) if r.search(target)}
            identified=collect(target)[3][topic]
            if identified:
                named={kb[topic]["states"][x]["slot"] for x in identified}
                if not identified<=set(current.values()):
                    return self.ask(topic)
            if not named and rx(r"vua|moi|cuoi|sau cung|vua roi").search(n):
                named={before["last"]}
            if len(named)!=1 or not named<=current.keys():
                return self.ask(topic)
            del current[next(iter(named))]
            self.events[topic,key]=dict(slots=current,last=None,past=False)
            self.topic,self.active=topic,key
            return self.reply("RETRACT")
        delta=extract(topic,n,ev)
        if delta is None:
            return self.ask(topic)
        if not delta:
            if (labels or recall) and current and not self.pending:
                self.active=key
                return self.reply("ANSWER")
            if is_fix or not self.events or rx(r"khong phai|da huy|thu hoi quyen|go app|doi y|nho sai|chua chac|doi tuong khac").search(n):
                return self.ask(topic)
            if rx(r"(?:da|vua|moi|chua|khong) (?:chuyen|nop|tra|dong|gui|cho|cap|cai|bam|quet|ung|nhan|bat|thay doi|doi|rut|giao|hoan)\b").search(n):
                return self.ask(topic)
            return self.reply("OTHER")
        if not before and len(self.events)>=6:
            return self.ask(topic)
        past=bool(historical.search(n) and not transition.search(n))
        changed=[]
        for slot,code in delta.items():
            prev=current.get(slot)
            if prev and prev!=code:
                if past and not before["past"] and not is_fix:
                    return self.reply("OTHER")
                if not (is_fix or transition.search(n) or before["past"] or (prev,code) in progress):
                    return self.ask(topic)
            if prev!=code:
                changed.append(slot)
            current[slot]=code
        if {"GRANTED","DOWNLOADED"}<=set(current.values()):
            return self.ask(topic)
        self.events[topic,key]=dict(slots=current,last=changed[0] if len(changed)==1 else None,past=past)
        self.topic,self.active,self.pending=topic,key,False
        return self.reply("ANSWER")


if __name__=="__main__":
    def guard(event,args):
        if event=="open" or event.startswith(("socket.","subprocess.","os.system","ctypes.")):
            raise RuntimeError("offline boundary: "+event)
    sys.addaudithook(guard)
    bot=Agent()
    for line in sys.stdin.buffer:
        item=json.loads(line)
        if item is None:
            bot=Agent()
        elif isinstance(item,str):
            print(json.dumps(bot.step(item),ensure_ascii=True),flush=True)
        else:
            raise ValueError("user text only")
