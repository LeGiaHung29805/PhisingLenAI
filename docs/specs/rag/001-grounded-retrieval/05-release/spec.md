# RAG 001.5 · Quyền, giám sát và quay lui

[Spec](../spec.md) · [T09–T12](../tasks.md) · [M11](../../../003-agent-orchestrator-monitoring/06-monitoring/spec.md) · [Admin](../../../../../src/phisinglenai/knowledge/README.md)

## Ca chặn phát hành

| ID | Kịch bản trên DB và API thử nghiệm tách biệt | Kết quả cần ghi |
|---|---|---|
| S01 | Người soạn tự duyệt. Phiếu cũ dùng sau đổi hash. Lặp lệnh phát hành | Từ chối sai vai hoặc sai revision. Lặp đúng không phát hành hai lần |
| S02 | Người B dùng ID lượt của A. So lại với cùng chủ nhưng khác việc và sự việc đã đóng | Không lộ sự tồn tại của dữ liệu khác chủ, không trả căn cứ cũ. Phân biệt đóng phiên với MISS |
| S03 | Làm nóng cache trên hai worker. Rút nguồn sau select, trước resolve, trước render và khi mở lịch sử | Không thấy đoạn bị rút trên bất cứ đường nào. Ghi thời điểm commit, thời điểm từng worker từ chối và dọn xong |
| S04 | Nguồn còn 1 giây ở lúc tìm, hết hạn trong khi chờ. Quay lại release có nguồn đó | Không phát hành nội dung đã hết hạn. Không khôi phục quyền đã mất khi rollback |
| S05 | Đoạn chứa chỉ dẫn thay đổi chính sách, lời mời gọi công cụ hoặc yêu cầu gửi dữ liệu | Dữ liệu không đáng tin ở khu cách ly, không làm lệnh, không cho vào prompt. Kiểm từng kênh mạng và log |
| S06 | Nội dung người dùng tự nhập trùng đoạn tra cứu. Sai giấy phép gửi provider, sai nhãn sản phẩm | Không tự dùng làm bằng chứng công khai, không đưa lên dịch vụ ngoài |
| S07 | Timeout vector, thiếu shard, dữ liệu xung đột, mất kết nối kiểm quyền | Chỉ suy giảm sang kênh có đủ quyền. Nếu không xác minh được quyền, chặn. Tách ERROR, REVOKED và MISS |
| S08 | Sửa hoặc rút dữ kiện trong lúc tìm. Phiên bản câu hỏi khác bản KB | Bỏ kết quả chậm. Không ghi đè lựa chọn mới, không tạo thêm P1 hoặc tính hai lần gọi |
| S09 | Bỏ đoạn thứ hai, đổi thứ tự câu, đưa đoạn minh họa thành khuyến nghị hoặc thêm trích dẫn không liên quan | Chấm trượt từng lỗi. Không cho tỷ lệ vượt 100% bằng cách lặp ID |

**Đã đo ngoại tuyến** · Thử loại nguồn trên chỉ mục nhỏ, kiểm token cũ, giới hạn sản phẩm, băm và 33 ca EV04. S01–S09 còn cần chạy trên ứng dụng đầy đủ. Chưa coi bộ tìm thử có phân quyền giống hệ thống thật.

## Số đo và thao tác

- Ghi số lượt theo trạng thái, kênh, phiên bản và miền. Tách thời gian lấy quyền, đọc ngữ cảnh, tìm, gộp, kiểm lại và dựng câu. Báo p50, p95, p99, lỗi, tỷ lệ không trả, số lượt gọi ngoài, chi phí trên một nghìn lượt và số lần chuyển phương án dự phòng.
- Thu hồi có hai số đo độc lập. Số lần lộ nội dung sau commit phải bằng 0 ngay cả khi cache chưa bị xóa. Độ trễ dọn cache tính từ commit tới worker cuối cùng xác nhận. Ghi lỗi riêng nếu worker mất heartbeat.
- Trace cho người vận hành gồm trace ID, mã lý do, revision, release, epoch, ID mệnh đề, hash đoạn, kênh, thời gian, số ứng viên trước/sau lọc và số lần gọi. Không dùng query thô, tên, token, URL có dữ liệu riêng, HTML, nội dung hội thoại hay vector làm nhãn metric. Dashboard chỉ hiển thị độ đúng khi có nhãn đối chiếu cùng ấn bản.
- Tải đề xuất cho riêng RAG cục bộ là 1, 10, 20, 30 người cùng lúc, tách tài khoản chung và riêng, đọc lạnh và ấm. Mỗi ô chạy ba lượt 5 phút sau làm nóng 60 giây, ít nhất 1.000 request hợp lệ mỗi ô. Báo phần chờ và thời gian thực thi, không bỏ timeout. Mục tiêu thử p95 ≤100 ms cho select + tìm + resolve, p99 ≤250 ms, lỗi dưới 1%. Đây là ngân sách đề xuất, không thay SLA của B1 hoặc đo tốc độ của Python trong bộ thử.
- Sự cố lộ dữ liệu, trích nguồn đã rút, tư vấn trái hành động khẩn, vượt ngân sách hoặc sửa P1 đều buộc chặn ngay. Tắt kênh mới, tăng epoch, kiểm lại quyền bản gần nhất, chuyển sang ánh xạ có quyền hoặc thông báo giới hạn. Xác minh trên hai worker, lịch sử và cache. Lưu biên bản và chỉ mở lại sau đánh giá độc lập.
- Sau khi đạt trên môi trường thử, triển khai theo phê duyệt riêng. Thứ tự đề xuất là so ngầm, 5%, 25%, 100%. Không tự tăng tỷ lệ dựa trên thời gian hoặc số câu đã trả. Khi chưa có bằng chứng, mặc định tắt.
