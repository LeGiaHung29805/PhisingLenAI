"""A shadow revision guard over frozen VN7. Consume only user text and local resources."""

import hashlib
import json
import re
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = runpy.run_path(str(HERE.parent / "vn_scope7/agent.py"))
M = V["M"]
env = V["env"]
S = V["S"]
G = runpy.run_path(str(M["ROOT"] / "src/phisinglenai/agents/revision_guard_vi.py"))
raw = (M["KB"].parent / "scope7_1/revision.vi.json").read_text(encoding="utf-8-sig")
PIN = "1a8a3d916faac3f7af6995506bb0ddc2300223216b6daf801a8220077b30c8c7"
if hashlib.sha256(raw.encode()).hexdigest() != PIN:
    raise ValueError("revision vocabulary changed")
words = G["Vocabulary"](json.loads(raw), S["normalized"])
has = G["has"]
schema = V["schema"]
INDEX = V["INDEX"]


class Agent(V["Agent"]):
    """Stage the whole turn. A failed correction cannot revive superseded advice."""

    def __init__(self, strategy="hybrid", *, index=None):
        super().__init__(strategy, index=index)
        self.holds = {}

    def tentative(self):
        trial = super().tentative()
        trial.holds = self.holds.copy()
        return trial

    def _hold(self, event, why, target):
        if event not in self.revisions:
            return self.ask(why, event)
        old = self.holds.get(event, ())
        uncertain = (
            frozenset((target,))
            if type(target) is int and target in (0, 1)
            else frozenset((-1,))
        )
        self.holds[event] = frozenset(old) | uncertain
        return self.ask(why, event, target=target)

    def _pending(self, event, text):
        """Only positive statements about a named field may clear uncertainty.

        Reading a previous answer (or mentioning a fee in a question) does not
        reconfirm a disputed fact. A valid change to the other field still counts.
        """
        topic = event[0]
        n = S["normalized"](text)
        if (
            words.mentions("cancel", n)
            or words.mentions("reported", n)
            or words.external(n)
            or V["uncertain"](text, n, topic)
            or has(n, S["IGNORE"])
            or S["nonfactual"](n, topic)
            or has(
                n,
                r"bao (?:em|toi|tui|minh)|nhac (?:lai|giup)|tom tat|ke lai|chua kiem|ho noi"
                r"|co nen|the nao|ra sao|lam gi|lam chi|xin hoi|hay khong|can kiem|tinh sao",
            )
            or "?" in text
        ):
            return None
        # Only explicit own statements or direct first-hand observations.
        prefix = (
            G["rx"](
                r"^(?:(?:doi )?voi |ve |rieng |o |trong )?(?:vi tri|viec|job|nhom|goi|khoan"
                r"|lan rut|ben|vu) [abc]"
            )
            .sub("", n)
            .strip()
        )
        if not has(
            prefix,
            rf"^(?:(?:hien tai|bay gio|gio|chinh|rieng|that ra|thuc te|xin) )?(?:{G['PERSON']}"
            r"|xac nhan|noi ro|dinh chinh|moi kiem|nguoi (?:thu|nhan)|cho (?:thu|nhan)"
            r"|noi (?:thu|nhan)|tai khoan (?:thu|nhan)|dia chi (?:thu|nhan)|tien (?:da|vua)"
            r"|ngan hang|rut (?:lai )?(?:y|loi|phan)|bo (?:y|phan)|xoa (?:y|phan))",
        ):
            return None
        if has(
            n,
            r"(?:chua|khong) (?:he |tung |muon |the |dam |dinh |duoc |biet )*(?:ke|noi|bao"
            r"|xac nhan|cong nhan|khang dinh|nho|ghi|rut|huy|sua|chac|ro)|nghe|mau|chua$"
            r"|minh hoa|xac nhan giup|hoi ho|chi (?:thu|ke|doc|go|viet|lap lai)|neu|doc lai"
            r"|nguoi ta|ep (?:noi|ke)|vu khac|nhom khac|phi khac|nhac (?:phi|phan|chuyen)"
            r"|nhac dung|nhac ho|gia dinh rang|duoc nhac|duoc yeu cau|tinh huong|nhan tin"
            r"|chu khong phai|tat ca|ca hai|ca 2|rut lai quyen|thu hoi quyen|da tat|de nguyen"
            r"|khong muon|hoac",
        ):
            return None
        identified = words.field(topic, n)
        if identified is None:
            return None
        if words.mentions("remove", n):
            if identified in self.revisions[event].slots():
                return G["Decision"]("withdraw", "pending_withdraw", identified)
            return None
        if not has(
            n,
            rf"{G['PERSON']} (?:da|vua|lo|trot|chua|khong|xac nhan|moi)|xac nhan|thuc te|dung la"
            r"|da vao|da nhan|da ve|vua doi|moi doi|da doi|khong doi|van nhu|gio thi|tien ve roi",
        ) and not words.mentions("replace", n):
            return None
        part = words.corrected(n)
        direct = V["resolve_claims"](topic, part)
        value = words.value(topic, part)
        if value and direct and value not in direct.values():
            return None
        code = value or direct.get(identified)
        if code and schema[topic][code] == identified and set(direct) <= {identified}:
            return G["Decision"]("write", "pending_confirmation", code)
        return None

    def _after_update(self, event, slot, n, output):
        if event not in self.holds or output["mode"] not in {"ANSWER", "RETRACT"}:
            return output
        remaining = self.holds[event] - {slot}
        if (
            -1 in remaining
            and words.field(event[0], n) == slot
            and (
                words.mentions("replace", n)
                or words.mentions("remove", n)
                or has(
                    n,
                    r"chinh xac|xac nhan|dung la|chot lai|thuc ra|noi ro|chi sua|y toi la"
                    r"|xin rut|chi bo|y muon bo",
                )
            )
        ):
            remaining = remaining - {-1}
        if remaining:
            self.holds[event] = remaining
            self.trace = M["OLD"]["empty"]()
            target = next(iter(remaining)) if len(remaining) == 1 else None
            return self.ask("edit_pending", event, target=target)
        self.holds.pop(event)
        return output

    def step(self, text):
        self.trace = M["OLD"]["empty"]()
        self.followup = self.preview_args = self.question = None
        trial = self.tentative()
        proposal = super(Agent, trial).step(text)
        next_event = (trial.core.topic, trial.core.active)

        def accept():
            if proposal["mode"] in {"ANSWER", "RETRACT"} and next_event in self.holds:
                return self.ask("edit_pending", next_event)
            return self.accept(trial, proposal)

        if (
            proposal["mode"] == "BLOCK"
            or not isinstance(text, str)
            or len(text) > 500
            or trial.reason in G["NO_OVERRIDE"]
        ):
            return accept()
        n = S["normalized"](text)
        current = self.core.topic
        topic = current or words.domain(n, proposal["topic"])
        if (
            topic not in schema
            or not n
            or self.unknown
            and current
            and not S["named_events"](text)
        ):
            return accept()
        if not self.index.enabled or set(schema[topic]) & set(self.index.revoked):
            return accept()
        keys = S["named_events"](text)
        roles = {
            x.upper()
            for x in re.findall(
                r"\b(?:vị trí|vi tri|chân việc|chan viec)\s+([ABC])\b",
                text,
                re.IGNORECASE,
            )
        }
        if len(keys | roles) > 1:
            return self.ask("multiple_events", (current, self.core.active))
        key = next(iter(keys | roles), self.core.active)
        event = (topic, key)
        prior = self.revisions.get(event, M["Revision"](event))
        state = prior.slots()
        scoped = bool(roles and topic == "JOB" and key != trial.core.active)
        if (
            not keys
            and not roles
            and current
            and trial.core.active != self.core.active
            and proposal["mode"] == "ANSWER"
        ):
            return accept()
        if current and trial.core.topic and current != trial.core.topic:
            return accept()
        review = words.review(
            topic=topic,
            text=text,
            n=n,
            state=state,
            proposed=proposal,
            reason=trial.reason,
            active=bool(current),
            semantics=S,
            parse=V["resolve_claims"],
            uncertain=V["uncertain"],
            slots=schema[topic],
        )
        if event in self.holds and (review is None or review.operation == "write"):
            review = self._pending(event, text)
        if scoped and not review and event not in self.holds:
            # Position labels are event selectors. Never copy another position's fields.
            facts = V["resolve_claims"](topic, n)
            if (
                len(facts) == 1
                and not words.external(n)
                and not words.mentions("reported", n)
                and not has(n, S["IGNORE"])
                and not V["uncertain"](text, n, topic)
                and not S["nonfactual"](n, topic)
                and "?" not in text
                and not words.mentions("remove", n)
            ):
                review = G["Decision"](
                    "write", "explicit_position", next(iter(facts.values()))
                )
            elif proposal["mode"] == "ANSWER":
                return self.ask("confirm_position", event)
        if not review:
            return accept()
        if review.operation == "other":
            return self.other(review.why, topic)
        if review.operation == "hold":
            return self._hold(event, review.why, review.value)
        if review.operation == "recall":
            if event in self.holds:
                return self.ask("edit_pending", event)
            return self.recall(event, bool(keys or roles))
        if review.operation == "withdraw":
            if event in self.gaps and event not in self.holds:
                return accept()
            field = review.value
            change = M["Patch"](
                event,
                prior.number,
                drop=field,
                preserved=tuple(code for i, code in state.items() if i != field),
            )
        else:
            value = review.value
            field = schema[topic][value]
            if (
                event in self.gaps
                and self.gaps[event] not in (field, -1)
                and event not in self.holds
            ):
                return accept()
            if field in prior.withdrawn and not (
                has(
                    n,
                    r"chinh (?:toi|em|tui|minh)|toi da|em da|minh da|tui da|xac nhan|nay da|gio da",
                )
                or words.mentions("replace", n)
            ):
                return accept()
            change = M["Patch"](event, prior.number, write=(value,))
            rank, _ = self.rank(n, topic)
            supported = self.index.grounded(
                rank, topic, {value}, current=True, authorized=True
            )
            self.trace.update(grounded=list(supported), used=[])
        result = self.remember(change, n, review.why)
        return self._after_update(event, field, n, result)


if __name__ == "__main__":
    route = sys.argv[1] if len(sys.argv) > 1 else "hybrid"
    if sys.argv[2:] not in ([], ["--trace"]):
        raise ValueError("unexpected argument")
    sys.addaudithook(M["boundary"])
    bot = Agent(route)
    for line in sys.stdin.buffer:
        text = json.loads(line)
        if text is None:
            bot = Agent(route)
        elif isinstance(text, str):
            row = bot.step(text)
            print(
                json.dumps(
                    [row, bot.trace] if sys.argv[2:] else row, ensure_ascii=True
                ),
                flush=True,
            )
        else:
            raise ValueError("text only")
