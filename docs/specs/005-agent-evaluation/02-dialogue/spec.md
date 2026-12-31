# 02 · Điều phối hội thoại, câu hỏi và lựa chọn

[Chỉ mục](../spec.md) · [36 cặp hội thoại](../../../../eval/agents/v1_quality/dialogs.json) · [Bảng lỗi theo lượt](../../../../eval/agents/v1_quality/baseline/guided-errors.csv)

**P0 · Q01–Q04.** Người dùng đã bấm chọn phải thấy câu hỏi mới có ích hoặc hướng dẫn ngay. Dữ kiện đã rút không tự quay lại. Đọc [bộ chọn](../../../../v1/overlay/src/phisinglenai/agents/guided.py), [ngân hàng V1](../../../../v1/overlay/src/phisinglenai/agents/v1_decisions.json), [chính sách xác minh](../../../../src/phisinglenai/verification/policy.py), [bảng bổ sung](../../../../frontend/src/features/verification/ContextPanel.tsx) và [Mira](../../../../frontend/src/features/verification/MiraGuide.tsx).

## Q01 · Quyết định sau mỗi lượt

1. Kiểm chủ, trạng thái phiên, hạn, revision, bộ câu hỏi và sự việc. Lấy từng giá trị hiện hành cùng dấu rút. Hủy câu đang chờ nếu đã được trả lời qua lựa chọn, tin nhắn được xác nhận hoặc tab khác. Bỏ kết quả mạng có revision thấp hơn bản đang hiển thị.
2. Tách câu bắt buộc theo chính sách M7 và câu ngữ cảnh tự nguyện. Giữ giới hạn M7 theo P1. Dưới 0,35 chỉ hỏi một câu khi người dùng yêu cầu kiểm sâu. Từ 0,35 đến dưới 0,65 tối đa ba. Từ 0,65 đến dưới 0,85 tối đa hai. Từ 0,85 dùng hướng dẫn chung. Không kéo dài phiên hoặc đặt lại ngân sách bằng cách chuyển sang ngữ cảnh.
3. `guided.plan` hiện chỉ cho phiên được quản lý, bản tri thức phù hợp, đã có revision và toàn bộ dữ kiện nguy cơ hiện hữu là NO. Nếu không hợp lệ, dùng luồng M7/M9 đã kiểm soát. Không dùng câu tùy chọn để che cảnh báo cấp thiết. Nếu có đề xuất chờ, hiển thị xác nhận trước, chưa dùng đề xuất làm căn cứ tư vấn.
4. Trong luồng ngữ cảnh hợp lệ, bỏ mọi trường có giá trị, đã rút, người dùng từ chối trả lời hoặc đã chọn bỏ qua trong vòng hiện tại. Ưu tiên hỏi trường còn thiếu có thể thay đổi hành động. Khi một thông tin mơ hồ có thể làm đổi lời khuyên khẩn cấp, hỏi đúng chi tiết đó. Không tự đoán từ chọn “khác”.
5. Trả tối đa một câu mới cùng lý do ngắn, những mã đã xác nhận, danh sách mã lựa chọn đúng thứ tự và hướng dẫn dựa trên phần đủ căn cứ. Nếu không còn câu hữu ích thì kết thúc. Không ép người dùng bổ sung để nhận hướng dẫn an toàn.

## Q02 · Ngân hàng câu và phụ đề đề xuất

| Mã câu | Câu chính | Hai lựa chọn nghiệp vụ theo thứ tự | Câu phụ khi dễ nhầm |
|---|---|---|---|
| v1-JOB-0 | Bạn đã ứng bao nhiêu cho công việc này? | Chưa chuyển · Đã chuyển một phần | Chỉ tính khoản bạn thực sự đã gửi. Nếu trả đủ, chọn “Trường hợp khác”. |
| v1-JOB-1 | Bên tuyển có đổi nơi nhận tiền cọc không? | Đã đổi · Vẫn như cũ | So với thông tin họ đưa lúc đầu, không tính tài khoản nhận lương của bạn. |
| v1-INVEST-0 | Khoản rút lần này đã về đâu? | Mới hiện trên sàn · Đã về tài khoản thật | Nếu lần trước đã nhận, chỉ xét lần đang hỏi. |
| v1-INVEST-1 | Phí rút sẽ thu bằng cách nào? | Phải chuyển riêng · Khấu trừ vào tiền rút | Nếu mới phỏng đoán, có thể bỏ qua. |
| v1-RECOVERY-0 | Bạn đã trả tiền cho bên hứa lấy lại tiền chưa? | Chưa trả · Đã trả | Tách khoản này khỏi số tiền đã mất trước đó. |
| v1-RECOVERY-1 | Bạn đã cho bên hỗ trợ điều khiển thiết bị chưa? | Chưa cho · Đã cho | Chỉ cài ứng dụng chưa xác nhận họ điều khiển được máy. |

Đây là nội dung đề xuất để duyệt. Mã nghiệp vụ lấy theo [bảng sáu trường](../01-context/spec.md). “Chưa rõ”, “Trường hợp khác”, “Bỏ qua” và “Kết thúc” là điều khiển riêng, không biến thành lựa chọn phủ định hoặc mã KB. Mỗi câu có các thuộc tính ID, phiên bản, trường, điều kiện hiện, câu chính, câu phụ, lý do, danh sách lựa chọn, đích sau chọn, điều kiện dừng. Các biến thể phải giữ nghĩa và thứ tự mã. Dùng một biến thể ổn định qua tải lại. Nếu vừa giải thích và người dùng vẫn không rõ, dừng hỏi trường đó và trả hướng dẫn chung.

## Q03 · Bảng chuyển trạng thái

| Sau khi áp dụng thao tác hợp lệ | Kế hoạch mong đợi |
|---|---|
| Không có dòng ngữ cảnh | `select=None`, dùng chính sách mặc định, không tự mở phiên |
| Một trường xác nhận, một trường chưa có | `v1-{topic}-{missing}` và đúng hai mã của trường còn lại |
| Hai trường đã có hoặc một xác nhận và một đã rút | `v1-{topic}-done`, danh sách lựa chọn rỗng, chỉ trình bày dữ kiện còn hiệu lực |
| Chỉ còn dấu rút | `v1-withdrawn`, không hiển thị chủ đề cũ, không gợi ý lại |
| Dòng lặp, sai nguồn, sai trường, nhầm sự việc, lẫn chủ đề | Từ chối ghép. Tải lại bản hợp lệ hoặc dùng hướng dẫn chung. Không lấy dòng đầu làm đáp án |
| Hủy xem trước | Dữ kiện và câu cũ giữ nguyên nếu còn đúng. Câu chưa từng được xác nhận vẫn được phép hiện |

**Ví dụ liên lượt.** Với J06a, người dùng đã chọn SAME rồi nói đã nộp nửa cọc và bên tuyển đổi người nhận. Hiển thị cả hai ý. Sau khi xác nhận đủ, giữ PART_PAID và CHANGED, không hỏi thêm. Khi người dùng rút riêng ý đổi người nhận, chỉ còn PART_PAID. Không phục hồi SAME. Với I04a, đã có FEE_EXTRA và bổ sung “lần trước đã về, lần này chỉ hiện trên sàn”. Câu tiếp theo kết thúc khi xác nhận DISPLAY. Dù tên câu kết thúc giống nhau, đổi thành CREDITED vẫn bị chấm sai.

## Q04 · Kiểm thử

- [Ma trận](../../../../eval/agents/v1_quality/measure.py) phải đạt 48/48 và từ chối 15/15. Kiểm riêng nhóm chưa xác nhận, hủy, đã rút và hai ý. Đo cả `confirmed` vì so riêng ID câu bỏ lọt I04a. Câu trống, lý do trống hoặc lựa chọn của trường khác đều trượt.
- Trên 144 lượt, cần ít nhất 137 đúng, không gợi lại trường đã xử lý, không thêm khi phải giữ nguyên, giữ đúng cả 6 thao tác hủy. Phân biệt hỏi lại do đã ghi mà bị mất và hỏi lại do chưa nhận ra phát biểu. Bộ thử hiện mô phỏng bấm theo kịch bản. Để đo xác nhận thật, cần E2E ghi qua API rồi tải lại, thử hai tab và chuyển tài khoản.
- Trình duyệt phải đọc được thay đổi bằng bàn phím và trình đọc màn hình, giữ tiêu điểm đúng sau khi xác nhận, hỗ trợ quay lại xem và sửa rõ ràng. Chạy ở độ rộng 320 và 390 px, không phụ thuộc màu, không trộn câu cũ vào phiên mới. Liên kết [nghiệm thu](../08-release/spec.md).
