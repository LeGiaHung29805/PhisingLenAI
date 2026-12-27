"""Post hoc SITE-VI-3 rule review. Applicable only in the local development lab."""

import json
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = runpy.run_path(str(HERE / "site_lab.py"))
norm, contains = OLD["normalize"], OLD["contains"]
SOURCE = OLD["KB"] / "scope7_1/site-revisions.json"
AMBIG = r"chua hieu|khong nho ro|khong chac|chua biet|lieu co|co phai .{0,32} khong|lam vi du|bai mo phong|minh hoa|tin gia dinh|da noi nham|khong phai toi noi"
SCOPE_ONLY = r"chi minh hoa|chi uoc luong|chi liet ke|khong yeu cau|huong dan phan biet|chi giai thich|mo ta cong viec|du lieu gia lap|chi niem yet|huong dan trinh bao|cong khai ket qua|lich tiep nhan"
NO = r"(?:khong|chua|chang|dung|khong phai|dau co|chua tung|khong he|hong|k|ko)(?: (?:thay|duoc|he|co|ai|phai|xac nhan|noi|bat|keu|bao|yeu cau|doi|toi|em|minh)){0,3}$"


def prepare():
    bank = OLD["compile_bank"]()
    _, domains, rules = bank
    delta = OLD["read"](SOURCE)
    if delta["status"] != "REVIEW_ONLY" or delta["edition"] != "VN71-SITE-LAB-2":
        raise ValueError("expected draft")
    for name, values in delta["scenes"].items():
        domains[name] += tuple(map(norm, values))
    for name, items in delta["rules"].items():
        rules[name][1].extend(items)
    return bank


def suggests(record, bank):
    groups, domains, rules = bank
    known = set(record) == {"scene", "text", "group", "gates"}
    if not known and set(record) != {"scene", "text"}:
        raise ValueError("unexpected keys")
    text = record["text"]
    scene = norm(record["scene"])
    if known:
        group = record["group"]
        if group not in groups:
            raise ValueError("unknown scene")
        gates = set(record["gates"])
        if not gates <= {q["gate"] for q in groups[group]["questions"]}:
            raise ValueError("out of scope")
    else:
        gates = None
        # Phrases common to multiple pages (e.g. device linking) cannot
        # override a specific application like voting.
        rank = {
            g: sum(1 for t in terms if contains(re.escape(t), scene))
            for g, terms in domains.items()
        }
        best = max(rank.values())
        options = [g for g in rank if rank[g] == best and best]
        group = options[0] if len(options) == 1 else None
    blank = {"topic": group, "propose": []}
    if (
        not group
        or not text
        or len(text) > 500
        or re.search(r'[\d?@/<>:“”"\u200b-\u200f]', text)
    ):
        return blank
    folded = norm(text)
    if contains(AMBIG, folded) or contains(SCOPE_ONLY, scene):
        return blank
    social = group == "SOCIAL" and contains(
        r"(?:ban toi|ban minh|chu tai khoan).{0,20}(?:phu nhan|khong (?:he )?nho)",
        folded,
    )
    if contains(OLD["BLOCK"], folded) and not social:
        return blank
    if social and contains(r"trich|vi du|bai bao|tin mau|chi doc|neu|chua ro", folded):
        return blank
    if group == "JOB" and contains(
        r"nap ho so|nop ho so ung tuyen|nop cv thay vi|phi xin viec cua nguoi khac",
        folded,
    ):
        return blank
    if group == "LOAN" and contains(
        r"tinh thu|tra bang lai|thu tinh|thu cong cu", folded
    ):
        return blank
    result = []
    for question in groups[group]["questions"]:
        if gates is not None and question["gate"] not in gates:
            continue
        if contains(re.escape(norm(question["exclude_when"])), folded):
            continue
        hits = set()
        for opt in question["options"]:
            code = opt["code"]
            if code not in rules:
                continue
            phrases, patterns = rules[code]
            for pattern in phrases + patterns:
                match = contains(pattern, folded)
                if match and not contains(NO, folded[: match.start()].strip()):
                    hits.add(code)
                    break
        if question["id"] == "Q25" and contains(
            r"(?:tra roi|nhan (?:tien )?cong|nhan luong|rut luong|linh luong|rut cong|rut thu nhap)",
            folded,
        ):
            hits.discard("Q25_NO_FEE")
            if not contains(
                r"nhan viec|nhan don|ung von|nhan nhiem vu|dat coc|nhan viec moi",
                folded,
            ):
                hits.discard("Q25_REQUIRED")
        if question["id"] == "Q36" and "Q36_TRANSFER" in hits and "Q36_INFO" in hits:
            hits.clear()
        if question["id"] == "Q35" and contains(
            r"anh (?:chup )?sao ke|anh cua|nguoi khac", folded
        ):
            hits.clear()
        if question["id"] == "Q42" and contains(
            r"(?:tien|khoan) (?:toi |da )?mat (?:tu )?truoc", folded
        ):
            hits.discard("Q42_ASKED")
        if len(hits) == 1:
            result.extend(hits)
    return {"topic": group, "propose": sorted(result)}


if __name__ == "__main__":
    bank = prepare()
    sys.addaudithook(OLD["boundary"])
    for line in sys.stdin.buffer:
        print(json.dumps(suggests(json.loads(line), bank)))
