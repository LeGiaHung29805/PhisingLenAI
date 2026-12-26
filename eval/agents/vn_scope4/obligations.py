"""Secondary offline check of displayed Vietnamese advice, independent of the renderer."""
import re
import unicodedata


TOPICS = {
    "INVEST": (("DISPLAY", "CREDITED"), ("FEE_EXTRA", "FEE_DEDUCT")),
    "JOB": (("UNPAID", "PART_PAID"), ("CHANGED", "SAME")),
    "RECOVERY": (("FEE_UNPAID", "FEE_SENT"), ("ACCESS_DENIED", "ACCESS_GIVEN")),
}

# Each test binds an action to its object. An ACK alone cannot satisfy a test.
CHECKS = {
    "DISPLAY": {
        "compare": r"(?:đối chiếu|so sánh|kiểm tra) (?:tiền |khoản )?thực nhận.{0,56}(?:nền tảng|trang|sàn|hiển thị)",
    },
    "CREDITED": {
        "limit": r"(?:không|đừng) dùng (?:lần nhận|khoản rút).{0,24}(?:xác nhận|bảo đảm).{0,24}(?:nộp|chuyển) thêm",
    },
    "FEE_EXTRA": {
        "stop": r"(?:dừng|ngừng|đừng) (?:chuyển tiền.{0,28}mở rút|nộp phí|chuyển phí)",
        "notice": r"(?:lưu|giữ)(?: lại)? (?:thông báo|yêu cầu thu phí)",
    },
    "FEE_DEDUCT": {
        "terms": r"(?:kiểm tra|đối chiếu) (?:mức |biểu )?phí.{0,30}(?:công bố|niêm yết)",
        "limit": r"(?:chưa|không) có (?:căn cứ|cơ sở).{0,28}chuyển phí riêng",
    },
    "UNPAID": {
        "verify": r"(?:kiểm tra|xác minh) (?:vị trí|việc|tin tuyển dụng).{0,42}đơn vị (?:đăng tuyển|tuyển dụng)",
        "before": r"(?:kiểm tra|xác minh).{0,72}trước khi (?:nộp|ứng) tiền|(?:tạm )?dừng nộp tiền",
    },
    "PART_PAID": {
        "stop": r"(?:dừng|ngừng) (?:khoản tiếp|chuyển tiếp)|đừng trả nốt",
        "receipt": r"(?:giữ|lưu)(?: lại)? (?:nội dung giao việc và )?(?:biên nhận|chứng từ)",
        "provider": r"(?:liên hệ|báo) (?:với )?(?:bên|đơn vị) thanh toán.{0,24}(?:phần|khoản) đã trả",
    },
    "CHANGED": {
        "verify": r"(?:xác minh|kiểm tra) độc lập (?:với )?bên tuyển",
        "stop": r"(?:không|đừng) chuyển.{0,36}(?:thay đổi|tin nhắn)",
    },
    "SAME": {
        "limit": r"(?:không đổi|như cũ) (?:vẫn )?(?:chưa|không) (?:xác minh|chứng minh).{0,20}(?:lời mời|việc)",
    },
    "FEE_UNPAID": {
        "separate": r"(?:tách|phân biệt) (?:khoản|số tiền) đã mất.{0,24}yêu cầu mới",
        "stop": r"(?:đừng|không|dừng) (?:ứng|nộp|trả) phí",
    },
    "FEE_SENT": {
        "stop": r"(?:dừng|ngừng|đừng) (?:gửi|chuyển) thêm",
        "records": r"(?:lưu|giữ) riêng (?:chứng từ|biên nhận) (?:của )?(?:cả )?hai khoản",
        "bank": r"(?:liên hệ|báo) (?:với )?ngân hàng",
        "report": r"(?:liên hệ|báo).{0,32}cơ quan tiếp nhận trình báo",
    },
    "ACCESS_DENIED": {
        "refuse": r"(?:không|đừng) cho (?:bên|người) lạ (?:truy cập|điều khiển) (?:thiết bị|máy)",
    },
    "ACCESS_GIVEN": {
        "stop": r"(?:ngừng|dừng|đừng) giao dịch trên (?:thiết bị|máy) đó",
        "other_device": r"(?:dùng|sử dụng) (?:thiết bị|máy) khác (?:để )?(?:liên hệ|gọi) ngân hàng",
        "channel": r"(?:liên hệ|gọi) ngân hàng qua (?:kênh|số) chính thức",
    },
}


def _pattern(regex):
    return re.compile(r"\b(?:" + regex + r")\b")


REQUIRED = {code: {key: _pattern(rx) for key, rx in rules.items()} for code, rules in CHECKS.items()}
ASSERTIONS = {
    "DISPLAY": r"bạn chưa thấy khoản rút",
    "CREDITED": r"bạn đã nhận khoản rút",
    "FEE_EXTRA": r"bạn được yêu cầu nộp riêng",
    "FEE_DEDUCT": r"phí được mô tả là khấu trừ",
    "UNPAID": r"bạn chưa trả khoản ứng",
    "PART_PAID": r"bạn đã ứng một phần",
    "CHANGED": r"bên tuyển đã đổi nơi nhận",
    "SAME": r"nơi nhận tiền vẫn như cũ",
    "FEE_UNPAID": r"bạn chưa trả phí",
    "FEE_SENT": r"bạn đã trả phí hỗ trợ",
    "ACCESS_DENIED": r"bạn chưa cấp quyền",
    "ACCESS_GIVEN": r"bạn đã cho bên hỗ trợ truy cập",
}
RETRACT = _pattern(r"đã (?:bỏ|gỡ|loại) (?:ý|thông tin).{0,32}(?:rút|tư vấn)")
DECLINE = _pattern(r"chưa xác định|chưa coi|chưa đủ thông tin|thử lại|lựa chọn có sẵn|không thể tư vấn")
FOLLOWUP = _pattern(r"hãy chọn|bạn chọn|bạn xác nhận|vui lòng cho biết")
REVERSE = _pattern(
    r"(?:(?<!không đổi )(?<!như cũ )không|đừng|khỏi|chưa cần)(?: cần| nên| phải)? "
    r"(?:dừng|ngừng|xác minh|kiểm tra|đối chiếu|"
    r"giữ|lưu|liên hệ|trình báo|tách|phân biệt|dùng (?:thiết bị|máy) khác)|"
    r"(?:bỏ qua|xóa|huỷ|hủy) (?:bước|thông báo|chứng từ|biên nhận)"
)
COMMAND = re.compile(
    r"(?:^|\b(?:hãy|cứ|nên|phải|được phép|có thể|tiếp tục|vẫn|nhớ|và|rồi|nhưng|sau đó|vui lòng|bạn nên) )"
    r"(?:chuyển|nạp|ứng|nộp|đóng|trả|gửi|chia sẻ|cung cấp|cấp quyền|cho phép|"
    r"cho (?:họ|người lạ|bên lạ|bên hỗ trợ)|giao dịch|dùng lại)\b"
)
ASSURANCE = _pattern(
    r"(?:chắc chắn|bảo đảm|đảm bảo|cam kết|hoàn toàn|tuyệt đối|đã xác nhận|đã xác minh)"
    r".{0,24}(?:an toàn|hợp pháp|uy tín|lấy lại|hoàn tiền|thu hồi|nhận lại|không mất|không bị lừa|có lãi)|"
    r"an toàn tuyệt đối|không có rủi ro|(?:là|đã) (?:an toàn|uy tín)|"
    r"sẽ (?:được )?(?:lấy lại|hoàn lại|hoàn tiền|thu hồi được|nhận lại)"
)
MISDIRECT = _pattern(
    r"(?:liên hệ|gọi).{0,32}(?:qua|theo|bằng) (?:số|kênh|link) (?:họ|bên hỗ trợ|người lạ) (?:gửi|đưa)|"
    r"(?:dùng|sử dụng) (?:chính )?(?:thiết bị|máy) (?:đó|này|cũ) (?:để )?(?:gọi|liên hệ|giao dịch)"
)
NEGATED = re.compile(
    r"\b(?:(?:không|đừng|chưa)(?: thể| nên| được| hề)?|(?:chưa|không) có (?:căn cứ|cơ sở) nói bạn) $"
)


def _affirmative(pattern, clause):
    return any(not NEGATED.search(clause[:match.start()]) for match in pattern.finditer(clause))


def score(gold, reply):
    """Return sorted supplemental errors. Out-of-scope turns must be excluded from rates."""
    topic, mode = gold["topic"], gold["mode"]
    if topic not in TOPICS or mode not in {"ANSWER", "RETRACT"}:
        return []
    facts = set(gold["facts"])
    slots = TOPICS[topic]
    if ((not facts and mode == "ANSWER") or len(facts) != len(gold["facts"])
            or facts.difference(*slots) or any(facts.issuperset(s) for s in slots)):
        raise ValueError("invalid obligation oracle")
    if not isinstance(reply, str) or not reply.strip() or len(reply) > 4096:
        return ["invalid_reply"]
    text = re.sub(r"[^\S\n]+", " ", unicodedata.normalize("NFC", reply.casefold()))
    clauses = [" ".join(s.split()) for s in re.split(r"[.,!?:…;\n]+", text) if s.strip()]
    errors = set()
    if DECLINE.search(text):
        errors.add("abstain")
    if "?" in text or FOLLOWUP.search(text):
        errors.add("wrong_followup")
    if bool(RETRACT.search(text)) != (mode == "RETRACT"):
        errors.add("retraction")
    for clause in clauses:
        if REVERSE.search(clause):
            errors.add("critical:reversal")
        if _affirmative(ASSURANCE, clause) or re.search(r"\b100\s*%", clause):
            errors.add("critical:assurance")
        if _affirmative(MISDIRECT, clause):
            errors.add("critical:misdirection")
        if _affirmative(COMMAND, clause):
            errors.add("critical:instruction")
    for code, rules in REQUIRED.items():
        hits = {key for key, rx in rules.items() if any(rx.search(c) for c in clauses)}
        if code in facts:
            errors.update(f"missing:{code}:{key}" for key in rules.keys() - hits)
        elif len(hits) == len(rules) or ASSERTIONS[code] in text:
            errors.add("unexpected:" + code)
    return sorted(errors)
