# 089 · Thương hiệu theo vùng URL và HTML

27/12/2026 · Phase 5 · `experiment/ml-brand-regions-089` → `develop` · [Kaggle 155435170 v1 COMPLETE.](https://www.kaggle.com/code/thomastedison/phisinglenai-brand-regions-089/versions/1) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-089) · [Log](kaggle-089/kaggle-log.json) · [Cấu hình](kaggle-089/config.json) · [SHA](kaggle-089/sha256.json)

Chỉ heading của 068 qua tiêu chí thăm dò. W50 đạt Recall 86,43% và FPR 1,39%, tăng trung bình 6,8 TP, giảm 1 FP và còn 4/25 fold vi phạm. Không cột mới nào của 087 qua sàng lọc ở lượt này.

## Kết quả từng tuyến

Trung bình 5 seed. B1 và W50 có dự phòng dùng 10.889 trang. B3 dùng 10.787 trang đủ HTML. B1 giống nhau giữa các nhánh thử. Chưa chấm lại B1 Việt Nam.

| Biến | Tuyến | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold FPR ≥ 2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | B1 | 3555,8 | 97,4 | 6494,6 | 741,2 | 82,751% | 1,478% | 97,340% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 | 4/25 |
| base | B3 | 3410,4 | 97,4 | 6419,6 | 859,6 | 79,869% | 1,495% | 97,227% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 | 4/25 |
| base | W50 | 3707,2 | 92,4 | 6499,6 | 589,8 | 86,274% | 1,402% | 97,574% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 | 5/25 |
| heading | B3 | 3382,6 | 92,0 | 6425,0 | 887,4 | 79,218% | 1,412% | 97,355% | 0,9013 | 0,9631 | 0,9703 | 0,0579 | 0,0137 | 3/25 |
| heading | W50 | 3714,0 | 91,4 | 6500,6 | 583,0 | 86,432% | 1,387% | 97,600% | 0,9337 | 0,9807 | 0,9850 | 0,0427 | 0,0337 | 4/25 |
| path_brand | B3 | 3398,0 | 93,2 | 6423,8 | 872,0 | 79,578% | 1,430% | 97,337% | 0,9029 | 0,9622 | 0,9695 | 0,0586 | 0,0143 | 3/25 |
| path_brand | W50 | 3696,8 | 93,0 | 6499,0 | 600,2 | 86,032% | 1,411% | 97,550% | 0,9318 | 0,9803 | 0,9848 | 0,0430 | 0,0334 | 4/25 |
| footer | B3 | 3405,8 | 93,2 | 6423,8 | 864,2 | 79,761% | 1,430% | 97,339% | 0,9037 | 0,9629 | 0,9700 | 0,0584 | 0,0148 | 4/25 |
| footer | W50 | 3698,8 | 91,8 | 6500,2 | 598,2 | 86,079% | 1,393% | 97,580% | 0,9321 | 0,9804 | 0,9848 | 0,0430 | 0,0334 | 4/25 |
| header | B3 | 3410,4 | 93,0 | 6424,0 | 859,6 | 79,869% | 1,427% | 97,347% | 0,9042 | 0,9626 | 0,9695 | 0,0580 | 0,0142 | 3/25 |
| header | W50 | 3696,4 | 89,4 | 6502,6 | 600,6 | 86,023% | 1,356% | 97,642% | 0,9321 | 0,9805 | 0,9848 | 0,0428 | 0,0334 | 4/25 |
| copyright | B3 | 3397,4 | 93,0 | 6424,0 | 872,6 | 79,564% | 1,427% | 97,338% | 0,9028 | 0,9628 | 0,9700 | 0,0583 | 0,0151 | 3/25 |
| copyright | W50 | 3710,0 | 93,8 | 6498,2 | 587,0 | 86,339% | 1,423% | 97,537% | 0,9331 | 0,9804 | 0,9849 | 0,0429 | 0,0329 | 4/25 |
| social | B3 | 3417,0 | 95,4 | 6421,6 | 853,0 | 80,023% | 1,464% | 97,285% | 0,9047 | 0,9631 | 0,9704 | 0,0581 | 0,0133 | 5/25 |
| social | W50 | 3709,0 | 95,2 | 6496,8 | 588,0 | 86,316% | 1,444% | 97,501% | 0,9328 | 0,9804 | 0,9848 | 0,0429 | 0,0332 | 4/25 |

## W50 so với đối chứng trên cùng hàng

Cứu và mất là số phishing chuyển quyết định. Thêm và sửa là số báo nhầm xuất hiện và được khắc phục. Khoảng 95% của chênh lệch tính theo điểm phần trăm, bootstrap 2.000 lần trên nhóm liên thông sau khi lấy trung bình chênh lệch từng hàng qua 5 seed. Không coi 5 lần dự báo là 5 mẫu độc lập.

| Thử | Cứu | Mất | FP thêm | FP sửa | ΔFP login | ΔFP payment | Seed tăng TP | ΔRecall và khoảng 95% | ΔFPR và khoảng 95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| heading | 40,6 | 33,8 | 10,2 | 11,2 | -1,2 | 0,0 | 4/5 | 0,158 [-0,047 đến 0,343] | -0,015 [-0,084 đến 0,055] |
| path_brand | 28,8 | 39,2 | 9,8 | 9,2 | -1,2 | 0,0 | 2/5 | -0,242 [-0,466 đến -0,060] | 0,009 [-0,060 đến 0,076] |
| footer | 35,2 | 43,6 | 9,8 | 10,4 | -0,8 | 0,0 | 2/5 | -0,195 [-0,513 đến 0,162] | -0,009 [-0,078 đến 0,058] |
| header | 31,0 | 41,8 | 8,6 | 11,6 | -0,4 | 0,0 | 1/5 | -0,251 [-0,537 đến 0,039] | -0,046 [-0,107 đến 0,015] |
| copyright | 35,8 | 33,0 | 9,8 | 8,4 | -1,0 | 0,0 | 2/5 | 0,065 [-0,129 đến 0,255] | 0,021 [-0,042 đến 0,086] |
| social | 40,4 | 38,6 | 12,6 | 9,8 | -1,4 | 0,2 | 2/5 | 0,042 [-0,170 đến 0,247] | 0,042 [-0,030 đến 0,112] |

Qua tiêu chí thăm dò 088 (heading). Cần tăng TP trung bình, FP và số fold vi phạm không tăng, đồng thời FP trên các trang hợp lệ có dấu hiệu đăng nhập không tăng. Login và payment là dấu hiệu văn bản 073, có thể chồng nhau. Phân nhóm chỉ dùng báo cáo.

## Cột bổ sung và độ phủ

| Thử | Biến | Trang khác 0 | Nhóm | Nhóm lớn nhất |
|---|---|---:|---:|---:|
| heading | heading | 663 | 492 | 70 |
| path_brand | F5 | 84 | 63 | 11 |
| footer | F62 | 3759 | 3171 | 115 |
| header | F63 | 4447 | 3823 | 113 |
| copyright | F64 | 4445 | 3640 | 181 |
| social | F65 | 1180 | 1003 | 48 |

Dấu hiệu thương hiệu khác trong title hoặc H1 tăng TP W50 ở 4/5 seed, trong khi B3 riêng giảm Recall còn 79,22%. Khoảng 95% chênh Recall W50 từ −0,047 đến +0,343 điểm phần trăm. Hiệu quả khác theo tuyến, chưa chứng minh lợi ích độc lập.

Trong 2.217 trang được từ điển nhận diện, W50 với heading tăng 5,4 TP và không đổi FP. Trong 8.570 trang còn lại tăng 1,4 TP và giảm 1 FP. Nhóm sau gồm cả trang không xưng danh. Chưa có phân hoạch cách ly theo danh tính thương hiệu. Khi bỏ nhóm lớn nhất khỏi thống kê vẫn tăng 6,2 TP. Ở đợt sớm tăng 5 TP, đợt muộn tăng 1,8 TP.

## Tái lập và giới hạn

Mã `658d726`, Kaggle CPU tắt mạng, 425,22 giây trong script. 175 lần fit CatBoost × 180 vòng, depth 6, learning rate 0,08, seed 42. ROOT LinearSVC 314 vòng và ExtraTrees 400 cây trên 77.243 hàng riêng, một lần cho cả lượt. Không có epoch mạng nơ-ron. 25 phân hoạch, 100 vai trò, 525 pin ngưỡng. Mỗi đối chứng tái lập số đếm 083 ở cả 5 seed. Tách learn, cal, tune và held, ngân sách tune dưới 1,5%, tính dự phòng. Dùng nhóm 065/070 và kiểm pin trước held.

[Tổng hợp](kaggle-089/summary.csv) · [Độ phủ](kaggle-089/coverage.csv) · [Phân nhóm](kaggle-089/slices.csv) · [Bất đồng](kaggle-089/changes.csv) · [Phân hoạch](kaggle-089/splits.csv) · [Bootstrap](kaggle-089/bootstrap.csv). Mỗi thư mục thử lưu folds, metrics, cuts, pins, history, loss, SHA. Kiểm bằng `uv run --locked --group ml python -m phisingml.training.report_088 089 --check`.

Các lát thời gian và ngôn ngữ là kết quả trên các nhóm held, chưa phải phép dự báo tương lai hay xác nhận xuyên nguồn. Pilot đã dùng thăm dò nhiều lần. Không dùng lỗi held để fit, không đọc CompPhish, test hoặc tập xác nhận. G2 mở, giữ nguyên 022, B3, ROOT 083 và chuẩn 020.

090 kiểm đích và nội dung tĩnh. Giữ nguyên tám tổ hợp 091 đã đăng ký ở aca54f7, không thay bằng cột đứng đầu.
