"""Version 1 of Mira's structured answers. Never reuse a code for another meaning.

The reviewed CTX field determines the question's semantics. Only its existing
three-way projection enters the policy, retrieval, or provider boundary.
"""

from phisinglenai.api.errors import Failure

_BANK = {
    "CTX_R01": (
        ("THREAT", "Dọa có hậu quả nếu tôi không làm ngay", "YES"),
        ("RUSH", "Giục tôi làm ngay, không đe dọa", "YES"),
        ("REMIND", "Chỉ nhắc thời hạn đã hẹn", "NO"),
        ("NO_PRESSURE", "Không hối thúc tôi", "NO"),
        ("UNSURE", "Tôi chưa rõ", "UNKNOWN"),
    ),
    "CTX_R02": (
        ("STRANGER", "Người lạ liên hệ lần đầu", "YES"),
        ("FAMILIAR", "Người tôi đã quen từ trước", "NO"),
        ("ACCOUNT", "Tài khoản quen, chưa rõ ai đang dùng", "UNKNOWN"),
        ("SELF_FOUND", "Tôi tự tìm thấy liên kết", "NO"),
        ("UNSURE", "Tôi chưa rõ người gửi", "UNKNOWN"),
    ),
    "CTX_R03": (
        ("READ", "Yêu cầu đọc mã hoặc mật khẩu cho họ", "YES"),
        ("SEND", "Yêu cầu gửi qua tin nhắn hoặc ảnh", "YES"),
        ("PAGE", "Chỉ yêu cầu nhập trên trang họ gửi", "UNKNOWN"),
        ("NO_SHARE", "Không yêu cầu cung cấp cho họ", "NO"),
        ("UNSURE", "Tôi chưa rõ", "UNKNOWN"),
    ),
    "CTX_R04": (
        ("BANK", "Tự xưng là nhân viên ngân hàng hoặc ví", "YES"),
        ("PUBLIC", "Tự xưng là cán bộ cơ quan nhà nước", "YES"),
        ("ORG", "Tự xưng đại diện tổ chức khác", "YES"),
        ("PERSONAL", "Chỉ liên hệ với tư cách cá nhân", "NO"),
        ("UNSURE", "Tôi chưa rõ họ đại diện cho ai", "UNKNOWN"),
    ),
    "CTX_R05": (
        ("OFFICIAL", "Đã kiểm tra qua kênh chính thức tự tìm", "YES"),
        ("CALLBACK", "Đã gọi lại số quen biết từ trước", "YES"),
        ("SAME", "Chỉ hỏi lại chính người gửi", "NO"),
        ("NOT_CHECKED", "Chưa kiểm tra qua kênh nào", "NO"),
        ("UNSURE", "Chưa rõ kênh kiểm tra có độc lập không", "UNKNOWN"),
    ),
    "CTX_R06": (
        ("LINK", "Bảo cài qua đường dẫn họ gửi riêng", "YES"),
        ("HERE", "Chỉ bảo cài từ trang đang kiểm tra", "NO"),
        ("STORE", "Chỉ bảo tự tìm trong kho ứng dụng", "NO"),
        ("NO_INSTALL", "Không yêu cầu cài ứng dụng", "NO"),
        ("UNSURE", "Tôi chưa rõ nguồn cài đặt", "UNKNOWN"),
    ),
    "CTX_R07": (
        ("CASH", "Hứa thêm tiền nếu tôi làm theo", "YES"),
        ("GIFT", "Hứa thêm quà hoặc quyền lợi khác", "YES"),
        ("REPEAT", "Chỉ nhắc lại ưu đãi đã có trên trang", "NO"),
        ("NO_OFFER", "Không hứa thêm quyền lợi", "NO"),
        ("UNSURE", "Tôi chưa rõ", "UNKNOWN"),
    ),
}


def options(field):
    return [dict(code=field + "_" + key, label=label, answer=answer)
            for key, label, answer in _BANK[field]]


def validate_option(field, code, answer):
    if code is not None and not any(
        o["code"] == code and o["answer"] == answer for o in options(field)
    ):
        raise Failure(422)
