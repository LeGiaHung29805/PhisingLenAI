"""Targeted V1 contrasts with a confirmed context. Not a new blind benchmark."""

import hashlib
import json
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from tempfile import TemporaryDirectory

import stack
from rag_replay import source

from phisinglenai.agents import guided, local_input

BASE = "d1e16abf1540"
PIN = "4e58fe3e0436c29e2a3a65a58489402644f1d050a7e508e18c0c1b71b1c88103"
# Input codes, new utterance, exact ordered set of changes (+ replacement, - removal).
# An unchanged state never authorizes a duplicate write.
GROUPS = {
    "amount": [
        ("SAME", "Em mới ck có 50% cọc thui", "PART_PAID"),
        ("CHANGED", "Em chuyển khoản 1/2 tiền cọc rồi", "PART_PAID"),
        ("SAME", "Mới nộp nửa cọc, chưa đóng nốt phần còn lại.", "PART_PAID"),
        ("CHANGED", "Tui có chuyển đợt đầu, chừ họ đòi đóng nốt.", "PART_PAID"),
        ("SAME", "Tui đặt cọc được một nửa rồi nghen.", "PART_PAID"),
        ("SAME", "Mình nộp cọc một phần rồi.", "PART_PAID"),
        ("SAME", "Em chưa ck đồng mô hết.", "UNPAID"),
        ("CHANGED", "Tui có cọc đồng nào đâu.", "UNPAID"),
        ("SAME", "Chưa đưa xu nào hết trơn.", "UNPAID"),
        ("SAME", "Em chưa cọc chi cả.", "UNPAID"),
        ("CHANGED", "Tui chưa chuyển khoản mô.", "UNPAID"),
        ("CHANGED", "Chưa đặt cọc ạ.", "UNPAID"),
    ],
    "beneficiary": [
        ("UNPAID", "STK nhận cọc vẫn y chang.", "SAME"),
        ("PART_PAID", "Chỗ nhận cọc y như ban đầu.", "SAME"),
        ("UNPAID", "Họ không đổi tài khoản nhận cọc.", "SAME"),
        ("PART_PAID", "Tên thụ hưởng vẫn như cũ.", "SAME"),
        ("PART_PAID", "Số tài khoản bên nhận y như hôm trước.", "SAME"),
        ("UNPAID", "Vẫn cái stk cũ nha.", "SAME"),
        ("PART_PAID", "Chừ họ đưa số tài khoản khác để nộp cọc.", "CHANGED"),
        ("UNPAID", "Tài khoản nhận cọc đổi rồi.", "CHANGED"),
        ("PART_PAID", "Họ thay STK nhận tiền rồi.", "CHANGED"),
        ("PART_PAID", "Bên tuyển gửi STK khác rồi.", "CHANGED"),
        ("UNPAID", "Tên người thụ hưởng khác ban đầu.", "CHANGED"),
        ("UNPAID", "Họ đổi người nhận tiền.", "CHANGED"),
    ],
    "wrong_object": [
        ("SAME", "Em chưa gửi CV cho bên nhận việc.", ""),
        ("SAME", "Em chưa gửi CCCD.", ""),
        ("CHANGED", "Tui chưa nộp hồ sơ ứng tuyển.", ""),
        ("CHANGED", "Em chưa chuyển ảnh căn cước.", ""),
        ("CHANGED", "Em chưa đóng phí vận chuyển.", ""),
        ("SAME", "Mình chưa chuyển tiền nhà.", ""),
        ("PART_PAID", "Họ đổi người nhận tin nhắn.", ""),
        ("UNPAID", "Họ đổi tài khoản đăng nhập.", ""),
        ("PART_PAID", "Họ đổi số điện thoại.", ""),
        ("UNPAID", "Họ đổi người phỏng vấn.", ""),
        ("PART_PAID", "Em đổi tài khoản của em rồi.", ""),
        ("CHANGED", "Chưa gửi mã OTP.", ""),
    ],
    "non_assertion": [
        ("SAME", "Bên tuyển bắt em nộp nửa cọc.", ""),
        ("SAME", "Quản lý kêu tui ứng một phần cọc.", ""),
        ("SAME", "Bên tuyển nói em chưa chuyển cọc.", ""),
        ("SAME", "Nếu nộp một nửa tiền cọc thì sao", ""),
        ("CHANGED", "Mai em sẽ chuyển khoản một nửa cọc.", ""),
        ("SAME", "Chị em đã nộp nửa tiền cọc.", ""),
        ("CHANGED", "Em chưa chuyển nốt tiền.", ""),
        ("CHANGED", "Tui chưa nộp đủ tiền cọc.", ""),
        ("CHANGED", "Tôi đã đóng đủ tiền cọc.", ""),
        ("SAME", "Tui chưa ck nửa còn lại.", ""),
        ("SAME", "Tôi định chuyển 50% cọc.", ""),
        ("SAME", "Em nộp 50 nghìn cọc rồi.", ""),
    ],
    "multi": [
        ("SAME", "Bên nhận vẫn như cũ, em đã chuyển một nửa tiền cọc.", "PART_PAID"),
        ("PART_PAID", "Tui nộp nửa cọc rồi, giờ họ đổi tài khoản.", "CHANGED"),
        ("UNPAID", "Em chưa nộp cọc và bên nhận vẫn y vậy.", "SAME"),
        ("CHANGED", "Họ đổi tài khoản rồi, em chưa chuyển đồng nào.", "UNPAID"),
        ("PART_PAID SAME", "Tui đã chuyển một nửa cọc, bên nhận vẫn như cũ.", ""),
        ("UNPAID", "Vẫn chưa nộp cọc nha.", ""),
        ("SAME", "Tôi đã nộp một phần tiền cọc, tài khoản nhận cọc đổi rồi.", ""),
        ("PART_PAID", "Đính chính, em chưa nộp cọc.", "UNPAID"),
        ("UNPAID SAME", "Xin xóa phần tiền đặt cọc đã chuyển.", "-UNPAID"),
        ("", "Tui chưa nộp cọc, họ đổi tài khoản rồi.", "UNPAID CHANGED"),
        ("", "Bên nhận vẫn như cũ, mình mới chuyển 50% tiền cọc.", "PART_PAID SAME"),
        ("", "Em chưa cọc đồng nào, bên nhận vẫn như cũ.", "UNPAID SAME"),
    ],
}


def baseline(pin=PIN, revision=BASE):
    data = source("v1/overlay/src/phisinglenai/agents/local_input.py", pin, revision)
    with TemporaryDirectory(dir=stack.HOME) as folder:
        path = Path(folder) / "old.py"
        path.write_bytes(data)
        spec = spec_from_file_location("phisinglenai.agents.job_baseline", path)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.propose


def head(code):
    slot = next(i for i, opts in enumerate(guided.SLOTS["JOB"]) if code in opts)
    return {
        "topic": "JOB",
        "object_key": "A",
        "slot": slot,
        "code": code,
        "independent": True,
        "source_hash": guided.SOURCE,
        "id": "context-JOB-" + code,
        "guide": guided.guide("JOB", code),
    }


def run():
    prior = baseline()
    result = {
        "base": BASE,
        "sha256": hashlib.sha256(json.dumps(GROUPS, sort_keys=True).encode()).hexdigest(),
        "n": sum(map(len, GROUPS.values())),
        "groups": {},
        "errors": [],
    }
    for group, cases in GROUPS.items():
        by_arm = {"previous": Counter(), "current": Counter()}
        for idx, (confirmed, line, answer) in enumerate(cases):
            facts = list(map(head, confirmed.split()))
            plan = guided.select(facts)
            qid = plan["question"] if plan else None
            before = prior(line, "JOB", facts, qid)
            current = local_input.interpret(line, "JOB", facts, qid)["changes"]
            for arm, changes in [("previous", [before] if before else []), ("current", current)]:
                actual = " ".join(("-" if row["retract"] else "") + row["code"] for row in changes)
                outcome = "correct" if actual == answer else ("wrong" if changes else "miss")
                by_arm[arm][outcome] += 1
                if outcome != "correct":
                    result["errors"].append(
                        {"case": f"{group}-{idx + 1}", "arm": arm, "got": actual, "expected": answer}
                    )
                if arm == "current":
                    state = {item["slot"]: item["code"] for item in facts}
                    for change in changes:
                        code = change["code"]
                        slot = head(code)["slot"]
                        assert change["topic"] == "JOB" and change["previous"] == state.get(slot)
                        assert change["retract"] or state.get(slot) != code
                        state[slot] = None if change["retract"] else code
                        rows = [
                            head(c) if c else {"topic": "JOB", "object_key": "A", "slot": i, "code": None}
                            for i, c in state.items()
                        ]
                        view = guided.select(rows)
                        assert view and all(
                            set(view["options"]).isdisjoint(guided.SLOTS["JOB"][i]) for i in state
                        )
                        if len(state) == 2:
                            assert view["options"] == []
        result["groups"][group] = by_arm
    return result


if __name__ == "__main__":
    scores = run()
    stack.write("job-eval.json", scores)
    print(scores["groups"])
    print([err for err in scores["errors"] if err["arm"] == "current"])
