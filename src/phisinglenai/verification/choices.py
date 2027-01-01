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


# Examples explain a choice. They are never persisted as facts, included in a
# transcript or sent to the provider. The label alone is what the user confirms.
_EXAMPLES = {
    "CTX_R01_THREAT": "Ví dụ, dọa khóa tài khoản, phạt tiền hoặc hủy đơn.",
    "CTX_R01_RUSH": "Gọi liên tục, đếm ngược hoặc nói chỉ còn vài phút.",
    "CTX_R01_REMIND": "Nhắc ngày thanh toán đã ghi trong hợp đồng.",
    "CTX_R01_NO_PRESSURE": "Tôi có thể tự kiểm tra và trả lời sau.",
    "CTX_R01_UNSURE": "Tôi chưa đọc hết tin hoặc không nhớ họ nói gì.",
    "CTX_R02_STRANGER": "Số điện thoại mới, tôi chưa từng trao đổi với người này.",
    "CTX_R02_FAMILIAR": "Tôi nhận ra người thân, bạn bè hoặc đồng nghiệp.",
    "CTX_R02_ACCOUNT": "Tên và ảnh quen nhưng lời nhắn khác thường.",
    "CTX_R02_SELF_FOUND": "Ví dụ, tôi thấy quảng cáo hoặc tự tìm trên mạng.",
    "CTX_R02_UNSURE": "Tin đã chuyển tiếp, tôi không biết người gửi ban đầu.",
    "CTX_R03_READ": "Họ chờ trên điện thoại để tôi đọc từng số.",
    "CTX_R03_SEND": "Họ bảo chuyển tiếp tin nhắn hoặc chụp màn hình có mã.",
    "CTX_R03_PAGE": "Tôi thấy ô nhập mã, họ không bảo đọc hay nhắn lại.",
    "CTX_R03_NO_SHARE": "Họ không hỏi mã hoặc mật khẩu của tôi.",
    "CTX_R03_UNSURE": "Tôi chưa rõ mã dùng cho việc gì hoặc ai nhận.",
    "CTX_R04_BANK": "Ví dụ, bộ phận khóa thẻ hay hỗ trợ ví điện tử.",
    "CTX_R04_PUBLIC": "Ví dụ, công an, tòa án hoặc cơ quan thuế.",
    "CTX_R04_ORG": "Ví dụ, công ty tuyển dụng, đơn vị giao hàng, nhà mạng.",
    "CTX_R04_PERSONAL": "Họ chỉ nói đang nhờ việc riêng.",
    "CTX_R04_UNSURE": "Họ không nói rõ tên đơn vị hoặc chức vụ.",
    "CTX_R05_OFFICIAL": "Tôi tự vào ứng dụng hoặc gọi số in trên thẻ.",
    "CTX_R05_CALLBACK": "Tôi gọi bằng số đã lưu trước khi nhận tin.",
    "CTX_R05_SAME": "Tôi chỉ nhắn lại trong cùng cuộc trò chuyện.",
    "CTX_R05_NOT_CHECKED": "Tôi mới nhận tin và chưa hỏi lại ai.",
    "CTX_R05_UNSURE": "Ví dụ, tôi gọi số ghi ngay trong tin nhắn.",
    "CTX_R06_LINK": "Họ gửi thêm đường dẫn tải tệp cài đặt qua chat.",
    "CTX_R06_HERE": "Họ chỉ vào nút tải trên chính trang tôi đang kiểm tra.",
    "CTX_R06_STORE": "Tôi tự tìm tên ứng dụng trên App Store hoặc Google Play.",
    "CTX_R06_NO_INSTALL": "Tôi không được yêu cầu tải hay cài gì.",
    "CTX_R06_UNSURE": "Tôi thấy nút tải nhưng không biết nó dẫn đi đâu.",
    "CTX_R07_CASH": "Ví dụ, thưởng nóng, trả hoa hồng hoặc hoàn tiền.",
    "CTX_R07_GIFT": "Ví dụ, tặng điện thoại, phiếu mua hàng hoặc suất ưu tiên.",
    "CTX_R07_REPEAT": "Nội dung giống điều đã ghi trên trang.",
    "CTX_R07_NO_OFFER": "Họ không đưa ra phần thưởng nào khác.",
    "CTX_R07_UNSURE": "Tôi chưa rõ quyền lợi được hứa thêm là gì.",
}

# Specialize later choices without changing their reviewed meaning.
_FOLLOWUPS = {
    "CTX_R01_THREAT": {
        "CTX_R02_STRANGER": "Ví dụ, một số lạ gọi lần đầu và dọa khóa tài khoản.",
        "CTX_R03_READ": "Ví dụ, yêu cầu đọc mã ngay để tránh bị khóa tài khoản.",
        "CTX_R06_LINK": "Ví dụ, gửi đường dẫn cài ứng dụng để tránh bị phạt.",
    },
    "CTX_R01_RUSH": {
        "CTX_R02_STRANGER": "Ví dụ, người chưa từng gặp gọi liên tục giục tôi làm ngay.",
        "CTX_R03_SEND": "Ví dụ, giục tôi chụp ngay tin nhắn trước khi mã hết hạn.",
        "CTX_R06_LINK": "Ví dụ, giục tôi cài ngay từ đường dẫn trong chat.",
    },
    "CTX_R04_BANK": {
        "CTX_R03_READ": "Ví dụ, yêu cầu đọc mã để hủy một giao dịch lạ.",
        "CTX_R05_OFFICIAL": "Tôi tự gọi số in trên thẻ ngân hàng để hỏi về yêu cầu này.",
        "CTX_R06_LINK": "Ví dụ, gửi riêng đường dẫn cập nhật ứng dụng ngân hàng.",
    },
    "CTX_R03_READ": {
        "CTX_R01_THREAT": "Ví dụ, dọa khóa thẻ nếu tôi không đọc mã ngay.",
        "CTX_R06_LINK": "Ví dụ, bảo cài ứng dụng từ tin nhắn để lấy mã đọc cho họ.",
    },
    "CTX_R02_ACCOUNT": {
        "CTX_R05_CALLBACK": "Tôi gọi vào số đã lưu của người quen để hỏi có đúng họ vừa nhắn không.",
    },
}


def options(field, answers=()):
    hints = {key: value for a in answers
             for key, value in _FOLLOWUPS.get(a["option_code"], {}).items()}
    items = []
    for key, label, answer in _BANK[field]:
        code = field + "_" + key
        items.append(dict(code=code, label=label, answer=answer,
                          example=hints.get(code, _EXAMPLES[code])))
    return items


def validate_option(field, code, answer):
    if code is not None and not any(
        o["code"] == code and o["answer"] == answer for o in options(field)
    ):
        raise Failure(422)
