"""Public precautions, independent of retrieved or generated advice.

Only known keys select text. Nothing here infers that an incident occurred,
updates a fact or changes a score. Bibliography lives in frontend safety.ts.
"""

from typing import NamedTuple


class Guide(NamedTuple):
    title: str
    now: str
    verify: str
    prevent: str
    condition: str
    recovery: str
    source: str


PAYMENT = ("Nếu bạn đã chuyển tiền",
           "Gọi ngay ngân hàng qua số trên thẻ để báo giao dịch và hỏi cách tra soát. Lưu biên lai và tin nhắn. Đừng trả phí cho người hứa lấy lại tiền.")
ACCESS = ("Nếu bạn đã nhập hoặc gửi mã, mật khẩu",
          "Liên hệ ngay đơn vị quản lý tài khoản. Nếu liên quan đến tiền, gọi ngân hàng để yêu cầu khóa giao dịch. Dùng máy tin cậy để đổi mật khẩu và đăng xuất các phiên lạ.")
INSTALL = ("Nếu bạn đã cài ứng dụng lạ",
           "Ngừng dùng máy đó để giao dịch. Nếu đã cấp quyền điều khiển, ngắt kết nối mạng. Dùng máy khác gọi ngân hàng và nhờ người có chuyên môn kiểm tra máy.")
CALL = "Tìm số liên hệ trên thẻ hoặc trong ứng dụng bạn vẫn dùng. Đừng gọi số họ vừa gửi."
BANK = "Dùng thiết bị tin cậy để gọi ngân hàng ngay qua số trên thẻ, báo giao dịch và yêu cầu tra soát."
SAVE = "Giữ tin nhắn, biên lai, thời gian giao dịch và thông tin bên nhận để cung cấp cho ngân hàng."

GUIDES = {
    "recipient": Guide("Xác minh người nhận",
        "Khoan chuyển tiền hoặc gửi giấy tờ khi bạn chỉ mới hỏi lại chính người gửi.",
        "Gọi vào số quen thuộc hoặc số công khai của đơn vị liên quan để xác nhận yêu cầu.",
        "Nếu tài khoản nhắn tin bị chiếm, hỏi lại qua cùng cuộc trò chuyện vẫn có thể gặp kẻ giả danh.", *PAYMENT, "pressure"),
    "link": Guide("Xác minh nơi liên kết dẫn đến",
        "Khoan mở liên kết hoặc điền thông tin trên trang.",
        "Tự mở ứng dụng bạn vẫn dùng và tìm thông báo tương ứng. Nếu không thấy, hỏi bộ phận hỗ trợ trong ứng dụng.",
        "Lưu địa chỉ chính thức sau khi kiểm tra. Lần sau hãy mở từ dấu trang đã lưu.", *ACCESS, "phishing"),
    "password": Guide("Bảo vệ tài khoản đăng nhập",
        "Đừng nhập mật khẩu trên trang vừa nhận.",
        "Tự mở ứng dụng của dịch vụ. Kiểm tra xem tài khoản có thực sự cần đăng nhập lại hay đổi mật khẩu.",
        "Dùng mật khẩu riêng cho từng dịch vụ và bật xác thực hai bước.", *ACCESS, "phishing"),
    "form": Guide("Kiểm tra ai sẽ nhận thông tin",
        "Nếu trang yêu cầu điền thông tin cá nhân, hãy dừng lại trước khi nhập.",
        "Vào thẳng trang của tổ chức để tìm mẫu tương ứng. Nếu không có, hỏi họ nơi tiếp nhận hồ sơ.",
        "Chỉ điền thông tin cần thiết khi đã xác minh đúng bên nhận.",
        "Nếu bạn đã gửi biểu mẫu",
        "Liên hệ tổ chức qua kênh chính thức. Đổi mật khẩu đã nhập. Nếu đã gửi thông tin thẻ, gọi ngay ngân hàng để bảo vệ thẻ.", "phishing"),
    "secret": Guide("Bảo vệ quyền truy cập",
        "Đừng đọc, gửi hay chụp lại mã hoặc mật khẩu cho bất kỳ ai.",
        "Tự mở ứng dụng để kiểm tra hoạt động đăng nhập và từ chối yêu cầu lạ.",
        "Chỉ dùng mã cho thao tác bạn tự bắt đầu và hiểu rõ.", *ACCESS, "otp"),
    "otp": Guide("Giữ kín mã xác thực",
        "Không đọc mã hay mật khẩu cho người gọi. Dừng cuộc gọi nếu họ vẫn yêu cầu.",
        "Mở ứng dụng chính thức, kiểm tra mục đích của mã. Từ chối mọi yêu cầu đăng nhập hoặc giao dịch mà bạn không tạo.",
        "Chỉ dùng mã cho thao tác bạn tự bắt đầu và hiểu rõ.", *ACCESS, "otp"),
    "send": Guide("Bảo vệ mã trong tin nhắn",
        "Đừng gửi mã, ảnh chụp màn hình hoặc mật khẩu qua chat.",
        "Kiểm tra nội dung tin nhắn cấp mã. Nếu bạn không yêu cầu mã, hãy vào ứng dụng chính thức để xem hoạt động đăng nhập.",
        "Giữ kín cả ảnh chụp thông báo có mã. Không chia sẻ màn hình khi đang xác thực.", *ACCESS, "otp"),
    "page": Guide("Kiểm tra nơi nhập mã",
        "Đừng nhập mã hoặc mật khẩu vào trang mở từ tin nhắn.",
        "Đóng trang đó. Tự mở ứng dụng và kiểm tra yêu cầu, số tiền và người nhận nếu có giao dịch.",
        "Chỉ xác nhận thao tác do bạn tự bắt đầu trong ứng dụng chính thức.", *ACCESS, "otp"),
    "install": Guide("Kiểm tra nguồn cài ứng dụng",
        "Đừng tải tệp cài đặt hay cấp quyền điều khiển máy.",
        "Tự tìm website của đơn vị cung cấp. Kiểm tra tên nhà phát hành và đường dẫn đến kho ứng dụng của họ.",
        "Từ chối yêu cầu đọc tin nhắn hoặc chia sẻ màn hình để được hỗ trợ.", *INSTALL, "device"),
    "remote": Guide("Ưu tiên bảo vệ thiết bị và tài khoản",
        "Ngắt kết nối mạng của máy đang bị điều khiển. Dùng máy khác gọi ngay ngân hàng để bảo vệ tài khoản.",
        "Trên thiết bị tin cậy, kiểm tra giao dịch, đổi mật khẩu và đăng xuất các phiên lạ.",
        "Nhờ người có chuyên môn kiểm tra máy trước khi giao dịch lại. Không cấp quyền điều khiển cho người gọi bất ngờ.",
        "Nếu có khoản tiền bị trừ", SAVE + " Báo ngay khoản đó khi gọi ngân hàng.", "device"),
    "rush": Guide("Kiểm tra thời hạn thật",
        "Tạm dừng trao đổi. Đừng bấm liên kết chỉ để kịp thời hạn họ đưa ra.",
        "Tự tìm thông báo gốc trong ứng dụng hoặc gọi cho tổ chức để hỏi rõ thời hạn.",
        "Khi bị giục, hãy nhờ một người bạn tin cậy cùng xem yêu cầu trước khi quyết định.", *PAYMENT, "pressure"),
    "threat": Guide("Kiểm tra lời đe dọa",
        "Dừng cuộc gọi hoặc tin nhắn. Đừng làm theo yêu cầu chỉ vì sợ bị phạt hay khóa tài khoản.",
        "Tự liên hệ đơn vị được nhắc đến để hỏi có cảnh báo thật và thời hạn xử lý hay không.",
        "Nếu ai đó ép bạn giữ bí mật hoặc phải quyết định ngay, hãy tạm dừng và hỏi người bạn tin cậy.", *PAYMENT, "pressure"),
    "stranger": Guide("Xác minh người liên hệ",
        "Đừng gửi giấy tờ hoặc chuyển tiền cho người vừa liên hệ.",
        "Nếu họ nói đại diện một đơn vị, tìm số của đơn vị đó và hỏi về yêu cầu cụ thể.",
        "Đừng dùng ảnh đại diện hoặc tên hiển thị làm bằng chứng về danh tính.", *PAYMENT, "pressure"),
    "urgent": Guide("Người lạ giục bạn làm ngay",
        "Dừng trao đổi với người này. Đừng mở liên kết hay chuyển tiền để kịp hạn.",
        "Tự tìm số của nơi họ nói mình đại diện. Hỏi xem có đúng yêu cầu và thời hạn đó không.",
        "Khi người lạ giục bạn quyết định, hãy nhờ người thân cùng kiểm tra trước khi trả lời.", *PAYMENT, "pressure"),
    "familiar": Guide("Xác minh tài khoản quen",
        "Khoan chuyển tiền hoặc gửi mã qua cuộc trò chuyện này.",
        "Gọi cho người quen bằng số đã lưu từ trước. Hỏi trực tiếp họ có gửi liên kết và nhờ bạn việc đó không.",
        "Nếu người quen đổi số hoặc xin chuyển tiền gấp, luôn xác nhận qua một kênh khác.", *PAYMENT, "pressure"),
    "bank": Guide("Kiểm tra người tự xưng là nhân viên ngân hàng",
        "Kết thúc cuộc gọi. Không chuyển tiền sang tài khoản họ gọi là an toàn.",
        CALL, "Kiểm tra biến động số dư trong ứng dụng. Đừng tin chỉ vì người gọi biết tên hoặc số tài khoản của bạn.", *PAYMENT, "bank"),
    "public": Guide("Xác minh yêu cầu của cơ quan nhà nước",
        "Đừng chuyển tiền, gửi giấy tờ hoặc cài ứng dụng theo hướng dẫn qua điện thoại.",
        "Tìm số của cơ quan trên cổng thông tin chính thức và hỏi về thủ tục được nhắc đến.",
        "Đừng dùng số gọi lại hay liên kết có sẵn trong tin nhắn để xác minh người gửi.", *INSTALL, "pressure"),
    "organization": Guide("Kiểm tra đơn vị đứng sau yêu cầu",
        "Khoan làm theo yêu cầu mang tên tổ chức.",
        "Tự tìm trang chính thức và hỏi bộ phận hỗ trợ về thông báo bạn nhận được.",
        "Tên, logo và chữ ký trong tin nhắn có thể bị sao chép. Hãy kiểm tra qua một kênh khác.", *PAYMENT, "phishing"),
    "cash": Guide("Kiểm tra lời hứa trả tiền",
        "Đừng ứng tiền để nhận hoa hồng hoặc mở nhiệm vụ tiếp theo.",
        "Kiểm tra tiền thực nhận trong ngân hàng. Số dư hiển thị trên trang chưa chứng minh bạn rút được tiền.",
        "Một khoản thưởng nhỏ ban đầu cũng không bảo đảm các lần sau sẽ được trả.", *PAYMENT, "tasks"),
    "gift": Guide("Xác minh quà tặng",
        "Đừng trả phí vận chuyển, thuế hay tiền cọc để nhận quà.",
        "Tìm thể lệ trên kênh chính thức của bên tổ chức. Kiểm tra điều kiện nhận quà và bạn có thực sự tham gia không.",
        "Không cung cấp thông tin thẻ hay mã xác thực để nhận thưởng.", *PAYMENT, "gift"),
    "fee": Guide("Kiểm tra khoản phí",
        "Khoan trả khoản phí được yêu cầu.",
        "Hỏi đơn vị thu phí qua số công khai về căn cứ thu, số tiền và tên tài khoản nhận.",
        "Đối chiếu tên bên nhận trên ứng dụng ngân hàng với thông báo đã xác minh.", *PAYMENT, "pressure"),
    "deposit": Guide("Kiểm tra yêu cầu nộp tiền trước",
        "Đừng nộp tiền để nhận việc hoặc rút lợi nhuận.",
        "Kiểm tra nơi tuyển dụng hoặc đơn vị nhận đầu tư qua kênh công khai bạn tự tìm.",
        "Đừng dựa vào ảnh chụp số dư hoặc lời hứa trả lãi để quyết định nạp thêm tiền.", *PAYMENT, "tasks"),
    "job": Guide("Kiểm tra tiền cọc tuyển dụng",
        "Đừng chuyển tiền để giữ chỗ, nhận việc hoặc hoàn thành nhiệm vụ.",
        "Gọi phòng nhân sự theo số trên website công ty để hỏi về vị trí và bên nhận tiền.",
        "Tránh công việc yêu cầu ứng tiền để nhận lương hoặc hoa hồng.", *PAYMENT, "tasks"),
    "paid": Guide("Xử lý khoản cọc đã chuyển",
        "Dừng nộp thêm tiền cọc. " + BANK, SAVE,
        "Liên hệ trực tiếp phòng nhân sự trước khi nhận việc. Không trả tiền để mở nhiệm vụ.",
        "Nếu họ hứa hoàn cọc sau khi bạn nộp thêm", "Dừng trao đổi và báo yêu cầu này cho ngân hàng. Đừng chuyển thêm phí.", "tasks"),
    "invest": Guide("Xác minh khoản rút tiền",
        "Không nộp thêm phí hoặc thuế để mở khóa khoản rút.",
        "Tự mở ứng dụng ngân hàng kiểm tra tiền thực nhận. Đừng dựa vào ảnh chuyển khoản hay số dư trên sàn.",
        "Kiểm tra tư cách của bên nhận đầu tư trước khi nạp tiền. Cảnh giác với cam kết lợi nhuận chắc chắn.", *PAYMENT, "invest"),
    "recovery": Guide("Cẩn thận với dịch vụ lấy lại tiền",
        "Đừng trả phí trước cho người hứa thu hồi tiền. Không cho họ điều khiển máy.",
        "Liên hệ trực tiếp ngân hàng đã xử lý giao dịch để hỏi cách tra soát.",
        "Không gửi hồ sơ, thông tin thẻ hoặc mã cho người tự liên hệ để hứa hoàn tiền.", *PAYMENT, "recovery"),
    "fee_sent": Guide("Xử lý phí thu hồi đã gửi",
        "Dừng trả thêm phí. " + BANK, SAVE,
        "Chỉ theo dõi việc tra soát qua kênh chính thức. Cảnh giác với người hứa chắc chắn lấy lại được tiền.", *INSTALL, "recovery"),
    "qr": Guide("Kiểm tra địa chỉ sau mã QR",
        "Khoan mở đường dẫn hoặc xác nhận thanh toán từ mã QR.",
        "Xem địa chỉ đích. Nếu để thanh toán, hỏi nơi bán và đối chiếu tên người nhận cùng số tiền trong ứng dụng.",
        "Kiểm tra xem mã ở nơi công cộng có bị dán đè không. Khi nghi ngờ, yêu cầu cách thanh toán khác.", *PAYMENT, "qr"),
    "low": Guide("Kiểm tra lần cuối",
        "Đối chiếu địa chỉ với trang chính thức trước khi nhập thông tin.",
        "Nếu tin nhắn yêu cầu thanh toán, hãy tự mở ứng dụng để kiểm tra tên bên nhận và số tiền.",
        "Lưu trang chính thức vào dấu trang để tránh mở nhầm liên kết gần giống.", *ACCESS, "phishing"),
}

# Prefer direct observations with a valid evidence link over tentative labels.
_RULES = {"OTP_FIELD": "page", "CROSS_DOMAIN_FORM": "form", "PASSWORD_FIELD": "password"}
_LABELS = {"T01": "form", "T02": "organization", "T03": "fee", "T04": "deposit",
           "T05": "install", "T06": "gift", "T07": "qr"}


_POSSIBLE = {
    "T01": "Liên kết có nét giống những trang dùng để lấy thông tin cá nhân. Nếu có yêu cầu đăng nhập, bạn có thể để lộ tài khoản.",
    "T02": "Có dấu hiệu giống cách giả danh tổ chức. Tên và logo quen thuộc vẫn có thể bị sao chép.",
    "T03": "Có dấu hiệu giống yêu cầu thu phí giả. Nếu chuyển nhầm người nhận, bạn có thể khó lấy lại tiền.",
    "T04": "Hãy chú ý nếu có lời mời làm việc hoặc đầu tư. Người lạ có thể dùng lợi nhuận hiển thị để dụ bạn nạp tiền.",
    "T05": "Liên kết có nét giống cách dụ cài ứng dụng. Nếu cấp quyền cho ứng dụng lạ, người khác có thể đọc tin nhắn của bạn.",
    "T06": "Có dấu hiệu giống lời mời nhận quà. Người gửi có thể lợi dụng phần thưởng để xin thông tin thẻ hoặc thu phí.",
    "T07": "Nếu có mã QR, hãy kiểm tra đích đến. Mã có thể dẫn sang trang giả hoặc tài khoản nhận tiền khác.",
}


def _suspected(item):
    return next((label["id"] for label in item.get("labels", [])
                 if label["state"] == "SUSPECTED" and label["id"] in _LABELS), None)


def initial(item):
    if item["p1"]["level"] == "LOW":
        return GUIDES["low"]
    for rule, name in _RULES.items():
        if rule in (item.get("rule_hits") or []) and (item.get("rule_evidence", _RULES) or {}).get(rule):
            return GUIDES[name]
    if label := _suspected(item):
        return GUIDES[_LABELS[label]]
    return GUIDES["link"]


def initial_view(item):
    guide = initial(item)
    result = guide._asdict()
    label = _suspected(item)
    if label and guide is GUIDES[_LABELS[label]]:
        result["possibility"] = _POSSIBLE[label]
    return result


def contextual(answers, heads):
    # Neutral/unknown projections can inform a precaution, never a risk increase.
    selected = {a["option_code"] for a in answers}
    for code, key in (
        ("CTX_R03_PAGE", "page"), ("CTX_R06_HERE", "install"), ("CTX_R04_BANK", "bank"),
        ("CTX_R04_PUBLIC", "public"), ("CTX_R02_ACCOUNT", "familiar"),
        ("CTX_R04_ORG", "organization"), ("CTX_R05_SAME", "recipient"),
    ):
        if code in selected:
            return GUIDES[key]
    for row in heads:
        name = {"JOB": "job", "INVEST": "invest", "RECOVERY": "recovery"}.get(row["topic"])
        if name:
            return GUIDES[name]
    return None
