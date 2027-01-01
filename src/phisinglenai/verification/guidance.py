"""Precaution for the current action. Never change P1, the route or shadow score."""
from collections import defaultdict

from phisinglenai.assessment.policy import gate

from .safety import GUIDES

LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")


def guidance(p1, facts, answers, heads):
    baseline = LEVELS.index(gate(float(p1))[0])
    alerts = []

    def add(rank, reason, key):
        alerts.append((rank, reason, GUIDES[key]))

    # Only the effective version of a confirmed answer can affect this view.
    yes = {code for code, fact in facts.items() if fact.answer == "YES" and fact.separate}
    # Explicit structured statements inform precaution even on zero-weight
    # releases. The separate-event flag only controls shadow scoring there.
    yes.update(a["context_code"] for a in answers if a["answer"] == "YES")
    choices = {a["option_code"] for a in answers}
    if "CTX_R03" in yes:
        add(2, "Bạn được yêu cầu chia sẻ mã xác thực hoặc mật khẩu. Người có mã có thể đăng nhập hoặc xác nhận giao dịch thay bạn.",
            "otp" if "CTX_R03_READ" in choices else "send" if "CTX_R03_SEND" in choices else "secret")
    if "CTX_R06" in yes:
        add(2, "Bạn được yêu cầu cài ứng dụng qua đường dẫn riêng. Ứng dụng giả có thể đọc tin nhắn hoặc điều khiển máy.",
            "install")
    combined = "CTX_R01" in yes and bool(yes & {"CTX_R02", "CTX_R07"})
    if "CTX_R01" in yes and "CTX_R02" in yes and "CTX_R01_THREAT" not in choices:
        add(2, "Bạn cho biết một người lạ đang giục bạn làm ngay. Họ có thể lợi dụng lúc bạn vội để khiến bạn mở liên kết hoặc gửi thông tin trước khi kịp kiểm tra.",
            "urgent")
    elif "CTX_R01" in yes:
        threat = "CTX_R01_THREAT" in choices
        add(2 if threat else 1,
            "Bạn cho biết người gửi đe dọa nếu bạn không làm ngay. Khi bị ép phải quyết định vội, bạn dễ bỏ qua bước kiểm tra người gửi." if threat else "Người gửi giục bạn làm ngay. Điều này có thể khiến bạn bỏ qua bước kiểm tra danh tính.",
            "threat" if threat else "rush")
    if "CTX_R02" in yes and ("CTX_R01" not in yes or "CTX_R01_THREAT" in choices):
        add(1, "Người lạ chủ động liên hệ với bạn.",
            "stranger")
    if "CTX_R07" in yes:
        cash = "CTX_R07_CASH" in choices
        add(1, "Bạn được hứa trả thêm tiền. Lời hứa này có thể khiến bạn ứng tiền trước khi kiểm tra." if cash
            else "Người gửi hứa thêm quyền lợi. Hãy kiểm tra điều kiện nhận để tránh bị thu phí trước.",
            "cash" if cash else "gift")

    # Independent objects never corroborate one another. READ validates live heads.
    groups = defaultdict(set)
    for row in heads:
        groups[row["topic"], row["object_key"]].add(row["code"])
    for (topic, _), codes in groups.items():
        if topic == "JOB":
            if "PART_PAID" in codes:
                changed = "CHANGED" in codes
                add(3 if changed else 2, "Bạn đã nộp cọc và bên nhận đã thay đổi." if changed
                    else "Bạn đã nộp một phần tiền cọc tuyển dụng.",
                    "paid")
            elif "CHANGED" in codes:
                add(2, "Bên nhận tiền cọc đã thay đổi.",
                    "job")
        if topic == "INVEST" and "FEE_EXTRA" in codes:
            add(2, "Bạn được yêu cầu nộp phí riêng để rút tiền.",
                "invest")
        if topic == "RECOVERY":
            if "ACCESS_GIVEN" in codes:
                add(3, "Bạn đã cho người khác điều khiển thiết bị.",
                    "remote")
            if "FEE_SENT" in codes:
                add(3, "Bạn đã gửi tiền cho bên hứa thu hồi tiền.",
                    "fee_sent")
    if not alerts:
        return None
    # Contain actual harm first, including when more than one incident is live.
    priority = [GUIDES[k] for k in ("remote", "fee_sent", "paid", "invest", "job", "send", "otp", "install", "cash", "gift")]

    def order(alert):
        rank, _, guide = alert
        return -rank, priority.index(guide) if guide in priority else len(priority)

    alerts = sorted(dict.fromkeys(alerts), key=order)
    rank = max(baseline, alerts[0][0], 2 if combined else 0)
    return dict(level=LEVELS[rank], raised=rank > baseline,
                reasons=[a[1] for a in alerts], actions=[a[2].now for a in alerts],
                safety=alerts[0][2]._asdict())
