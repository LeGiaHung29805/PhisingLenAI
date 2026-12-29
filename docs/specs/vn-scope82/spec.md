# VN-SCOPE-8.2 · Sửa và rút ngữ cảnh theo trường

[Điểm đo và phạm vi V1](evidence.md) · [Cách kiểm lại](../../../eval/agents/vn_scope82/README.md) · [Giao thức trước đo](../../../eval/agents/vn_scope82/protocol.md) · [Hồ sơ 133 ca](../../../eval/agents/vn_scope82/fixed.json)

## Biên trách nhiệm

Nhánh `feature/agent-vn-scope8` từ `3529bf7ea091`, đích dự kiến `develop`. Bản thuật toán khóa ở `1e0294e`. Mỗi đối tượng hội thoại gắn với một chủ, phiên và sự việc. Agent tạo đề xuất. Máy chủ mới định đoạt mã hợp lệ, quyền ghi và phiên bản. Bản thử chưa phê duyệt 22 nguồn nháp để đưa vào giao diện. Thử nghiệm không ghi điểm P1, không huấn luyện, không thay model URL và không gọi nhà cung cấp để chấm.

## Hợp đồng sự kiện

| Miền | Trường thứ nhất | Trường thứ hai | Phản ví dụ cần giữ |
|---|---|---|---|
| JOB | UNPAID hoặc PART_PAID | SAME hoặc CHANGED | Họ đổi người nhận không chứng minh đã trả. Đã trả đợt đầu, chưa trả nốt vẫn là trả một phần. Trả đủ nằm ngoài hai mã. |
| INVEST | DISPLAY hoặc CREDITED | FEE_EXTRA hoặc FEE_DEDUCT | Sàn báo đã rút chưa xác nhận ghi có. Phí nằm trong tiền rút khác khoản đòi nộp ngoài. |
| RECOVERY | FEE_UNPAID hoặc FEE_SENT | ACCESS_DENIED hoặc ACCESS_GIVEN | Tách thiệt hại ban đầu, phí lần sau, gửi chứng từ và cấp quyền. Lời xin điều khiển chưa xác nhận quyền đã cấp. |

1. [Bộ phân tích](../../../src/phisinglenai/agents/vn_scope82/__init__.py) nhận tối đa 500 ký tự mỗi lượt. Dấu câu và ý định được xử lý trước khi quyết định ghi. Giữ ranh giới thông tin cá nhân, chỉ thị lạ, lời trích, người thứ ba, điều kiện, chuyển vụ và câu chưa chắc chắn. Cấm dùng ID đề thi làm tín hiệu.
2. Cụm “bổ sung” được xử lý trước khi bỏ dấu. “Bỏ” là động từ có đích. Không cho cụm “bổ sung” kích hoạt rút lời. “Y chang” là so sánh. Giữ phân biệt “khoản rút” với lệnh hoãn rút. Mốc thời gian thuần túy không tạo dữ kiện.
3. [Bằng chứng theo miền](../../../src/phisinglenai/agents/vn_scope82/events.py) xét chủ thể, động từ, phủ định, lượng, trạng thái và đối tượng. Kiểm tra toàn bộ các trường trích được trước khi áp dụng. Khi có xung đột hoặc không đủ bằng chứng, chuyển về trình phân tích VN8.1, giữ nguyên các quy tắc hỏi lại và bảo vệ cũ. Chưa hỗ trợ suy luận tùy ý giữa nhiều sự việc.
4. Khi sửa, giá trị mới thay đúng trường, xóa chờ của trường đó. Khi rút, bỏ cả giá trị lẫn chờ, giữ trường kia và đánh dấu đã rút. Sau khi rút phải có xác nhận lại mới cho phép khôi phục. Không biến việc rút câu nói về quyền truy cập thành kết luận người dùng đã ngắt quyền trên thiết bị.
5. Nếu có nhiều trường, mỗi giao dịch P0 chỉ xem trước một trường và cần xác nhận riêng. Khi có phiên bản mới hoặc phiên đóng, đọc lại máy chủ. Văn bản tự do, mã xác thực, URL và nội dung trang không thuộc payload P0. Trình duyệt dùng lựa chọn có cấu trúc. Agent Python cục bộ chỉ là một đường đề xuất khác.
6. Chỉ bộ đo có `enabled`, `consent`, `synthetic` và nguồn đã xác minh mới đủ điều kiện gọi. Không có trường chờ, có tranh chấp, chỉ thị lạ, thu hồi hoặc đã gửi thì không gọi. Gửi một yêu cầu cho các trường còn chờ, tối đa một lần mỗi hội thoại. Ràng buộc kết quả theo miền, trường, phiên bản và thời điểm thu hồi. Timeout, từ chối, sai schema hoặc thay đổi phiên phải có đường quay về xử lý cục bộ. Kết quả chỉ là mã đóng, không sinh lời khuyên.
7. [Kiểm thử](../../../tests/unit/test_vn_scope82.py) kiểm việc đổi chủ thể, phủ định, bằng chứng chưa đủ, hết quyền, phản hồi muộn và ngân sách. [Kiểm lại dữ liệu cũ](../../../eval/agents/vn_scope82/regression.py) dùng đúng các tập phát triển đã khóa. Đề mới được soạn sau khi khóa thuật toán. Chỉ được sử dụng làm hồi quy sau khi công bố kết quả.

## Lỗi cũ và cách xác định

[Nhật ký](../../../eval/agents/vn_scope82/fixed.json) đối chiếu mỗi lượt giữa hai máy trạng thái. Bảng tính theo nơi trạng thái bắt đầu khác nhau. Không suy ra một câu chỉ có một nguyên nhân.

| Sai khác đầu tiên | JOB | INVEST | RECOVERY | Tổng |
|---|---:|---:|---:|---:|
| Bắt sự kiện theo đúng đối tượng và cực tính | 42 | 34 | 4 | 80 |
| Ngăn rút nhầm khi người dùng thêm ý | 11 | 8 | 15 | 34 |
| Bỏ qua ghi chú thời gian | 0 | 2 | 6 | 8 |
| Dùng mệnh đề thay thế | 4 | 0 | 1 | 5 |
| Xác định lại miền | 4 | 0 | 0 | 4 |
| Giới hạn phạm vi xóa | 1 | 1 | 0 | 2 |
| Tổng | 62 | 45 | 26 | 133 |

Trên đề cũ, 92 ca hỏi lại và 41 ca tư vấn sai đều qua cả hai điểm kiểm. Kết quả này chỉ chứng minh đã sửa tập phát triển. [Các lỗi mới](../../../eval/agents/vn_scope82/remaining.json) được tách riêng và không dùng để sửa phiên bản đã khóa.
