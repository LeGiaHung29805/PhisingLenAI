# 066 · Khả năng tổng quát hóa xuyên nguồn

Phase 5 · [Spec SC-066](../docs/specs/training/003-b1-b3-lock/spec.md) · [Kế hoạch đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 065](../docs/next_turn/2026-12-23-065-template-audit.md) · [Bài học 065](../docs/rut_kinh_nghiem/2026-12-23-065-template-audit.md)

**B1 022 tái lập được kết quả trên PhiUSIIL. Chưa có bằng chứng FPR Việt Nam cho B1 đầy đủ hoặc kết quả xuyên nguồn cho B3 và các tuyến kết hợp.** Hai nguồn ngoài đã dùng trong phát triển. Không xét G2, không thay mô hình, feature hay ngưỡng. Pilot validation, confirmation, nguồn dự phòng 069 và test cuối vẫn đóng.

## Dữ liệu và phạm vi

| Nguồn phát triển | B1 đủ đầu vào URL | Đối chứng hostname | B3, W25, W50 |
|---|---|---|---|
| PhiUSIIL, 161.923 nhóm | 022, hai lớp | Không cần rút gọn | Thiếu snapshot tương thích |
| RMIT Việt Nam, 176 nhóm | 022, chỉ dương | Không cần rút gọn | Thiếu snapshot tương thích |
| PhishVN v4 | Thiếu giao thức và path | 7.269 hàng đủ điều kiện | Thiếu snapshot tương thích |
| PhreshPhish | B1 pilot fit lại theo fold | 89.726 hàng đủ điều kiện | 10.787/10.889 có HTML, 102 dùng B1 dự phòng |

## B1 022 trên nguồn ngoài

[Kaggle 154214728 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-url-transfer-066/versions/1) COMPLETE · CPU 139,53 giây cho cả hai phép đo URL · [Cấu hình](kaggle-066/url/hyperparameters.json) · [Số đếm](kaggle-066/url/metrics.csv) · [Log](kaggle-066/url/kaggle-log.json) · [SHA](kaggle-066/url/sha256.json).

Giữ gói [017](audit-017.json) đã loại miền giao, chuẩn hóa 020, kiểm SHA artifact và policy 022. Ngưỡng 0,534131775186149. Không fit lại B1 này. Các bảng URL dùng khoảng 95% theo phân vị bootstrap 1.000 lần lấy lại cả nhóm, seed 66, giữ dự đoán cố định. Khoảng này không bao gồm biến thiên khi học lại hoặc đổi nguồn.

| Nguồn | TP / dương | FP / âm | Recall % [95%] | FPR % [95%] |
|---|---:|---:|---:|---:|
| PhiUSIIL | 48.145 / 59.277 | 2.152 / 119.894 | 81,22 [80,40–82,12] | 1,795 [1,724–1,871] |
| RMIT | 146 / 178 | Không có âm | 82,02 [76,27–87,50] | Không đo được |

Số đếm khớp [022](kaggle-022/metrics.csv). RMIT còn 32 FN, cận dưới Recall dưới 80%. Không ghép mẫu lành PhishVN để tạo FPR. Trên PhiUSIIL, 11.100/11.132 FN có query_length bằng 0. Recall nhóm này 80,07%, nhóm có query 99,11% nhưng cả 3.579 hàng có query đều là dương. Nhóm HTTPS ngoài gốc chỉ đạt 64,15% Recall trên 10.159 dương. Đuôi miền rủi ro có 33 FP trên chỉ 36 âm. Có subdomain chiếm 2.151 FP nhưng cũng chiếm 119.875/119.894 âm. Không đủ căn cứ để dùng các tín hiệu đơn lẻ làm quy tắc. Giá trị query bằng 0 chỉ mô tả đầu vào lưu được.

## Đối chứng hostname hai chiều

Dùng chín biến hostname và n-gram, LinearSVC và ExtraTrees 400 cây. Fit và calibration riêng từng nguồn, giữ [ngưỡng 040](kaggle-040/splits.csv) theo fold. Dùng cùng phân nhóm liên thông, loại hàng bị chặn 039 khi học và khi báo bảng chính. Số đếm toàn tập khớp cả bốn đối chứng 040. [Fold](kaggle-066/url/splits.csv) · [Tiến trình](kaggle-066/url/history.csv).

| Nguồn học → nguồn chấm | TP / dương | FP / âm | Recall % [95%] | FPR % [95%] |
|---|---:|---:|---:|---:|
| PhreshPhish → PhreshPhish | 15.221 / 22.674 | 1.380 / 67.052 | 67,13 [66,26–67,95] | 2,06 [1,93–2,18] |
| PhreshPhish → PhishVN | 617 / 1.226 | 1.125 / 6.043 | 50,33 [44,64–55,69] | 18,62 [15,02–23,19] |
| PhishVN → PhishVN | 972 / 1.226 | 132 / 6.043 | 79,28 [75,68–82,61] | 2,18 [1,71–2,79] |
| PhishVN → PhreshPhish | 3.714 / 22.674 | 11.406 / 67.052 | 16,38 [15,76–17,01] | 17,01 [16,66–17,37] |

Cùng đích PhishVN, đổi nguồn học từ PhishVN sang PhreshPhish làm tăng 993 FP và giảm 355 TP. Cùng đích PhreshPhish, học từ PhishVN làm tăng 10.026 FP và giảm 11.507 TP. Khác biệt có thể đến từ phân bố hostname, quy mô, cách lấy mẫu và calibration. Không tách riêng được tác động của từng yếu tố. Đây là đối chứng rút gọn, không dùng các FPR này cho B1 022.

## Kiểm độ nhạy trong PhreshPhish

Giữ 8.590 nhóm sau khi nối các website chung khung DOM từ 20 thẻ theo 065. Kiểm từng nhóm HTML, văn bản và DOM chỉ thuộc một thành phần. Chạy năm seed 47, 147, 247, 347, 447 × năm fold × ba chế độ. Mỗi hàng chỉ thuộc held một lần mỗi seed. Giữ ngưỡng số 047 ở ngân sách 1,5% cho B1 pilot, W25 và W50, ngưỡng riêng 051 cho B3. W25 dùng 25% điểm B1 và 75% B3, W50 dùng đều. Khi thiếu HTML cả hai dùng quyết định B1. Chỉ chấm B3 khi đủ HTML.

- Đối chứng fit lại theo 065 trên nhóm gốc đã nối DOM. Hai phép thử dưới đây so với đối chứng trên cùng hàng đích.
- Thời gian loại khỏi học và calibration mọi nhóm chứa hàng từ 01/06/2025. Chấm 3.730 hàng từ mốc này.
- Ngôn ngữ chỉ học và calibration trên nhóm toàn tiếng Anh. Loại cả nhóm chứa mã thiếu (228 hàng thiếu). Chấm 2.662 hàng có mã khác tiếng Anh. Không suy ra Việt Nam từ mã ngôn ngữ.
- Chỉ truyền ba cờ Boolean từ pilot train qua dataset riêng tư. Kiểm SHA và chữ ký thứ tự. Không dùng cờ làm feature. Bộ nhỏ hơn sau loại nhóm, ngưỡng từng được chọn trên pilot và các seed dùng lại cùng hàng. Không diễn giải như kiểm định độc lập hoặc dự báo tương lai thuần túy.

[Kaggle 154215160 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-html-shift-066/versions/1) COMPLETE · CPU 229.8 giây · [Cấu hình](kaggle-066/html/hyperparameters.json) · [Tiến trình](kaggle-066/html/history.csv) · [SHA theo fold](kaggle-066/html/splits.csv) · [Ngưỡng và số đếm](kaggle-066/html/folds.csv) · [Log](kaggle-066/html/kaggle-log.json) · [SHA](kaggle-066/html/sha256.json).

Bảng dùng trung bình năm seed. Cột thay đổi tính bằng điểm phần trăm so với đối chứng trên cùng hàng, kèm min và max của năm chênh lệch. Cột cuối đếm fold có FPR ≥ 2% trên phần đích.

| Đích | Tuyến | Dương / âm | Recall % | Δ Recall [min, max] | FPR % | Δ FPR [min, max] | Fold ≥ 2% |
|---|---|---:|---:|---:|---:|---:|---:|
| Pilot | B1 | 4297 / 6592 | 74.359 | — | 1.629 | — | 6/25 |
| Pilot | B3 | 4270 / 6517 | 81.321 | — | 1.780 | — | 11/25 |
| Pilot | W25 | 4297 / 6592 | 83.831 | — | 1.796 | — | 10/25 |
| Pilot | W50 | 4297 / 6592 | 83.328 | — | 1.793 | — | 11/25 |
| Thời gian | B1 | 1371 / 2359 | 59.840 | -5.76 [-7.59, -4.45] | 1.458 | -0.14 [-0.25, +0.21] | 4/25 |
| Thời gian | B3 | 1365 / 2339 | 65.319 | -6.24 [-8.79, -5.13] | 1.437 | -0.04 [-0.30, +0.21] | 6/25 |
| Thời gian | W25 | 1371 / 2359 | 68.446 | -5.78 [-7.15, -3.43] | 1.416 | -0.14 [-0.42, +0.08] | 5/25 |
| Thời gian | W50 | 1371 / 2359 | 68.286 | -6.32 [-7.22, -5.32] | 1.433 | -0.19 [-0.42, +0.13] | 5/25 |
| Ngôn ngữ | B1 | 1727 / 935 | 53.746 | -22.41 [-24.96, -19.34] | 3.551 | +1.26 [+0.86, +1.82] | 18/25 |
| Ngôn ngữ | B3 | 1710 / 922 | 34.655 | -50.08 [-50.88, -48.54] | 1.302 | -0.50 [-0.76, -0.33] | 6/25 |
| Ngôn ngữ | W25 | 1727 / 935 | 37.753 | -49.26 [-49.91, -48.29] | 1.476 | -0.49 [-0.75, +0.00] | 9/25 |
| Ngôn ngữ | W50 | 1727 / 935 | 42.038 | -44.09 [-46.55, -38.39] | 1.968 | -0.19 [-0.96, +0.21] | 10/25 |

**W25 trên cùng đích thời gian giảm Recall từ 74,22% xuống 68,45%. Trên cùng đích ngoài tiếng Anh, Recall từ 87,02% xuống 37,75%.** Giảm ở cả năm seed. B3 giảm mạnh nhất theo ngôn ngữ. W50 giữ thêm 4,28 điểm Recall so với W25 trên đích ngoài tiếng Anh, nhưng FPR trung bình sát 2% và 10/25 fold vượt hoặc chạm mốc. B1 pilot cũng suy giảm, nên chưa thể quy toàn bộ cho đặc trưng HTML. Trung bình mỗi fold học 6.532 hàng ở đối chứng, 4.077 hàng khi giới hạn thời gian và 4.705 hàng khi giới hạn ngôn ngữ.

[Phân nhóm đầy đủ](kaggle-066/html/metrics.csv) cho thấy với W25, Recall khi tỷ lệ link ngoài bằng 0 so với lớn hơn 0 đảo chiều giữa thời gian (77,52% so với 59,68%) và ngôn ngữ (30,09% so với 57,72%). FPR ở nhóm bằng 0 lần lượt 5,56% trên 320 âm và 5,21% trên 142 âm. Giá trị 0 có thể gồm cả trang thiếu liên kết. Recall không query lần lượt 66,61% và 33,12%, có subdomain 65,66% và 26,09%. Cả hai đích đều không có âm có query, nhóm đuôi miền rủi ro có 2 và 0 âm. Tránh viết luật theo các lát này hoặc suy nguyên nhân trực tiếp từ chênh lệch.

## Quyết định và tái lập

Giữ 022, B3 016 và các ngưỡng đã khóa. Chưa có nguồn ngoài đủ URL và HTML cùng thời điểm theo schema 62 biến. F6603 còn mở. 067 cần so cùng quy mô và tỷ lệ lớp trước khi quy kết tác động của độ phủ ngôn ngữ. Không dùng kết quả này để chọn ngưỡng hay đưa W25 vào triển khai.

Dùng môi trường khóa nhóm ml. Tạo lại cờ bằng `python -m phisingml.datasets.prepare_066 <thư_mục_mới>` khi có pilot được duyệt, đối chiếu [manifest](kaggle-066/html/axes066.json). Dựng hai job với `python -m phisingml.training.stage_transfer_066 <thư_mục_url>` và `python -m phisingml.training.stage_shift_066 <thư_mục_html>`. Chạy riêng tư, CPU offline, timeout 1.800 giây. SHA script lấy từ Kaggle sau push. Kiểm tra đối chứng và SHA bằng [test 066](../tests/unit/test_transfer_066.py). Lưu bảng tổng hợp, cấu hình, log và hash, không đưa URL hay HTML thô vào Git.
