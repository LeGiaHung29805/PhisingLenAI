# 063 · Thiếu liên kết và chất lượng HTML

[Kaggle 154153159 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-diagnosis-063/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-063.md) · [next_turn](../next_turn/2026-12-23-063-link-diagnosis.md) · [Lộ trình](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063070)

Phase 5. Tái hiện ba đối chứng 062. W25 phân khoảng và tỷ lệ tách thiếu 84,775% Recall và 1,535% FPR. 208 kiểm thử đạt. Giữ B1 022, B3 016 và ngưỡng 047. Pilot validation, confirmation và test đóng. Chưa xét G2.

Trong nhóm ít dấu hiệu, ghép được 709/723 hàng thiếu đích và 6.662/7.756 hàng có đích qua 77 tầng. Tỷ lệ phishing sau ghép là 89,19% và 49,03%, chênh khoảng 40,2 điểm phần trăm theo số chưa làm tròn. Khi cân bằng theo nhóm website, chênh lệch vẫn là 41,0 điểm. Đây là tỷ lệ trong pilot đã chọn, không phải xác suất một website thực tế là phishing. Các phép ghép khác nhau có đối chứng khác nhau.

### Hai kiểu thiếu đích cần kiểm tra riêng

Đếm trước ghép trên 723 trang ít dấu hiệu. Hai cờ chuyển hướng và form có thể cùng xuất hiện.

| Dạng thiếu | Nhãn | Số trang | Dấu hiệu chuyển hướng | Form nhạy cảm |
|---|---|---:|---:|---:|
| Không có thẻ a | Phishing | 453 | 326 | 45 |
| Không có thẻ a | Hợp pháp | 21 | 3 | 9 |
| Có a nhưng thiếu đích | Phishing | 215 | 72 | 98 |
| Có a nhưng thiếu đích | Hợp pháp | 34 | 3 | 15 |

Dấu hiệu chuyển hướng xuất hiện ở 398/668 trang phishing (59,6%) và 6/55 trang hợp pháp (10,9%). Riêng HTTPS ngoài gốc là 307/439 và 6/50. Form nhạy cảm trên trang có a nhưng thiếu đích xuất hiện ở 98/215 phishing và 15/34 hợp pháp, tỷ lệ khá gần nhau. Đây là quan sát thăm dò, chưa đo tác dụng dự đoán độc lập. B3 đã có cờ meta refresh và chuyển hướng nội tuyến. Không thêm cờ trùng hoặc dùng chuyển hướng làm quy tắc chặn.

Trên trang ít dấu hiệu và thiếu đích, cặp phân khoảng tăng Recall 2,97 điểm phần trăm nhưng tăng FPR 2,26 điểm sau ghép riêng từng lớp. Chỉ ghép được 53/55 hàng hợp pháp thiếu đích. Cần báo cả hai chiều, tránh suy từ FPR tổng. Khi chỉ giữ nhóm một hàng, lợi ích vẫn còn, nhưng chưa loại được giao diện trùng giữa các nhóm.

Để phân biệt lỗi tải, nội dung sinh động và trang vốn không có liên kết, cần đối chiếu cùng thời điểm giữa trạng thái HTTP, độ dài phản hồi, bản HTML ban đầu và DOM sau render trong bộ dữ liệu được phép. Gói 063 không cung cấp các bằng chứng này. Không truy cập website hay chạy mã trang. Không thay baseline hoặc duyệt G2.
