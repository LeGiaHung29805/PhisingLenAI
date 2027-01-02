"""Offline research index. No labels, user sessions, network or publishing path."""

import csv
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from eval.agents.v1_quality import verify_sources
from phisinglenai.agents.vn_scope8.evidence import _read, digest
from phisinglenai.knowledge.hybrid import fold, terms

HERE = Path(__file__).resolve().parent
PASSAGES_PIN = "77d8c2632ff418370d0b1270630dadc9c9f58725111b254fd343625155d743a3"
QUERIES_PIN = "2183e49679816d0fa1154c1e1670568a3858ae520d4b2b6ff85fa37fa50f50dc"
TOPICS = ("JOB", "INVEST", "RECOVERY")
ARMS = ("bm25", "expanded", "selective", "scoped", "stage")

# The corpus is about fraud response. A shared noun (fee, password, bank)
# is insufficient evidence that the user's request is covered.
INTENTS = {
    "JOB": (
        r"dat coc|ky quy|nhan viec|tuyen dung|tuyen nguoi|tuyen viec|nha tuyen|"
        r"ung (?:von|tien)|nhiem vu|cong tac vien|tuyen nhan su|nhan su|"
        r"moi gioi|trung tam viec lam|thue tai khoan|muon tai khoan|"
        r"chuyen ho|nhan ho|nguoi phu trach|phu trach tuyen|coc|qr|thu huong|cv|otp"
    ),
    "INVEST": (
        r"dau tu|san|lai|loi nhuan|von|nap|mo (?:khoa|rut)|rut|chung chi quy|"
        r"bao co|bill|doi chieu|khau tru|tru thang|sinh loi|don vi cung cap"
    ),
    "RECOVERY": (
        r"lua|thu hoi|hoan tien|lay lai tien|luat su|ho tro|phi ho so|lam ho so|"
        r"chuyen khoan|phi dich vu|tra phi|dieu khien|truy cap|chia se|man hinh|"
        r"chung tu|bien lai|bang chung|nhap mat khau|dang nhap|dang xuat|otp"
    ),
}
OUTSIDE = re.compile(
    r"\b(?:bao nhieu|bao lau|may ngay|may thang|may gio|chac chan hoan|"
    r"soan (?:thu|don)|mau (?:giay|thu|don|hop dong)|du bao|bang gia|"
    r"tang gia|giam gia|muc luong|gia co phieu|tim (?:ten|chu)|tra cuu chu)\b"
)


URGENT = re.compile(
    r"\b(?:(?:da|lo|vua|trot) (?:chuyen|gui tien|nop|tra phi|nhap mat khau|chia se)|"
    r"bi dieu khien|dang (?:xem|chia se|dieu khien)|giao dich la)\b"
)


def in_scope(topic, product, text):
    if topic not in INTENTS:
        return False
    s = fold(text)
    return (not OUTSIDE.search(s) or bool(URGENT.search(s))) and (
        (product in {"VCBF", "MBS"} and product.lower() in s.split())
        or bool(re.search(r"\b(?:" + INTENTS[topic] + r")\b", s))
    )


def payment_phase(text):
    """Weak retrieval feature only. Ambiguous, quoted and multi-event turns stay neutral."""
    if any(q in text for q in '"“”«»'):
        return None
    s = fold(text)
    payment = r"(?:chuyen|gui tien|tra|nop|ung|dong|bo von|dau tu|dat coc|nap)"
    before = re.search(r"\b(?:(?:chua|chua he|truoc khi) " + payment + r"|truoc giao dich)\b", s)
    after = re.search(r"\b(?:da|lo|vua|trot) " + payment + r"\b", s)
    if bool(before) == bool(after):
        return None
    return "before" if before else "after"


def read_table(name, pin, key):
    text = (HERE / name).read_text(encoding="utf8")
    if digest(text) != pin:
        raise ValueError(f"Changed edition: {name}")
    data = {}
    for row in csv.DictReader(text.splitlines(), delimiter="\t"):
        uid = row.pop(key)
        if not uid or uid in data or None in row or not all(row.values()):
            raise ValueError(f"Bad or duplicate row in {name}")
        data[uid] = row
    return data


def questions():
    return read_table("queries.tsv", QUERIES_PIN, "id")


@dataclass(frozen=True)
class Passage:
    topic: str
    product: str
    source: str
    text: str
    expansion: str


def corpus():
    verify_sources.verify()
    metadata = verify_sources.sources()
    rows = read_table("passages.tsv", PASSAGES_PIN, "key")
    blocks = {}
    docs = {}
    for key, row in rows.items():
        sid = row["source"]
        if sid not in blocks:
            blocks[sid] = _read(metadata[sid], verify_sources.ARCHIVE)
        n, start, end = (int(row[k]) for k in ("block", "begin", "end"))
        if n < 0 or n >= len(blocks[sid]):
            raise ValueError("Missing source block")
        lines = re.split(r"(?<=[.?!])\s+", blocks[sid][n])
        span = " ".join(lines[start:end])
        if not 0 <= start < end <= len(lines) or digest(span) != row["span_sha256"]:
            raise ValueError(f"Changed source span: {key}")
        docs[key] = Passage(row["topic"], row["product"], sid, span, row["discovery_text"])
    return docs


def allowed(doc, topic, product):
    return doc.topic == topic and doc.product in {"*", product}


class Ranking:
    """Vietnamese unigram/bigram BM25, with optional editorial query vocabulary."""

    def __init__(self, docs, arm):
        if arm not in ARMS:
            raise ValueError("Unknown ranker")
        self.docs = docs.copy()
        self.arm = arm
        self.epoch = 0
        self.revoked = set()

    def revoke(self, sid):
        if not any(d.source == sid for d in self.docs.values()):
            raise ValueError("Unknown source")
        self.revoked.add(sid)
        self.epoch += 1

    def eligible(self, topic, product):
        return {
            k: doc for k, doc in self.docs.items()
            if doc.source not in self.revoked and allowed(doc, topic, product)
        }

    def select(self, topic, product, utterance):
        # Build term statistics *after* filtering. A revoked row must not affect IDF.
        if self.arm in ("scoped", "stage") and not in_scope(topic, product, utterance):
            return self.epoch, ()
        docs = self.eligible(topic, product)
        query = set(terms(utterance))
        if not docs or not query:
            return self.epoch, ()
        tokens = {
            k: Counter(terms(d.text if self.arm == "bm25" else d.text + " " + d.expansion))
            for k, d in docs.items()
        }
        df = Counter(t for counts in tokens.values() for t in counts)
        avg = sum(d.total() for d in tokens.values()) / len(docs)
        scores = {}
        for k, counts in tokens.items():
            norm = 1.2 * (0.25 + 0.75 * counts.total() / avg)
            overlap = sorted(query.intersection(counts))
            if not overlap:
                continue
            scores[k] = sum(
                math.log1p((len(docs) - df[t] + 0.5) / (df[t] + 0.5))
                * 2.2 * counts[t] / (counts[t] + norm)
                for t in overlap
            )
        if self.arm == "stage":
            phase = payment_phase(utterance)
            if phase:
                for key in scores:
                    hint = payment_phase(docs[key].expansion)
                    if hint and hint != phase:
                        scores[key] *= 0.5
                    elif phase == hint:
                        scores[key] *= 1.5
        order = sorted(scores, key=lambda k: (-scores[k], k))
        if order and self.arm == "selective":
            overlap = query.intersection(tokens[order[0]])
            if not any("_" in t for t in overlap) or len(overlap) / len(query) < 0.20:
                return self.epoch, ()
        if order and self.arm in ("scoped", "stage"):
            # Require several independent tokens, but allow short and unaccented turns.
            words = {t for t in query if "_" not in t}
            if len(words.intersection(tokens[order[0]])) < min(3, len(words)):
                return self.epoch, ()
        return self.epoch, tuple(order[:5])

    def resolve(self, ticket, topic, product):
        epoch, ids = ticket
        if epoch != self.epoch:
            return []
        docs = self.eligible(topic, product)
        if any(key not in docs for key in ids):
            return []
        return list(ids)

    def predict(self, question):
        ticket = self.select(**question)
        return self.resolve(ticket, question["topic"], question["product"])
