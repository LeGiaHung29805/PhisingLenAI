# 08 · Giám sát một quyết định của Mira

[Nơi ghi dấu vết](../../../../src/phisinglenai/observability/service.py) · [Giao diện truy vết](../../../../frontend/src/features/admin/TraceView.tsx) · [Diễn tập thu hồi](../05-knowledge/04-release/spec.md). Kiểm A21–A24 và đối chiếu với màn hình người dùng.

[Ca nghiệm thu](../07-evaluation/spec.md) · [Kho tri thức](../05-knowledge/spec.md)

## Ba màn hình vận hành

1. **Tổng quan** · Chọn khoảng theo thời điểm bắt đầu lượt và múi giờ. Hiện phễu lượt đủ điều kiện → được mời → mở → có xác nhận → nhận hướng dẫn. Tách người tự mở khỏi được mời, bỏ qua khỏi dừng và hết hạn khỏi lỗi. Báo số phiên còn mở thay vì gán thất bại.
2. **Chi tiết quyết định** · Người có quyền chọn một mã theo dõi để xem dòng thời gian, quyết định trước và sau, phiên bản, điều kiện đạt hoặc thiếu, thẻ bị loại và nguyên nhân. Truy vết bằng mã giả, không tìm bằng URL, số điện thoại hoặc câu chat.
3. **Chất lượng nội dung** · Lọc theo nhóm, câu và bản phát hành. Xem lựa chọn không phù hợp, khoảng trống, thẻ sắp hết hạn, nguồn bị rút, sai khác giữa tìm được và hiển thị. Chuyển đúng mã cho người rà, không kèm dữ liệu cá nhân.

## Biên nhận tối thiểu

Mỗi sự kiện có mã duy nhất, thời gian, lượt và phiên giả danh, thứ tự, loại thao tác, lần sửa, phiên bản chính sách, kho, mẫu, mã kết quả, lý do và thời lượng. Lưu ở vùng hạn chế mã điều kiện đã thỏa, mã luật, định danh thẻ, trạng thái quyền và lý do quyết định. Dòng tổng hợp không mang mã người dùng. Không ghi câu nhập, URL, HTML, đoạn nguồn, giá trị bí mật, khóa lặp gốc, P2 hoặc dữ liệu gửi nhà cung cấp.

Ghi mở hoặc từ chối phiên, cấp câu, xác nhận, sửa, rút, bỏ qua, dừng, thay đổi hướng dẫn, lọc nguồn, ghép căn cứ, quyết định gửi ngoài, lỗi và xóa. Đếm sự kiện một lần theo mã, sắp theo thứ tự trong phiên. Lỗ hổng thứ tự phải báo thiếu dữ liệu. Đọc nhật ký cũng phải kiểm quyền và ghi nhận. Áp dụng hạn lưu của từng loại dữ liệu. Khi xóa, cắt liên kết ngược và xóa phần phụ thuộc. Chỉ giữ thống kê không thể quy cá nhân và biên nhận tối thiểu được phép. Tái dựng sau xóa chỉ thực hiện trên ca thử tổng hợp.

## Chỉ số và mẫu số

| Chỉ số | Cách tính |
|---|---|
| Mở sau lời mời | Số lượt được mời có mở / số lượt được mời. Không dùng số lần nhấn |
| Gánh nặng hỏi | Phân bố số ý phát lần đầu mỗi phiên, tách số đã trả lời, bỏ qua, chưa rõ, không phù hợp, dừng |
| Ích lợi của câu | Lần xác nhận làm đổi hành động hoặc bước đối chiếu / lần xác nhận đầu tiên của câu. So với trước trên cùng việc |
| Chất lượng hiểu | Ý được chấp nhận nguyên trạng / ý đề xuất được xem. Ghi riêng sửa, hủy và bỏ dở. Không coi chấp nhận là nhãn đúng |
| Tìm thấy và giữ nguồn | Trên tập có nhãn cần nguồn, báo tỷ lệ đủ căn cứ trong năm kết quả và tỷ lệ đủ ở câu trả lời cuối, cùng mẫu số |
| Khớp sai | Số ca có trích khi phải từ chối / số ca phải từ chối. Ghi riêng sai chủ thể và sai thời điểm |
| Sức khỏe kho | Tách MATCH, HINT, MISS, CONFLICT, ERROR, OFF, REVOKED trên số quyết định truy hồi. Không tính lỗi thành MISS |
| Tốc độ | Trung vị và p95 từ xác nhận đủ điều kiện tới cảnh báo nhìn thấy, tách máy chủ, hiển thị và diễn giải tùy chọn |
| Gửi ngoài | Số lượt đủ điều kiện, giữ chỗ, thực gửi, hủy, bị chặn, quá hạn và dự phòng. Đếm số gửi tối đa trên một lượt |
| An toàn | Đếm tuyệt đối vượt trần, lộ thông tin, đọc trái quyền, trích sau thu hồi, gửi lặp và bỏ sót khẩn đã xác minh |

Tách theo phiên bản, B1/B3, vùng P1, thiết bị và nhóm tình huống khi đủ mẫu. Đề xuất ẩn lát cắt dưới mười lượt với bảng tổng hợp, không ẩn lỗi an toàn khỏi người trực có quyền. Mẫu số bằng 0 hiển thị “Chưa có dữ liệu”. Không suy độ chính xác từ nhật ký chưa có nhãn.

## Ví dụ tổng hợp và cách xử lý

Một lượt P1 = 0,58. Lần phát 1 Q25 xác nhận có yêu cầu cọc. Lần 2 Q43 đã trả một phần. Lần 3 Q44 thay đổi bên nhận cùng khoản, L03 ưu tiên bảo vệ giao dịch. Chỉnh Q43 thành UNPAID khi phiên còn quyền sửa thì L03 mất căn cứ, K25 bị loại và giữ Q44. Ghi 1 lượt, 1 phiên, 3 lần phát, 3 xác nhận đầu, 1 sửa, 0 gửi ngoài. Nếu bản kho chỉ có thẻ nháp thì số trích dẫn bằng 0.

Một sự cố lộ dữ liệu, sai chủ, gửi lặp, trích sau thu hồi hoặc bỏ sót bước bảo vệ đã xác minh đủ để dừng tính năng bị ảnh hưởng, giữ hướng dẫn cục bộ và báo người trực. Không tự đổi mô hình. Điều tra theo lần sửa → luật → nguồn → đóng gói → hiển thị. Chỉ mở lại sau khi loại nguyên nhân, kiểm cặp đối chứng, xác minh quyền và có quyết định phát hành. Tín hiệu độ trễ hoặc sụt độ phủ dẫn tới rà soát, không tự xuất bản thêm thẻ.
