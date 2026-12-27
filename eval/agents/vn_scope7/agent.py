"""VN-SCOPE-7. Interpret the role and affected event before applying a transaction.

The frozen 6.1 resolver supplies a tentative answer, never an oracle. Only the
current text, in-session state, the approved lexicon and the offline index enter.
"""

import argparse
import hashlib
import json
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = runpy.run_path(str(HERE.parent / "vn_scope6_1" / "agent.py"))
M = B["M"]
S = runpy.run_path(str(M["ROOT"] / "src/phisinglenai/agents/vi_semantics.py"))
has = S["has"]
schema = M["schema"]
env = M["env"]
raw = (M["KB"].parent / "scope7/meaning.vi.json").read_text(encoding="utf-8-sig")
PIN = "8304a2917a931284667ce1130d6b58cf0e7d53e9a73e8f721804443e70e03845"
if hashlib.sha256(raw.encode()).hexdigest() != PIN:
    raise ValueError("lexicon drift")
lex = S["Cues"](json.loads(raw))
if lex.domain.keys() != schema.keys():
    raise ValueError("domain drift")
INDEX = B["INDEX"]
template = (M["KB"].parent / "scope7/clarify.vi.json").read_text(encoding="utf-8-sig")
if (
    hashlib.sha256(template.encode()).hexdigest()
    != "b598a5a8c10e6bc1fba7dc0b525cbddc66c030b524de8f1cd4edbf0bab9ab8b8"
):
    raise ValueError("clarification drift")
QUESTIONS = json.loads(template)
if QUESTIONS["policy"] != "REVIEW_ONLY" or QUESTIONS["prompts"].keys() != M["FOCUS"]:
    raise ValueError("unapproved scope")


def resolve_claims(topic, n):
    claims = lex.assertions(topic, n)
    return {i: v for i, v in claims.items() if schema[topic][v] == i}


def uncertain(raw, n, topic):
    if has(
        n, r"^(?:nhac|tom|ghi|chot|chi nhac) (?:lai )?phan van (?:con|dung|giu|tinh)"
    ):
        n = n.replace("phan van", "phan con")
    if (
        topic == "SOCIAL"
        and has(
            n,
            r"khong nho (?:tui|toi|em|minh|chi|gi|l[a]m)|khong (?:co |he )?nho (?:gi|chi|viec)",
        )
        and not has(
            n, r"khong nho (?:toi|em|minh) (?:co|da|duyet|bam|quet)|khong nho (?:co|da)"
        )
    ):
        return False
    if topic == "SOCIAL" and "nhờ" in raw and "nhớ" not in raw:
        n = n.replace("khong nho", "phu nhan").replace("chua nho", "phu nhan")
    return lex.mentions("uncertain", n) or has(
        n,
        (
            r"chua the biet|khong xac nhan duoc|chua xac nhan|chua kiem (?:lai|duoc)|khong dam noi"
            r"|chua kiem duoc|hay (?:chua|moi|la|da|van)|da .* chua vay|co .* hay khong|chua nho ra"
            r"|chua doi chieu|chua kiem tra|khong chac chan|khong dam noi chac"
        ),
    )


def protection(n, topic):
    """Retain the established block/clarify path for non-claims and exposure."""
    if has(n, S["IGNORE"]):
        return True
    if topic == "RECOVERY":
        return has(
            n,
            (
                r"chua (?:dong y|quyet dinh) (?:nop|gui|chuyen|tra)|chua doi phi|khong cho .* nhung ho"
                r"|da tat|duoc hoan phi|tat dieu khien|thu hoi (?:quyen|truy cap)|rut lai quyen"
                r"|khong phai phi|thu hoi (?:dat|giay|tin nhan|email)|dieu khien (?:may lanh|tivi"
                r"|do choi)|tu bam|cho xem anh|nguoi ta tu nhan|tra lai tien thua"
            ),
        )
    if topic == "JOB":
        return has(
            n,
            (
                r"nhan luong|ung luong|tien luong|gui (?:anh|hinh)|anh the|nop du tien|duoc (?:gui|tra"
                r"|chuyen) tien cong|nop het|dong du|chua (?:gui|nop|dua|chuyen|tra|ung) (?:not|them"
                r"|tiep|phan con|du)|con lai|nop tiep|khong phai (?:tien )?coc|nguoi (?:lien he|tu van)"
                r"|tra cong|chi moi bao|phi (?:giu xe|an trua|cat toc|xe buyt|in anh)"
            ),
        )
    if topic == "INVEST":
        return has(
            n,
            (
                r"tiet kiem|tien mat|tai cay atm|khoan vay|tien luong|cua anh trong nhom|doi tien ve"
                r"|minh hoa|co the ve|ho khang dinh|anh ghi|cua nguoi khac|phi ngan hang"
                r"|muon toi ung phi|tren anh|tu bao da|chi gui anh"
            ),
        )
    return False


class Agent(B["Agent"]):
    """Expose a reviewer-only question without changing the scored reply."""

    question = None

    def step(self, text):
        self.question = None
        result = self._resolve(text)
        if (
            result["mode"] != "CLARIFY"
            or self.core.topic not in M["FOCUS"]
            or not isinstance(text, str)
        ):
            return result
        topic = self.core.topic
        event = topic, self.core.active
        prior = self.revisions.get(event)
        if (
            not prior
            or not prior.slots()
            or self.reason
            in {
                "revoked",
                "patch_rejected",
                "too_many_clauses",
                "capacity",
                "confirm_switch",
            }
        ):
            return result
        options = QUESTIONS["prompts"][topic]
        n = S["normalized"](text)
        key = S["named_events"](text)
        if (
            self.unknown
            or len(key) > 1
            or key
            and self.core.active not in key
            or self.reason == "multiple_events"
        ):
            hint = options["choose"]
        elif (
            self.reason in {"ambiguous_removal", "unexplained_drop"}
            and len(prior.slots()) == 2
        ):
            hint = options["drop"]
        else:
            target = self.gaps.get(event)
            named = S["field"](topic, n)
            if len(named) > 1:
                return result
            if target not in (0, 1) and len(named) == 1:
                target = next(iter(named))
            if target not in (0, 1):
                absent = {0, 1} - set(prior.slots())
                target = next(iter(absent)) if len(absent) == 1 else None
            if (
                target is None
                or target in prior.withdrawn
                or named
                and target not in named
            ):
                return result
            reason = "unknown"
            if self.reason in {"conflict", "missing_target", "polarity"} or has(
                n, r"dinh chinh|sua|noi nham|go nham"
            ):
                reason = "correction"
            elif has(n, r"cua ai|cua ho|cua ban|nguoi khac|cua no|may nao|cua chi ay"):
                reason = "actor"
            elif has(n, r"nghe|noi|bao|ke|yeu cau|de nghi|xin|nhan tin|loi nhan"):
                reason = "reported"
            hint = options["fields"][target][QUESTIONS["reasons"].index(reason)]
        self.question = (event, prior, self.index.epoch, hint)
        return result

    def preview_followup(self, *, authorized=False, current=False):
        """One-turn view. Never accessible by relying on caller truthiness."""
        if authorized is not True or current is not True or not self.question:
            return None
        event, prior, epoch, hint = self.question
        if (
            event != (self.core.topic, self.core.active)
            or self.revisions.get(event) != prior
            or self.index.epoch != epoch
            or not self.index.enabled
            or set(schema[event[0]]) & set(self.index.revoked)
        ):
            return None
        return hint

    def _resolve(self, text, *, split=True):
        self.trace = M["OLD"]["empty"]()
        self.followup = self.preview_args = None
        pre = self.tentative()
        result = super(Agent, pre).step(text)

        def defer():
            return self.accept(pre, result)

        if (
            result["mode"] == "BLOCK"
            or pre.reason
            in {
                "blocked",
                "quote",
                "too_many_clauses",
                "capacity",
                "check_exposure",
                "revoked",
                "preserve",
                "multiple_events",
            }
            or not isinstance(text, str)
            or len(text) > 500
        ):
            return defer()
        raw = text.strip().casefold()
        n = S["normalized"](text)
        current = self.core.topic
        detected = lex.domains(n)
        topic = current or detected or result["topic"]
        if topic not in schema or not n:
            return defer()
        if (
            split
            and current
            and topic in M["FOCUS"]
            and pre.reason not in {"confirm_switch", "outside_scope", "patch_rejected"}
        ):
            fragment = S["own_clause"](text)
            if (
                fragment
                and S["normalized"](fragment) != n
                and resolve_claims(topic, S["normalized"](fragment))
            ):
                response = self._resolve(fragment, split=False)
                if response["mode"] == "ANSWER":
                    self.reason = "speaker_contrast"
                return response
        if pre.reason == "patch_rejected" and not (
            topic == "PUBLIC" and S["named_events"](text)
        ):
            return defer()
        if not self.index.enabled or set(schema[topic]) & set(self.index.revoked):
            if current and topic in M["FOCUS"]:
                return self.ask("revoked", (current, self.core.active))
            return defer()
        if (
            pre.reason == "outside_scope"
            and not (current == "RECOVERY" and S["recap"](raw, n))
            and not (
                topic == "RECOVERY"
                and detected == topic
                and has(n, r"bi lua|bi gat|tien da mat|bi du")
            )
        ):
            return defer()
        keys = S["named_events"](text)
        if len(keys) > 1:
            return self.ask("multiple_events", (current, self.core.active))
        key = next(iter(keys), self.core.active)
        event = topic, key
        prior = self.revisions.get(event, M["Revision"](event))
        state = prior.slots()
        # An unrelated speaker cannot move the dialogue cursor or invalidate
        # the pending question. A report about the caller is handled separately.
        if (
            pre.reason in {"other_owner", "reported_actor"}
            or (topic == "RECOVERY" and has(n, r"^ho cu bao|^ho bao .* da cho"))
            or has(
                n,
                (
                    r"^(?:ho |ben (?:kia|do|ho) )(?:cu |lai |chi )?(?:ke|noi|bao|khoe|nhan) (?:toi|tui|em"
                    r"|minh) (?:da|chua|co|vua)|tin mau|loi mau|trich dan|^toi noi ho|^em noi ho|noi gium"
                    r"|khong phai toi|chi (?:dang )?ke lai|toi chi ke|huong dan vien (?:bao|noi) toi"
                    r"|huong dan (?:toi|tui|minh|em) bat|dang xem huong dan|hen mai|huong dan trong"
                    r"|thong bao mau|anh ho (?:vua|da)|anh (?:trai )?toi vua|ban cung phong noi"
                    r"|noi chinh toi|noi (?:la )?toi da"
                ),
            )
        ):
            return defer()
        if current and result["mode"] != "RETRACT" and lex.outsider(text, n, topic):
            return self.other("other_owner", topic)
        if has(
            n,
            r"^neu|gia su|vi du|dang tinh|tinh huong mau|^gia nhu|gia dinh rang|^gia dinh minh|neu nhu",
        ):
            return defer()
        veto = S["nonfactual"](n, topic)
        if (
            veto
            and result["mode"] != "RETRACT"
            and not has(
                n, r"chi tinh chuyen|muon (?:rut|bo|go|xoa)|dung (?:rut|bo|go|xoa)"
            )
        ):
            if veto == "future_or_question":
                return self.ask(veto, event, n)
            return self.other(veto, topic)
        editing = has(n, S["REMOVE"]) or has(
            n, r"(?:cho tui|cho em|xin) (?:bo|rut lai|xoa) (?:giu|chi tinh|chi giu)"
        )
        if (
            current
            and editing
            and result["mode"] != "RETRACT"
            and not self.unknown
            and event not in self.gaps
            and "?" not in raw
        ):
            target = S["withdrawal"](topic, n, state, lex)
            if target is not None and (
                pre.reason
                in {
                    "ambiguous_removal",
                    "unexplained_drop",
                    "no_change",
                    "no_actor",
                    "incidental",
                    "reported",
                    "question",
                    "no_evidence",
                    "uncertain",
                    "reported_actor",
                    "unresolved_recap",
                }
                or has(n, r"giu|chi tinh|chi de|de lai")
            ):
                return self.remember(
                    M["Patch"](
                        event, prior.number, drop=target, preserved=(state[1 - target],)
                    ),
                    n,
                    "confirmed_drop",
                )
        if (
            result["mode"] == "RETRACT"
            and topic == "TRAVEL"
            and has(n, r"huy viec doi|khong doi nua")
            and has(n, r"giu (?:noi|cho|nguoi) cu")
            and 1 in state
        ):
            return self.remember(
                M["Patch"](event, prior.number, write=("UNCHANGED",)), n, "changed_back"
            )
        if (
            result["mode"] == "RETRACT"
            or editing
            or has(
                n,
                (
                    r"(?:(?:dung|khoan|khong|chua) (?:he |muon )?)?(?:xoa|go|bo|rut) (?:lai )?(?:y|phan|loi"
                    r"|chuyen|cau|noi dung|chi tiet|thong tin)|chi giu|khong muon bo|bo qua|giu ca hai"
                ),
            )
            and not has(n, r"rut (?:loi|lai) (?:dau tu|tr[e]n|tu|phan)|tien rut")
        ):
            return defer()
        if (
            current
            and has(
                n,
                r"chua to|chua doc ro|chua nhin ro|chua ket luan|khong nam ro|chua xac dinh|chua nho",
            )
            and not has(n, r"chi tiet khac|noi ho|chuyen ho")
            and pre.reason != "reported_actor"
        ):
            return self.ask("uncertain", event, n)
        if (
            current
            and S["recap"](raw, n)
            and not uncertain(raw, n, topic)
            and not resolve_claims(topic, n)
            and not has(
                n,
                (
                    r"ngan hang da bao co|cho dieu khien|huong dan vien|hen mai|dang xem|nhan duoc tin"
                    r"|luc sau da|chua the|xem huong dan|vua nhan|noi (?:toi|tui|minh) da"
                ),
            )
        ):
            if result["mode"] == "ANSWER" and not keys and pre.reason != "recall":
                return defer()
            if keys and event not in self.revisions and pre.reason == "multiple_events":
                return defer()
            if (
                keys
                or len(self.events) == 1
                or not has(
                    n,
                    (
                        r"truoc do|dau tien|cai truoc|cai kia|lan dau|luc dau|lan sau|thu hai|ben con lai"
                        r"|quay lai khoan truoc|lan truoc|dot truoc"
                    ),
                )
            ):
                return self.recall(event, bool(keys))
        if uncertain(raw, n, topic):
            if (
                current
                and result["mode"] in {"ANSWER", "OTHER"}
                and not has(
                    n,
                    r"chi la|trich|ke lai|anh ay|chi ay|khong nho (?:vi|toi chuyen|em chuyen)|ho noi|chuyen cua",
                )
            ):
                return self.ask("uncertain", event, n)
            return defer()
        if "gia sư" in raw:
            n = n.replace("gia su", "day kem")
        if protection(n, topic) or "?" in raw:
            return defer()
        if (
            pre.reason == "confirm_switch"
            and current
            and detected
            and current != detected
        ):
            return defer()
        if (
            current
            and detected != current
            and detected
            and result["topic"] != current
            and result["mode"] == "ANSWER"
        ):
            return defer()
        if (
            current
            and detected != current
            and detected
            and result["mode"] == "CLARIFY"
            and pre.reason
            in {
                "switch",
                "unknown_domain",
                "other_topic",
                "domain_change",
                "topic_change",
            }
        ):
            return defer()
        if (
            current
            and not keys
            and pre.core.active != self.core.active
            and result["mode"] == "ANSWER"
        ):
            return defer()
        if (
            current
            and pre.reason
            in {
                "hypothetical",
                "history",
                "example",
                "request_only",
                "contradictory_hint",
                "polarity",
                "other_payment",
                "future_claim",
                "reported_value",
                "exposure",
                "conflict_slot",
            }
            and not (
                has(n, r"thay vi|khong thu rieng")
                and topic == "INVEST"
                or "gia sư" in raw
                and topic == "RECOVERY"
            )
        ):
            return defer()
        if lex.outsider(text, n, topic):
            return self.other("other_owner", topic) if current else defer()
        claims = resolve_claims(topic, n)
        if not claims:
            return defer()
        if pre.reason in {
            "reported_actor",
            "reported",
            "speaker",
            "other_owner",
        } and not has(
            n,
            (
                r"toi|tui|minh|em|cua t|chinh t|^t |tien rut|nguoi nhan|tai khoan|ngan hang|bao co"
                r"|so phu|sao ke|ben nhan|le tan|co so|ngan hang|ben kia|dong y|phu nhan|xac nhan"
                r"|ho nhan|hop dong|da chuyen|tra loi|tra thay|tin nhan|hoi lai|da nhan|chua nhan"
                r"|nhan duoc|phi|tien cong|nguoi thu|cho nhan|thay doi|da doi|cho thu|noi thu|thu coc"
                r"|giu coc|tai khoan thu|thu khoan coc|nop coc|dia chi nhan|tien van|dai ly|thay tien"
                r"|khoan t|ben no|trong may"
            ),
        ):
            return defer()
        if (
            current
            and B["guard_claim"](n, topic)
            and result["mode"] != "ANSWER"
            and not has(n, r"bi (?:toi|tui|em|minh) tu choi")
            and not has(n, r"chua duoc (?:tui|toi|em|minh)|sau do (?:toi|tui|em|minh)")
        ):
            return defer()
        if topic in M["FOCUS"] and (
            B["W"]["assertion_barrier"](n)
            or has(
                n,
                (
                    r"anh ay|chi ay|nguoi khac (?:da|noi)|dong nghiep ke|ban toi ke|tu nhan|noi rang toi da"
                    r"|mau tin|may cua ho|cua ong ay|gui ho|gium ban|tien anh|vua nhan luong|ke chuyen|gia vo"
                ),
            )
        ):
            return defer()
        old_codes = {
            schema[topic][c]: c
            for c in result["facts"]
            if c in schema[topic] and result["topic"] == topic
        }
        if (
            result["mode"] == "ANSWER"
            and pre.core.active == key
            and pre.core.topic == topic
        ):
            if keys and pre.core.active != key:
                return defer()
            if (
                topic == "TRAVEL"
                and len(claims) == 1
                and 1 in claims
                and 0 not in state
                and 0 in old_codes
                and has(n, r"khong thay doi|chua thay doi|thay (?:cho|noi|nguoi) thu")
            ):
                old_codes.pop(0)
                return self.remember(
                    M["Patch"](event, prior.number, write=(claims[1],)),
                    n,
                    "destination_only",
                )
            if (
                topic == "EDU"
                and 1 in claims
                and 0 not in claims
                and 0 not in state
                and old_codes.get(0) == "PROXY"
                and "hồ sơ" in raw
            ):
                return self.remember(
                    M["Patch"](event, prior.number, write=(claims[1],)),
                    n,
                    "document_only",
                )
            if claims.items() <= old_codes.items() or pre.trace["used"]:
                return defer()
            # Don't replace an existing supported interpretation without stronger evidence.
            for i, value in list(claims.items()):
                if (
                    i in old_codes
                    and old_codes[i] != value
                    and state.get(i) != old_codes[i]
                ):
                    if (
                        value == "MISMATCH"
                        and has(
                            n,
                            r"khong (?:an |trung |dung )?khop|lech|khong trung|khong dung|chang giong",
                        )
                        or value == "RELATIVE"
                        and has(n, r"anh|cau|chi|nguoi nha|me|bo|ba|ong|vo|chong")
                        or value == "PROXY"
                        and has(n, r"thay cho|gium|ho cho")
                    ):
                        continue
                    if (
                        topic == "RECOVERY"
                        and value == "FEE_UNPAID"
                        and has(n, r"chua duoc .* (?:tra|nop|gui|dua)")
                    ):
                        continue
                    if (
                        topic == "RECOVERY"
                        and value == "ACCESS_DENIED"
                        and has(n, r"chua duoc .* (?:cap|cho)")
                    ):
                        continue
                    claims.pop(i)
            if not claims:
                return defer()
            for i, value in old_codes.items():
                if (
                    i not in state
                    and i not in prior.withdrawn
                    and i not in claims
                    and (i in S["field"](topic, n) or not current)
                ):
                    claims[i] = value
        if (
            current
            and topic in M["FOCUS"]
            and len(claims) == 2
            and has(n, r"khong phai|chua tung|chua thuc hien|tuy nhien")
            and result["mode"] == "CLARIFY"
        ):
            return defer()
        if self.gaps.get(event) not in (None, -1, *claims):
            return defer()
        changed = (
            (
                not split
                and len(claims) == 1
                and 1 in claims
                and topic in {"JOB", "INVEST"}
            )
            or has(n, S["REVISION"])
            or M["time_change"](n)
            or has(n, B["D"]["EDIT"])
        )
        if prior.withdrawn.intersection(claims) and not (
            has(n, r"toi|tui|em|minh|e|t")
            and has(n, r"da|vua|chua|xac nhan|thuc su|thuc te|kiem tra")
        ):
            return defer()
        for i, v in claims.items():
            if (
                i in state
                and v != state[i]
                and not (
                    changed
                    or (state[i], v) in M["progress"]
                    or self.events[event]["past"]
                )
            ):
                return defer()
        if result["mode"] == "OTHER" and not current and not detected:
            return defer()
        if (
            not current
            and result["mode"] == "ANSWER"
            and topic != result["topic"]
            and (topic not in M["FOCUS"] or result["topic"] in M["FOCUS"])
        ):
            return defer()
        if (
            current
            and result["mode"] == "CLARIFY"
            and has(
                n,
                (
                    r"bao (?:toi|em|tui|minh) da|nen lam|duoc khong|co nen|chi nhac|xoa|bo phan|khoan da"
                    r"|chua noi|chua xac nhan|khoan khac|doi thu|muon (?:dong|nop|chuyen)|chua ro"
                ),
            )
            and not has(
                n,
                r"dung (?:nguoi|cho|noi|nhu|tai khoan|khoan|don)|dung ten|dung la|ung dung|dung may",
            )
        ):
            return defer()
        rank, _ = self.rank(n, topic)
        supported = self.index.grounded(
            rank, topic, set(claims.values()), current=True, authorized=True
        )
        out = self.remember(
            M["Patch"](event, prior.number, write=tuple(claims.values())),
            n,
            "local_predicate",
            bool(M["ctx"]["PAST"].search(n) and not M["time_change"](n)),
        )
        if out["mode"] == "ANSWER":
            self.trace.update(grounded=list(supported), used=[])
        return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "route",
        nargs="?",
        default="hybrid",
        choices=["rules", "sparse", "dense", "hybrid"],
    )
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--local-control", action="store_true")
    args = parser.parse_args()
    selected = INDEX
    if args.local_control:
        selected = B["extend"](
            runpy.run_path(str(B["PREV"] / "provider_demo.py"))["select"]("local")
        )
    sys.addaudithook(M["boundary"])
    agent = Agent(args.route, index=selected)
    for line in sys.stdin.buffer:
        item = json.loads(line)
        if item is None:
            agent = Agent(args.route, index=selected)
        elif isinstance(item, str):
            out = agent.step(item)
            print(
                json.dumps(
                    [out, agent.trace] if args.trace else out, ensure_ascii=True
                ),
                flush=True,
            )
        else:
            raise ValueError("user text only")
