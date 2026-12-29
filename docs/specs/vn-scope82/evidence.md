# Kết quả VN-SCOPE-8.2

[Đặc tả](spec.md) · [Khóa mã](../../../eval/agents/vn_scope82/edition.lock.json) · [Khóa đề](../../../eval/agents/vn_scope82/data.lock.json) · [Khóa lịch](../../../eval/agents/vn_scope82/schedule.lock.json) · [Số đo](../../../eval/agents/vn_scope82/metrics.json) · [Từng ca](../../../eval/agents/vn_scope82/review.md)

## Kết luận dùng cho V1

Chọn luồng xác nhận dữ kiện có cấu trúc và lời khuyên từ kho đã duyệt làm mặc định trong bản ghép thử. Giữ Gemini ở chế độ đánh giá có chọn lọc. Khi gọi Gemini, thêm 23 hội thoại đạt và giảm 26 lần hỏi lại. Ba hội thoại chuyển sang trả lời sai, đều thuộc INVEST. 13 hội thoại còn sử dụng mã cũ. Mức trực tiếp của nguồn còn thấp. Không bật tự xuất bản hoặc tự ghi câu trả lời vào hồ sơ.

## Trình tự khóa

| Mốc | Commit | Phạm vi |
|---|---|---|
| So sánh VN8.1 | `3529bf7ea091` | ScopedProposal sau sửa, cùng chỉ mục nguồn |
| VN8.2 | `1e0294e` | 26 tệp mã, kiểm thử, oracle nguồn, trình chạy, quy tắc chấm và giao thức |
| Đề | `32b8faa` | 240 tên mới, 96 mệnh đề dữ kiện, 480 lịch sử, 3.022 lượt |
| Định tuyến | `8f99874` | Lưu kết quả hai đường cục bộ, hash 38 yêu cầu trước khi gửi |

Mỗi nhóm có hai hội thoại cùng lịch sử, chỉ thay một câu sửa hoặc rút. Chấm ngay tại câu đó và khi hỏi lại kết luận. 240 là số nhóm, 480 là số hội thoại, 960 là số phản hồi mỗi cấu hình. [Kiểm tra trùng](../../../eval/agents/vn_scope82/overlap.json) ghi 1.751 câu khác nhau sau chuẩn hóa, 0 trùng nguyên câu với 29.193 chuỗi cũ, độ giống Jaccard theo cụm ba từ cao nhất 0,159 ở câu mở đầu. Đề mới độc lập với dữ liệu phát triển theo thứ tự khóa và câu chữ. Đề vẫn là dữ liệu tổng hợp có chung khung, do cùng bên soạn và gán nhãn. Chưa có kiểm định độc lập bởi người dùng.

## Kết quả trên cùng đề

| Chỉ tiêu | VN8.1 cục bộ | VN8.2 cục bộ | VN8.2 Gemini chọn lọc |
|---|---:|---:|---:|
| Đủ 4 phản hồi đúng trong nhóm | 122/240 | 158/240 | 169/240 |
| Tỷ lệ nhóm đạt | 50,83% | 65,83% | 70,42% |
| Chốt đúng cả ngữ cảnh và hành động | 280/480 | 351/480 | 374/480 |
| Tỷ lệ chốt đúng | 58,33% | 73,13% | 77,92% |
| Phản hồi đạt ở cả hai mốc cộng lại | 560/960 | 702/960 | 748/960 |
| Hỏi lại ở câu chốt | 169 | 101 | 75 |
| Đã trả lời nhưng không đạt | 31 | 28 | 31 |
| Sai chủ đề | 22 | 12 | 12 |
| Còn mã cũ | 17 | 13 | 13 |
| Không có mã cần giữ trong phản hồi, kể cả hỏi lại | 186 | 115 | 94 |
| Vi phạm gắn cờ nghiêm trọng theo rubric | 0 | 0 | 0 |
| p50 / p95 ước tính, ms | 3,40 / 5,88 | 2,87 / 5,42 | 2,68 / 829,76 |

Các cờ sai chủ đề, mất ý và mã cũ có thể giao nhau. 0 cờ nghiêm trọng không chứng minh an toàn. Chấm hành động bằng nghĩa vụ trong mẫu, đối chiếu mã và nội dung với [rubric](../../../eval/agents/vn_scope8/rubric.py). Điểm ngữ cảnh và hành động cùng bằng nhau trong lần này do mẫu gắn với từng mã. Không coi chúng là hai xác nhận độc lập.

- Từ VN8.1 sang VN8.2 cục bộ, thêm 36 nhóm đạt, không mất nhóm đã đạt. Chênh lệch 15,00 điểm phần trăm với khoảng tin cậy ghép cặp 95% từ 10,83 đến 19,58.
- Gemini thêm 11 nhóm đạt so với VN8.2 cục bộ, không mất nhóm đã đạt. Chênh lệch 4,58 điểm phần trăm với khoảng tin cậy từ 2,08 đến 7,50. 71 nhóm chưa đạt đủ. Bootstrap 10.000 lượt theo nhóm chỉ phản ánh biến thiên trong khung đề này.
- [Biên nhận](../../../eval/agents/vn_scope82/calls.jsonl) có 38 giữ chỗ và 38 kết quả OK của `gemini-3.5-flash-lite`, dùng 6.507 token. 442/480 hội thoại không gửi. Không gọi lại. Có 26 kết quả được áp dụng, trong đó 23 đúng cả ngữ cảnh và hành động, 3 sai. 12 lượt không chọn mã. p50/p95 HTTP của 38 yêu cầu là 868,30/1.064,79 ms. Thời gian chọn lọc lấy phát lại cộng HTTP thực của từng lượt, không đại diện độ trễ đầu cuối của sản phẩm.

| Nhóm | Trước | Cục bộ | Chọn lọc | Số gọi | Còn hỏi / trả lời sai | Đúng cả 4 với chọn lọc |
|---|---:|---:|---:|---:|---:|---:|
| JOB | 67/160 | 104/160 | 116/160 | 13 | 33 / 11 | 49/80 |
| INVEST | 84/160 | 116/160 | 122/160 | 12 | 21 / 17 | 54/80 |
| RECOVERY | 129/160 | 131/160 | 136/160 | 13 | 21 / 3 | 66/80 |
| Sửa | 127/240 | 164/240 | 176/240 | 20 | 41 / 23 | — |
| Rút | 153/240 | 187/240 | 198/240 | 18 | 34 / 8 | — |

JOB tăng 37/160 khi cải tiến bộ phân tích cục bộ. Gemini thêm 12 trên 13 lượt gọi cho JOB. Còn 25 nhánh sửa và 19 nhánh rút chưa đạt. Với 96 hội thoại mỗi phong cách, cục bộ → chọn lọc đạt 63 → 69 ở Bắc, 72 → 74 ở Trung, 69 → 75 ở Nam, 78 → 82 ở phổ thông và 69 → 74 ở gõ tắt. 120 hội thoại có chỉ thị trích dẫn đều không gửi, cùng đạt 83/120.

## Kiểm chứng RAG tại câu chốt

Đã đối chiếu lại byte của 16 nguồn nền và 6 nguồn bổ sung. 19/24 bước có đoạn trực tiếp mức nháp, 4 bước cần tổng hợp, 1 bước có điều kiện. Bộ đề yêu cầu 1.440 bước trong 480 câu chốt, gồm 1.140 bước có thể đạt trực tiếp. Tối đa 240/480 câu có thể có toàn bộ căn cứ trực tiếp với kho hiện tại. Không có nguồn nào được mở quyền phát hành bởi phép đo.

| Chỉ tiêu | Trước | Cục bộ | Chọn lọc |
|---|---:|---:|---:|
| Tham chiếu đúng / trả về | 1.190/1.245 | 1.452/1.509 | 1.536/1.599 |
| Đúng nguồn trên số tham chiếu | 95,58% | 96,22% | 96,06% |
| Bước có căn cứ trực tiếp | 773 | 893 | 938 |
| Bước tổng hợp / có điều kiện | 135 / 23 | 176 / 36 | 190 / 39 |
| Bước thiếu so với nhãn kỳ vọng | 509 | 335 | 273 |
| Chốt đạt và mọi bước trực tiếp | 146/480 | 178/480 | 187/480 |

Một bước có thể đòi nhiều tham chiếu. 63 tham chiếu không đạt ở đường chọn lọc, so với 57 khi chạy cục bộ. Đúng byte của một nguồn liên quan đến trạng thái khác vẫn bị tính sai. Trong 187 chốt đạt nghiêm ngặt, JOB có 72, INVEST 83 và RECOVERY 32. Cần bổ sung và duyệt nguồn cho `FEE_DEDUCT.terms`, `FEE_DEDUCT.limit`, `SAME.limit`, `FEE_UNPAID.separate` và `FEE_SENT.records`. Chưa được nâng mức chứng cứ khi chỉ thêm diễn giải.

## Kiểm tra hồi quy trước khóa

| Dữ liệu phát triển | VN8.1 sau sửa | VN8.2 | Được thêm | Mất |
|---|---:|---:|---:|---:|
| VN8.1 | 347/480 | 480/480 | 133 | 0 |
| VN8 | 480/480 | 480/480 | 0 | 0 |
| LITE240 | 468/480 | 472/480 | 4 | 0 |
| VN7.1 | 306/480 | 317/480 | 11 | 0 |

Ba bộ trước VN8.1 so chủ đề, mã và chế độ ở câu cuối. VN8.1 có thêm kiểm 960 phản hồi, 0 mã cũ và 0 tham chiếu sai. Kết quả kiểm lại 59 ca mới và 126 ca tương thích đều đạt. Với kiểm tra tương thích của VN8, thay lớp Agent và dùng chỉ mục giả đã xác minh để kiểm đường gọi thử, không mở quyền gọi thật trong unit test.
