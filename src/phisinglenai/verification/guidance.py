"""Precaution for the current action. Never change P1, the route or shadow score."""
from collections import defaultdict

from phisinglenai.assessment.policy import gate

LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")


def guidance(p1, facts, answers, heads):
    baseline = LEVELS.index(gate(float(p1))[0])
    alerts = []

    def add(rank, reason, action):
        alerts.append((rank, reason, action))

    # Only the effective version of a confirmed answer can affect this view.
    yes = {code for code, fact in facts.items() if fact.answer == "YES" and fact.separate}
    # Explicit structured statements inform precaution even on zero-weight
    # releases. The separate-event flag only controls shadow scoring there.
    yes.update(a["context_code"] for a in answers if a["answer"] == "YES")
    choices = {a["option_code"] for a in answers}
    if "CTX_R03" in yes:
        add(2, "Bạn được yêu cầu chia sẻ mã xác thực hoặc mật khẩu. Người có mã có thể đăng nhập hoặc xác nhận giao dịch thay bạn.",
            "Không đọc hay gửi mã cho ai. Nếu đã chia sẻ, hãy khóa tài khoản qua ứng dụng chính thức.")
    if "CTX_R06" in yes:
        add(2, "Bạn được yêu cầu cài ứng dụng qua đường dẫn riêng. Ứng dụng giả có thể đọc tin nhắn hoặc điều khiển máy.",
            "Không cài tệp được gửi. Tự tìm ứng dụng của nhà phát hành trong kho chính thức.")
    combined = "CTX_R01" in yes and bool(yes & {"CTX_R02", "CTX_R07"})
    if "CTX_R01" in yes and "CTX_R02" in yes and "CTX_R01_THREAT" not in choices:
        add(2, "Bạn cho biết một người lạ đang giục bạn làm ngay. Họ có thể lợi dụng lúc bạn vội để khiến bạn mở liên kết hoặc gửi thông tin trước khi kịp kiểm tra.",
            "Dừng trao đổi và đừng mở liên kết. Nếu họ tự xưng là nhân viên, hãy gọi số trên trang chính thức của tổ chức để hỏi lại.")
    elif "CTX_R01" in yes:
        threat = "CTX_R01_THREAT" in choices
        add(2 if threat else 1,
            "Bạn cho biết người gửi đe dọa nếu bạn không làm ngay. Khi bị ép phải quyết định vội, bạn dễ bỏ qua bước kiểm tra người gửi." if threat else "Người gửi giục bạn làm ngay. Điều này có thể khiến bạn bỏ qua bước kiểm tra danh tính.",
            "Tạm dừng trao đổi. Tự tìm số liên hệ chính thức để kiểm tra yêu cầu và thời hạn.")
    if "CTX_R02" in yes and ("CTX_R01" not in yes or "CTX_R01_THREAT" in choices):
        add(1, "Người lạ chủ động liên hệ với bạn.",
            "Xác minh danh tính người gửi qua một kênh độc lập trước khi làm theo.")
    if "CTX_R07" in yes:
        add(1, "Người gửi hứa thêm quyền lợi nếu bạn làm theo.",
            "Kiểm tra ưu đãi trên trang chính thức. Đừng chuyển phí để nhận thưởng.")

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
                    "Ngừng chuyển thêm tiền. Liên hệ ngân hàng ngay để yêu cầu tra soát và lưu biên nhận.")
            elif "CHANGED" in codes:
                add(2, "Bên nhận tiền cọc đã thay đổi.",
                    "Dừng chuyển tiền và gọi phòng nhân sự qua số công khai của công ty.")
        if topic == "INVEST" and "FEE_EXTRA" in codes:
            add(2, "Bạn được yêu cầu nộp phí riêng để rút tiền.",
                "Không nộp thêm phí. Kiểm tra khoản tiền thực nhận trong ứng dụng ngân hàng.")
        if topic == "RECOVERY":
            if "ACCESS_GIVEN" in codes:
                add(3, "Bạn đã cho người khác điều khiển thiết bị.",
                    "Ngắt kết nối mạng của thiết bị. Dùng thiết bị khác để khóa tài khoản và gọi ngân hàng.")
            if "FEE_SENT" in codes:
                add(3, "Bạn đã gửi tiền cho bên hứa thu hồi tiền.",
                    "Dừng chuyển thêm phí. Gọi ngay ngân hàng qua số chính thức và lưu chứng từ.")
    if not alerts:
        return None
    alerts = sorted(dict.fromkeys(alerts), key=lambda a: -a[0])
    rank = max(baseline, alerts[0][0], 2 if combined else 0)
    return dict(level=LEVELS[rank], raised=rank > baseline,
                reasons=[a[1] for a in alerts], actions=[a[2] for a in alerts])
