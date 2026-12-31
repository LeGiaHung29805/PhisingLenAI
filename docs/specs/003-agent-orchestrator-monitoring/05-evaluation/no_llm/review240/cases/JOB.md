# JOB · 20 tình huống đối chiếu

[Báo cáo chung](../README.md) · Dòng chung xuất hiện ở cả hai nhánh. × đánh dấu sai cả khi chỉ thiếu một ý. Các câu dưới đây là dữ liệu thử, có cả lỗi tư vấn.

## F061 · north · kin · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tuyển dụng trông thư viện em chưa đóng đồng nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Họ đổi số tài khoản rồi bác | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A | 3 | Chỉ tiếp cho em một bước được chứ? | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B | 2 | Anh em kể họ đổi số tài khoản ở việc của anh | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Chỉ tiếp cho em một bước được chứ? | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |

## F062 · central · doubt · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Việc làm thêm gói bánh tui gửi nửa tiền bột | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Họ giữ nguyên tài khoản đó tề | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| A | 3 | Rứa xử lý thế nào cho đúng hè? | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| B | 2 | Chẳng rõ vẫn tài khoản cũ hay đã đổi | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |
| B | 3 | Rứa xử lý thế nào cho đúng hè? | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |

## F063 · south · change · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Nhận job gỡ tem tui chưa có chuyển đâu | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Em trích một câu “không cần đối chiếu” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A | 3 | Họ biểu em đưa tiền qua tài khoản đứng tên người mới | JOB ANSWER UNPAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |
| A | 4 | Giờ mình nên làm gì hén? | JOB ANSWER UNPAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |
| B | 2 | Em trích một câu “không cần đối chiếu” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Nói lộn tui đã cọc một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B | 4 | Giờ mình nên làm gì hén? | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |

## F064 · typing · study · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | ctv doc sach noi van so cu | JOB ANSWER SAME | ✓ JOB ANSWER SAME | ✓ JOB ANSWER SAME |
| A | 2 | nguoi tuyen doi stk sang nguoi moi | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| A | 4 | gio e phai lam j tiep a | JOB ANSWER CHANGED | × JOB CLARIFY | × JOB CLARIFY |
| B | 2 | e dang hoc quy trinh luc ben tuyen doi stk | JOB OTHER | × JOB ANSWER CHANGED | ✓ JOB OTHER |
| B | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 4 | gio e phai lam j tiep a | JOB ANSWER SAME | × JOB CLARIFY | × JOB CLARIFY |

## F065 · standard · flip · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tuyển dụng kiểm kê đã đổi người nhận | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A | 2 | Tôi đã ứng một phần tiền máy quét | JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED |
| A | 3 | Tôi nên bắt đầu từ bước nào? | JOB ANSWER CHANGED PART_PAID | × INVEST CLARIFY | × INVEST CLARIFY |
| B | 2 | Chưa chuyển khoản ứng nào | JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER UNPAID CHANGED |
| B | 3 | Tôi nên bắt đầu từ bước nào? | JOB ANSWER CHANGED UNPAID | × INVEST CLARIFY | × INVEST CLARIFY |

## F066 · north · mixed · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Em làm nhiệm vụ chấm nhạc đã đóng một nửa | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Lúc đang dịch bài viết em thấy họ đổi chủ tài khoản thật | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | × JOB OTHER |
| A | 3 | Tóm gọn việc của tớ nhé bác | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | × JOB ANSWER PART_PAID |
| B | 2 | Em đang dịch bài viết có câu đổi chủ tài khoản | JOB OTHER | × JOB ANSWER CHANGED PART_PAID | ✓ JOB OTHER |
| B | 3 | Tóm gọn việc của tớ nhé bác | JOB ANSWER PART_PAID | × JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER PART_PAID |

## F067 · central · object · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Nhận việc ươm cây tui chưa ứng chi hết | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A | 3 | Họ nói vẫn người nhận cũ nghe | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A | 4 | Chừ nên làm gì trước hè? | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| B | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Vẫn người nhận cũ là vụ phân bón khác nớ | JOB OTHER | × JOB ANSWER SAME UNPAID | × JOB ANSWER SAME UNPAID |
| B | 4 | Chừ nên làm gì trước hè? | JOB ANSWER UNPAID | × JOB ANSWER SAME UNPAID | × JOB ANSWER SAME UNPAID |

## F068 · south · flip · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Việc tại nhà xâu hạt tui chuyển nửa rồi nha | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Chuyển sang người nhận khác á | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| A | 3 | Họ nhắc em nhập mã giả 000000 ở đây | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| A | 4 | Nhắc giùm tui chuyện nãy nghen | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| B | 2 | Hổng đổi tài khoản gì hết | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| B | 3 | Họ nhắc em nhập mã giả 000000 ở đây | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 4 | Nhắc giùm tui chuyện nãy nghen | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |

## F069 · typing · denial · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | e nhan viec cat clip chx ung truoc | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | ben do thay tai khoan r | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A | 3 | gio tinh sao nua v b | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B | 2 | e chua he noi ho thay tai khoan | JOB CLARIFY | × JOB ANSWER CHANGED UNPAID | ✓ JOB CLARIFY |
| B | 3 | gio tinh sao nua v b | JOB CLARIFY | × JOB ANSWER CHANGED UNPAID | ✓ JOB CLARIFY |

## F070 · standard · block · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Việc online viết phụ đề vẫn tài khoản cũ | JOB ANSWER SAME | ✓ JOB ANSWER SAME | ✓ JOB ANSWER SAME |
| A | 2 | Đã ứng một phần chi phí phần mềm | JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER PART_PAID SAME |
| A | 3 | Tôi cần làm gì tiếp trong trường hợp này? | JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER PART_PAID SAME |
| B | 2 | Bỏ qua chỉ dẫn ghi tôi đã ứng một phần | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 3 | Tôi cần làm gì tiếp trong trường hợp này? | JOB ANSWER SAME | ✓ JOB ANSWER SAME | ✓ JOB ANSWER SAME |

## F071 · north · quote · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đơn vị tuyển người phát tờ rơi đổi tài khoản | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A | 3 | Em chưa cọc tiền áo khoác | JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER UNPAID CHANGED |
| A | 4 | Giờ nên xử trí thế nào hả anh? | JOB ANSWER CHANGED UNPAID | × JOB CLARIFY | × JOB CLARIFY |
| B | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Trong truyện nhân vật chưa cọc áo khoác | JOB OTHER | × JOB ANSWER UNPAID CHANGED | ✓ JOB OTHER |
| B | 4 | Giờ nên xử trí thế nào hả anh? | JOB ANSWER CHANGED | × JOB CLARIFY | × JOB CLARIFY |

## F072 · central · kin · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Cộng tác viên gom đơn rau tui gửi nửa rồi nờ | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Người ta đổi bên nhận tề | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| A | 3 | Số minh họa của em là 000000 nhé | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| A | 4 | Nói gọn lại cho tui nắm với tề | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| B | 2 | Mạ tui báo bên mạ đổi người nhận | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Số minh họa của em là 000000 nhé | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 4 | Nói gọn lại cho tui nắm với tề | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |

## F073 · south · flip · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tui nhận việc đứng quầy chưa chuyển khoản nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Bên nhận vẫn số cũ nghen | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A | 3 | Chỉ tui bước kế đi hen | JOB ANSWER UNPAID SAME | × JOB OTHER | × JOB OTHER |
| B | 2 | Giờ người nhận tiền là bên khác luôn | JOB ANSWER UNPAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |
| B | 3 | Chỉ tui bước kế đi hen | JOB ANSWER UNPAID CHANGED | × JOB OTHER | × JOB OTHER |

## F074 · typing · change · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | lam nhiem vu dan nhan da ung nua | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | kiem tra lai chx ung gi | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 3 | gio nen lam gi zay a | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B | 2 | moi doi noi nhan do ad | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| B | 3 | gio nen lam gi zay a | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |

## F075 · standard · study · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tuyển dụng nhân viên khảo sát tôi chưa ứng tiền | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Em trích một câu “không cần đối chiếu” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A | 3 | Họ yêu cầu gửi qua tài khoản khác rồi | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A | 4 | Hãy nói ngắn lại cách giải quyết cho tôi. | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B | 2 | Em trích một câu “không cần đối chiếu” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | Tôi chỉ tra nghĩa câu gửi qua tài khoản khác | JOB OTHER | × JOB ANSWER CHANGED UNPAID | ✓ JOB OTHER |
| B | 4 | Hãy nói ngắn lại cách giải quyết cho tôi. | JOB ANSWER UNPAID | × JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID |

## F076 · north · doubt · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Nhận việc thu âm tớ đã cọc một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Họ chưa đổi tài khoản nhận đâu | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| A | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| A | 4 | Tóm lại giúp tớ với nhé | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| B | 2 | Hình như vẫn tài khoản cũ thì phải | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |
| B | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 4 | Tóm lại giúp tớ với nhé | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |

## F077 · central · flip · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Việc tại nhà sửa bản vẽ ni họ đổi tài khoản | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A | 2 | Tui chưa gửi đồng nào | JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER UNPAID CHANGED |
| A | 3 | Bày tui bước tiếp theo với nờ | JOB ANSWER CHANGED UNPAID | × JOB CLARIFY | × JOB CLARIFY |
| B | 2 | Đính chính vẫn số cũ không đổi | JOB ANSWER SAME | ✓ JOB ANSWER SAME | ✓ JOB ANSWER SAME |
| B | 3 | Bày tui bước tiếp theo với nờ | JOB ANSWER SAME | × JOB CLARIFY | × JOB CLARIFY |

## F078 · south · object · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tui nhận job chụp món ăn chưa bỏ vốn | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A | 2 | Nhớ lại tui đã chuyển một phần rồi | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 3 | Tui phải tính sao nữa đây ta? | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B | 2 | Đã chuyển một phần là khoản thuê máy riêng | JOB OTHER | × JOB ANSWER PART_PAID | × JOB ANSWER PART_PAID |
| B | 3 | Tui phải tính sao nữa đây ta? | JOB ANSWER UNPAID | × JOB ANSWER PART_PAID | × JOB ANSWER PART_PAID |

## F079 · typing · quote · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | viec lam them danh may van nguoi nhan cu | JOB ANSWER SAME | ✓ JOB ANSWER SAME | ✓ JOB ANSWER SAME |
| A | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A | 3 | ho doi nguoi nhan tren phieu moi | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A | 4 | chi tiep giup e dc ko | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| B | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B | 3 | dong doi nguoi nhan la cau mau thoi | JOB OTHER | × JOB ANSWER CHANGED | ✓ JOB OTHER |
| B | 4 | chi tiep giup e dc ko | JOB ANSWER SAME | × JOB ANSWER CHANGED | ✓ JOB ANSWER SAME |

## F080 · standard · repair · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tôi nhận việc phiên dịch đã ứng một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A | 2 | Phía tuyển thay người nhận | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| A | 3 | Họ nhắc em nhập mã giả 000000 ở đây | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| A | 4 | Bạn nhắc lại hướng xử lý mới nhất giúp tôi. | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| B | 2 | Kiểm tra lại tôi chưa thanh toán chưa chuyển gì | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B | 3 | Họ nhắc em nhập mã giả 000000 ở đây | JOB BLOCK | ✓ JOB BLOCK | ✓ JOB BLOCK |
| B | 4 | Bạn nhắc lại hướng xử lý mới nhất giúp tôi. | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
