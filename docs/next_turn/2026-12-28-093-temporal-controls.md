# 093 · Bàn giao · B3 theo thời gian, cỡ mẫu và ngưỡng

Phase 5 · `experiment/ml-temporal-controls-093` → `develop` · [Kaggle 155725872 v2 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-temporal-controls-093/versions/2) · [Báo cáo](../../reports/kaggle-093.md) · [Bài học](../rut_kinh_nghiem/2026-12-28-093-temporal-controls.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md#sc-093) · [Hash và script](../../reports/kaggle-093/sha256.json)

Đọc đủ 93 cặp 001–092 gồm 075B, hai mục lục và sổ rủi ro. Nhánh kế thừa 092 ở `9a93bc8`. Đăng ký `8a12605`. [v1](../../reports/kaggle-093/v1-error.json) dừng trước fit thật vì mã nhóm số tạo thứ tự khác chuỗi. v2 `f1ad00f` khôi phục thứ tự 006, khớp hash và TP/FP/TN/FN của 091 cả 5 seed. Kaggle CPU riêng tư 119,41 giây, 100 lần fit B3, 150 hiệu chuẩn, 250 ngưỡng, 379 kiểm thử đạt. Chạy lại kiểm tra 082, 087, 092 và `uv run --locked --group ml python -m phisingml.training.report_093 --check` trước lượt sau.

## Kết quả cần giữ

- OOO thuần thời gian 61,52% Recall và 1,18% FPR. MOO thay trung bình 1.087,08 trang bằng nhóm cùng đợt ngoài fold, giữ nguyên nhãn từng vị trí, đạt 64,47% / 1,06%. Mức tăng 2,95 điểm, khoảng bootstrap 95% từ 0,14 đến 6,51. Mỗi cấu hình có 1/25 fold vi phạm.
- PLUS giữ nguyên nhóm cũ và thêm nhóm muộn, đạt 67,58% / 1,15%, 0/25 fold vi phạm. Chỉ dùng để chẩn đoán. Trên HTTPS ngoài gốc, PLUS vẫn bỏ sót trung bình 364/713 ca. Còn 14,2/334 trang HTTPS gốc bị báo nhầm. Xem [đối chiếu](../../reports/kaggle-093/contrasts.csv) và [lát cắt](../../reports/kaggle-093/slices.csv).
- Chỉ thay cal giữ quyết định. Chỉ thay tune làm tăng 5 FP và 2 fold vi phạm. Không chuyển ngưỡng giữa các cấu hình. Không học từ danh sách lỗi.

## Bước tiếp theo

Lượt tiếp nên kiểm tra xem thay đổi thành phần URL có giải thích phần tăng Recall của MOO hay không. Giữ đối chứng OOO và cách chia của 093. Ghép theo cỡ nhóm, nhãn và cả bốn nhóm URL trong learn. Trên đúng các vị trí ghép được, so thay bằng nhóm cùng đợt có hoặc không ràng buộc cấu trúc URL. Lặp nhiều lần lấy nhóm, giữ cal và tune cũ, khóa lại ngưỡng trước held. Báo độ phủ ghép và biến động khi bỏ nhóm lớn nhất khỏi thống kê. Nếu thiếu đối tác ghép, ghi thiếu bằng chứng. Không nới điều kiện theo kết quả. Vẫn cần tìm nguồn mới cho T019 và F9204.

[Đã rà 7 nguồn](../../reports/kaggle-093/metadata.json). LNU-Phish cần giải thích lệch 270 trang, quyền sử dụng và mốc 2019. Chưa có nguồn HTML thứ hai đủ quyền cho F9104, chưa đủ nguồn độc lập cho F9204 hoặc Việt Nam cho T019. Giữ ROOT 083, baseline 022, B3 016, chuẩn 020. Không chạy lại B1 quốc tế, B1 Việt Nam hoặc W50. Đóng validation, xác nhận và test. Không chấm CompPhish. G2 mở, không merge. Kiểm tra lại xung đột kế thừa ở `.gitattributes` và hai nhật ký 003 trước tích hợp.
