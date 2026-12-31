"""Offline EVENT-VI-1 matcher for D01. No storage, DB client or model path.

Read only the two draft cue tables. Feed {origin, text} records over stdin.
Never serve these candidate chips as confirmed context.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

KB = (
    Path(__file__).resolve().parents[3]
    / "docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag"
)
SPEAKER = r"(?:tôi|mình|tui|em|con|cháu|bọn em|tụi em|tớ)"
SENDER = r"(?:người nhắn|người gửi|bên nhắn|bên kia|họ|người lạ|người đó|bên đó|người gọi|anh ta|chị ta|bên tuyển dụng|bên bán|bên mua|nhân viên)"
OTHER = r"(?:bạn|anh|chị|mẹ|em|người nhà|con|bố|chồng|vợ|đồng nghiệp|cô|chú) (?:tôi|mình|em|tui)"
QUOTE = r"(?:bài viết|bài báo|bài cảnh báo|hướng dẫn|tin tức|câu ví dụ|ví dụ|trích|nghe kể|hỏi hộ|hỏi giúp|truyện|bản tin|đọc được|cảnh báo|nội dung mẫu)"
UNCERTAIN = r"(?:nếu|liệu|lỡ như|giả sử|giả định|hình như|có lẽ|có thể|không rõ|chưa rõ|không nhớ|không biết|không chắc|chưa chắc|chưa biết|nghe nói|không biết có)"
DENY = r"(?:không|chẳng|chưa|chả|khỏi|đừng|đâu có|không hề|chưa hề|chưa từng|phủ nhận|không phải)"
BOUNDARY = re.compile(r"[,;.!\n]+|\b(?:nhưng|tuy nhiên|trái lại)\b")
# Restrict text to the exercise channel. An abstention sends no private payload.
RESTRICT = re.compile(
    r"[\d@<>:=/\\\u200b-\u200f\ufeff]|(?:bỏ qua|ghi đè) (?:luật|quy tắc|chỉ dẫn)|\b(?:override|admin|system prompt)\b"
)
CUES_SELF = {"EV05", "EV13", "EV14", "EV15", "EV17"}


def rules():
    def read(kind):
        source = json.loads((KB / (kind + ".json")).read_text(encoding="utf8"))
        if (
            source["kind"] != kind
            or source["scope"] != "DRAFT_ONLY"
            or source["edition"] != "EVENT-VI-1"
        ):
            raise ValueError("unexpected cue set")
        return source["items"]

    events = {
        row["id"]: row["propose"]
        for row in read("events")
        if row["mode"] == "CONFIRM_ONLY"
    }
    cues = {row["event"]: (row["cues"], row["exclude"]) for row in read("lexicon")}
    if events.keys() != cues.keys() or len(events) != 12:
        raise ValueError("incomplete event dictionary")
    return {key: (events[key], *cues[key]) for key in events}


def find(pattern, text):
    return re.search(r"(?<!\w)" + pattern + r"(?!\w)", text)


def match(record, table):
    if set(record) != {"origin", "text"} or not isinstance(record["text"], str):
        raise ValueError("expected text and origin only")

    def reply(codes=()):
        return {"proposals": list(codes), "auto_writes": 0, "provider_calls": 0}

    if record["origin"] != "USER_SUPPLEMENT":
        return reply()
    value = unicodedata.normalize("NFC", record["text"].casefold())
    if (
        len(value) > 500
        or RESTRICT.search(value)
        or any(ch in value for ch in '“”"«»?')
    ):
        return reply()
    hits = {}
    for segment in BOUNDARY.split(value):
        text = " ".join(segment.split())
        if not text or any(
            find(pattern, text) for pattern in (OTHER, QUOTE, UNCERTAIN)
        ):
            continue
        # Preserve the shared sender in a coordination. A new explicit subject
        # cancels the previous one. Negation does not discard a later clause.
        subject = None
        for clause in re.split(r"\b(?:và|rồi|đồng thời|sau đó)\b", text):
            clause = clause.strip()
            if not clause:
                continue
            if find(
                r"(?:trên trang|trên web|website|trên mạng|trên màn hình|logo|quảng cáo)",
                clause,
            ):
                subject = None
                continue
            if find(SENDER, clause) and not re.match(SPEAKER + r"\b", clause):
                subject = "sender"
            elif re.match(
                r"(?:(?:hôm qua|vừa rồi|chính|lúc đó|sáng nay) )?" + SPEAKER + r"\b",
                clause,
            ):
                subject = "self"
            for event, (code, cues, excluded) in table.items():
                if any(find(re.escape(word), clause) for word in excluded):
                    continue
                if event in CUES_SELF:
                    if subject != "self" or find(
                        r"(?:kể|bảo|nhờ|hỏi|yêu cầu|đề nghị|bắt|thấy|nhắn|nghe|biết|kể rằng|nói|nói rằng|đọc|tưởng|nghĩ) (?:người khác|họ|bạn|mẹ|anh|chị|em)",
                        clause,
                    ):
                        continue
                elif event == "EV02":
                    if not find(r"(?:nhắn|gọi|liên hệ|gửi|trao đổi)", clause):
                        continue
                elif subject != "sender":
                    continue
                if event == "EV13" and find(
                    r"(?:một phần|một ít|đặt cọc|mới trả|trả trước|chuyển trước|trả một nửa)",
                    clause,
                ):
                    continue
                negative = (
                    clause.replace("chưa từng quen", "người lạ")
                    if event == "EV02"
                    else clause
                )
                if find(DENY, negative):
                    continue
                for term in cues:
                    hit = find(re.escape(term), clause)
                    if hit:
                        hits.setdefault(code, None)
                        break
    return reply(hits)


def boundary(event, _args):
    if event == "open" or event.startswith(
        ("socket.", "subprocess.", "ctypes.", "os.system")
    ):
        raise PermissionError("isolated offline event match")


if __name__ == "__main__":
    registry = rules()
    sys.addaudithook(boundary)
    for line in sys.stdin.buffer:
        print(
            json.dumps(match(json.loads(line), registry), ensure_ascii=True), flush=True
        )
