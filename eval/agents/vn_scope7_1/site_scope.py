"""Local SITE experiment. Separate the current offer from the earlier loss."""

import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = runpy.run_path(str(HERE / "site_review.py"))
BASE = PREV["OLD"]
norm, contains = BASE["normalize"], BASE["contains"]
SOURCE = BASE["KB"] / "scope7_1/site-purpose.vi.json"


def prepare():
    bank = PREV["prepare"]()
    lex = BASE["read"](SOURCE)
    if (lex.pop("edition"), lex.pop("status")) != ("VN71-SITE-LAB-3", "REVIEW_ONLY"):
        raise ValueError("draft only")
    if set(lex) != {"offers", "purpose", "past", "competing", "uncertain"}:
        raise ValueError("unexpected intent fields")
    terms = {}
    for name, items in lex.items():
        values = [norm(i) for i in items]
        if not values or len(set(values)) != len(items) or "" in values:
            raise ValueError("ambiguous intent lexicon")
        terms[name] = "|".join(map(re.escape, sorted(values, key=len, reverse=True)))
    return bank, terms


def recovery_service(scene, terms):
    offer = contains(terms["offers"], scene)
    if offer is None or contains(
        r"khong|phu nhan|canh bao|tin tuc|huong dan|minh hoa|vi du|giai thich|thao luan|bai bao|so sanh|tu choi|chi dan|danh sach|mau tin",
        scene,
    ):
        return False
    after = scene[offer.end() :].strip()
    purpose = contains(terms["purpose"], after)
    return (
        purpose is not None
        and purpose.start() <= 44
        and bool(contains(terms["past"], scene))
    )


def propose(record, bundle):
    bank, terms = bundle
    result = PREV["suggests"](record, bank)
    known = "group" in record
    scene = norm(record["scene"])
    scope = record
    if not known and recovery_service(scene, terms):
        if contains(terms["competing"], scene):
            return {"topic": None, "propose": []}
        # Only the offer may select the group. No gold gate is available.
        scope = dict(
            record,
            group="RECOVERY",
            gates=[q["gate"] for q in bank[0]["RECOVERY"]["questions"]],
        )
        result = PREV["suggests"](scope, bank)
    topic = result["topic"]
    text = unicodedata.normalize("NFC", record["text"].casefold())
    folded = norm(text)
    blank = {"topic": topic, "propose": []}
    if (
        not topic
        or not text
        or len(text) > 500
        or re.search(r'[\d?@/<>:“”"\u200b-\u200f]', text)
        or contains(terms["uncertain"], norm(re.sub(r"\bnhờ\b", "yêu cầu giúp", text)))
        or contains(
            r"(?:da|co) .{0,50} (?:hay|hay la|roi hay) chua|nho khong ro", folded
        )
        or contains(PREV["SCOPE_ONLY"], scene)
        or contains(PREV["AMBIG"], folded)
    ):
        return blank
    if topic == "RECOVERY" and contains(
        r"phi (?:coc|nhan viec|dau tu|rut von|rut lai|ung tuyen|rut luong)|khoan cu|phi cu|tien cu|truoc do|vu truoc|khoan mat ban dau",
        folded,
    ):
        return {
            "topic": topic,
            "propose": [x for x in result["propose"] if not x.startswith("Q42_")],
        }
    # Accents distinguish asking them (hỏi họ) from asking on behalf of another (hỏi hộ).
    if topic == "RECOVERY":
        text = re.sub(r"\b(?:nhắn|gọi) hỏi họ\b", "nhắn cho họ", text)
    # Only a direct self-correction to the previous role or notification.
    if topic == "SHOP" and known:
        text = re.sub(
            r"^(?:không|nhầm|sai rồi)\s*[,!]\s*(?=(?:tôi|mình|em) là )", "", text
        )
    if known and topic == "LOAN":
        text = re.sub(
            r"^(?:tôi|em|mình) đọc lại thì (?=(?:đó |này )?(?:mới|chỉ) là thông báo)",
            "",
            text,
        )
    folded = norm(text)
    if contains(BASE["BLOCK"], folded):
        return result
    if text != record["text"].casefold():
        result = PREV["suggests"](dict(scope, text=text), bank)
    available = set(
        scope.get("gates", [q["gate"] for q in bank[0][topic]["questions"]])
    )
    hits = set(result["propose"])

    def add(code):
        parent = next(
            q for q in bank[0][topic]["questions"] if q["id"] == code.partition("_")[0]
        )
        if parent["gate"] in available and not contains(
            re.escape(norm(parent["exclude_when"])), folded
        ):
            hits.add(code)

    if (
        topic == "LOAN"
        and not contains(
            r"chua|khong|chac se|sap|se|quen|tam giu|cua ho|cua ban|cua nguoi|tai khoan khac|ben vay noi|tren anh",
            folded,
        )
        and contains(
            r"(?:khoan vay|tien vay|tien giai ngan)(?: (?:thang nay|hom nay|dot nay|vua roi))? (?:da|vua) (?:vao|ve) tai khoan (?:tien gui |thanh toan )?(?:cua )?(?:toi|minh|em|tui)",
            folded,
        )
    ):
        add("Q38_RECEIVED")
    if (
        topic == "RECOVERY"
        and contains(
            r"(?:toi|em|tui|minh) (?:la nguoi |tu |chu dong )?(?:nhan|goi) cho ho truoc",
            folded,
        )
        and not contains(r"chua|khong|dau co|hoi ho|nhan ho|goi ho", folded)
    ):
        add("Q41_SELF")
    # Keep a previous negation outside a new explicit first-person clause.
    if topic == "EDU" and "Q31_DENIED" in hits:
        parts = re.split(r"[,.!;]\s*", text.rstrip(".,!; "))
        if (
            len(parts) == 2
            and re.match(
                r"^(?:toi|minh|em) (?:lai|lo|da|trot) (?:gui|nop|tai) (?:anh|ban chup|giay to)\b",
                norm(parts[1]),
            )
            and not contains(r"chua|khong|cho nguoi khac|du dinh", norm(parts[1]))
        ):
            add("Q32_SENT")
    if (
        topic == "TRAVEL"
        and re.search(
            r"\bnội dung[,.;]\s*(?:họ |lại )?(?:phải|đòi|bắt|yêu cầu) (?:đặt |chuyển )?cọc (?:lại|thêm|lần nữa)\b",
            text,
        )
        and not contains(r"khong|chua|dung coc|dung dat coc", folded)
    ):
        add("Q34_REPEAT")
    if len({x.partition("_")[0] for x in hits}) != len(hits):
        return blank
    return {"topic": topic, "propose": sorted(hits)}


if __name__ == "__main__":
    prepared = prepare()
    sys.addaudithook(BASE["boundary"])
    for line in sys.stdin.buffer:
        print(json.dumps(propose(json.loads(line), prepared)))
