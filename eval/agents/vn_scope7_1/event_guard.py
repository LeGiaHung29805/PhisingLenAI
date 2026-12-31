"""Review-only D01 candidate. Keep quotes separate from independent first-person clauses."""

import json
import re
import runpy
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE / "event_lab.py"))
SOURCE = BASE["KB"] / "scope7_1/event-guard.vi.json"
QUOTES = re.compile(r'“[^“”]*”|«[^«»]*»|"[^"]*"|‘[^‘’]*’')
BREAK = re.compile(r"[.!?;\n]+")
# Never accept claimed actions inside another person's assertion about the owner.
INDIRECT = re.compile(
    r"\b(?:bảo|nói|kể|nhắn|xác nhận|nghĩ|khoe|đọc|viết|đồn|nghe|hỏi) (?:rằng |là )?(?:họ|người ta|tôi|em|mình|tui|tớ|anh ấy|chị ấy|bạn)\b"
)
PRIVATE = re.compile(
    r"\b(?:họ|bên kia|bên nhắn|người gửi|người nhắn|bên đó|người gọi|người đó|thằng đó|bên bán|bên mua)\b"
)
SHIFT = re.compile(r"\b(?:nhưng|tuy nhiên|trái lại)\b")


def alternatives(words):
    if not words or len(set(words)) != len(words) or not all(words):
        raise ValueError("invalid dictionary")
    return (
        "(?:"
        + "|".join(re.escape(word) for word in sorted(words, key=len, reverse=True))
        + ")"
    )


def prepare():
    config = json.loads(SOURCE.read_text(encoding="utf8"))
    table = BASE["rules"]()
    if (
        config["state"] != "DRAFT_ONLY"
        or config["edition"] != "EVENT-VI-1-REVIEW"
        or config["phrases"].keys() != table.keys()
    ):
        raise ValueError("mismatched draft dictionaries")
    for key, (code, cues, negatives) in table.items():
        new = config["phrases"][key]
        if set(cues) & set(new) or len(set(new)) != len(new):
            raise ValueError("duplicate phrase")
        table[key] = code, cues + new, negatives
    rules = {
        k: alternatives(config[k])
        for k in ("reported", "reset", "negation", "actor_other", "speaker")
    }
    rules["other"] = re.compile(
        r"\b" + rules["actor_other"] + " " + rules["speaker"] + r"\b"
    )
    rules["owner"] = re.compile(
        r"^(?:(?:mà|thì|là|chính|hôm qua|sáng nay) )?" + rules["speaker"] + r"\b"
    )
    rules["reset_re"] = re.compile(r"\b" + rules["reset"] + r"\b")
    return table, rules


def fragments(value, rules):
    # Do not strip a cue from a quote and attach it to an outside subject.
    cleaned = QUOTES.sub(" ; ", value)
    if any(c in cleaned for c in '“”"«»‘’'):
        return
    for sentence in BREAK.split(cleaned):
        sentence = " ".join(sentence.split())
        if not sentence:
            continue
        # A reported story can span several commas. Only a marked change
        # of scope can re-enable a first-person statement inside that story.
        cuts = list(rules["reset_re"].finditer(sentence))
        boundaries = [0, *(hit.start() for hit in cuts), len(sentence)]
        for i in range(len(boundaries) - 1):
            part = sentence[boundaries[i] : boundaries[i + 1]].strip()
            if not part:
                continue
            if i:
                start = cuts[i - 1].group()
                rest = part[len(start) :].strip(" ,")
                rest = re.sub(r"^(?:thì|là) ", "", rest)
                subject = BASE["find"](rules["speaker"], start)
                if (
                    subject
                    and not rules["owner"].match(rest)
                    and not PRIVATE.match(rest)
                ):
                    rest = subject.group() + " " + rest
                part = rest
            if BASE["find"](rules["reported"], part):
                continue
            for clause in SHIFT.split(part):
                for phrase in clause.split(","):
                    phrase = phrase.strip()
                    if (
                        not phrase
                        or rules["other"].search(phrase)
                        or INDIRECT.search(phrase)
                    ):
                        continue
                    if BASE["find"](
                        rules["negation"], phrase.replace("chưa từng quen", "xa lạ")
                    ):
                        continue
                    if re.search(
                        r"\b(?:đang định|sắp|dự định|chỉ định|định|cứ tưởng|chỉ giả vờ|có vẻ|giá như|ước gì|không biết|giả vờ|một nửa|nửa số|mới một phần|chút ít)\b",
                        phrase,
                    ):
                        continue
                    if re.search(
                        r"\b(?:gửi|nhắn|báo|nói|trả lời) (?:rằng |là )?(?:tôi|tui|mình|em) đã\b",
                        phrase,
                    ):
                        continue
                    if re.search(
                        r"\b(?:họ|người ta|anh ấy|chị ấy|bên đó|bạn ấy|người khác) đã\b",
                        phrase,
                    ) and rules["owner"].match(phrase):
                        continue
                    if not rules["owner"].match(phrase) and re.match(
                        r"^(?:người xa lạ|người hoàn toàn xa lạ)\b", phrase
                    ):
                        phrase = "người lạ " + phrase
                    yield phrase


def match(record, registry):
    if set(record) != {"origin", "text"} or not isinstance(record["text"], str):
        raise ValueError("only input channel and text")
    table, guards = registry
    empty = {"proposals": [], "auto_writes": 0, "provider_calls": 0}
    if record["origin"] != "USER_SUPPLEMENT":
        return empty
    value = unicodedata.normalize("NFC", record["text"].casefold())
    if (
        len(value) > 500
        or BASE["RESTRICT"].search(value)
        or "?" in value
        or any(unicodedata.category(c) == "Cf" for c in value)
    ):
        return empty
    choices = {}
    for piece in fragments(value, guards):
        answer = BASE["match"]({"text": piece, "origin": "USER_SUPPLEMENT"}, table)
        for code in answer["proposals"]:
            choices.setdefault(code, None)
    return {**empty, "proposals": list(choices)}


if __name__ == "__main__":
    registry = prepare()
    sys.addaudithook(BASE["boundary"])
    for line in sys.stdin.buffer:
        print(json.dumps(match(json.loads(line), registry)), flush=True)
