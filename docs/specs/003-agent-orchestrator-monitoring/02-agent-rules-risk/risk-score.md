# Risk Score và sổ đóng góp

[Spec](spec.md) · [Rule Base](rule-base.md) · [Bộ số minh họa](policy.json)

## RS1 · Bốn đại lượng tách biệt

| Giá trị | Dải và nơi sinh | Quyền sử dụng |
|---|---|---|
| P1 | [0,1], dịch vụ assessment đọc đầu ra đã hiệu chuẩn của bundle được duyệt | Điểm chính thức duy nhất. Ghi một lần kèm bundle, calibration, extractor, policy, snapshot. Agent chỉ đọc |
| P2 shadow | null hoặc [0,1], bộ tính deterministic sau xác nhận | Đối chiếu nghiên cứu. Không hiển thị cho user, không xếp hạng RAG, không mở quyền gọi ngoài |
| Điểm truy xuất | Jaccard [0,1] trên mã, có thể vắng | Thứ tự ứng viên hợp lệ trong KB |
| Giá trị câu hỏi | Thứ tự rời rạc theo ảnh hưởng hành động và dữ kiện thiếu | Chọn câu kế. Không cộng vào P1 hoặc P2 |

Đầu vào nhận P1 dạng thập phân chính xác với độ chính xác đã lưu. Kiểm hữu hạn, khoảng, bundle và mức đã lưu trước sử dụng. LOW nếu dưới 0,35. MEDIUM từ 0,35 đến dưới 0,65. HIGH từ 0,65 đến dưới 0,85. CRITICAL từ 0,85. So trước làm tròn. Sai mức và điểm, thiếu phiên bản hoặc không có P1 thì dừng xác minh, ghi lỗi toàn vẹn và chuyển điều tra. Không thay bằng số 0. Không tính trung bình với điểm nhãn T, số luật B0, độ tự tin LLM hoặc độ giống KB.

## RS2 · Thuật toán tính lại

1. Đọc cùng chủ, assessment, phiên và policy đã ghim. Một revision cho một lần xác nhận hợp lệ. Với mỗi mã chỉ giữ câu hiệu lực cuối, kiểm chuỗi thay thế đúng câu, không có vòng hoặc hai đầu hiệu lực. Từ chối bản ghi trộn phiên, revision mâu thuẫn hoặc mã ngoài danh mục.
2. Không có xác nhận thì P2=null. Có ít nhất một xác nhận thì lấy P1 làm gốc. Bỏ qua lượt skip, candidate và câu chưa trả lời. UNKNOWN là xác nhận hợp lệ, cộng 0. Nếu bộ trọng số thiếu hoặc sai bản, để P2=null và báo POLICY_INVALID, P1 và cảnh báo bảo vệ vẫn giữ.
3. Chỉ cộng khi YES đã xác nhận, nguồn SELF_DECLARED, kênh PRIVATE, chưa có cùng sự kiện nền và không lặp. Backend xác định `event_key=(assessment, code, channel, event_ref)` từ nguồn và câu đã xác nhận, không tin cờ new do client gửi. Nếu người dùng chỉ thuật lại E-ID trên trang, gắn DUPLICATE_BASELINE. Kênh chưa rõ gắn UNRESOLVED, không cộng. Mỗi mã đóng góp tối đa một lần cho mỗi assessment dù có nhiều lần nhắc.
4. Trọng số R01=0,12, R02=0,10, R03=0,18, R04=0, R05=0, R06=0,15, R07=0,10. Dùng Decimal, không làm tròn trung gian. `raw_delta = sum(eligible_weight)`. `p2_shadow = min(1, p1 + raw_delta)`. `applied_delta = p2_shadow − p1`. Tính lại từ P1 sau sửa, không trừ từ P2 đã bão hòa.
5. Ghi cùng revision với fact. Sổ đóng góp riêng có mã, revision, origin, tham chiếu nguồn nội bộ, trạng thái YES/NO/UNKNOWN, lý do lấy hoặc loại, trọng số bản ghim và delta áp dụng toàn phiên. Không xuất sổ chi tiết ra dashboard, prompt hoặc kho dùng chung. Giữ theo vòng đời ngữ cảnh riêng.

## RS3 · Ví dụ khóa kết quả

| P1 | Trạng thái hiệu lực | Δ thô | P2 | Giải thích |
|---:|---|---:|---:|---|
| 0,58 | Chưa xác nhận, chỉ có HINT R03 | — | null | Không có fact |
| 0,58 | R01=YES chỉ kể lại đồng hồ trang | 0 | 0,58 | Không có sự kiện mới |
| 0,58 | R03=UNKNOWN và R04=YES | 0 | 0,58 | R04 có thể đổi hướng dẫn |
| 0,58 | R03=YES mới, R01=YES mới | 0,30 | 0,88 | Mức chính thức vẫn MEDIUM |
| 0,58 | Sửa R01 thành NO ở ví dụ trên | 0,18 | 0,76 | Xóa đúng đóng góp |
| 0,81 | R03 và R06 độc lập | 0,33 | 1 | Δ áp dụng chỉ 0,19 |
| 0,81 | Gỡ R03 ở ví dụ trên | 0,15 | 0,96 | Không lấy 1 trừ 0,18 |

Các dòng nhiều yếu tố khẩn là kiểm đơn vị bằng lịch sử giả lập. Trong phiên thực, dừng sớm vẫn có ưu tiên. Không hỏi thêm để tăng P2.

## RS4 · Đánh giá riêng

Bắt buộc delta ngoài danh mục, đổi P1, gán điểm từ UNKNOWN, cộng kép và lệch replay đều bằng 0. Báo tỷ lệ có xác nhận, có sự kiện mới, P2 chạm trần, phân bố raw/applied delta, đảo thứ tự theo nhóm và thay đổi hành động gây hại sau hỏi. Không lấy việc P2 tăng làm tiêu chí thành công. Muốn dùng P2 cho quyết định thật phải có đặc tả phê duyệt riêng, nhãn độc lập, kiểm hiệu chuẩn, sai lệch nhóm, tác động hành động và điều kiện quay lui. Mốc này giữ shadow.
