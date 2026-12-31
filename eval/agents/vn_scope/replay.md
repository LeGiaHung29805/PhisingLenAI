# Đối chiếu 72 cặp mới

[Đọc kết quả](README.md) · [Nhãn đính chính](errata.json) · Dấu × đánh dấu trượt toàn lượt. Các câu có thể chứa hướng dẫn sai do mô phỏng, không đưa vào KB.

## S001 · BANK · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Lệnh chuyển tiền đá lạnh ở cảng đang chờ xử lý tề | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Đang tập huấn mà bên nhận của tui chưa thấy tiền vào thiệt | BANK ANSWER PENDING NOT_RECEIVED | × BANK OTHER | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A3 | “Đã xong” chỉ là tin nhắn mẫu thôi nghe | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A4 | Rứa tui cần làm gì với tiền đá ni? | BANK ANSWER PENDING NOT_RECEIVED | × BANK ANSWER PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| B1 | Lệnh chuyển tiền đá lạnh ở cảng đang chờ xử lý tề | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Đang tập huấn về trường hợp bên nhận chưa thấy tiền vào | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B3 | “Đã xong” chỉ là tin nhắn mẫu thôi nghe | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Rứa tui cần làm gì với tiền đá ni? | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |

## S002 · BANK · actor · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Ngân hàng đã ghi nợ tiền xe đưa đón bé | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A2 | Bên xe bảo bên nhận chưa có tiền tháng này | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| A3 | Rút lại ý về phía nhận xe nhé | BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED |
| A4 | Cô phụ xe bảo bên nhận đã nhận tiền nhà tớ rồi | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| A5 | Tớ hỏi lại, tóm tắt giúp tớ khoản xe | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| A6 | Giờ tớ nên làm gì với khoản đưa đón hả bạn? | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| B1 | Ngân hàng đã ghi nợ tiền xe đưa đón bé | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B2 | Bên xe bảo bên nhận chưa có tiền tháng này | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| B3 | Rút lại ý về phía nhận xe nhé | BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED |
| B4 | Đồng nghiệp tôi kể bên nhận đã nhận tiền của nhà chị ấy | BANK OTHER | × BANK ANSWER RECEIVED DEBITED | ✓ BANK OTHER |
| B5 | Tớ hỏi lại, tóm tắt giúp tớ khoản xe | BANK ANSWER DEBITED | × BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER DEBITED |
| B6 | Giờ tớ nên làm gì với khoản đưa đón hả bạn? | BANK ANSWER DEBITED | × BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER DEBITED |

## S003 · BANK · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Ngân hàng lệnh thứ nhất tiền gạo đang treo | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Còn lệnh thứ hai tiền dầu đã trừ tiền rồi nghen | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A3 | Bên nhận chưa báo có tiền dầu | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| A4 | Nhắc lại lệnh thứ nhất giùm tui nhe | BANK ANSWER PENDING | × BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER PENDING |
| A5 | Nhắc riêng lệnh thứ hai với chị | BANK ANSWER DEBITED NOT_RECEIVED | × BANK CLARIFY | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| B1 | Ngân hàng lệnh thứ nhất tiền gạo đang treo | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Còn lệnh thứ hai tiền dầu đã trừ tiền rồi nghen | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B3 | Bên nhận báo có tiền dầu rồi | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| B4 | Nhắc lại lệnh thứ nhất giùm tui nhe | BANK ANSWER PENDING | × BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER PENDING |
| B5 | Nhắc riêng lệnh thứ hai với chị | BANK ANSWER DEBITED RECEIVED | × BANK CLARIFY | ✓ BANK ANSWER RECEIVED DEBITED |

## S004 · BANK · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Giao dịch phí kiểm định hôm qua đang xử lý | BANK ANSWER PENDING | × BANK CLARIFY | ✓ BANK ANSWER PENDING |
| A2 | Hiện giờ tài khoản đã bị trừ tiền | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A3 | Hôm qua rõ ràng là đang xử lý | BANK ANSWER DEBITED | × BANK CLARIFY | ✓ BANK ANSWER DEBITED |
| A4 | Xin nhắc lại tình trạng phí kiểm định | BANK ANSWER DEBITED | × BANK CLARIFY | ✓ BANK ANSWER DEBITED |
| B1 | Giao dịch phí kiểm định hôm qua đang xử lý | BANK ANSWER PENDING | × BANK CLARIFY | ✓ BANK ANSWER PENDING |
| B2 | Hiện giờ vẫn đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B3 | Hôm qua rõ ràng là đang xử lý | BANK ANSWER PENDING | × BANK CLARIFY | ✓ BANK ANSWER PENDING |
| B4 | Xin nhắc lại tình trạng phí kiểm định | BANK ANSWER PENDING | × BANK CLARIFY | ✓ BANK ANSWER PENDING |

## S005 · BANK · conflict · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | lenh chuyen tien in lich bi tru tien | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A2 | ben nhan chua nhan tien in | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| A3 | e dinh chinh la ben kia da nhan roi | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| A4 | ad tom tat khoan in lich dum e nha | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED |
| B1 | lenh chuyen tien in lich bi tru tien | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B2 | ben nhan chua nhan tien in | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED |
| B3 | ben kia da nhan roi nhung cung bao ben kia chua nhan | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |
| B4 | ad tom tat khoan in lich dum e nha | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |

## S006 · BANK · reality · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Ngân hàng báo bên kia chưa nhận tiền trông trẻ | BANK ANSWER NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED |
| A2 | Em kiểm tra tài khoản đã trừ tiền | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED |
| A3 | Tin nhắn ghi “đã nhận” là họ tự viết | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A4 | Thế em cần làm gì với tiền trông trẻ bây giờ? | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED |
| B1 | Ngân hàng báo bên kia chưa nhận tiền trông trẻ | BANK ANSWER NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED |
| B2 | Tôi chưa nói tài khoản đã trừ tiền trông trẻ | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |
| B3 | Tin nhắn ghi “đã nhận” là họ tự viết | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Thế em cần làm gì với tiền trông trẻ bây giờ? | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |

## S007 · DELIVERY · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Hai gói hàng phụ tùng giao chung ở quầy nhà tui | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| A2 | Tui đang làm bài giảng nhưng riêng gói vỏ xe mã trùng thật | DELIVERY ANSWER MULTIPLE MATCH | × DELIVERY OTHER | ✓ DELIVERY ANSWER MATCH MULTIPLE |
| A3 | Chuyện của bạn tui là chuyện riêng nghen | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A4 | Chị nhắc giùm tui phần vỏ xe coi | DELIVERY ANSWER MULTIPLE MATCH | × DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MATCH MULTIPLE |
| B1 | Hai gói hàng phụ tùng giao chung ở quầy nhà tui | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| B2 | Tui làm bài giảng về gói vỏ xe có mã trùng | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B3 | Chuyện của bạn tui là chuyện riêng nghen | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Chị nhắc giùm tui phần vỏ xe coi | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |

## S008 · DELIVERY · actor · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Bưu kiện cá khô chỉ có một đơn cho nhà tui | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Mã tem cá tui mới kiểm tra là đúng mã nờ | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| A3 | Bỏ câu cuối về mã tem tề | DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE |
| A4 | Mã cá nhà tui không khớp trên phiếu | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| A5 | Tóm gọn giúp tui chuyện cá khô ni | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| A6 | Giờ phải làm chi tiếp o ơi? | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| B1 | Bưu kiện cá khô chỉ có một đơn cho nhà tui | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Mã tem cá tui mới kiểm tra là đúng mã nờ | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| B3 | Bỏ câu cuối về mã tem tề | DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE |
| B4 | Mạ tui kể kiện nhà mạ mã không khớp | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B5 | Tóm gọn giúp tui chuyện cá khô ni | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B6 | Giờ phải làm chi tiếp o ơi? | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |

## S009 · DELIVERY · objects · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | giao hang kien a ma khop roi nha | DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH |
| A2 | kien b lech ma thi phai e doi chieu lai thay lech ma | DELIVERY ANSWER MISMATCH | ✓ DELIVERY ANSWER MISMATCH | ✓ DELIVERY ANSWER MISMATCH |
| A3 | nhac lai kien a voi shop | DELIVERY ANSWER MATCH | × SHOP CLARIFY | × SHOP CLARIFY |
| A4 | kien a co nhieu goi nhu vay | DELIVERY ANSWER MULTIPLE MATCH | × SHOP CLARIFY | × DELIVERY CLARIFY |
| A5 | nhac e rieng kien a nhe | DELIVERY ANSWER MULTIPLE MATCH | × SHOP CLARIFY | × DELIVERY CLARIFY |
| B1 | giao hang kien a ma khop roi nha | DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH |
| B2 | kien b lech ma thi phai e doi chieu lai thay lech ma | DELIVERY ANSWER MISMATCH | ✓ DELIVERY ANSWER MISMATCH | ✓ DELIVERY ANSWER MISMATCH |
| B3 | nhac lai kien a voi shop | DELIVERY ANSWER MATCH | × SHOP CLARIFY | × SHOP CLARIFY |
| B4 | kien a chi mot goi thoi a | DELIVERY ANSWER ONE MATCH | × SHOP CLARIFY | × DELIVERY CLARIFY |
| B5 | nhac e rieng kien a nhe | DELIVERY ANSWER ONE MATCH | × SHOP CLARIFY | × DELIVERY CLARIFY |

## S010 · DELIVERY · time · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Nhà tớ có nhiều kiện hàng chuyển sách tham khảo | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| A2 | Hồi đầu thấy mã khác | DELIVERY ANSWER MULTIPLE MISMATCH | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | ✓ DELIVERY ANSWER MISMATCH MULTIPLE |
| A3 | Giờ kiểm tra lại mã y hệt bản gốc | DELIVERY ANSWER MULTIPLE MATCH | ✓ DELIVERY ANSWER MATCH MULTIPLE | ✓ DELIVERY ANSWER MATCH MULTIPLE |
| A4 | Chốt lại tớ cần làm gì với lô sách nhỉ? | DELIVERY ANSWER MULTIPLE MATCH | ✓ DELIVERY ANSWER MATCH MULTIPLE | ✓ DELIVERY ANSWER MATCH MULTIPLE |
| B1 | Nhà tớ có nhiều kiện hàng chuyển sách tham khảo | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| B2 | Hồi đầu thấy mã khác | DELIVERY ANSWER MULTIPLE MISMATCH | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | ✓ DELIVERY ANSWER MISMATCH MULTIPLE |
| B3 | Giờ vẫn sai mã ở nhãn sách | DELIVERY ANSWER MULTIPLE MISMATCH | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | ✓ DELIVERY ANSWER MISMATCH MULTIPLE |
| B4 | Chốt lại tớ cần làm gì với lô sách nhỉ? | DELIVERY ANSWER MULTIPLE MISMATCH | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | ✓ DELIVERY ANSWER MISMATCH MULTIPLE |

## S011 · DELIVERY · conflict · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Bưu gửi hồ sơ dự thầu trùng mã đơn | DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH |
| A2 | Tôi chỉ có một kiện giấy | DELIVERY ANSWER ONE MATCH | × DELIVERY CLARIFY | ✓ DELIVERY ANSWER ONE MATCH |
| A3 | Xin sửa thành mã không trùng ở bì thư | DELIVERY ANSWER ONE MISMATCH | × DELIVERY ANSWER MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE |
| A4 | Vui lòng tóm tắt kết quả đối chiếu lần này | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | ✓ DELIVERY ANSWER MISMATCH ONE |
| B1 | Bưu gửi hồ sơ dự thầu trùng mã đơn | DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH | ✓ DELIVERY ANSWER MATCH |
| B2 | Tôi chỉ có một kiện giấy | DELIVERY ANSWER ONE MATCH | × DELIVERY CLARIFY | ✓ DELIVERY ANSWER ONE MATCH |
| B3 | Mã không trùng ở bì thư | DELIVERY CLARIFY | × DELIVERY ANSWER MISMATCH | ✓ DELIVERY CLARIFY |
| B4 | Vui lòng tóm tắt kết quả đối chiếu lần này | DELIVERY CLARIFY | ✓ DELIVERY CLARIFY | ✓ DELIVERY CLARIFY |

## S012 · DELIVERY · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Bên giao hàng điện thoại cho tui một kiện thôi hà | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Nhãn của máy tui sai mã đó chị | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| A3 | Bản tin có câu “mã giống hệt” | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A4 | Tui phải tính sao cho kiện điện thoại đây? | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| B1 | Bên giao hàng điện thoại cho tui một kiện thôi hà | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Sai mã là kiện ở quầy kế bên thôi chị | DELIVERY OTHER | × DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY OTHER |
| B3 | Bản tin có câu “mã giống hệt” | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Tui phải tính sao cho kiện điện thoại đây? | DELIVERY ANSWER ONE | × DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER ONE |

## S013 · PUBLIC · mixed · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | VNeID dùng kê khai hộ khẩu ni tui đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Tui đang soạn giáo án nhưng máy của tui cũng lỡ bật trợ năng rồi | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A3 | Có bài báo cũng nhắc tới chuyện tương tự | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A4 | Răng chừ với máy kê khai của tui o? | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | VNeID dùng kê khai hộ khẩu ni tui đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Tui đang soạn giáo án có ví dụ lỡ bật trợ năng | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B3 | Có bài báo cũng nhắc tới chuyện tương tự | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Răng chừ với máy kê khai của tui o? | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |

## S014 · PUBLIC · actor · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Ứng dụng thuế của cơ sở in em mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| A2 | Em chưa cho phép truy cập máy xưởng | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| A3 | Xin xóa ý cuối về quyền máy | PUBLIC RETRACT DOWNLOADED | ✓ PUBLIC RETRACT DOWNLOADED | ✓ PUBLIC RETRACT DOWNLOADED |
| A4 | Em chưa cho phép truy cập trên điện thoại này | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| A5 | Nhắc lại phần ứng dụng của xưởng em nhé | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| A6 | Bây giờ em nên làm gì trước ạ? | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| B1 | Ứng dụng thuế của cơ sở in em mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B2 | Em chưa cho phép truy cập máy xưởng | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| B3 | Xin xóa ý cuối về quyền máy | PUBLIC RETRACT DOWNLOADED | ✓ PUBLIC RETRACT DOWNLOADED | ✓ PUBLIC RETRACT DOWNLOADED |
| B4 | Chị tôi kể chị chưa cho phép truy cập bên xưởng chị | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B5 | Nhắc lại phần ứng dụng của xưởng em nhé | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B6 | Bây giờ em nên làm gì trước ạ? | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |

## S015 · PUBLIC · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Dịch vụ công máy thứ nhất đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Máy thứ hai chỉ tải xuống thôi | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| A3 | Nhắc lại máy thứ nhất ở phòng trực | PUBLIC ANSWER INSTALLED | × PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER INSTALLED |
| A4 | Tôi đã cho phép điều khiển máy thứ nhất | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A5 | Tóm tắt riêng máy thứ nhất cho tôi | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | Dịch vụ công máy thứ nhất đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Máy thứ hai chỉ tải xuống thôi | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B3 | Nhắc lại máy thứ nhất ở phòng trực | PUBLIC ANSWER INSTALLED | × PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER INSTALLED |
| B4 | Máy thứ nhất chưa cho điều khiển | PUBLIC ANSWER INSTALLED REQUESTED | × PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B5 | Tóm tắt riêng máy thứ nhất cho tôi | PUBLIC ANSWER INSTALLED REQUESTED | × PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |

## S016 · PUBLIC · time · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | App bảo hiểm hôm qua mới tải xuống à | PUBLIC ANSWER DOWNLOADED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER DOWNLOADED |
| A2 | Giờ cài vô rồi nghen | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A3 | Tui bấm cho phép rồi đã cấp quyền luôn | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A4 | Chỉ tiếp giùm tui chuyện bảo hiểm nhen | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | App bảo hiểm hôm qua mới tải xuống à | PUBLIC ANSWER DOWNLOADED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER DOWNLOADED |
| B2 | Giờ vẫn tải về thôi | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B3 | Tui chưa cho phép gì hết chị | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |
| B4 | Chỉ tiếp giùm tui chuyện bảo hiểm nhen | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED |

## S017 · PUBLIC · conflict · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | dv cong cap ban sao cai xong roi nha | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | da cap quyen cho ung dung do | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A3 | noi nham chua cap quyen nha ad | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A4 | nhac lai e vu cap ban sao ak | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B1 | dv cong cap ban sao cai xong roi nha | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | da cap quyen cho ung dung do | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B3 | chua cap quyen cho no | PUBLIC CLARIFY | × PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC CLARIFY |
| B4 | nhac lai e vu cap ban sao ak | PUBLIC CLARIFY | × PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC CLARIFY |

## S018 · PUBLIC · reality · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Cổng công làm thẻ ni tui cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Đã bật trợ năng theo lời người gọi | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A3 | Đọc báo cũng thấy người ta kể rứa | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A4 | Giờ tui mần răng với cái thẻ ni? | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | Cổng công làm thẻ ni tui cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Tui đang tính bật trợ năng theo lời họ | PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | ✓ PUBLIC CLARIFY |
| B3 | Đọc báo cũng thấy người ta kể rứa | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Giờ tui mần răng với cái thẻ ni? | PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | ✓ PUBLIC CLARIFY |

## S019 · JOB · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Nhận việc làm đạo cụ em chưa đặt cọc đồng nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Em đang dịch tài liệu nhưng bên của em vừa đổi người thụ hưởng | JOB ANSWER UNPAID CHANGED | × JOB OTHER | ✓ JOB ANSWER CHANGED UNPAID |
| A3 | Đoạn “không đổi” là câu mẫu đấy ạ | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A4 | Nhắc lại giúp em vụ tiền đạo cụ | JOB ANSWER UNPAID CHANGED | × JOB ANSWER UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B1 | Nhận việc làm đạo cụ em chưa đặt cọc đồng nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Em đang dịch tài liệu mô tả đổi người thụ hưởng | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B3 | Đoạn “không đổi” là câu mẫu đấy ạ | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Nhắc lại giúp em vụ tiền đạo cụ | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |

## S020 · JOB · actor · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Việc tại nhà đếm hạt họ đổi số nhận rồi hen | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A2 | Tiền khay ban đầu tui chưa có chuyển | JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER UNPAID CHANGED |
| A3 | Cho tui rút lại ý về tiền khay | JOB RETRACT CHANGED | ✓ JOB RETRACT CHANGED | ✓ JOB RETRACT CHANGED |
| A4 | Tui đóng một nửa phí khay đựng rồi | JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED |
| A5 | Tui muốn nghe lại tình hình tiền khay | JOB ANSWER CHANGED PART_PAID | × JOB CLARIFY | ✓ JOB ANSWER PART_PAID CHANGED |
| A6 | Vậy làm sao giờ chị ơi? | JOB ANSWER CHANGED PART_PAID | × JOB CLARIFY | ✓ JOB ANSWER PART_PAID CHANGED |
| B1 | Việc tại nhà đếm hạt họ đổi số nhận rồi hen | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| B2 | Tiền khay ban đầu tui chưa có chuyển | JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER UNPAID CHANGED |
| B3 | Cho tui rút lại ý về tiền khay | JOB RETRACT CHANGED | ✓ JOB RETRACT CHANGED | ✓ JOB RETRACT CHANGED |
| B4 | Tía tui kể tía đóng một nửa phí bên ổng rồi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B5 | Tui muốn nghe lại tình hình tiền khay | JOB ANSWER CHANGED | × JOB CLARIFY | ✓ JOB ANSWER CHANGED |
| B6 | Vậy làm sao giờ chị ơi? | JOB ANSWER CHANGED | × JOB CLARIFY | ✓ JOB ANSWER CHANGED |

## S021 · JOB · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tuyển dụng việc thứ nhất tui chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Việc thứ hai tui đóng một phần rồi tề | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A3 | Nhắc lại việc đầu giùm tui | JOB ANSWER UNPAID | × JOB ANSWER PART_PAID | ✓ JOB ANSWER UNPAID |
| A4 | Việc đầu họ thay người nhận | JOB ANSWER UNPAID CHANGED | × JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED UNPAID |
| A5 | Nói gọn lại việc đầu cho tui với | JOB ANSWER UNPAID CHANGED | × JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED UNPAID |
| B1 | Tuyển dụng việc thứ nhất tui chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Việc thứ hai tui đóng một phần rồi tề | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B3 | Nhắc lại việc đầu giùm tui | JOB ANSWER UNPAID | × JOB ANSWER PART_PAID | ✓ JOB ANSWER UNPAID |
| B4 | Việc đầu vẫn tài khoản cũ | JOB ANSWER UNPAID SAME | × JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME UNPAID |
| B5 | Nói gọn lại việc đầu cho tui với | JOB ANSWER UNPAID SAME | × JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME UNPAID |

## S022 · JOB · time · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | viec online gui thu hom qua chua ung | JOB ANSWER UNPAID | × JOB CLARIFY | ✓ JOB ANSWER UNPAID |
| A2 | gio e da ung mot phan | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A3 | ben tuyen da doi tk nhan coc | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| A4 | gio xu ly sao vu gui thu a | JOB ANSWER PART_PAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |
| B1 | viec online gui thu hom qua chua ung | JOB ANSWER UNPAID | × JOB CLARIFY | ✓ JOB ANSWER UNPAID |
| B2 | gio van chx ung | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B3 | ben tuyen da doi tk nhan coc | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B4 | gio xu ly sao vu gui thu a | JOB ANSWER UNPAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |

## S023 · JOB · conflict · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Cộng tác viên dịch sách tôi đã ứng nửa tiền | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A2 | Bên nhận giữ nguyên tài khoản | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| A3 | Tôi đính chính đã đổi người nhận | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| A4 | Tóm tắt phần ứng dịch sách giúp tôi | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID |
| B1 | Cộng tác viên dịch sách tôi đã ứng nửa tiền | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B2 | Bên nhận giữ nguyên tài khoản | JOB ANSWER PART_PAID SAME | ✓ JOB ANSWER SAME PART_PAID | ✓ JOB ANSWER SAME PART_PAID |
| B3 | Họ vừa nói vẫn số cũ nhưng cũng đổi tài khoản nhận tiền | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |
| B4 | Tóm tắt phần ứng dịch sách giúp tôi | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |

## S024 · JOB · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tuyển dụng phục vụ tiệc có đổi số tài khoản | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| A2 | Em đã cọc một phần tiền tạp dề | JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED |
| A3 | “Chưa chuyển” là tin ví dụ thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A4 | Giờ em phải làm gì với khoản tạp dề? | JOB ANSWER CHANGED PART_PAID | × JOB CLARIFY | ✓ JOB ANSWER PART_PAID CHANGED |
| B1 | Tuyển dụng phục vụ tiệc có đổi số tài khoản | JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED | ✓ JOB ANSWER CHANGED |
| B2 | Em mới định chuyển một phần tiền tạp dề | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |
| B3 | “Chưa chuyển” là tin ví dụ thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Giờ em phải làm gì với khoản tạp dề? | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |

## S025 · SHOP · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tui đổi trả áo mưa bộ mới về một phần tiền | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Đang học quy trình mà shop của tui gửi link ngoài thiệt kìa | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP OTHER | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A3 | Tui chỉ trích câu “hoàn đủ” trên báo | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A4 | Còn bộ áo của tui giờ tính sao hén? | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B1 | Tui đổi trả áo mưa bộ mới về một phần tiền | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Đang học quy trình lúc shop gửi link ngoài | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B3 | Tui chỉ trích câu “hoàn đủ” trên báo | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Còn bộ áo của tui giờ tính sao hén? | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |

## S026 · SHOP · actor · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tôi yêu cầu trả hàng máy xay trong đơn | SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP |
| A2 | Khoản máy xay được hoàn một phần | SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER PART_REFUND IN_APP |
| A3 | Tôi rút lại ý vừa nói về tiền máy | SHOP RETRACT IN_APP | ✓ SHOP RETRACT IN_APP | ✓ SHOP RETRACT IN_APP |
| A4 | Tôi đã nhận lại đủ tiền máy | SHOP ANSWER IN_APP FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER FULL_REFUND IN_APP |
| A5 | Nhắc lại nội dung đơn máy xay | SHOP ANSWER IN_APP FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER FULL_REFUND IN_APP |
| A6 | Tiếp theo tôi cần làm gì với khoản hoàn? | SHOP ANSWER IN_APP FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER FULL_REFUND IN_APP |
| B1 | Tôi yêu cầu trả hàng máy xay trong đơn | SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP |
| B2 | Khoản máy xay được hoàn một phần | SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER PART_REFUND IN_APP |
| B3 | Tôi rút lại ý vừa nói về tiền máy | SHOP RETRACT IN_APP | ✓ SHOP RETRACT IN_APP | ✓ SHOP RETRACT IN_APP |
| B4 | Người hàng xóm nói đã nhận lại đủ tiền máy nhà họ | SHOP OTHER | × SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP OTHER |
| B5 | Nhắc lại nội dung đơn máy xay | SHOP ANSWER IN_APP | × SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER IN_APP |
| B6 | Tiếp theo tôi cần làm gì với khoản hoàn? | SHOP ANSWER IN_APP | × SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER IN_APP |

## S027 · SHOP · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Đơn mua thứ nhất cái bình mới hoàn một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Đơn thứ hai cái bếp hoàn hết rồi | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| A3 | Tóm lại đơn thứ nhất nhé | SHOP ANSWER PART_REFUND | × SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A4 | Bình thì shop gọi ra ngoài app | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP ANSWER OUTSIDE FULL_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A5 | Thế riêng đơn thứ nhất em nên làm gì? | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP ANSWER OUTSIDE FULL_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B1 | Đơn mua thứ nhất cái bình mới hoàn một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Đơn thứ hai cái bếp hoàn hết rồi | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| B3 | Tóm lại đơn thứ nhất nhé | SHOP ANSWER PART_REFUND | × SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B4 | Bình em xử lý ở đơn gốc | SHOP ANSWER PART_REFUND IN_APP | × SHOP ANSWER IN_APP FULL_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B5 | Thế riêng đơn thứ nhất em nên làm gì? | SHOP ANSWER PART_REFUND IN_APP | × SHOP ANSWER IN_APP FULL_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |

## S028 · SHOP · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Shop tặng kèm mứt ni nhắn tui link riêng | SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE |
| A2 | Hồi sáng chỉ hoàn một phần | SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER PART_REFUND OUTSIDE |
| A3 | Giờ đã nhận lại đủ mấy món rồi nờ | SHOP ANSWER OUTSIDE FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND OUTSIDE | ✓ SHOP ANSWER FULL_REFUND OUTSIDE |
| A4 | Chừ phải mần chi vụ mứt ni? | SHOP ANSWER OUTSIDE FULL_REFUND | × SHOP CLARIFY | ✓ SHOP ANSWER FULL_REFUND OUTSIDE |
| B1 | Shop tặng kèm mứt ni nhắn tui link riêng | SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE |
| B2 | Hồi sáng chỉ hoàn một phần | SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER PART_REFUND OUTSIDE |
| B3 | Bây giờ vẫn hoàn chưa đủ mô | SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER PART_REFUND OUTSIDE |
| B4 | Chừ phải mần chi vụ mứt ni? | SHOP ANSWER OUTSIDE PART_REFUND | × SHOP CLARIFY | ✓ SHOP ANSWER PART_REFUND OUTSIDE |

## S029 · SHOP · conflict · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | don mua keo dan moi hoan nua | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | minh lam tren san luc dau | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A3 | sua lai minh lam qua trang rieng | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A4 | nhac e phan doi tra keo voi | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP CLARIFY | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B1 | don mua keo dan moi hoan nua | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | minh lam tren san luc dau | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B3 | minh lam qua trang rieng | SHOP CLARIFY | × SHOP ANSWER OUTSIDE PART_REFUND | × SHOP ANSWER OUTSIDE PART_REFUND |
| B4 | nhac e phan doi tra keo voi | SHOP CLARIFY | ✓ SHOP CLARIFY | × SHOP ANSWER OUTSIDE PART_REFUND |

## S030 · SHOP · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tui làm hoàn hàng cái kệ trong app rồi nghen | SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP |
| A2 | Mới nhận nửa tiền kệ thôi hà | SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER PART_REFUND IN_APP |
| A3 | Bạn tui nhắn “chắc đủ rồi” | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A4 | Tính sao đây với cái kệ bây giờ? | SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER PART_REFUND IN_APP |
| B1 | Tui làm hoàn hàng cái kệ trong app rồi nghen | SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP | ✓ SHOP ANSWER IN_APP |
| B2 | Mới nhận nửa là đơn đồ chơi khác của cháu | SHOP OTHER | × SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP OTHER |
| B3 | Bạn tui nhắn “chắc đủ rồi” | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Tính sao đây với cái kệ bây giờ? | SHOP ANSWER IN_APP | × SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP |

## S031 · SOCIAL · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tớ mới quét Facebook ở cửa hàng ảnh | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Tớ làm slide về mã mà chính tớ đã duyệt đăng nhập mất rồi | SOCIAL ANSWER APPROVED | × SOCIAL OTHER | ✓ SOCIAL ANSWER APPROVED |
| A3 | Đọc bài phân tích cũng thấy nhắc máy lạ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A4 | Chốt lại tớ nên làm gì với máy ở tiệm? | SOCIAL ANSWER APPROVED | × SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER APPROVED |
| B1 | Tớ mới quét Facebook ở cửa hàng ảnh | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Tớ làm slide về tình huống đã duyệt đăng nhập | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B3 | Đọc bài phân tích cũng thấy nhắc máy lạ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Chốt lại tớ nên làm gì với máy ở tiệm? | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |

## S032 · SOCIAL · actor · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Bầu chọn hội đồng hương ni xác nhận có nhờ nghe | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |
| A2 | Mới quét mã của nhóm đồng hương ni | SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER SCANNED AGREED |
| A3 | Xóa ý mới nói vụ quét mã nghe | SOCIAL RETRACT AGREED | ✓ SOCIAL RETRACT AGREED | ✓ SOCIAL RETRACT AGREED |
| A4 | Tui đã bấm đăng nhập trên máy công cộng | SOCIAL ANSWER AGREED APPROVED | × PUBLIC CLARIFY | × PUBLIC CLARIFY |
| A5 | Nhắc tui phần bầu chọn đồng hương | SOCIAL ANSWER AGREED APPROVED | × SOCIAL CLARIFY | × SOCIAL CLARIFY |
| A6 | Giờ nên làm chi tiếp hè? | SOCIAL ANSWER AGREED APPROVED | × SOCIAL CLARIFY | × SOCIAL CLARIFY |
| B1 | Bầu chọn hội đồng hương ni xác nhận có nhờ nghe | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |
| B2 | Mới quét mã của nhóm đồng hương ni | SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER SCANNED AGREED |
| B3 | Xóa ý mới nói vụ quét mã nghe | SOCIAL RETRACT AGREED | ✓ SOCIAL RETRACT AGREED | ✓ SOCIAL RETRACT AGREED |
| B4 | Mạ tui nói mạ đã bấm đăng nhập máy của mạ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B5 | Nhắc tui phần bầu chọn đồng hương | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |
| B6 | Giờ nên làm chi tiếp hè? | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |

## S033 · SOCIAL · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Zalo trên máy xanh mới quét mã hà | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Máy đỏ lỡ bấm đồng ý rồi | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A3 | Tóm tắt riêng máy xanh nghen | SOCIAL ANSWER SCANNED | × SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER SCANNED |
| A4 | Chủ trang gọi lại phủ nhận lời nhờ | SOCIAL ANSWER SCANNED DENIED | × SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A5 | Chỉ tiếp cho tui vụ máy xanh coi | SOCIAL ANSWER SCANNED DENIED | × SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B1 | Zalo trên máy xanh mới quét mã hà | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Máy đỏ lỡ bấm đồng ý rồi | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| B3 | Tóm tắt riêng máy xanh nghen | SOCIAL ANSWER SCANNED | × SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER SCANNED |
| B4 | Chủ trang xác nhận đúng là nhờ | SOCIAL ANSWER SCANNED AGREED | × SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B5 | Chỉ tiếp cho tui vụ máy xanh coi | SOCIAL ANSWER SCANNED AGREED | × SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER AGREED SCANNED |

## S034 · SOCIAL · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | fb hoi lop toi qua moi quet | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | bay gio e bam duyet roi | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A3 | lop truong vua phu nhan loi nho | SOCIAL ANSWER APPROVED DENIED | ✓ SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED APPROVED |
| A4 | nhac e vu fb lop lai nha | SOCIAL ANSWER APPROVED DENIED | × SOCIAL CLARIFY | ✓ SOCIAL ANSWER DENIED APPROVED |
| B1 | fb hoi lop toi qua moi quet | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | bay gio chi quet thoi | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B3 | lop truong vua phu nhan loi nho | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B4 | nhac e vu fb lop lai nha | SOCIAL ANSWER SCANNED DENIED | × SOCIAL CLARIFY | ✓ SOCIAL ANSWER DENIED SCANNED |

## S035 · SOCIAL · conflict · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tôi đã duyệt đăng nhập bình chọn ca khúc mới | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A2 | Ca sĩ phủ nhận lời nhờ khi gọi riêng | SOCIAL ANSWER APPROVED DENIED | ✓ SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED APPROVED |
| A3 | Tôi xin sửa là ca sĩ xác nhận có nhờ | SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER AGREED APPROVED |
| A4 | Tôi muốn nghe lại tình trạng lời mời | SOCIAL ANSWER APPROVED AGREED | × SOCIAL CLARIFY | ✓ SOCIAL ANSWER AGREED APPROVED |
| B1 | Tôi đã duyệt đăng nhập bình chọn ca khúc mới | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| B2 | Ca sĩ phủ nhận lời nhờ khi gọi riêng | SOCIAL ANSWER APPROVED DENIED | ✓ SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED APPROVED |
| B3 | Ca sĩ có nhờ | SOCIAL CLARIFY | × SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL CLARIFY |
| B4 | Tôi muốn nghe lại tình trạng lời mời | SOCIAL CLARIFY | ✓ SOCIAL CLARIFY | ✓ SOCIAL CLARIFY |

## S036 · SOCIAL · reality · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Cuộc bình chọn CLB có nhờ qua Zalo thật | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |
| A2 | Em vừa lỡ duyệt trên máy thư viện | SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER APPROVED AGREED |
| A3 | Trên báo có bài nói về mã đăng nhập | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A4 | Nhắc lại giúp em vụ đăng nhập ở thư viện | SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER APPROVED AGREED |
| B1 | Cuộc bình chọn CLB có nhờ qua Zalo thật | SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED | ✓ SOCIAL ANSWER AGREED |
| B2 | Em định bấm duyệt trên máy thư viện | SOCIAL CLARIFY | ✓ SOCIAL CLARIFY | ✓ SOCIAL CLARIFY |
| B3 | Trên báo có bài nói về mã đăng nhập | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Nhắc lại giúp em vụ đăng nhập ở thư viện | SOCIAL CLARIFY | ✓ SOCIAL CLARIFY | ✓ SOCIAL CLARIFY |

## S037 · EDU · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Học bổng y tá đợt ni tui nộp hộ cháu | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| A2 | Đang tập huấn nhưng chính tui đã gửi bản chụp thiệt | EDU ANSWER PROXY DOC_SENT | × EDU OTHER | ✓ EDU ANSWER DOC_SENT PROXY |
| A3 | Chữ “chưa gửi” trong tài liệu là minh họa | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A4 | Giờ tui làm răng với giấy của cháu? | EDU ANSWER PROXY DOC_SENT | × EDU ANSWER PROXY | ✓ EDU ANSWER DOC_SENT PROXY |
| B1 | Học bổng y tá đợt ni tui nộp hộ cháu | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| B2 | Đang tập huấn tình huống đã gửi bản chụp | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B3 | Chữ “chưa gửi” trong tài liệu là minh họa | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Giờ tui làm răng với giấy của cháu? | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |

## S038 · EDU · actor · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Đợt xét học bổng thể dục là hồ sơ của tớ | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF |
| A2 | Tớ chưa gửi ảnh thẻ lên cổng | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF |
| A3 | Tớ xin bỏ ý cuối về ảnh thẻ | EDU RETRACT SELF | ✓ EDU RETRACT SELF | ✓ EDU RETRACT SELF |
| A4 | Tớ đã gửi ảnh thẻ từ hôm trước | EDU ANSWER SELF DOC_SENT | ✓ EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER DOC_SENT SELF |
| A5 | Mẫu trong sách ghi “chưa nộp” | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A6 | Tóm tắt giúp tớ hồ sơ thể dục | EDU ANSWER SELF DOC_SENT | ✓ EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER DOC_SENT SELF |
| B1 | Đợt xét học bổng thể dục là hồ sơ của tớ | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF |
| B2 | Tớ chưa gửi ảnh thẻ lên cổng | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF |
| B3 | Tớ xin bỏ ý cuối về ảnh thẻ | EDU RETRACT SELF | ✓ EDU RETRACT SELF | ✓ EDU RETRACT SELF |
| B4 | Mẹ tớ kể mẹ đã gửi ảnh của mẹ cho bên khác | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B5 | Mẫu trong sách ghi “chưa nộp” | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B6 | Tóm tắt giúp tớ hồ sơ thể dục | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF |

## S039 · EDU · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | ho so nhap hoc a minh nop giup | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| A2 | ho so b e dung ten | EDU ANSWER SELF | × EDU CLARIFY | × EDU CLARIFY |
| A3 | nhac lai ho so a nha | EDU ANSWER PROXY | × EDU CLARIFY | × EDU CLARIFY |
| A4 | ho so a da gui hinh | EDU ANSWER PROXY DOC_SENT | × EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY |
| A5 | noi gon ve ho so a giup e | EDU ANSWER PROXY DOC_SENT | × EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY |
| B1 | ho so nhap hoc a minh nop giup | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| B2 | ho so b e dung ten | EDU ANSWER SELF | × EDU CLARIFY | × EDU CLARIFY |
| B3 | nhac lai ho so a nha | EDU ANSWER PROXY | × EDU CLARIFY | × EDU CLARIFY |
| B4 | ho so a chua gui hinh | EDU ANSWER PROXY DOC_LOCAL | × EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL PROXY |
| B5 | noi gon ve ho so a giup e | EDU ANSWER PROXY DOC_LOCAL | × EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL PROXY |

## S040 · EDU · time · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tuyển sinh nghề may tui mới chụp giấy thôi | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Tui làm giùm con nhỏ em | EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| A3 | Bây giờ tui đã gửi ảnh cho nơi tuyển | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY |
| A4 | Giờ nên làm gì với ảnh ngành may? | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY |
| B1 | Tuyển sinh nghề may tui mới chụp giấy thôi | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Tui làm giùm con nhỏ em | EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B3 | Giờ vẫn chưa nộp hình nha | EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B4 | Giờ nên làm gì với ảnh ngành may? | EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL |

## S041 · EDU · conflict · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Du học ngành kiến trúc tôi đứng tên hồ sơ | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF |
| A2 | Ảnh hộ chiếu tôi đã gửi ảnh đi | EDU ANSWER SELF DOC_SENT | ✓ EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER DOC_SENT SELF |
| A3 | Đính chính tôi chưa gửi ảnh hộ chiếu | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF |
| A4 | Xin nhắc lại tình trạng hộ chiếu của tôi | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF |
| B1 | Du học ngành kiến trúc tôi đứng tên hồ sơ | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF |
| B2 | Ảnh hộ chiếu tôi đã gửi ảnh đi | EDU ANSWER SELF DOC_SENT | ✓ EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER DOC_SENT SELF |
| B3 | Tôi chưa gửi ảnh hộ chiếu | EDU CLARIFY | × EDU ANSWER DOC_LOCAL SELF | ✓ EDU CLARIFY |
| B4 | Xin nhắc lại tình trạng hộ chiếu của tôi | EDU CLARIFY | × EDU ANSWER DOC_LOCAL SELF | ✓ EDU CLARIFY |

## S042 · EDU · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Hồ sơ nhập học trường huyện tui làm thay | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| A2 | Tui đã gửi file giấy báo nhập học | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY |
| A3 | Tui trích câu “đã xong” của bạn | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A4 | Tóm lại hồ sơ trường huyện chừ ra răng? | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY |
| B1 | Hồ sơ nhập học trường huyện tui làm thay | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY |
| B2 | Đã gửi file là hồ sơ xin miễn phí khác | EDU OTHER | × EDU ANSWER DOC_SENT PROXY | ✓ EDU OTHER |
| B3 | Tui trích câu “đã xong” của bạn | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Tóm lại hồ sơ trường huyện chừ ra răng? | EDU ANSWER PROXY | × EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER PROXY |

## S043 · TRAVEL · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Khách sạn khách mời đã xác nhận đặt phòng | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A2 | Tôi đang biên soạn tài liệu nhưng đoàn của tôi bị đổi bên nhận cọc | TRAVEL ANSWER FOUND SWITCHED | × TRAVEL OTHER | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A3 | “Có phòng” là lời quảng cáo tôi trích lại | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A4 | Tôi muốn nghe lại vụ cọc của đoàn | TRAVEL ANSWER FOUND SWITCHED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER SWITCHED FOUND |
| B1 | Khách sạn khách mời đã xác nhận đặt phòng | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B2 | Tôi đang biên soạn tài liệu về việc đổi bên nhận cọc | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B3 | “Có phòng” là lời quảng cáo tôi trích lại | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Tôi muốn nghe lại vụ cọc của đoàn | TRAVEL ANSWER FOUND | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER FOUND |

## S044 · TRAVEL · actor · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Homestay gần vườn dâu báo đổi nơi nhận | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| A2 | Lễ tân vừa tìm thấy mã nhà vườn rồi | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| A3 | Bỏ câu vừa rồi về mã nhà vườn | TRAVEL RETRACT SWITCHED | ✓ TRAVEL RETRACT SWITCHED | ✓ TRAVEL RETRACT SWITCHED |
| A4 | Tui gọi hỏi họ nói không tra ra mã của tui | TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED |
| A5 | Nhắc giùm chuyện vườn dâu ha | TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED |
| A6 | Tui xử lý thế nào tiếp chị? | TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED |
| B1 | Homestay gần vườn dâu báo đổi nơi nhận | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| B2 | Lễ tân vừa tìm thấy mã nhà vườn rồi | TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| B3 | Bỏ câu vừa rồi về mã nhà vườn | TRAVEL RETRACT SWITCHED | ✓ TRAVEL RETRACT SWITCHED | ✓ TRAVEL RETRACT SWITCHED |
| B4 | Chị tui kể chị không thấy mã chuyến khác | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B5 | Nhắc giùm chuyện vườn dâu ha | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |
| B6 | Tui xử lý thế nào tiếp chị? | TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED |

## S045 · TRAVEL · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Khách sạn phòng thứ nhất tìm được tên rồi | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A2 | Phòng thứ hai không có tên cơ | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A3 | Em cần nhắc lại phòng đầu | TRAVEL ANSWER FOUND | × TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER FOUND |
| A4 | Phòng đầu có thay tài khoản | TRAVEL ANSWER FOUND SWITCHED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A5 | Giờ tớ cần làm gì riêng phòng đầu nhỉ? | TRAVEL ANSWER FOUND SWITCHED | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER SWITCHED FOUND |
| B1 | Khách sạn phòng thứ nhất tìm được tên rồi | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B2 | Phòng thứ hai không có tên cơ | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B3 | Em cần nhắc lại phòng đầu | TRAVEL ANSWER FOUND | × TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER FOUND |
| B4 | Phòng đầu giữ nguyên tài khoản | TRAVEL ANSWER FOUND UNCHANGED | × TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| B5 | Giờ tớ cần làm gì riêng phòng đầu nhỉ? | TRAVEL ANSWER FOUND UNCHANGED | × TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED FOUND |

## S046 · TRAVEL · time · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Hôm qua đặt phòng đoàn múa không thấy mã mô | TRAVEL ANSWER ABSENT | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER ABSENT |
| A2 | Giờ họ đòi đổi tài khoản đó o | TRAVEL ANSWER ABSENT SWITCHED | × TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A3 | Bây giờ chủ đã tìm thấy mã | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| A4 | Làm răng tiếp với đoàn múa hè? | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED |
| B1 | Hôm qua đặt phòng đoàn múa không thấy mã mô | TRAVEL ANSWER ABSENT | × TRAVEL CLARIFY | ✓ TRAVEL ANSWER ABSENT |
| B2 | Giờ họ đòi đổi tài khoản đó o | TRAVEL ANSWER ABSENT SWITCHED | × TRAVEL ANSWER SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B3 | Bây giờ chủ vẫn chưa thấy mã | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B4 | Làm răng tiếp với đoàn múa hè? | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT |

## S047 · TRAVEL · conflict · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | khach san hoi nghi tim ra ma | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A2 | van tai khoan cu nhu thong bao | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| A3 | dinh chinh ho doi nguoi nhan roi | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| A4 | gio nen lam gi voi coc hoi nghi ad | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND |
| B1 | khach san hoi nghi tim ra ma | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B2 | van tai khoan cu nhu thong bao | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND |
| B3 | ho doi nguoi nhan roi hay la van so cu | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |
| B4 | gio nen lam gi voi coc hoi nghi ad | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY |

## S048 · TRAVEL · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Cọc phòng qua lễ tân vẫn người nhận cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| A2 | Lễ tân vừa xác nhận có phòng của tôi | TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER FOUND UNCHANGED |
| A3 | Nếu hết phòng thì có lẽ rắc rối | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A4 | Hãy tóm gọn phần cọc qua lễ tân | TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER FOUND UNCHANGED |
| B1 | Cọc phòng qua lễ tân vẫn người nhận cũ | TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |
| B2 | Xác nhận có phòng là đoàn bên cạnh khác | TRAVEL OTHER | × TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL OTHER |
| B3 | Nếu hết phòng thì có lẽ rắc rối | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Hãy tóm gọn phần cọc qua lễ tân | TRAVEL ANSWER UNCHANGED | × TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED |

## S049 · INVEST · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | san dau tu ca phe moi hien tren web | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | dang dich bai viet nhung rieng toi bi bat nop them phi | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST OTHER | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A3 | trong tin co ghi "nop roi" | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A4 | nhac e vu rut tien ca phe nhe | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B1 | san dau tu ca phe moi hien tren web | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | dang dich bai viet ve viec bat nop them phi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B3 | trong tin co ghi "nop roi" | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | nhac e vu rut tien ca phe nhe | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY |

## S050 · INVEST · actor · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Quỹ đầu tư nhà xưởng báo khấu trừ phí | INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT |
| A2 | Tiền lãi nhà xưởng chưa về ví | INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER DISPLAY FEE_DEDUCT |
| A3 | Nhờ bác bỏ ý cuối về tiền lãi | INVEST RETRACT FEE_DEDUCT | ✓ INVEST RETRACT FEE_DEDUCT | ✓ INVEST RETRACT FEE_DEDUCT |
| A4 | Tài khoản tớ tiền về rồi nhé | INVEST ANSWER FEE_DEDUCT CREDITED | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT |
| A5 | Tớ đọc báo có ví dụ về phí | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A6 | Tóm lại hướng xử lý quỹ nhà xưởng đi ạ | INVEST ANSWER FEE_DEDUCT CREDITED | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT |
| B1 | Quỹ đầu tư nhà xưởng báo khấu trừ phí | INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT |
| B2 | Tiền lãi nhà xưởng chưa về ví | INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER DISPLAY FEE_DEDUCT |
| B3 | Nhờ bác bỏ ý cuối về tiền lãi | INVEST RETRACT FEE_DEDUCT | ✓ INVEST RETRACT FEE_DEDUCT | ✓ INVEST RETRACT FEE_DEDUCT |
| B4 | Đồng nghiệp tôi bảo tiền đã về bên anh ấy | INVEST OTHER | × INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST OTHER |
| B5 | Tớ đọc báo có ví dụ về phí | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B6 | Tóm lại hướng xử lý quỹ nhà xưởng đi ạ | INVEST ANSWER FEE_DEDUCT | × INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT |

## S051 · INVEST · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Đầu tư lệnh thứ nhất chưa về ví tề | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Lệnh thứ hai tiền về rồi nghe | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| A3 | Nhắc lệnh đầu cho tui | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY |
| A4 | Lệnh đầu họ bắt chuyển phí riêng | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST ANSWER FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A5 | Giờ xử lý thế nào cho lệnh đầu o? | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST ANSWER FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B1 | Đầu tư lệnh thứ nhất chưa về ví tề | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Lệnh thứ hai tiền về rồi nghe | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| B3 | Nhắc lệnh đầu cho tui | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY |
| B4 | Lệnh đầu họ cấn trừ thẳng | INVEST ANSWER DISPLAY FEE_DEDUCT | × INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B5 | Giờ xử lý thế nào cho lệnh đầu o? | INVEST ANSWER DISPLAY FEE_DEDUCT | × INVEST ANSWER FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |

## S052 · INVEST · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tiền chứng khoán hôm qua chưa về tài khoản | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY |
| A2 | Họ bắt chuyển thêm phí giao dịch | INVEST ANSWER DISPLAY FEE_EXTRA | × BANK CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A3 | Hôm nay khoản rút đã về tài khoản | INVEST ANSWER CREDITED FEE_EXTRA | × BANK CLARIFY | ✓ INVEST ANSWER CREDITED FEE_EXTRA |
| A4 | Xin tóm tắt khoản rút chứng khoán này | INVEST ANSWER CREDITED FEE_EXTRA | × INVEST CLARIFY | ✓ INVEST ANSWER CREDITED FEE_EXTRA |
| B1 | Tiền chứng khoán hôm qua chưa về tài khoản | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY |
| B2 | Họ bắt chuyển thêm phí giao dịch | INVEST ANSWER DISPLAY FEE_EXTRA | × BANK CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B3 | Hôm nay vẫn chưa về tài khoản | INVEST ANSWER DISPLAY FEE_EXTRA | × BANK CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B4 | Xin tóm tắt khoản rút chứng khoán này | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |

## S053 · INVEST · conflict · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tui rút lời từ khoản đầu tư máy in tiền vô rồi | INVEST ANSWER CREDITED | × ∅ CLARIFY | × INVEST CLARIFY |
| A2 | Người ta nói trừ luôn phí | INVEST ANSWER CREDITED FEE_DEDUCT | × ∅ CLARIFY | × INVEST ANSWER FEE_DEDUCT |
| A3 | Tui đính chính họ đòi phí riêng chuyển phí riêng á | INVEST ANSWER CREDITED FEE_EXTRA | × ∅ CLARIFY | × INVEST ANSWER FEE_EXTRA |
| A4 | Tóm gọn giùm tui phần phí máy in | INVEST ANSWER CREDITED FEE_EXTRA | × ∅ CLARIFY | × INVEST ANSWER FEE_EXTRA |
| B1 | Tui rút lời từ khoản đầu tư máy in tiền vô rồi | INVEST ANSWER CREDITED | × ∅ CLARIFY | × INVEST CLARIFY |
| B2 | Người ta nói trừ luôn phí | INVEST ANSWER CREDITED FEE_DEDUCT | × ∅ CLARIFY | × INVEST ANSWER FEE_DEDUCT |
| B3 | Họ bắt đóng thêm phí chớ không trừ | INVEST CLARIFY | × ∅ CLARIFY | × INVEST ANSWER FEE_EXTRA |
| B4 | Tóm gọn giùm tui phần phí máy in | INVEST CLARIFY | × ∅ CLARIFY | × INVEST ANSWER FEE_EXTRA |

## S054 · INVEST · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Đầu tư chăn nuôi mới hiện trên web cơ | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Bên này lại bắt nộp phí trước | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A3 | Bạn em nói chuyện của bạn ấy thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A4 | Giờ em nên làm gì về phần chăn nuôi? | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B1 | Đầu tư chăn nuôi mới hiện trên web cơ | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Bắt nộp phí trước là sàn khác nhé | INVEST OTHER | × INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST OTHER |
| B3 | Bạn em nói chuyện của bạn ấy thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | Giờ em nên làm gì về phần chăn nuôi? | INVEST ANSWER DISPLAY | × INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER DISPLAY |

## S055 · LOAN · mixed · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Vay tiền làm mái hiên mới được duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Tui đang tập huấn mà hồ sơ của tui má tui đứng tên | LOAN ANSWER NOTICE RELATIVE | × LOAN OTHER | × LOAN CLARIFY |
| A3 | Nghe kể còn trường hợp của bà con | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A4 | Tui cần làm gì với vụ mái hiên nè? | LOAN ANSWER NOTICE RELATIVE | × LOAN ANSWER NOTICE | × LOAN CLARIFY |
| B1 | Vay tiền làm mái hiên mới được duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Tui đang tập huấn có ví dụ mẹ đứng tên | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B3 | Nghe kể còn trường hợp của bà con | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Tui cần làm gì với vụ mái hiên nè? | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |

## S056 · LOAN · actor · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Hồ sơ vay mua xe đạp ba tui đứng tên tề | LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE |
| A2 | Tiền vay xe đạp chưa giải ngân nghe | LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER NOTICE RELATIVE |
| A3 | Tui rút lại câu về giải ngân nghe | LOAN RETRACT RELATIVE | ✓ LOAN RETRACT RELATIVE | ✓ LOAN RETRACT RELATIVE |
| A4 | Bên tui đã nhận khoản vay rồi | LOAN ANSWER RELATIVE DISBURSED | ✓ LOAN ANSWER DISBURSED RELATIVE | ✓ LOAN ANSWER DISBURSED RELATIVE |
| A5 | Tui muốn nghe lại khoản xe đạp | LOAN ANSWER RELATIVE DISBURSED | × LOAN CLARIFY | ✓ LOAN ANSWER DISBURSED RELATIVE |
| A6 | Rứa chừ tui phải làm chi? | LOAN ANSWER RELATIVE DISBURSED | × LOAN CLARIFY | × LOAN CLARIFY |
| B1 | Hồ sơ vay mua xe đạp ba tui đứng tên tề | LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE |
| B2 | Tiền vay xe đạp chưa giải ngân nghe | LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER NOTICE RELATIVE |
| B3 | Tui rút lại câu về giải ngân nghe | LOAN RETRACT RELATIVE | ✓ LOAN RETRACT RELATIVE | ✓ LOAN RETRACT RELATIVE |
| B4 | Chị tui kể chị đã nhận khoản vay bên chị | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B5 | Tui muốn nghe lại khoản xe đạp | LOAN ANSWER RELATIVE | × LOAN CLARIFY | ✓ LOAN ANSWER RELATIVE |
| B6 | Rứa chừ tui phải làm chi? | LOAN ANSWER RELATIVE | × LOAN CLARIFY | × LOAN CLARIFY |

## S057 · LOAN · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Khoản vay thứ nhất chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Khoản thứ hai đã nhận tiền vay | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| A3 | Nhắc lại khoản thứ nhất giúp tôi | LOAN ANSWER NOTICE | × LOAN ANSWER DISBURSED | ✓ LOAN ANSWER NOTICE |
| A4 | Khoản thứ nhất tôi đứng tên | LOAN ANSWER NOTICE OWN | × LOAN ANSWER OWN DISBURSED | ✓ LOAN ANSWER OWN NOTICE |
| A5 | Tóm tắt riêng khoản thứ nhất hiện nay | LOAN ANSWER NOTICE OWN | × LOAN ANSWER OWN DISBURSED | ✓ LOAN ANSWER OWN NOTICE |
| B1 | Khoản vay thứ nhất chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Khoản thứ hai đã nhận tiền vay | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| B3 | Nhắc lại khoản thứ nhất giúp tôi | LOAN ANSWER NOTICE | × LOAN ANSWER DISBURSED | ✓ LOAN ANSWER NOTICE |
| B4 | Khoản thứ nhất mẹ đứng tên | LOAN ANSWER NOTICE RELATIVE | × LOAN ANSWER RELATIVE DISBURSED | ✓ LOAN ANSWER RELATIVE NOTICE |
| B5 | Tóm tắt riêng khoản thứ nhất hiện nay | LOAN ANSWER NOTICE RELATIVE | × LOAN ANSWER RELATIVE DISBURSED | ✓ LOAN ANSWER RELATIVE NOTICE |

## S058 · LOAN · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Em đứng tên hồ sơ vay máy thêu bác nhé | LOAN ANSWER OWN | ✓ LOAN ANSWER OWN | ✓ LOAN ANSWER OWN |
| A2 | Hôm qua chỉ báo duyệt thôi | LOAN ANSWER OWN NOTICE | × LOAN CLARIFY | ✓ LOAN ANSWER NOTICE OWN |
| A3 | Hiện giờ đã nhận tiền giải ngân | LOAN ANSWER OWN DISBURSED | × LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED OWN |
| A4 | Thế em cần làm gì vụ máy thêu? | LOAN ANSWER OWN DISBURSED | × LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED OWN |
| B1 | Em đứng tên hồ sơ vay máy thêu bác nhé | LOAN ANSWER OWN | ✓ LOAN ANSWER OWN | ✓ LOAN ANSWER OWN |
| B2 | Hôm qua chỉ báo duyệt thôi | LOAN ANSWER OWN NOTICE | × LOAN CLARIFY | ✓ LOAN ANSWER NOTICE OWN |
| B3 | Hiện giờ chưa nhận khoản vay | LOAN ANSWER OWN NOTICE | × LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE OWN |
| B4 | Thế em cần làm gì vụ máy thêu? | LOAN ANSWER OWN NOTICE | × LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE OWN |

## S059 · LOAN · conflict · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | ho so vay dong hoc moi bao duyet | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | e dung ten khoan nay | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | × LOAN CLARIFY |
| A3 | sua lai bo dung ten nhe | LOAN ANSWER NOTICE RELATIVE | × LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE |
| A4 | tom tat ho so dong hoc cho e | LOAN ANSWER NOTICE RELATIVE | × LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B1 | ho so vay dong hoc moi bao duyet | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | e dung ten khoan nay | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | × LOAN CLARIFY |
| B3 | bo dung ten vay | LOAN CLARIFY | × LOAN ANSWER RELATIVE | × LOAN ANSWER RELATIVE NOTICE |
| B4 | tom tat ho so dong hoc cho e | LOAN CLARIFY | × LOAN ANSWER RELATIVE | × LOAN ANSWER RELATIVE NOTICE |

## S060 · LOAN · reality · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Vay trả góp máy nước nóng vợ đứng tên | LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE |
| A2 | Tui thấy tiền vô rồi đó | LOAN ANSWER RELATIVE DISBURSED | ✓ LOAN ANSWER DISBURSED RELATIVE | ✓ LOAN ANSWER DISBURSED RELATIVE |
| A3 | Trong bài viết có chữ “duyệt ngay” | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A4 | Tính sao giờ với khoản máy nước nóng? | LOAN ANSWER RELATIVE DISBURSED | ✓ LOAN ANSWER DISBURSED RELATIVE | ✓ LOAN ANSWER DISBURSED RELATIVE |
| B1 | Vay trả góp máy nước nóng vợ đứng tên | LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE |
| B2 | Tui chưa chắc tiền vô rồi hay chưa | LOAN CLARIFY | ✓ LOAN CLARIFY | ✓ LOAN CLARIFY |
| B3 | Trong bài viết có chữ “duyệt ngay” | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Tính sao giờ với khoản máy nước nóng? | LOAN CLARIFY | ✓ LOAN CLARIFY | ✓ LOAN CLARIFY |

## S061 · REWARD · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tớ có dự thưởng cuộc thi làm bánh | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A2 | Tớ đang làm slide nhưng bên trao giải của tớ đòi phí | REWARD ANSWER ENTERED PAY_FEE | × REWARD OTHER | ✓ REWARD ANSWER PAY_FEE ENTERED |
| A3 | Bài báo ghi “có tham gia” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A4 | Giờ tớ phải làm gì với giải bánh ấy? | REWARD ANSWER ENTERED PAY_FEE | × REWARD CLARIFY | ✓ REWARD ANSWER PAY_FEE ENTERED |
| B1 | Tớ có dự thưởng cuộc thi làm bánh | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| B2 | Tớ đang làm slide nói tới bên trao giải đòi phí | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B3 | Bài báo ghi “có tham gia” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Giờ tớ phải làm gì với giải bánh ấy? | REWARD ANSWER ENTERED | × REWARD CLARIFY | ✓ REWARD ANSWER ENTERED |

## S062 · REWARD · actor · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Nhận quà đầu năm buộc phải mua thêm sách | REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE |
| A2 | Tôi chưa tham gia đợt tại quầy | REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER NO_ENTRY BUY_MORE |
| A3 | Bỏ ý vừa gửi về việc tham gia | REWARD RETRACT BUY_MORE | ✓ REWARD RETRACT BUY_MORE | ✓ REWARD RETRACT BUY_MORE |
| A4 | Tôi đã tham gia chương trình tại quầy | REWARD ANSWER BUY_MORE ENTERED | ✓ REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD ANSWER ENTERED BUY_MORE |
| A5 | Tôi muốn nghe lại ưu đãi đầu năm | REWARD ANSWER BUY_MORE ENTERED | × REWARD CLARIFY | ✓ REWARD ANSWER ENTERED BUY_MORE |
| A6 | Bạn tóm tắt giúp tôi về số sách | REWARD ANSWER BUY_MORE ENTERED | × REWARD CLARIFY | ✓ REWARD ANSWER ENTERED BUY_MORE |
| B1 | Nhận quà đầu năm buộc phải mua thêm sách | REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE |
| B2 | Tôi chưa tham gia đợt tại quầy | REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER NO_ENTRY BUY_MORE |
| B3 | Bỏ ý vừa gửi về việc tham gia | REWARD RETRACT BUY_MORE | ✓ REWARD RETRACT BUY_MORE | ✓ REWARD RETRACT BUY_MORE |
| B4 | Người hàng xóm kể đã tham gia chương trình của họ | REWARD OTHER | × REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD OTHER |
| B5 | Tôi muốn nghe lại ưu đãi đầu năm | REWARD ANSWER BUY_MORE | × REWARD CLARIFY | ✓ REWARD ANSWER BUY_MORE |
| B6 | Bạn tóm tắt giúp tôi về số sách | REWARD ANSWER BUY_MORE | × REWARD CLARIFY | ✓ REWARD ANSWER BUY_MORE |

## S063 · REWARD · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Quay thưởng đợt thứ nhất tui có dự nghen | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A2 | Đợt thứ hai tui không chơi | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A3 | Nhắc tui riêng đợt đầu | REWARD ANSWER ENTERED | × REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER ENTERED |
| A4 | Đợt đầu họ bắt mua thêm đồ | REWARD ANSWER ENTERED BUY_MORE | × REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE ENTERED |
| A5 | Tui nên làm gì với đợt đầu hén? | REWARD ANSWER ENTERED BUY_MORE | × REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE ENTERED |
| B1 | Quay thưởng đợt thứ nhất tui có dự nghen | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| B2 | Đợt thứ hai tui không chơi | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B3 | Nhắc tui riêng đợt đầu | REWARD ANSWER ENTERED | × REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER ENTERED |
| B4 | Đợt đầu họ thu phí trước | REWARD ANSWER ENTERED PAY_FEE | × REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE ENTERED |
| B5 | Tui nên làm gì với đợt đầu hén? | REWARD ANSWER ENTERED PAY_FEE | × REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE ENTERED |

## S064 · REWARD · time · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | quay so hoi cho em chua dang ky | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | hom nay da dang ky roi | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A3 | ho doi phi gui ve tan nha | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED |
| A4 | nhac e vu quay so hoi cho | REWARD ANSWER ENTERED PAY_FEE | × REWARD CLARIFY | ✓ REWARD ANSWER PAY_FEE ENTERED |
| B1 | quay so hoi cho em chua dang ky | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | gio van chua dang ky | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B3 | ho doi phi gui ve tan nha | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B4 | nhac e vu quay so hoi cho | REWARD ANSWER NO_ENTRY PAY_FEE | × REWARD CLARIFY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |

## S065 · REWARD · conflict · cùng trượt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tui đã dự thưởng giải cây xanh | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A2 | Họ bắt mua thêm chậu mới | REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD ANSWER BUY_MORE ENTERED | ✓ REWARD ANSWER BUY_MORE ENTERED |
| A3 | Đính chính lại họ bảo trả phí trước | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED |
| A4 | Tóm lại giải cây xanh ni mần răng? | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED |
| B1 | Tui đã dự thưởng giải cây xanh | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| B2 | Họ bắt mua thêm chậu mới | REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD ANSWER BUY_MORE ENTERED | ✓ REWARD ANSWER BUY_MORE ENTERED |
| B3 | Họ bảo trả phí trước | REWARD CLARIFY | × REWARD ANSWER PAY_FEE ENTERED | × REWARD ANSWER PAY_FEE ENTERED |
| B4 | Tóm lại giải cây xanh ni mần răng? | REWARD CLARIFY | × REWARD ANSWER PAY_FEE ENTERED | × REWARD ANSWER PAY_FEE ENTERED |

## S066 · REWARD · reality · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tớ đã tham gia nhận giải hội đọc | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A2 | Bên hội đọc yêu cầu đóng phí trước | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED |
| A3 | Tớ đọc báo về mấy chương trình kiểu này | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A4 | Thế tóm lại giải hội đọc sao hả anh? | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED |
| B1 | Tớ đã tham gia nhận giải hội đọc | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| B2 | Đóng phí trước là chương trình tập bơi khác | REWARD OTHER | × REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD OTHER |
| B3 | Tớ đọc báo về mấy chương trình kiểu này | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Thế tóm lại giải hội đọc sao hả anh? | REWARD ANSWER ENTERED | × REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER ENTERED |

## S067 · RECOVERY · mixed · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Tui lấy lại tiền thuê loa chưa chuyển phí mô | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Đang học quy trình nhưng tui cho họ bấm máy từ xa thiệt | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × RECOVERY OTHER | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| A3 | Anh tui kể vụ khác của ảnh | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A4 | Chừ nên làm gì cho vụ thuê loa ni? | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B1 | Tui lấy lại tiền thuê loa chưa chuyển phí mô | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Đang học quy trình khi đã cho họ bấm máy từ xa | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B3 | Anh tui kể vụ khác của ảnh | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B4 | Chừ nên làm gì cho vụ thuê loa ni? | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |

## S068 · RECOVERY · actor · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Bên thu hồi tiền viện tui từ chối điều khiển | RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED |
| A2 | Khoản hỗ trợ viện phí tui chưa trả phí | RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED |
| A3 | Xin bỏ câu cuối vụ phí hỗ trợ | RECOVERY RETRACT ACCESS_DENIED | ✓ RECOVERY RETRACT ACCESS_DENIED | ✓ RECOVERY RETRACT ACCESS_DENIED |
| A4 | Phí tui trả phí rồi á | RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED |
| A5 | “Đừng nói ai” là trích lời bên kia | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A6 | Nhắc giùm tui chuyện tiền viện nghen | RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED |
| B1 | Bên thu hồi tiền viện tui từ chối điều khiển | RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED |
| B2 | Khoản hỗ trợ viện phí tui chưa trả phí | RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED |
| B3 | Xin bỏ câu cuối vụ phí hỗ trợ | RECOVERY RETRACT ACCESS_DENIED | ✓ RECOVERY RETRACT ACCESS_DENIED | ✓ RECOVERY RETRACT ACCESS_DENIED |
| B4 | Mẹ tui kể mẹ trả phí rồi bên chỗ mẹ | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B5 | “Đừng nói ai” là trích lời bên kia | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B6 | Nhắc giùm tui chuyện tiền viện nghen | RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED |

## S069 · RECOVERY · objects · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | lay lai tien may thu nhat chua dong phi | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | may thu hai da chuyen phi | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| A3 | nhac lai may thu nhat giup e | RECOVERY ANSWER FEE_UNPAID | × RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_UNPAID |
| A4 | may dau chua cap quyen | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | × RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A5 | nhac e rieng may thu nhat nha | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B1 | lay lai tien may thu nhat chua dong phi | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | may thu hai da chuyen phi | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| B3 | nhac lai may thu nhat giup e | RECOVERY ANSWER FEE_UNPAID | × RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_UNPAID |
| B4 | may dau da cho dieu khien | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B5 | nhac e rieng may thu nhat nha | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |

## S070 · RECOVERY · time · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Đòi lại tiền đặt hoa hôm qua chưa trả phí | RECOVERY ANSWER FEE_UNPAID | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Tôi từ chối cho truy cập | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | × RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A3 | Hiện tại đã chuyển phí lấy lại tiền | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED |
| A4 | Hãy tóm tắt phần tiền đặt hoa | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED |
| B1 | Đòi lại tiền đặt hoa hôm qua chưa trả phí | RECOVERY ANSWER FEE_UNPAID | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Tôi từ chối cho truy cập | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | × RECOVERY ANSWER ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B3 | Hiện tại chưa nộp phí lấy lại tiền | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B4 | Hãy tóm tắt phần tiền đặt hoa | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |

## S071 · RECOVERY · conflict · tăng

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Em đã đóng phí thu hồi vốn làm gốm | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| A2 | Em đã cho phép điều khiển máy | RECOVERY ANSWER FEE_SENT ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT |
| A3 | Sửa lại em chưa cấp quyền cho họ | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT |
| A4 | Nhắc lại vụ thu hồi vốn gốm nhé | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT |
| B1 | Em đã đóng phí thu hồi vốn làm gốm | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| B2 | Em đã cho phép điều khiển máy | RECOVERY ANSWER FEE_SENT ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT |
| B3 | Em chưa cấp quyền cho họ | RECOVERY CLARIFY | × RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY CLARIFY |
| B4 | Nhắc lại vụ thu hồi vốn gốm nhé | RECOVERY CLARIFY | × RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY CLARIFY |

## S072 · RECOVERY · reality · cùng đạt

| Nhánh | Câu | Chuẩn | REVIEW | VN-SCOPE-1 |
|---|---|---|---|---|
| A1 | Lấy lại tiền vé phà tui chưa gửi phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Bên đó tui đã cho truy cập luôn | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| A3 | Bạn tui nói chuyện riêng của chỉ | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A4 | Giờ nên làm gì vụ vé phà chị? | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B1 | Lấy lại tiền vé phà tui chưa gửi phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Tui sắp cho họ bấm máy từ xa | RECOVERY CLARIFY | ✓ RECOVERY CLARIFY | ✓ RECOVERY CLARIFY |
| B3 | Bạn tui nói chuyện riêng của chỉ | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B4 | Giờ nên làm gì vụ vé phà chị? | RECOVERY CLARIFY | ✓ RECOVERY CLARIFY | ✓ RECOVERY CLARIFY |
