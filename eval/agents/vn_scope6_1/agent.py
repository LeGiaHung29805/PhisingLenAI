"""VN-SCOPE-6.1. Apply bounded evidence to a tentative, isolated VN6 turn."""

import copy
import hashlib
import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "vn_scope6"
M = runpy.run_path(str(PREV / "agent.py"))
W = runpy.run_path(str(M["ROOT"] / "src/phisinglenai/agents/discourse_vi.py"))
D = M["V"]
env = M["env"]
FOCUS = M["FOCUS"]
has, words = M["has"], M["words"]
schema = M["schema"]
FIRST = W["FIRST"]
b = (M["KB"].parent / "scope6_1/predicate-support.json").read_text(encoding="utf-8-sig")
if (
    hashlib.sha256(b.encode()).hexdigest()
    != "f36fe80fd3227e5b35604bbf7c160c9937db07a1c1d6a5de8f4a9f2750a2da20"
):
    raise ValueError("predicate-support manifest drift")
doc = json.loads(b)
if (
    doc["edition"] != "VN-SCOPE-6.1"
    or doc["status"] != "DRAFT_LOCAL"
    or doc["domains"].keys() != FOCUS
):
    raise ValueError("wrong scope")
terms = {
    t: {c: D["vocabulary"](map(words, items)) for c, items in row.items()}
    for t, row in doc["domains"].items()
}


def extend(index):
    instance = copy.deepcopy(index)
    # A change to any alias invalidates older hints, even with the same vector table.
    instance.epoch = (instance.epoch << 256) + int(
        hashlib.sha256(b.encode()).hexdigest(), 16
    )
    for topic, entries in doc["domains"].items():
        for code, phrases in entries.items():
            if code == "topic_hints":
                continue
            if code not in schema[topic]:
                raise ValueError("invalid state")
            for phrase in phrases:
                key = tuple(M["BASE"]["engine"]["fold"](phrase).split())
                instance.aliases[key].update(
                    M["OLD"]["questions"].signals[code]["profiles"]
                )
    instance.longest = max(map(len, instance.aliases))
    return instance


INDEX = extend(M["INDEX"])
FIELDS = {"JOB": W["job"], "RECOVERY": W["recovery"], "INVEST": W["investment"]}


def topic_for(n, suggestion):
    proposals = {t for t, values in terms.items() if values["topic_hints"].search(n)}
    if has(
        n,
        r"(?:quy|san|lai|tien loi|von|co tuc|dau tu) .{0,55}(?:rut|tien ve|co tuc)|rut (?:phan |tien |lai )*(?:loi|lai|von)",
    ) and not has(
        n,
        r"rut (?:lai |loi )?(?:cau|y|loi noi|phan|thong tin|khuc)|rut tien mat|so tiet kiem",
    ):
        proposals.add("INVEST")
    if has(
        n, r"viec lam|giu ca|nhan viec|tuyen nguoi|lam them|ben tuyen|cong tac vien"
    ) and has(n, r"coc|tien|ung|lich lam|ca lam|vi thu"):
        proposals.add("JOB")
    if has(n, r"bi lua|bi gat|khoan da mat|tien mat oan|truoc do bi mat") and has(
        n,
        r"(?:nhan |giup |tim |truy |thu |doi |lay |do )+(?:tien|lai|ho|vet|hoi|tim)|dich vu|nhom .{0,15}giup",
    ):
        proposals.add("RECOVERY")
    if (
        has(n, r"dat ve|tien coc|nhan coc|coc phong|dat phong|dat cho|tien dat coc")
        and has(
            n,
            r"chuyen (?:di|a|b|ngu)|tren tau|le tan|dat ve|khach san|nha (?:nghi|san|xe)|cho nghi|dat phong|khu nghi|ve do|xe dua don|ben tau|dat leu|ve xe|tour|bai cam trai|nghi mat|nha do",
        )
        and not proposals
    ):
        return "TRAVEL"
    if has(
        n,
        r"trung (?:giai|thuong|qua)|nhan (?:giai|thuong)|quay thuong|du thuong|boc tham|trao thuong|trao giai",
    ):
        return "REWARD"
    if has(n, r"dang nhap|quet (?:ma|qr)|ma qr|quet ma qr") and has(
        n, r"nho|phu nhan|ban|nhom|mang xa hoi|tai khoan"
    ):
        return "SOCIAL"
    if has(n, r"anh|hinh|ban chup|giay to") and has(
        n, r"dang ky (?:khoa|hoc|lop)|tuyen sinh|nhap hoc|ho so hoc"
    ):
        return "EDU"
    if (
        not proposals
        and has(n, r"chuyen (?:tien|khoan)|ngan hang da tru|lenh chuyen")
        and has(n, r"nhan (?:duoc )?tien|chua nhan|tai khoan|tru tien|ngan hang")
        and not has(n, r"hoan tien|giai ngan|dau tu|rut von|tien thuong|trung thuong")
    ):
        return "BANK"
    if len(proposals) == 1:
        chosen = next(iter(proposals))
        if not has(
            n,
            r"coc tro|chuyen luong|nhan luong|dieu khien tivi|tiet kiem|rut tien mat|dang ky nhan qua|dien thoai khac|nhan lai tien thua",
        ):
            return chosen
    return suggestion


def report_exception(n, topic):
    # Recipient reports on this transfer are evidence for receipt only.
    own_receipt = (
        topic == "BANK"
        and has(n, r"bao|xac nhan|goi lai|tra loi")
        and has(
            n,
            r"nguoi nhan|xuong|quan|tiem|nha cung cap|ben ban|thu quy|ke toan|shop|phong kham",
        )
        and not has(
            n,
            r"cua (?:nguoi khac|ho hang|anh ay|chi ay)|ho ke|ke lai|khach khac|hang xom|cung phong|cung nhom|cua (?:chi|anh|co|chu) ",
        )
    )
    beneficiary = (
        topic == "JOB"
        and has(
            n,
            r"(?:vi|tai khoan|thu tien|noi nhan|nguoi thu|chu vi|ten) .{0,32}nguoi khac|(?:ten|cua) nguoi khac$",
        )
        and not has(
            n, r"nguoi khac (?:ke|bao|khoe|noi)|don cua|cua ban|cua chi|tin mau"
        )
    )
    self_report = has(
        n,
        rf"chuyen cua {FIRST} la {FIRST}|phan {FIRST} thi|^chinh {FIRST} (?:vua|moi|da|lo|chua|khong)",
    )
    bank_owner = topic == "BANK" and has(
        n,
        rf"(?:ngan hang|tai khoan|the) cua {FIRST} (?:cung |vua |moi |da )*bao (?:da |vua )?(?:bi )?tru tien",
    )
    return bank_owner or own_receipt or beneficiary or self_report


def guard_claim(n, topic):
    if topic not in FOCUS:
        return False
    if has(
        n,
        rf"(?:{FIRST}|^|neu) (?:chi |moi |dang |rat |con )?(?:dinh|sap|tinh|muon|chuan bi|se|du kien|co the) (?:di |thu )?(?:{W['PAY']}|bat|cap|cho|nhan|bam|dong y|mo)|^neu|gia su|vi du|chi minh hoa|ke ho|ho (?:bao|keu|nhac|noi|khuyen|de nghi) {FIRST} (?:da|vua|se|phai|nen)|chua (?:chac|tin|kiem|biet|ro|nho)|khong (?:ro|nho|chac|biet|dam chac)",
    ):
        return True
    if topic == "INVEST":
        return has(
            n,
            r"dung tin|loi canh bao|ho noi doi|ho phu nhan|chi la mau|anh chup|chup man hinh|theo anh|hua se|co nguoi khoe|chup lai|thu rut chua xong|doi chieu chua xong",
        )
    if topic in {"JOB", "RECOVERY"} and (
        has(
            n,
            r"^ho (?:da |vua |se )?(?:gui|chuyen|tra|hoan|ung) .{0,48}(?:cho|ve) (?:toi|em|tui|minh|to)",
        )
        or has(
            n,
            rf"(?:bao|nhac|de nghi|yeu cau|keu|bat|nho|khuyen|goi y|nhan tin|doi|xin) (?:{FIRST} )?(?:phai |hay |can |nen |thu |lam on )?(?:{W['PAY']}|cap|mo|cho|bat|bam|chap nhan|dong y)",
        )
    ):
        return not has(
            n,
            rf"(?:nhung |con |rieng |song |ma |chu )?{FIRST} (?:van |moi |da |vua |lo |trot )*(?:tu choi|chua|khong|bam (?:tu choi|dong y)|da cho phep)|(?:nhung|song|rieng) {FIRST} (?:da|trot|vua|lo)",
        )
    return False


class Agent(M["Agent"]):
    def __init__(self, strategy="hybrid", *, index=None):
        super().__init__(strategy, index=INDEX if index is None else index)

    def tentative(self):
        trial = copy.copy(self)
        trial.core = copy.deepcopy(self.core)
        trial.revisions = self.revisions.copy()
        trial.gaps = self.gaps.copy()
        return trial

    def accept(self, trial, response):
        if response["mode"] in {"BLOCK", "OTHER", "CLARIFY"}:
            trial.core.active = self.core.active
            trial.core.topic = self.core.topic
        self.__dict__.update(trial.__dict__)
        return response

    def step(self, text):
        self.trace = M["OLD"]["empty"]()
        self.followup = self.preview_args = None
        trial = self.tentative()
        # Resolve a named existing object before the legacy proposal is made.
        if isinstance(text, str) and len(text) <= 500 and self.core.topic:
            literal, expanded = M["alias_text"](text)
            requested = W["explicit_key"](literal, expanded)
            if (
                len(requested) == 1
                and (self.core.topic, next(iter(requested))) in self.revisions
            ):
                trial.core.active = next(iter(requested))
        result = M["Agent"].step(trial, text)
        if (
            result["mode"] not in {"BLOCK", "RETRACT"}
            and trial.reason == "preserve"
            and isinstance(text, str)
        ):
            segments = re.split(
                r"\b(?:chứ|nhưng) đừng (?:bỏ|rút|xóa|gỡ) ", text, 1, flags=re.IGNORECASE
            )
            if (
                len(segments) == 2
                and D["REMOVE"].search(words(segments[0]))
                and not D["keep_only"](words(segments[0]))
            ):
                return super().step(segments[0] + ", giữ lại " + segments[1])
        if result["mode"] == "BLOCK" or trial.reason in {
            "quote",
            "too_many_clauses",
            "capacity",
            "outside_scope",
            "confirm_switch",
            "multiple_events",
            "preserve",
            "check_exposure",
        }:
            return self.accept(trial, result)
        s, n = M["alias_text"](text)
        if "chi ra" in text.casefold():
            n = n.replace("gi ra", "chi ra")
        # The word for opening a support file is different from "vague".
        n = n.replace("mo ho so", "lap ho so")
        s = s.replace("mo ho so", "lap ho so").replace("mở hồ sơ", "lập hồ sơ")
        raw = unicodedata.normalize("NFC", text.casefold()).strip()
        current = self.core.topic
        topic = current or topic_for(n, result["topic"])
        keys = (
            W["explicit_key"](s, n)
            or D["explicit_event"](s, n)
            or M["OLD"]["marks"](s, n)
        )
        if len(keys) > 1:
            return self.ask("multiple_events", (current, self.core.active))
        if not W["explicit_key"](s, n) and has(
            n,
            r"tranh lan|dung lan|khoi lan|dung nham|tranh nham|khoan sau la tien khac",
        ):
            keys = set()
        if not W["explicit_key"](s, n) and has(
            n,
            r"lan rut sau|dot sau|rut dot sau|cho lan rut ke|lan rut tiep|cho lan toi|khoan sau la tien khac",
        ):
            keys = set()
        if (
            not W["explicit_key"](s, n)
            and result["mode"] == "ANSWER"
            and trial.core.active != self.core.active
            and has(
                n,
                r"quay lai|noi vu|tro lai|dang noi|chuyen ve|con nhom|noi ve|hoi ve|chuyen sang|noi rieng|tren mang|cho toi hoi|cai .{0,18} kia|chi tinh",
            )
        ):
            return self.accept(trial, result)
        key = next(iter(keys), self.core.active)
        event = topic, key
        if topic is None or (
            current
            and result["topic"]
            and result["topic"] != current
            and trial.reason == "asserted"
        ):
            return self.accept(trial, result)
        barrier = W["assertion_barrier"](n) if topic in FOCUS else None
        if barrier == "reported_value":
            return self.other(barrier, topic)
        if barrier:
            return self.ask(barrier, event, n)
        if topic == "JOB" and has(
            n,
            r"(?:phi|tien) (?:anh the|chup anh|an trua|giu xe|xe buyt|cat toc|photo|in anh)|khong phai (?:tien )?(?:dong |nop )?coc (?:nhan |cho |giu )?viec|khoan khac khong lien quan",
        ):
            return self.other("other_payment", topic)
        old = self.revisions.get(event, M["Revision"](event))
        state = old.slots()
        if (
            has(
                n,
                rf"^(?:anh|chi|em gai|chu|co|ba|me|bo|ong|ban|anh trai|chi gai|cau|di) {FIRST} (?:da|lo|moi|vua|trot|chua|khong|co) (?:{W['PAY']}|bat|cho|cap|bam|nhan|doi|thay)",
            )
            and not has(n, r"vay|dung ten|tra thay cho")
            and topic in FOCUS
        ):
            return self.other("other_owner", topic)
        if (
            has(
                n,
                rf"{FIRST} (?:moi |chi |dang |co )*(?:tinh|dinh|muon|sap|se|du kien|thu) (?:noi|ke|bao|ghi|go|nhap|viet|dat cau|vi du|nhan|khai|xac nhan) (?:la|rang|ve|cau|minh|toi|tui|em|da|chua)",
            )
            and topic in FOCUS
        ):
            return self.ask("future_claim", event, n)
        if (
            current
            and has(
                n,
                r"^(?:nho |xin |hay |giup toi |vui long )?(?:nhac|tom|chot|noi lai|xem lai|cho biet) .{0,90}sau khi (?:rut|xoa|go|bo) (?:lai )?(?:y|loi|phan|cau|thong tin)",
            )
            and not has(
                n, r"va (?:rut|xoa|go|bo)|tien the|bo sung|thay bang|da chuyen|da nhan"
            )
        ):
            return self.recall(event, bool(keys))
        if (
            current == "JOB"
            and state.get(0) == "PART_PAID"
            and has(
                n,
                r"chua (?:gui|tra|nop|dua|chuyen|ung) (?:not|them|tiep|phan (?:sau|con lai)|dot sau)",
            )
            and not has(
                n, r"chua chac|gia su|^neu|khong ro|khong nho|tui nham|nham roi"
            )
            and not W["third_party"](n)
            and not M["hearsay"](n)
        ):
            if (
                has(
                    n,
                    r"(?:vi|so|tai khoan|nguoi|cho) moi (?:vua |da )?(?:thay|doi)|van (?:la )?(?:vi|tai khoan|nguoi|cho) moi",
                )
                and state.get(1) == "CHANGED"
            ):
                return self.recall(event, bool(keys))
            if not has(n, W["RECIPIENT"]) and not has(
                n, r"thu rieng|chuyen sang|doi ten|da chuyen|nhung|chuyen tien|da gui"
            ):
                return self.recall(event, bool(keys))
        if W["third_party"](n) and not report_exception(n, topic):
            return self.other("reported_actor", topic)
        # Referring to a bystander does not undo a statement by the user.
        if (
            current
            and has(
                n,
                r"^(?:dung tinh|bo qua|bo|khong tinh|thoi nhac) (?:cau |y |viec |chuyen |loi )?(?:cua )?(?:anh|chi|co|ong|ba|bac|chu|di|nguoi khac|ban ay|hang xom) (?:\w+ ){0,4}",
            )
            and W["recap"](n)
            and not has(n, r"cua toi|cua tui|cua em|chi tiet ve|viec toi|chuyen toi")
        ):
            return self.recall(event, bool(keys))
        if (
            topic == "INVEST"
            and trial.reason == "ambiguous_removal"
            and not has(
                n,
                r"(?:bo|rut|huy|go|xoa|rut lai) (?:y|cau|phan|khuc|noi dung|thong tin|chi tiet|viec|loi noi|chuyen)",
            )
        ):
            if (
                "rút lời " in raw
                and W["recap"](n)
                and not has(n, r"loi (?:noi|ve|da|khang dinh|xac nhan|cua)")
            ):
                return self.recall(event, bool(keys))
            if (
                "tiền rút" in raw
                and has(
                    n,
                    r"(?:doi|bat|yeu cau) (?:toi |tui |em |minh )?(?:chuyen|tra|nop|gui) them",
                )
                and not has(n, r"khong|chua|chi hoi|rut y|co nen|dinh|gia su|neu")
                and state
                and 1 not in state
                and event not in self.gaps
                and not W["third_party"](n)
                and not M["hearsay"](n)
                and not guard_claim(n, topic)
            ):
                return self.remember(
                    M["Patch"](event, old.number, write=("FEE_EXTRA",)),
                    n,
                    "fee_request",
                )
        if (
            trial.reason == "ambiguous_removal"
            and current
            and W["recap"](n)
            and has(n, r"(?:voi|cai) bo vua (?:noi|nhac|ke)")
            and not has(n, r"bo (?:phan|y|loi|cau|thong tin|chi tiet)")
        ):
            return self.recall(event, bool(keys))
        if (
            trial.reason == "ambiguous_removal"
            and topic in {"SHOP", "TRAVEL", "REWARD"}
            and len(state) == 2
            and event not in self.gaps
            and not has(
                n,
                r"chua chac|khong ro|gia su|muon xoa|thu hoi|khong xoa|dung xoa|chua muon|bo qua|khoan da",
            )
            and "?" not in text
            and D["REMOVE"].search(n)
            and has(n, r"giu|van la|van dung")
        ):
            head = re.split(r"\b(?:giu|van la|van dung)\b", n, 1)[0]
            target = None
            if topic == "TRAVEL" and has(
                head, r"nhan tien|tai khoan|vi nhan|nguoi nhan|coc"
            ):
                target = 1
            elif topic == "TRAVEL" and has(
                head, r"nha xe|dat phong|cho nghi|co ten|dat cho|nha nghi|thay cho"
            ):
                target = 0
            if topic == "SHOP" and has(
                head, r"kenh|nhan tin|noi lien he|tro chuyen|noi nhan|noi trao doi"
            ):
                target = 1
            if topic == "REWARD" and has(
                head, r"phai mua|mua them|phai nop|doi phi|dong phi"
            ):
                target = 1
            rival = W["control_slots"](topic, head)
            if (
                target is not None
                and all(state.get(i) == v for i, v in rival.items())
                and not has(
                    head, r"va|lan ca|ca hai|toan bo|tat ca|hai y|tien da nhan|nhan du"
                )
            ):
                return self.remember(
                    M["Patch"](
                        event, old.number, drop=target, preserved=(state[1 - target],)
                    ),
                    n,
                    "scoped_withdraw",
                )
        if result["mode"] == "RETRACT" or trial.reason in {
            "ambiguous_removal",
            "unexplained_drop",
            "revoked",
            "patch_rejected",
            "conflict_slot",
            "contradictory_hint",
            "polarity",
        }:
            return self.accept(trial, result)
        unsure = has(words(re.sub(r"\bnhờ\b", "giup", s)), D["UNCERTAIN"]) or has(
            n,
            r"chua chac|hong chac|khong xac dinh|phan van|chua dam|chua the xac nhan|chua hoi|chua doi chieu xong|khong ro|khong biet|ko ro|nho mang mang|tinh huong mau|quen mat|chua phan biet|chua kiem tra|chua biet",
        )
        if (
            topic == "SOCIAL"
            and has(
                n,
                rf"(?:khong|chua) (?:he )?nho {FIRST} (?:dang nhap|quet|vao|binh chon)",
            )
            and not has(n, r"khong nho (?:da|co|bam|la)")
        ):
            unsure = False
        if unsure or has(n, r"^gia su|^neu|^vi du|chi la vi du|dung de minh hoa"):
            return self.accept(trial, result)
        if (
            result["mode"] == "OTHER"
            and trial.reason in {"speaker", "reported"}
            and topic in FOCUS
            and not W["recap"](n)
            and not report_exception(n, topic)
            and not has(n, r"phi .{1,19}chua chi|^tien ung .{0,20}(?:nguyen|van trong)")
        ):
            return self.accept(trial, result)
        recall = W["recap"](n)
        active_claim = W["factual"](n)
        if (
            current
            and recall
            and not active_claim
            and (
                trial.reason
                not in {"speaker", "reported_actor", "hypothetical", "uncertain"}
                or has(
                    n,
                    r"^(?:nhac|tom|chot|noi lai|chi noi rieng|xin |de nghi |goi y|cho em|chi nhac|chi xet|bay |hay |giup|can lam gi|toi can|gio tui hoi|gio toi hoi)",
                )
            )
        ):
            return self.recall(event, bool(keys))
        if (
            trial.reason in {"speaker", "reported"}
            and not report_exception(n, topic)
            and M["hearsay"](n)
        ):
            return self.accept(trial, result)
        if (
            trial.reason == "hypothetical"
            and topic == "JOB"
            and state.get(0) == "PART_PAID"
            and has(
                n, r"chua (?:gui|dua|nop|tra|chuyen) (?:not|tiep|them|phan con lai)"
            )
            and W["job"](n).get(1) == state.get(1)
            and 1 in state
        ):
            return self.recall(event, bool(keys))
        if (
            trial.reason
            in {"hypothetical", "question", "request_only", "history", "example"}
            and topic in FOCUS
            and not report_exception(n, topic)
        ):
            return self.accept(trial, result)
        if "?" in s and not (recall and active_claim):
            return self.accept(trial, result)
        if guard_claim(n, topic):
            return self.accept(trial, result)
        if (
            not current
            and topic not in FOCUS
            and result["topic"] in FOCUS
            and result["mode"] == "ANSWER"
        ):
            return self.accept(trial, result)
        edit = has(n, D["EDIT"]) or bool(M["ctx"]["FIX"].search(n))
        content = M["segment_value"](s, edit) if edit else n
        if topic in FOCUS:
            claims = FIELDS[topic](content)
        else:
            claims = W["control_slots"](topic, content)
            if topic == "DELIVERY" and has(n, r"^gio|bay gio|luc nay") and 1 in claims:
                edit = True
        # Topic recoveries require an explicit new domain cue and a confirmed predicate.
        if not current and topic != result["topic"] and topic in FOCUS and not claims:
            claims = M["facts"](topic, content) or {}
        if keys and current and topic in FOCUS and trial.core.active != key:
            claims = {**(M["facts"](topic, content) or {}), **claims}
        if not current and not claims and topic not in FOCUS:
            return self.accept(trial, result)
        if topic == "RECOVERY" and has(
            n,
            r"phi .* (?:hien tren|chup|bao gia)|phi dong y|chua (?:dong y|quyet dinh) (?:chuyen|gui|tra|nop)|duoc (?:tra|hoan)|thu hoi quyen|tat quyen|dieu khien tivi",
        ):
            return self.accept(trial, result)
        if topic == "JOB" and has(
            n,
            r"chuyen luong|nhan luong|thue phong|coc tro|tra luong|tai khoan nhan luong|ung luong|tien luong|tra cong",
        ):
            return self.accept(trial, result)
        facts = {
            schema[topic][code]: code
            for code in result["facts"]
            if topic == result["topic"] and code in schema[topic]
        }
        if (
            trial.core.active != key
            and state
            and not W["explicit_key"](s, n)
            and has(n, r"(?:nham|sai|sot|khoan sau|dong sau|giao dich sau|gia tri sau)")
            and claims
            and edit
        ):
            return self.remember(
                M["Patch"](event, old.number, write=tuple(claims.values())),
                n,
                "same_event",
            )
        if (
            not claims
            or (
                claims.items() <= facts.items()
                and result["mode"] == "ANSWER"
                and (not W["explicit_key"](s, n) or trial.core.active == key)
            )
        ) and result["mode"] == "ANSWER":
            return self.accept(trial, result)
        weak = set()
        if (
            not claims
            and topic in FOCUS
            and trial.reason
            in {
                "no_change",
                "incidental",
                "unresolved_recap",
                "reported",
                "no_topic",
                "no_actor",
            }
            and not M["hearsay"](n)
            and not recall
            and not has(
                n,
                r"cho toi|cho em|ve toi|cua ho|nguoi ta|yeu cau|du kien|se|chuan bi|ho (?:bao|keu|noi)|tinh gui|tinh chuyen|dinh|sap|neu|bao toi|de nghi|khoe|chu khong|khong phai|theo ho|nhan giup|mong muon",
            )
        ):
            # Rare expressions only. A rank without a local positive predicate cannot write.
            cues = {
                c
                for c, r in terms[topic].items()
                if c != "topic_hints" and r.search(content)
            }
            if len(cues) == 1:
                code = next(iter(cues))
                negative = code in {
                    "UNPAID",
                    "FEE_UNPAID",
                    "DISPLAY",
                    "ACCESS_DENIED",
                    "SAME",
                }
                if (
                    negative or not has(n, r"chua|khong|chang|cha|khong he|tu choi")
                ) and (current or topic_for(n, None) == topic):
                    rank, hints = self.rank(content, topic)
                    if (
                        code in hints
                        and (
                            schema[topic][code] not in state
                            or state[schema[topic][code]] == code
                        )
                        and schema[topic][code] not in old.withdrawn
                        and code
                        in self.index.grounded(
                            rank, topic, cues, current=True, authorized=True
                        )
                    ):
                        weak.add(code)
                        claims[schema[topic][code]] = code
        if not claims:
            return self.accept(trial, result)
        if self.gaps.get(event) not in (None, -1, *claims):
            return self.accept(trial, result)
        if not edit and not M["time_change"](n):
            for i, code in claims.items():
                if (
                    i in state
                    and code != state[i]
                    and (state[i], code) not in M["progress"]
                    and not self.events[event]["past"]
                ):
                    return self.ask("conflict", event, n, i)
        if (
            facts
            and result["mode"] == "ANSWER"
            and trial.core.active == key
            and not edit
        ):
            claims.update(
                {
                    i: c
                    for i, c in facts.items()
                    if i not in claims and i not in state and i not in old.withdrawn
                }
            )
        rank, _ = self.rank(content, topic)
        grounded = self.index.grounded(
            rank, topic, set(claims.values()), current=True, authorized=True
        )
        if not weak <= set(grounded):
            return self.ask("revoked", event, n)
        out = self.remember(
            M["Patch"](event, old.number, write=tuple(claims.values())),
            n,
            "lexical_hint" if weak else "scoped_predicate",
            bool(M["ctx"]["PAST"].search(n) and not M["time_change"](n)),
        )
        if out["mode"] == "ANSWER":
            self.trace.update(grounded=list(grounded), used=sorted(weak))
        return out


if __name__ == "__main__":
    route = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
    diagnostic = sys.argv[2:3] == ["--trace"]
    selected = INDEX
    if sys.argv[3:] == ["--local-control"] and diagnostic:
        selected = extend(
            runpy.run_path(str(PREV / "provider_demo.py"))["select"]("local")
        )
    elif sys.argv[3:]:
        raise ValueError("unexpected parameter")
    sys.addaudithook(M["boundary"])
    agent = Agent(route, index=selected)
    for line in sys.stdin.buffer:
        item = json.loads(line)
        if item is None:
            agent = Agent(route, index=selected)
        elif isinstance(item, str):
            out = agent.step(item)
            print(
                json.dumps(
                    [out, agent.trace] if diagnostic else out, ensure_ascii=True
                ),
                flush=True,
            )
        else:
            raise ValueError("user text only")
