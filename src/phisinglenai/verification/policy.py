"""Gate 2 consumes only confirmed, deduplicated events. Never rescore a snapshot."""
from dataclasses import dataclass
from decimal import Decimal

WEIGHTS = dict(zip(
    (f"CTX_R0{i}" for i in range(1, 8)),
    map(Decimal, ("0.12", "0.10", "0.18", "0", "0", "0.15", "0.10")), strict=True,
))
GUIDE = ("Hãy tạm dừng và kiểm tra qua kênh chính thức do bạn tự tìm. "
         "Đừng gửi mật khẩu, mã xác thực hoặc chuyển tiền theo yêu cầu trên trang.")


@dataclass(frozen=True)
class Fact:
    code: str
    revision: int
    answer: str | None
    separate: bool


def latest(changes: list[Fact]) -> dict[str, Fact]:
    # A withdrawal supersedes earlier assertions from either channel.
    current = {}
    for fact in sorted(changes, key=lambda f: f.revision):
        if fact.answer is None:
            current.pop(fact.code, None)
        else:
            current[fact.code] = fact
    return current


def shadow(p1: Decimal, facts: dict[str, Fact]) -> Decimal | None:
    if not facts:
        return None
    extra = sum(WEIGHTS[code] for code, fact in facts.items()
                if fact.answer == "YES" and fact.separate)
    return min(Decimal(1), p1 + extra)


def select_question(questions, facts, pending, displayed, limit):
    if not limit:
        return None, "EXPLAIN_ONLY"
    missing = [q for q in questions if q["context_code"] not in facts]
    for q in missing:
        if q["id"] == pending:
            return q, None
    if not missing:
        return None, "ENOUGH_FACTS" if facts else "NO_QUESTION"
    if displayed >= limit:
        return None, "TURN_LIMIT"
    return missing[0], None
