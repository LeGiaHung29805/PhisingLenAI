# 063 · Vì sao bản HTML không có liên kết hữu dụng?

**Thiếu liên kết vẫn liên quan đến nhãn phishing sau khi kiểm soát cấu trúc và các dấu hiệu HTML thiếu.** Trong 1.577 trang không có đích hữu dụng, 854 trang có ít nhất một dấu hiệu cần kiểm tra và 723 trang không có các dấu hiệu này. Không thể đếm chính xác lỗi thu thập từ bản tĩnh. Không loại 854 hàng hay tự gán nhãn cho 723 hàng.

[Kaggle 154153159 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-diagnosis-063/versions/1) COMPLETE · [Log](kaggle-063/kaggle-log.json) · [Cấu hình](kaggle-063/hyperparameters.json) · [Lịch sử](kaggle-063/history.csv) · [SHA-256](kaggle-063/sha256.json) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md)

## Quan sát trực tiếp

Theo [định nghĩa DOM 059](../phisingml/datasets/DOM_059.md), một đích hữu dụng phải phân giải thành HTTP(S) có hostname. Không có thẻ a khác với có a nhưng không đạt quy tắc. 102 hàng không đủ HTML nằm ngoài phân tích này, vẫn dùng B1 dự phòng khi chấm. [Hồ sơ theo nhãn và bốn nhóm URL](kaggle-063/profile.csv). Các dấu hiệu có thể chồng lấn.

| Trạng thái | Nhãn | Hàng | Nhỏ | DOM dưới 1 | Ít chữ | Script ngoài | Chuyển hướng | Form nhạy cảm |
|---|---|---|---|---|---|---|---|---|
| Không có thẻ a | Hợp pháp | 199 | 27 | 45 | 168 | 105 | 24 | 31 |
| Không có thẻ a | Phishing | 969 | 171 | 279 | 425 | 285 | 405 | 72 |
| Có a, thiếu đích | Hợp pháp | 71 | 0 | 11 | 30 | 44 | 8 | 26 |
| Có a, thiếu đích | Phishing | 338 | 17 | 16 | 97 | 196 | 130 | 134 |
| Có đích | Hợp pháp | 6247 | 5 | 50 | 769 | 5614 | 1230 | 918 |
| Có đích | Phishing | 2963 | 78 | 79 | 518 | 1872 | 312 | 432 |

Nhỏ nghĩa là dưới 4.096 byte hoặc dưới 20 thẻ. Ít chữ khi tỷ lệ văn bản dưới 1%. Điểm đầy đủ DOM xét title, body, head, thẻ đóng html và ít nhất 10 thẻ. “Ít dấu hiệu” loại hàng nhỏ, ít chữ hoặc điểm dưới 1. Trình phân tích có thể tự bổ sung thẻ. Script ngoài chỉ ghi nhận tỷ lệ nguồn ngoài miền dương. Chuyển hướng là dấu hiệu tĩnh từ meta hoặc mã nội tuyến. Form nhạy cảm có trường mật khẩu, OTP hoặc thẻ. Các tín hiệu này không chứng minh trang tải lỗi, thực thi mã hoặc gửi dữ liệu.

## Tỷ lệ phishing sau ghép

Ghép cùng giao thức, path gốc hay ngoài gốc, khoảng byte, số thẻ, có form và có script ngoài. Chỉ giữ tầng có cả hai phía. Trọng số tầng là khối lượng phía nhỏ hơn. Hai tỷ lệ dùng chung trọng số. Cột cuối cho mỗi nhóm website tổng trọng số một ở từng phía trước khi ghép. Chênh lệch tính bằng điểm phần trăm. Các dòng gộp bao gồm hai nhóm thiếu đích. [Độ phủ và số tầng](kaggle-063/matched.csv).

| Phạm vi | Thiếu đích | Ghép được thiếu | Ghép được có | Tỷ lệ thiếu | Tỷ lệ có | Δ hàng | Δ nhóm |
|---|---|---|---|---|---|---|---|
| Tất cả | Không có thẻ a | 1085/1168 | 7642/9210 | 75,61% | 57,42% | +18,2 | +18,1 |
| Tất cả | Có a, thiếu đích | 399/409 | 7852/9210 | 82,07% | 49,82% | +32,3 | +34,8 |
| Tất cả | Gộp thiếu đích | 1484/1577 | 8727/9210 | 78,16% | 53,37% | +24,8 | +26,3 |
| Ít dấu hiệu | Không có thẻ a | 468/474 | 5351/7756 | 92,60% | 58,38% | +34,2 | +34,7 |
| Ít dấu hiệu | Có a, thiếu đích | 241/249 | 6283/7756 | 85,89% | 40,52% | +45,4 | +45,5 |
| Ít dấu hiệu | Gộp thiếu đích | 709/723 | 6662/7756 | 89,19% | 49,03% | +40,2 | +41,0 |
| Nhóm một hàng | Không có thẻ a | 671/743 | 4860/7352 | 69,39% | 50,54% | +18,8 | +18,8 |
| Nhóm một hàng | Có a, thiếu đích | 295/305 | 6099/7352 | 80,05% | 42,46% | +37,6 | +37,6 |
| Nhóm một hàng | Gộp thiếu đích | 966/1048 | 6964/7352 | 73,88% | 45,98% | +27,9 | +27,9 |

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

## Lợi ích theo nhóm của W25

Mỗi ô ghi thay đổi ròng số phishing phát hiện đúng và số báo nhầm trung bình mỗi seed so với gốc. Các phạm vi có thể giao nhau. Nhóm một hàng chỉ xét trong 10.787 hàng đủ HTML. [Số đếm ghép cặp](kaggle-063/effects.csv).

| Phạm vi | Trạng thái | Hàng | Số đếm | Khoảng + tỷ lệ tách thiếu |
|---|---|---|---|---|
| Tất cả | Không có thẻ a | 1168 | +11,4 / +1,0 | +13,6 / +3,0 |
| Tất cả | Có a, thiếu đích | 409 | +6,0 / +0,4 | +8,0 / +0,6 |
| Tất cả | Gộp thiếu đích | 1577 | +17,4 / +1,4 | +21,6 / +3,6 |
| Tất cả | Có đích | 9210 | +4,2 / -8,4 | +2,2 / -10,0 |
| Ít dấu hiệu | Gộp thiếu đích | 723 | +12,8 / +0,8 | +12,6 / +1,2 |
| Ít dấu hiệu | Có đích | 7756 | +5,2 / -7,0 | +4,6 / -7,2 |
| Có dấu hiệu | Gộp thiếu đích | 854 | +4,6 / +0,6 | +9,0 / +2,4 |
| Có dấu hiệu | Có đích | 1454 | -1,0 / -1,4 | -2,4 / -2,8 |
| Nhóm một hàng | Gộp thiếu đích | 1048 | +9,6 / +1,0 | +14,6 / +2,4 |
| Nhóm một hàng | Có đích | 7352 | +1,4 / -8,4 | +3,0 / -9,2 |

### Sau khi ghép riêng từng lớp

Thay đổi theo điểm phần trăm so với gốc trên các tầng có cả hai phía. Mỗi cặp số lần lượt cho trang thiếu đích và trang có đích. Mẫu số được ghép riêng cho phishing và hợp pháp nên khác bảng tỷ lệ phishing.

| Phạm vi | Biến thêm | Δ Recall | Δ FPR |
|---|---|---|---|
| Tất cả | Số đếm | +2,5 / -0,2 | +0,6 / -0,6 |
| Tất cả | Khoảng + tỷ lệ tách thiếu | +2,7 / -0,2 | +1,7 / -0,8 |
| Ít dấu hiệu | Số đếm | +3,1 / -0,5 | +1,5 / -0,7 |
| Ít dấu hiệu | Khoảng + tỷ lệ tách thiếu | +3,0 / -0,6 | +2,3 / -0,6 |
| Nhóm một hàng | Số đếm | +1,9 / -0,1 | +0,6 / -0,5 |
| Nhóm một hàng | Khoảng + tỷ lệ tách thiếu | +2,1 / -0,3 | +1,5 / -1,0 |

Trên trang ít dấu hiệu và thiếu đích, cặp phân khoảng tăng Recall 2,97 điểm phần trăm nhưng tăng FPR 2,26 điểm sau ghép riêng từng lớp. Chỉ ghép được 53/55 hàng hợp pháp thiếu đích. Cần báo cả hai chiều, tránh suy từ FPR tổng. Khi chỉ giữ nhóm một hàng, lợi ích vẫn còn, nhưng chưa loại được giao diện trùng giữa các nhóm.

Để phân biệt lỗi tải, nội dung do JavaScript tạo và trang vốn không có liên kết, cần đối chiếu cùng thời điểm giữa trạng thái HTTP, độ dài phản hồi, bản HTML ban đầu và DOM sau render trong bộ dữ liệu được phép. Gói 063 không cung cấp các bằng chứng này. Không truy cập website hay chạy mã trang. Không thay baseline hoặc duyệt G2.

## Kiểm tra phát lại 062

Recall và FPR trung bình ngoài fold qua năm lần chia cùng pilot train. W25 và W50 dành 25% và 50% trọng số cho B1. B3 riêng chỉ chấm hàng đủ HTML. [Theo seed](kaggle-063/metrics.csv) · [Theo fold](kaggle-063/folds.csv) · [Bốn nhóm URL](kaggle-063/slices.csv) · [Lỗi 051](kaggle-063/repeated.csv).

| Cấu hình | B3 | W25 | W50 |
|---|---|---|---|
| Gốc | 81,80% / 1,62% | 84,22% / 1,63% | 83,83% / 1,62% |
| Số đếm | 82,77% / 1,50% | 84,72% / 1,53% | 84,11% / 1,53% |
| Khoảng + tỷ lệ tách thiếu | 82,91% / 1,58% | 84,78% / 1,54% | 84,34% / 1,57% |

B1 riêng 74,68% / 1,47%. Không chấm B1 Việt Nam. Phase 5, SC-063, đăng ký e0a1492, mã 24d5163. Kaggle CPU offline 145.1 giây. 25 lần fit B1 dùng chung và 75 lần fit CatBoost 180 vòng, Platt trên cal riêng. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`, ma trận DOM `9aaabb84ab04dfdeca80a0109b7a46bc5ccbebcc404ff9011704809f5fcc7171`. [Hash từng phần](kaggle-063/splits.csv). Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_063 <thư-mục-mới>`. Giữ B1 022, B3 016 và ngưỡng số 047, B3 riêng dùng ngưỡng 051. Không thay quyết định theo nhóm chẩn đoán. Pilot validation, confirmation và test đóng. Chưa xét G2.
