# 091 · Độ bền của từng nhóm tín hiệu

27/12/2026 · Phase 5 · `experiment/ml-feature-stability-091` → `develop` · [Kaggle 155467369 v1 COMPLETE.](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-stability-091/versions/1) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-091) · [Log](kaggle-091/kaggle-log.json) · [Cấu hình](kaggle-091/config.json) · [SHA](kaggle-091/sha256.json)

Ghép F70, F65, F57 làm W50 giảm Recall từ 86,27% xuống 85,77%, FPR từ 1,40% xuống 1,39%. Mất ròng 21,6 TP mỗi seed. Không tổ hợp nào qua sàng lọc.

## Kết quả từng tuyến

Trung bình 5 seed. B1 và W50 có dự phòng dùng 10.889 trang. B3 dùng 10.787 trang đủ HTML. B1 giống nhau giữa các nhánh thử. Chưa chấm lại B1 Việt Nam.

| Biến | Tuyến | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold FPR ≥ 2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | B1 | 3555,8 | 97,4 | 6494,6 | 741,2 | 82,751% | 1,478% | 97,340% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 | 4/25 |
| base | B3 | 3410,4 | 97,4 | 6419,6 | 859,6 | 79,869% | 1,495% | 97,227% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 | 4/25 |
| base | W50 | 3707,2 | 92,4 | 6499,6 | 589,8 | 86,274% | 1,402% | 97,574% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 | 5/25 |
| hostname | B3 | 3378,2 | 93,0 | 6424,0 | 891,8 | 79,115% | 1,427% | 97,323% | 0,9008 | 0,9623 | 0,9692 | 0,0585 | 0,0143 | 4/25 |
| hostname | W50 | 3711,2 | 96,4 | 6495,6 | 585,8 | 86,367% | 1,462% | 97,472% | 0,9330 | 0,9803 | 0,9847 | 0,0430 | 0,0332 | 5/25 |
| social | B3 | 3417,0 | 95,4 | 6421,6 | 853,0 | 80,023% | 1,464% | 97,285% | 0,9047 | 0,9631 | 0,9704 | 0,0581 | 0,0133 | 5/25 |
| social | W50 | 3709,0 | 95,2 | 6496,8 | 588,0 | 86,316% | 1,444% | 97,501% | 0,9328 | 0,9804 | 0,9848 | 0,0429 | 0,0332 | 4/25 |
| download | B3 | 3377,0 | 90,8 | 6426,2 | 893,0 | 79,087% | 1,393% | 97,382% | 0,9009 | 0,9627 | 0,9701 | 0,0582 | 0,0139 | 3/25 |
| download | W50 | 3714,4 | 98,0 | 6494,0 | 582,6 | 86,442% | 1,487% | 97,432% | 0,9331 | 0,9805 | 0,9850 | 0,0429 | 0,0336 | 4/25 |
| without_form | B3 | 3407,8 | 93,8 | 6423,2 | 862,2 | 79,808% | 1,439% | 97,321% | 0,9038 | 0,9630 | 0,9703 | 0,0582 | 0,0141 | 5/25 |
| without_form | W50 | 3707,0 | 93,2 | 6498,8 | 590,0 | 86,269% | 1,414% | 97,551% | 0,9328 | 0,9805 | 0,9850 | 0,0429 | 0,0338 | 3/25 |
| without_social | B3 | 3410,6 | 95,2 | 6421,8 | 859,4 | 79,874% | 1,461% | 97,285% | 0,9040 | 0,9625 | 0,9699 | 0,0586 | 0,0136 | 4/25 |
| without_social | W50 | 3698,0 | 91,2 | 6500,8 | 599,0 | 86,060% | 1,383% | 97,596% | 0,9321 | 0,9804 | 0,9849 | 0,0430 | 0,0335 | 4/25 |
| without_download | B3 | 3437,4 | 98,8 | 6418,2 | 832,6 | 80,501% | 1,516% | 97,206% | 0,9065 | 0,9628 | 0,9702 | 0,0583 | 0,0145 | 6/25 |
| without_download | W50 | 3702,0 | 93,4 | 6498,6 | 595,0 | 86,153% | 1,417% | 97,542% | 0,9323 | 0,9804 | 0,9849 | 0,0429 | 0,0340 | 3/25 |
| all_three | B3 | 3387,6 | 94,6 | 6422,4 | 882,4 | 79,335% | 1,452% | 97,283% | 0,9016 | 0,9629 | 0,9702 | 0,0584 | 0,0149 | 5/25 |
| all_three | W50 | 3685,6 | 91,4 | 6500,6 | 611,4 | 85,771% | 1,387% | 97,584% | 0,9308 | 0,9805 | 0,9849 | 0,0430 | 0,0336 | 3/25 |

## W50 so với đối chứng trên cùng hàng

Cứu và mất là số phishing chuyển quyết định. Thêm và sửa là số báo nhầm xuất hiện và được khắc phục. Khoảng 95% của chênh lệch tính theo điểm phần trăm, bootstrap 2.000 lần trên nhóm liên thông sau khi lấy trung bình chênh lệch từng hàng qua 5 seed. Không coi 5 lần dự báo là 5 mẫu độc lập.

| Thử | Cứu | Mất | FP thêm | FP sửa | ΔFP login | ΔFP payment | Seed tăng TP | ΔRecall và khoảng 95% | ΔFPR và khoảng 95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hostname | 35,4 | 31,4 | 12,4 | 8,4 | 0,0 | 0,0 | 3/5 | 0,093 [-0,138 đến 0,288] | 0,061 [-0,006 đến 0,131] |
| social | 40,4 | 38,6 | 12,6 | 9,8 | -1,4 | 0,2 | 2/5 | 0,042 [-0,170 đến 0,247] | 0,042 [-0,030 đến 0,112] |
| download | 37,4 | 30,2 | 12,2 | 6,6 | 1,8 | -0,2 | 3/5 | 0,168 [-0,013 đến 0,357] | 0,085 [0,027 đến 0,148] |
| without_form | 35,8 | 36,0 | 10,0 | 9,2 | 0,0 | 0,0 | 3/5 | -0,005 [-0,171 đến 0,207] | 0,012 [-0,048 đến 0,076] |
| without_social | 25,8 | 35,0 | 8,8 | 10,0 | -0,2 | 0,0 | 2/5 | -0,214 [-0,384 đến -0,058] | -0,018 [-0,076 đến 0,039] |
| without_download | 33,6 | 38,8 | 9,6 | 8,6 | 0,0 | 0,0 | 2/5 | -0,121 [-0,341 đến 0,124] | 0,015 [-0,045 đến 0,079] |
| all_three | 31,8 | 53,4 | 9,8 | 10,8 | -0,6 | -0,2 | 0/5 | -0,503 [-0,734 đến -0,267] | -0,015 [-0,077 đến 0,046] |

Qua tiêu chí thăm dò 088 (không có). Cần tăng TP trung bình, FP và số fold vi phạm không tăng, đồng thời FP trên các trang hợp lệ có dấu hiệu đăng nhập không tăng. Login và payment là dấu hiệu văn bản 073, có thể chồng nhau. Phân nhóm chỉ dùng báo cáo.

## Cột bổ sung và độ phủ

| Thử | Biến | Trang khác 0 | Nhóm | Nhóm lớn nhất |
|---|---|---:|---:|---:|
| hostname | F70 | 890 | 791 | 17 |
| social | F65 | 1180 | 1003 | 48 |
| download | F57 | 259 | 253 | 3 |
| without_form | F65 | 1180 | 1003 | 48 |
| without_form | F57 | 259 | 253 | 3 |
| without_social | F70 | 890 | 791 | 17 |
| without_social | F57 | 259 | 253 | 3 |
| without_download | F70 | 890 | 791 | 17 |
| without_download | F65 | 1180 | 1003 | 48 |
| all_three | F70 | 890 | 791 | 17 |
| all_three | F65 | 1180 | 1003 | 48 |
| all_three | F57 | 259 | 253 | 3 |

Cùng 3.704 trang muộn gồm 1.365 phishing và 2.339 hợp lệ, B3 gốc chia theo nhóm đạt 69,57% / 1,23%. Chỉ học giai đoạn trước đạt 61,52% / 1,18%, giảm 8,04 điểm Recall. Cũng thay đổi cỡ mẫu, nhóm và ngưỡng nên không quy toàn bộ cho thời gian. Heading ở phép kiểm B3 thời gian đạt 56,76% / 1,03%.

Khi bỏ nhóm lớn nhất khỏi thống kê, ba cột kết hợp vẫn mất ròng 17,2 TP. Nhóm không có tín hiệu thương hiệu trong từ điển mất 22,2 TP, nhóm có tín hiệu tăng 0,6 TP. Các số này mô tả thay đổi quyết định trên cùng mẫu. Không đủ bằng chứng rằng riêng một biến gây ra lỗi.

### B3 theo thời gian

Chấm riêng 3704 trang đủ HTML thuộc đợt từ 01/06/2025. Loại thêm 856 trang sớm có nhóm dính tới đợt muộn. Đã chia lại nhóm sớm vào learn, cal, tune và khóa 45 pin riêng. So sánh này chỉ dành cho B3. Chưa kiểm được hàng rào thời gian của pool URL cho B1 và W50.

| Thử | TP | FP | Recall | FPR | Seed FPR ≥ 2% |
|---|---:|---:|---:|---:|---:|
| base | 839,80 | 27,60 | 61,52% | 1,18% | 0/5 |
| hostname | 816,40 | 26,00 | 59,81% | 1,11% | 0/5 |
| social | 836,20 | 30,00 | 61,26% | 1,28% | 0/5 |
| download | 823,20 | 27,40 | 60,31% | 1,17% | 0/5 |
| without_form | 839,60 | 27,40 | 61,51% | 1,17% | 0/5 |
| without_social | 808,00 | 25,00 | 59,19% | 1,07% | 0/5 |
| without_download | 840,00 | 28,60 | 61,54% | 1,22% | 0/5 |
| all_three | 819,40 | 28,80 | 60,03% | 1,23% | 0/5 |
| heading | 774,80 | 24,20 | 56,76% | 1,03% | 0/5 |

[Bảng thời gian](kaggle-091/time.csv) · [Từng fold](kaggle-091/forward/folds.csv) · [Ngưỡng riêng](kaggle-091/forward/cuts.json) · [Lịch sử](kaggle-091/forward/history.csv). Các biến thêm sau khi sàng lọc được ghi riêng trong kế hoạch, không thay đổi tám tổ hợp chính.

## Tái lập và giới hạn

Mã `d116c59`, Kaggle CPU tắt mạng, 502,26 giây trong script. 200 lần fit theo nhóm và 45 lần fit theo thời gian, mỗi lần CatBoost 180 vòng, depth 6, learning rate 0,08, seed 42. ROOT LinearSVC 314 vòng và ExtraTrees 400 cây trên 77.243 hàng riêng, một lần cho cả lượt. Không có epoch mạng nơ-ron. 25 phân hoạch, 100 vai trò, 600 pin ngưỡng theo nhóm và 45 pin riêng theo thời gian. Mỗi đối chứng tái lập số đếm 083 ở cả 5 seed. Tách learn, cal, tune và held, ngân sách tune dưới 1,5%, tính dự phòng. Dùng nhóm 065/070 và kiểm pin trước held.

[Tổng hợp](kaggle-091/summary.csv) · [Độ phủ](kaggle-091/coverage.csv) · [Phân nhóm](kaggle-091/slices.csv) · [Bất đồng](kaggle-091/changes.csv) · [Phân hoạch](kaggle-091/splits.csv) · [Bootstrap](kaggle-091/bootstrap.csv). Mỗi thư mục thử lưu folds, metrics, cuts, pins, history, loss, SHA. Kiểm bằng `uv run --locked --group ml python -m phisingml.training.report_088 091 --check`.

Trong bảng 25 fold, các lát thời gian và ngôn ngữ là kết quả trên các nhóm held, chưa phải phép dự báo tương lai hay xác nhận xuyên nguồn. Pilot đã dùng thăm dò nhiều lần. Không dùng lỗi held để fit, không đọc CompPhish, test hoặc tập xác nhận. G2 mở, giữ nguyên 022, B3, ROOT 083 và chuẩn 020.

092 rà điều kiện từng tuyến và giữ xác nhận đóng khi thiếu nguồn. Chưa đo xuyên nguồn vì chỉ một nguồn phát triển có đủ HTML và quyền. Không đưa cột mới vào mô hình đang giữ.
