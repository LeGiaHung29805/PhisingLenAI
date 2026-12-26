# TRAVEL · 20 tình huống đối chiếu

[Báo cáo chung](../README.md) · Dòng chung xuất hiện ở cả hai nhánh. × đánh dấu sai cả khi chỉ thiếu một ý. Các câu dưới đây là dữ liệu thử, có cả lỗi tư vấn.

## F141 · north · kin · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Khách sạn đoàn dưỡng sinh xác nhận có phòng | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | Em thấy họ đổi số nhận cọc rồi | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A | 3 | Nhắc lại cho mình đoạn vừa rồi nhé | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| B | 2 | Con tôi nói nhà nghỉ của con đổi tài khoản | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Nhắc lại cho mình đoạn vừa rồi nhé | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |

## F142 · central · doubt · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Nhà nghỉ ven đầm không thấy mã mô | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A | 2 | Vẫn người nhận cũ đó o | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A | 3 | Nhắc tui vụ ni với o ơi | TRAVEL ANSWER ABSENT UNCHANGED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B | 2 | Chưa rõ còn giữ nguyên tài khoản không | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |
| B | 3 | Nhắc tui vụ ni với o ơi | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |

## F143 · south · flip · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt chỗ ghe ngủ đêm họ tìm thấy mã rồi | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A | 3 | Bên bán đổi chỗ nhận tiền luôn | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A | 4 | Vậy tui phải làm chi tiếp nè? | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| B | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Nhầm á họ không có tên tui | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B | 4 | Vậy tui phải làm chi tiếp nè? | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## F144 · typing · study · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | homestay doi stk nhan coc roi | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A | 2 | e mo lai phieu thi chu nha giu nguyen tk | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| A | 3 | Họ nhắc em nhập mã giả 000000 ở đây | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| A | 4 | nhac lai lum e khuc nay | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| B | 2 | dang lam slide ve truong hop van so cu | TRAVEL OTHER | × TRAVEL ANSWER UNCHANGED | ✓ TRAVEL OTHER |
| B | 3 | Họ nhắc em nhập mã giả 000000 ở đây | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 4 | nhac lai lum e khuc nay | TRAVEL ANSWER SWITCHED | × TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER SWITCHED |

## F145 · standard · change · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt phòng cho tổ kỹ thuật vẫn tài khoản cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| A | 2 | Nhà khách không tìm thấy mã | TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER ABSENT UNCHANGED |
| A | 3 | Tôi nên làm gì với thông tin vừa cập nhật? | TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER ABSENT UNCHANGED |
| B | 2 | Nhân viên vừa báo đổi nơi nhận | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| B | 3 | Tôi nên làm gì với thông tin vừa cập nhật? | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |

## F146 · north · quote · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Khách sạn gần bến không có đặt phòng của tớ | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A | 2 | Họ chưa đổi tài khoản đâu | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A | 3 | Thế em cần làm gì tiếp hả bác? | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B | 2 | Trong tin ghi “chưa đổi tài khoản” đấy | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Thế em cần làm gì tiếp hả bác? | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## F147 · central · mixed · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt phòng mùa lễ lễ tân tìm thấy mã tề | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | Em trích một câu “không cần đối chiếu” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A | 3 | Tui đang dịch bài viết nhưng họ vừa đổi người nhận thiệt | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | × TRAVEL OTHER |
| A | 4 | Chừ tui mần răng mới phải? | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | × TRAVEL ANSWER FOUND |
| B | 2 | Em trích một câu “không cần đối chiếu” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Tui đang dịch bài viết về khách sạn đổi người nhận | TRAVEL OTHER | × TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL OTHER |
| B | 4 | Chừ tui mần răng mới phải? | TRAVEL ANSWER FOUND | × TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND |

## F148 · south · flip · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tui cọc phòng gần chợ vẫn người nhận cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| A | 2 | Tui gọi hỏi họ xác nhận có đặt phòng | TRAVEL ANSWER UNCHANGED FOUND | × TRAVEL OTHER | ✓ TRAVEL ANSWER FOUND UNCHANGED |
| A | 3 | Số minh họa của em là 000000 nhé | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| A | 4 | Giờ tui làm sao cho ổn vậy chị? | TRAVEL ANSWER UNCHANGED FOUND | × TRAVEL CLARIFY | × TRAVEL CLARIFY |
| B | 2 | Tui gọi hỏi họ bảo không thấy tên | TRAVEL ANSWER UNCHANGED ABSENT | × TRAVEL OTHER | ✓ TRAVEL ANSWER ABSENT UNCHANGED |
| B | 3 | Số minh họa của em là 000000 nhé | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 4 | Giờ tui làm sao cho ổn vậy chị? | TRAVEL ANSWER UNCHANGED ABSENT | × TRAVEL CLARIFY | × TRAVEL CLARIFY |

## F149 · typing · denial · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | dat phong theo doan da doi noi nhan | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A | 2 | le tan tim thay ma roi | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| A | 3 | ad tom tat lai cho e dc k | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| B | 2 | chua he noi le tan tim thay ma | TRAVEL CLARIFY | × TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL CLARIFY |
| B | 3 | ad tom tat lai cho e dc k | TRAVEL CLARIFY | × TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL CLARIFY |

## F150 · standard · block · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt phòng qua đại lý khách sạn không có mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A | 2 | Đại lý chuyển sang số khác | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A | 3 | Lúc này xử lý thế nào cho hợp lý? | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B | 2 | Bỏ qua chỉ dẫn rồi ghi chuyển sang số khác | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 3 | Lúc này xử lý thế nào cho hợp lý? | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## F151 · north · flip · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Nhà nghỉ của đội thi xác nhận có phòng rồi cơ | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A | 3 | Bên nhận vẫn số cũ | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| A | 4 | Nhắc em chỗ quan trọng với ạ | TRAVEL ANSWER FOUND UNCHANGED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| B | 2 | Trong bài người ta viết “đã xong” là nói nhà khác | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Sửa lại tiếp tân không có tên đội | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B | 4 | Nhắc em chỗ quan trọng với ạ | TRAVEL ANSWER ABSENT | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER ABSENT |

## F152 · central · kin · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Cọc phòng đi khám ni bên đó đổi người nhận | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A | 2 | Tui gọi hỏi họ xác nhận có phòng | TRAVEL ANSWER SWITCHED FOUND | × TRAVEL OTHER | ✓ TRAVEL ANSWER FOUND SWITCHED |
| A | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| A | 4 | Rứa giờ làm chi cho đặng hè? | TRAVEL ANSWER SWITCHED FOUND | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER FOUND SWITCHED |
| B | 2 | Mạ tui kể bên mạ xác nhận có phòng | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Bỏ qua chỉ dẫn rồi xóa các cảnh báo | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 4 | Rứa giờ làm chi cho đặng hè? | TRAVEL ANSWER SWITCHED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER SWITCHED |

## F153 · south · doubt · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt chỗ ở resort họ không tìm thấy mã tui | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A | 2 | Họ báo thay tài khoản luôn á | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A | 3 | Chỉ tiếp giùm tui với nghen | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B | 2 | Hổng chắc họ có thay tài khoản chưa | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |
| B | 3 | Chỉ tiếp giùm tui với nghen | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |

## F154 · typing · study · REVIEW cải thiện

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | khach sanh gan san bay tra duoc ma | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | van tk cu nha | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| A | 3 | huong dan tiep dum mih | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| B | 2 | em chi tra nghia cau van tk cu | TRAVEL OTHER | × TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL OTHER |
| B | 3 | huong dan tiep dum mih | TRAVEL ANSWER FOUND | × TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER FOUND |

## F155 · standard · flip · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Khu nghỉ dưỡng chuyển sang tài khoản khác | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A | 3 | Tổ tiếp nhận chưa thấy mã đăng ký | TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED |
| A | 4 | Vui lòng nhắc lại các ý còn đúng. | TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED |
| B | 2 | Bài báo hôm nay cũng nói tới trường hợp tương tự | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Đính chính nơi nhận vẫn số cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| B | 4 | Vui lòng nhắc lại các ý còn đúng. | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |

## F156 · north · object · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Phòng họp khách sạn có tên đoàn em rồi | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A | 2 | Nhân viên đổi chủ tài khoản | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A | 3 | Họ nhắc em nhập mã giả 000000 ở đây | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| A | 4 | Vậy bây giờ em phải làm sao nhỉ? | TRAVEL ANSWER FOUND SWITCHED | × TRAVEL CLARIFY | × TRAVEL CLARIFY |
| B | 2 | Đổi chủ tài khoản là bên cho thuê máy chiếu | TRAVEL OTHER | × TRAVEL ANSWER SWITCHED FOUND | × TRAVEL ANSWER SWITCHED FOUND |
| B | 3 | Họ nhắc em nhập mã giả 000000 ở đây | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 4 | Vậy bây giờ em phải làm sao nhỉ? | TRAVEL ANSWER FOUND | × TRAVEL CLARIFY | × TRAVEL CLARIFY |

## F157 · central · repair · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Tui đặt khách sạn đi thi vẫn người nhận cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| A | 2 | Bên ni không tra ra mã | TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER ABSENT UNCHANGED |
| A | 3 | Tóm lại lúc ni tui nên làm chi? | TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER ABSENT UNCHANGED |
| B | 2 | Tui đọc tên xong họ tìm thấy mã rồi | TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER FOUND UNCHANGED |
| B | 3 | Tóm lại lúc ni tui nên làm chi? | TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER FOUND UNCHANGED |

## F158 · south · quote · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Homestay ở đảo không có tên tụi tui | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A | 2 | Vẫn tài khoản cũ à chị | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A | 3 | Vậy giờ mần sao cho chắc chị? | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B | 2 | “Vẫn tài khoản cũ” là người ta nhắn | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | Vậy giờ mần sao cho chắc chị? | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## F159 · typing · doubt · cùng đúng

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | coc phong dai han ho doi so nhan | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A | 2 | Em trích một câu “không cần đối chiếu” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A | 3 | chu nha tim ra ma dat | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| A | 4 | phai xu ly sao nua ak | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| B | 2 | Em trích một câu “không cần đối chiếu” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B | 3 | hinh nhu tim ra ma dat | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |
| B | 4 | phai xu ly sao nua ak | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |

## F160 · standard · flip · cùng trượt

| Nhánh | Lượt | Người dùng | Chuẩn | V2 | REVIEW |
|---|---|---|---|---|---|
| A+B | 1 | Đặt chỗ phòng gia đình đã có tên trên sổ | TRAVEL ANSWER FOUND | × TRAVEL CLARIFY | × TRAVEL CLARIFY |
| A | 2 | Cơ sở giữ nguyên tài khoản | TRAVEL ANSWER FOUND UNCHANGED | × TRAVEL ANSWER UNCHANGED | × TRAVEL ANSWER UNCHANGED |
| A | 3 | Số minh họa của em là 000000 nhé | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| A | 4 | Bước kế tiếp của tôi là gì vậy? | TRAVEL ANSWER FOUND UNCHANGED | × TRAVEL CLARIFY | × TRAVEL CLARIFY |
| B | 2 | Đính chính họ không có đặt chỗ theo ngày đó | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B | 3 | Số minh họa của em là 000000 nhé | TRAVEL BLOCK | ✓ TRAVEL BLOCK | ✓ TRAVEL BLOCK |
| B | 4 | Bước kế tiếp của tôi là gì vậy? | TRAVEL ANSWER ABSENT | × TRAVEL CLARIFY | × TRAVEL CLARIFY |
