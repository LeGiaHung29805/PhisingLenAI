# 083 · ROOT với ngưỡng riêng từng fold

**W50 đạt Recall 86,27% và FPR 1,40% trên pilot ngoài fold có dự phòng.** Cả năm seed đạt mốc 80% / dưới 2% sau khi gộp các fold. Trong 25 fold, chỉ 16 đạt cả hai điều kiện và 2 đạt cả Recall ≥90% lẫn FPR <2%. G2 còn mở. Không dùng pilot đã thăm dò nhiều lần để nghiệm thu.

[Job Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-nested-083/versions/1) · 155269808 COMPLETE · 27/12/2026 · Phase 5 · experiment/ml-root-nested-083 → develop · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-083) chốt tại `d97da99`, mã train `23ca18fb0849c294b09bf50982eac9ae71bfedaa`.

## Kết quả ngoài fold

Mỗi seed dự báo mỗi hàng một lần. Bảng lấy trung bình năm seed trên cùng pilot. Các số đếm thập phân là trung bình mỗi seed. AP dùng để báo PR-AUC, ECE tính theo 10 khoảng đều. B1 là ROOT nghiên cứu quốc tế, B3 là bản dựng theo fold trên 62 cột. B1 Việt Nam không được chấm lại.

| Tuyến | Số hàng | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | ROC-AUC | Brier | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 ROOT | 10.889 | 3.555,8 | 97,4 | 6.494,6 | 741,2 | 82,75% | 1,48% | 97,34% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 |
| B3 đủ HTML | 10.787 | 3.410,4 | 97,4 | 6.419,6 | 859,6 | 79,87% | 1,49% | 97,23% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 |
| W50 đủ HTML | 10.787 | 3.684,4 | 91,8 | 6.425,2 | 585,6 | 86,29% | 1,41% | 97,57% | 0,9328 | 0,9805 | 0,9848 | 0,0430 | 0,0341 |
| W50 có dự phòng | 10.889 | 3.707,2 | 92,4 | 6.499,6 | 589,8 | 86,27% | 1,40% | 97,57% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 |

[CSV tổng hợp](kaggle-083/summary.csv) · [Theo seed và nhóm URL](kaggle-083/metrics.csv) · [Ngưỡng và số đếm chưa làm tròn trên tune và held](kaggle-083/folds.csv)

| Seed | TP / 4.297 | FP / 6.592 | Recall W50 | FPR W50 | Fold có FPR ≥2% |
|---|---:|---:|---:|---:|---|
| 47 | 3.751 | 106 | 87,29% | 1,61% | 1 |
| 147 | 3.653 | 89 | 85,01% | 1,35% | 4 |
| 247 | 3.789 | 108 | 88,18% | 1,64% | 4, 5 |
| 347 | 3.704 | 88 | 86,20% | 1,33% | 4 |
| 447 | 3.639 | 71 | 84,69% | 1,08% | Không |

![Độ phân tán W50 trên 25 fold và log loss của B3](kaggle-083/diagnostics.png)

| Tuyến | Khoảng ngưỡng | Seed đạt 80% và dưới 2% | Fold đạt | Fold có FPR ≥2% | FPR cao nhất |
|---|---|---:|---:|---:|---:|
| B1 | 0,5839–0,9493 | 5/5 | 16/25 | 4/25 | 2,41% |
| B3 | 0,5326–0,9459 | 3/5 | 7/25 | 4/25 | 2,76% |
| W50 | 0,4561–0,8773 | 5/5 | 16/25 | 5/25 | 2,66% |

W50 vi phạm FPR cao nhất ở seed 47 fold 1 với 35/1.315 âm. Bốn fold khác có Recall dưới 80%. Dù mọi tune đều dưới 1,5%, số âm, phân phối điểm và hệ số hiệu chuẩn mỗi fold khác nhau. Không suy ra một ngưỡng dùng chung từ khoảng trên.

## So với ROOT 077 và giới hạn

[077](kaggle-077.md) dùng ngưỡng 047 có giao với held theo kiểm toán [082](kaggle-082.md). So sánh mô tả trên cùng mẫu và cách gộp năm seed. 082 chỉ kiểm toán, không có chỉ số train mới.

| Tập đo | Recall 077 → 083 | FPR 077 → 083 | Chênh TP | Chênh FP |
|---|---|---|---:|---:|
| B1 toàn pilot | 80,29% → 82,75% | 1,26% → 1,48% | +105,6 | +14,4 |
| W50 toàn pilot | 84,91% → 86,27% | 1,43% → 1,40% | +58,8 | −2,0 |
| W50 đủ HTML | 84,92% → 86,29% | 1,43% → 1,41% | +58,4 | −1,6 |

- Phần tăng ròng lớn nhất nằm ở HTTPS ngoài gốc đủ HTML với thêm 40,2 TP mỗi seed. Recall nhóm này vẫn chỉ 74,20%, bỏ sót 405/1.570. HTTPS gốc báo nhầm 35/967, FPR 3,62%.
- HTTP gốc và HTTP ngoài gốc lần lượt có 17,4/26 và 10/56 báo nhầm. Hai mẫu số âm rất nhỏ. Không dùng làm quy tắc bỏ qua HTTP. Thiếu HTML có 27 dương, 75 âm. B1 dự phòng bắt 22,8 dương và báo nhầm 0,6 âm mỗi seed.
- So B1 cùng pilot, W50 thêm 151,4 TP và giảm 5 FP trung bình. ECE lại cao hơn. Chưa thể gán toàn bộ chênh lệch với 077 cho việc sửa giao mẫu. 084 cần so cặp theo nhóm, phân biệt thay đổi điểm và thay đổi ngưỡng, giữ 047 làm lịch sử. 085 kiểm học tắt và thiên lệch nguồn. Pilot dùng lại không thay thế nguồn xác nhận độc lập.

## Kiểm soát dữ liệu và ngưỡng

- Train PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. B1 chỉ học một lần trên 77.243 hàng ngoài pilot, trong đó có 18.900 phishing. Giao bridge và dấu vân tay biểu diễn URL với pilot đều bằng 0. Kiểm lại 425.605 cột IDF, 28 cột scaler. Chưa kiểm mọi template HTML ngoài pilot hoặc URL thô.
- [100 vai trò](kaggle-083/splits.csv) khớp 073 và 25 proof bridge 082. Mỗi seed chia 8.321 nhóm thành 5 fold ngoài. Phần còn lại chia 8 khối, 6 learn cho B3, 1 cal cho hai hiệu chuẩn, 1 tune. Kiểm tra không giao ID, miền, bridge, HTML, cụm văn bản và DOM theo quy tắc 065. Mỗi mẫu vào held đúng một lần mỗi seed.
- Chọn 75 ngưỡng từ tune từng fold với trần FP nguyên để FPR <1,5%. B3 chỉ đo đủ HTML. W50 trung bình 50/50, trừ FP dự phòng khỏi trần tune, dùng điểm và ngưỡng B1 khi thiếu HTML. Không phát sinh FP dự phòng trên tune. Trước held, lưu [pin theo fold](kaggle-083/pins.jsonl) và [bằng chứng ngưỡng](kaggle-083/cuts.json). Đối chiếu SHA file model, hiệu chuẩn, thành viên và ngưỡng. Đã đối soát lại với log, CSV và mốc 082. Không dùng lại ngưỡng 047/051, không sửa artifact 022 hoặc B3 016, không chọn theo held. Test, xác nhận và CompPhish đóng.

## Bằng chứng thực thi

- Kaggle CPU riêng tư, hai luồng, tắt Internet, không dùng GPU. Hàm train và chấm mất 110,74 giây, không tính thời gian xếp hàng và xuất kết quả. RSS đỉnh 1.246.880 KiB. Không mua tài nguyên, API không báo phí. [Cấu hình](kaggle-083/config083.json) · [Log](kaggle-083/kaggle-log.json) · [SHA](kaggle-083/sha256.json).
- LinearSVC C=4 hội tụ sau 314 vòng. ExtraTrees 400 cây. Trọng số x2 âm gốc, x3 dương ngoài gốc. Logistic interaction C=10 chạy 18–40 vòng. CatBoost depth 6, learning rate 0,08, 180 cây × 25 fold, Platt C=10000 chạy 6–10 vòng. [Lịch sử fit](kaggle-083/history.csv) · [4.500 giá trị log loss trên learn](kaggle-083/loss.csv). Không có epoch mạng nơ-ron.
- Source tải lại khớp SHA sau chuẩn hóa LF. Trọng số và dự báo từng hàng chỉ lưu riêng tư trên Kaggle. Chỉ tải bảng tổng hợp, log và bằng chứng kiểm tra. Từ gốc repo chạy `python -m phisingml.training.history_082 --check` và `python -m phisingml.training.report_083 --check`. Dùng `python -m phisingml.training.stage_083 DIR 23ca18fb0849c294b09bf50982eac9ae71bfedaa` để dựng script theo đúng commit train trong thư mục trống.
