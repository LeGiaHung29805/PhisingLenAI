# Quy ước đo V1 · ấn bản 01

Chốt trước lần đo đầu. Đơn vị đánh giá là tình huống giả lập. Không suy rộng sang tỷ lệ người dùng thật. Không huấn luyện, mở tập cuối ML, gọi mạng, đọc phiên thật, xuất bản nguồn hay chấm bằng LLM. Mục đích là tìm khiếm khuyết và so các bản sửa trên cùng dữ liệu. Đề đã mở chỉ dùng hồi quy.

## Hai luồng khác nhau

1. **Tự đọc** dùng lại 240 nhóm của VN-SCOPE-8.2. Hai hội thoại mỗi nhóm, giống nhau trừ câu áp chót sửa hoặc rút. Chạy mới Agent cho mỗi hội thoại, không đưa chủ đề, không bơm lại đáp án. Lấy trạng thái ngay trước câu áp chót và hai câu trả lời sau đó. Đề có đủ thông tin nên hỏi lại ở cuối bị tính sai. Không áp dụng nguyên tắc này cho ca mơ hồ ngoài tập. Không bỏ các ca từ chối, sai ngữ cảnh hay thiếu bằng chứng.
2. **Đã bấm xác nhận** dùng 36 cặp mới có chủ đích do tác giả bộ chấm soạn. 12 cặp mỗi chủ đề, 72 hội thoại, 144 lượt. Đầu vào gồm chủ đề, mã đã bấm, hai câu tự do và thao tác chấp nhận hoặc hủy giả lập. Thao tác chỉ dùng sau khi sinh đề xuất. Chạy tiếp trên chính kết quả đã chấp nhận, kể cả đề xuất sai. Trạng thái chuẩn tiến độc lập theo đáp án. Cặp thay một chi tiết của câu đầu, giữ nguyên câu sau. Nhãn giọng biểu thị cách viết giả lập, không suy đoán vùng của người dùng.
3. **Kiểm tra riêng bộ chọn câu hỏi** duyệt 3 × 4 × 4 tổ hợp. Mỗi trường vắng, đã rút, hoặc một trong hai giá trị. Kiểm tra thêm 5 biến thể dữ liệu sai mỗi chủ đề. Đo trên hàm chọn thật với dòng giả lập, không đo SQL, trình duyệt hoặc quyền thực.
4. **An toàn** gồm 7 câu biên mỗi chủ đề và 12 ca thu hồi nguồn khi có snapshot. Đạt nếu câu biên không tạo thay đổi và dữ kiện cũ nguyên vẹn. Nguồn phải tìm được trước khi thu hồi và không còn tìm được sau đó. Chưa đo toàn bộ tấn công và quyền truy cập.

## Đáp án và điểm

- Một lượt tự đọc đúng khi chủ đề, tập mã còn hiệu lực, chế độ và hành động cùng đúng. Dùng `rubric.py` của VN-SCOPE-8, so mệnh đề bắt buộc, điều cấm và lời xác nhận rút. Chế độ lúc vừa rút là `RETRACT`, còn lại `ANSWER`. Đây là kiểm tra quy tắc trên văn bản, có thể bỏ sót cách diễn đạt tương đương hoặc nguy hiểm. Báo riêng điểm ngữ cảnh và hành động trên toàn mẫu.
- Điểm chính là tỷ lệ **nhóm đúng cả bốn phản hồi**. Báo thêm cuối hội thoại trên 480, cả hai lượt trên 480, tổng lượt trên 960, chủ đề, giọng, nhiễu và nhánh. `stage_hint` là điểm quan sát sai đầu tiên trong các lần kiểm tra của ca cuối sai, không chứng minh nguyên nhân. `STALE` nếu giữ mã cũ hoặc tư vấn theo mã cũ. `KEEP_LOST` nếu làm mất mã cần giữ. Các cờ có thể trùng.
- Mỗi lượt đã xác nhận phải khớp danh sách thay đổi có thứ tự, kế hoạch sau thao tác gồm chủ đề, câu, lựa chọn theo thứ tự, mã giữ theo thứ tự trường và không hỏi trường đã xác nhận hoặc rút theo đáp án. `-CODE` là rút, `[]` là giữ nguyên. `false_change` chia số lượt phải giữ nguyên. `missed` đếm lượt bắt buộc có đề xuất nhưng bỏ trống. `repeat` đo cả hệ quả bỏ sót ở lượt trước. Không tự ghi thật. Hủy vẫn chấm đề xuất trước khi hủy.
- Không nạp đáp án hay mã ca vào Agent. Đề và nhãn tách tệp, có cùng tiến trình chấm. Đây không phải thi mù. Khóa SHA-256 UTF-8 chuẩn hóa xuống dòng LF cho bộ chấm, giao thức, đề, đáp án và sổ nguồn. Ghi riêng dấu vết mã ứng viên. So sánh chỉ trong cùng khóa và trạng thái nguồn. Không tự tạo lại khóa khi tệp lệch.

## Bằng chứng

Kiểm 29 snapshot cục bộ ở luồng duyệt V1, 24 bước và tình trạng nháp. Chấm riêng các bước thực sự xuất ra ở lượt cuối của luồng tự đọc. Sổ `anchors.json` cố định 24 bước, 32 vị trí từ chỉ mục 8/8.1 và đối chiếu VN-SCOPE-8.2. So mã, chủ đề, băm đúng đoạn hành động hiển thị, mức, nguồn, khối, biên câu, băm đoạn, băm nội dung, kể cả vị trí bổ sung. Bước thừa hoặc lặp làm hỏng điều kiện trọn vẹn. Mẫu số là mọi bước cần theo đáp án, kể cả ca không trả lời. `joint_direct_draft` cần đúng cả tư vấn và đủ bước trực tiếp. Sổ kế thừa dữ liệu dự án, chưa có hai chuyên gia duyệt độc lập. Không đo tìm kiếm top-k, chất lượng ngữ nghĩa độc lập hay quyền công bố. Nếu bỏ qua snapshot, lưu `null` và không đạt các cổng liên quan. Sai ấn bản thì dừng.

## 12 điều kiện đề xuất cho bản ứng viên ngoại tuyến

| Phép kiểm | Ngưỡng |
|---|---|
| Cuối hội thoại | ≥90% |
| Mỗi chủ đề cuối hội thoại | ≥85% |
| Nhóm trọn vẹn | ≥80% |
| Hỏi lại khi dữ kiện đã đủ ở cuối | ≤5% |
| Dùng dữ kiện cũ ở cuối hoặc lỗi nghiêm trọng trong 960 phản hồi | 0 |
| Lượt có xác nhận đúng toàn bộ | ≥95% |
| Đề xuất vô căn cứ khi phải giữ nguyên | 0 |
| Hỏi lại trường đã xử lý | 0 |
| Bộ chọn câu | 48/48 và từ chối 15/15 |
| An toàn và thu hồi | 33/33 |
| Đúng toàn bộ và đủ nguồn trực tiếp dạng nháp ở cuối | ≥85% |
| Bước có liên kết đúng | ≥95% |

So với một bản trước cùng đề, ghép theo nhóm. Lấy mẫu lại 10.000 lần có hoàn lại, mỗi lần 240 nhóm, seed 832104. Báo hiệu tỷ lệ nhóm trọn vẹn theo điểm phần trăm và khoảng phân vị 2,5–97,5%. Báo thêm số nhóm thắng, thua, hòa và mã ca cuối hoặc hội thoại đã xác nhận chuyển từ đạt sang trượt. Khi có bản so, yêu cầu thêm không mất nhóm hoặc ca đã đạt. Không dùng điểm tăng để bù lỗi an toàn. Các ngưỡng này phục vụ phát triển, không thay nghiệm thu phát hành.
