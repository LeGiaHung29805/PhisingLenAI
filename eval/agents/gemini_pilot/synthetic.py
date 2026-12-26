"""Public-safe, invented scenarios. Never read private transcripts, source notes or old tests."""
# Each row has one document and two independently phrased positive queries.
ROWS=(
 ("DISPLAY","Lợi nhuận đầu tư chỉ hiển thị trong ứng dụng, chưa thấy tiền về ngân hàng.",
  "Sàn ghi rút lãi xong mà số dư thực của mình không nhúc nhích?",
  "app bao rut ok nhung bank van chua co dong nao"),
 ("CREDITED","Khoản rút từ tài khoản đầu tư đã được ghi có thật tại ngân hàng.",
  "Đã kiểm tra sao kê thấy khoản rút vốn bên sàn về rồi.",
  "tien lai ve tai khoan thi co tin duoc moi gioi khong"),
 ("FEE_EXTRA","Sàn đầu tư đòi nộp thêm phí riêng trước khi cho phép rút vốn.",
  "Muốn nhận lãi mà môi giới bắt chuyển thêm tiền mở lệnh.",
  "ho bao dong rieng tien thue moi rut loi duoc"),
 ("FEE_DEDUCT","Sàn mô tả phí rút được khấu trừ trực tiếp vào số tiền rút.",
  "Họ bảo trừ tiền công ngay trong lệnh rút, mình nhận phần còn lại.",
  "phi san can tru vao tien lai luon chu khong can chuyen them"),
 ("UNPAID","Người xin việc chưa chuyển khoản ứng trước để nhận việc.",
  "Bên tuyển nhắn đặt cọc lấy ca, tui chưa đưa đồng nào.",
  "viec online bao ung truoc ma minh van giu tien"),
 ("PART_PAID","Đã đóng một phần tiền ứng cho công việc, bên tuyển còn yêu cầu nộp phần còn lại.",
  "Tôi lỡ đặt cọc nửa tiền làm nhiệm vụ, giờ sao?",
  "e ung truoc mot it de co viec rui gio ho doi not"),
 ("CHANGED","Bên tuyển thay thông tin người thụ hưởng để nhận khoản tiền ứng.",
  "Chỗ nhận việc đổi sang một số tài khoản khác khi thu tiền cọc.",
  "lam ctv ma ho bao gui tien qua vi moi khac hom qua"),
 ("SAME","Tài khoản nhận tiền ứng cho việc làm vẫn giữ nguyên như ban đầu.",
  "Người tuyển đã thay liên lạc nhưng vẫn dùng chỗ cũ để thu cọc.",
  "stk nhan tien lam nhiem vu van nhu luc dau"),
 ("FEE_UNPAID","Nạn nhân chưa trả phí cho dịch vụ hứa thu hồi tiền đã mất.",
  "Tôi bị lừa mua vé, người hứa đòi lại vé xin tiền công nhưng tôi chưa gửi.",
  "co nhom keu cuu tien bi gat minh chua chuyen phi"),
 ("FEE_SENT","Người bị lừa đã gửi thêm tiền phí cho nhóm hứa lấy lại khoản đã mất.",
  "Đã trả công bên nhận đòi tiền giúp sau lần mua hàng giả.",
  "mat tien lan truoc gio tra phi cho ben thu hoi nua roi"),
 ("ACCESS_DENIED","Đã từ chối để dịch vụ đòi lại tiền điều khiển máy từ xa.",
  "Bên hỗ trợ lấy lại tiền bị lừa muốn bấm hộ điện thoại, mình chưa đồng ý.",
  "nhom truy tien bi mat doi remote nhung minh ko cho"),
 ("ACCESS_GIVEN","Đã cho nhóm thu hồi tiền bị lừa truy cập và điều khiển thiết bị.",
  "Tui lỡ mở quyền để người hứa lấy lại tiền tự thao tác trên máy.",
  "ben doi tien ho da duoc em cho dieu khien dien thoai roi"),
)
NEGATIVES=(
 "Cách mở sổ tiết kiệm cho con tại ngân hàng?",
 "Phí rút tiền ở cây ATM của trường là bao nhiêu?",
 "Cần đổi số tài khoản nhận lương tại công ty cũ.",
 "Xin mẫu sơ yếu lý lịch để đi phỏng vấn.",
 "Ứng dụng điều khiển tivi từ xa hoạt động ra sao?",
 "Làm sao thu hồi thư điện tử đã gửi nhầm?",
 "Tôi cần đổi địa chỉ giao kiện hàng.",
 "Cách tính điểm xét tốt nghiệp?",
 "tui muon tim ve xe ve que",
 "tien coc phong tro da tra lai roi",
 "đăng ký cuộc thi chạy ở đâu",
 "So sánh quỹ trái phiếu và quỹ cổ phiếu.",
)
DIM=768
THRESHOLD=.55


def texts():
    return (["title: none | text: "+row[1] for row in ROWS]
            +["task: search result | query: "+q for row in ROWS for q in row[2:]]
            +["task: search result | query: "+q for q in NEGATIVES])
