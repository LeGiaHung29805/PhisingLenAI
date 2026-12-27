# 088 · Quan hệ trường nhập, form và đích nhận

27/12/2026 · Phase 5 · `experiment/ml-form-destination-088` → `develop` · [Kaggle 155431951 v2 COMPLETE.](https://www.kaggle.com/code/thomastedison/phisinglenai-form-destination-088/versions/2) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-088) · [Log](kaggle-088/kaggle-log.json) · [Cấu hình](kaggle-088/config.json) · [SHA](kaggle-088/sha256.json)

F70 tăng trung bình 4 TP và 4 FP. W50 đạt 86,37% / 1,46% so với 86,27% / 1,40%. Không biến nào vượt đủ tiêu chí sàng lọc.

## Kết quả từng tuyến

Trung bình 5 seed. B1 và W50 có dự phòng dùng 10.889 trang. B3 dùng 10.787 trang đủ HTML. B1 giống nhau giữa các nhánh thử. Chưa chấm lại B1 Việt Nam.

| Biến | Tuyến | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold FPR ≥ 2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | B1 | 3555,8 | 97,4 | 6494,6 | 741,2 | 82,751% | 1,478% | 97,340% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 | 4/25 |
| base | B3 | 3410,4 | 97,4 | 6419,6 | 859,6 | 79,869% | 1,495% | 97,227% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 | 4/25 |
| base | W50 | 3707,2 | 92,4 | 6499,6 | 589,8 | 86,274% | 1,402% | 97,574% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 | 5/25 |
| orphan | B3 | 3384,4 | 89,6 | 6427,4 | 885,6 | 79,260% | 1,375% | 97,421% | 0,9018 | 0,9624 | 0,9697 | 0,0585 | 0,0145 | 2/25 |
| orphan | W50 | 3705,8 | 93,8 | 6498,2 | 591,2 | 86,242% | 1,423% | 97,538% | 0,9326 | 0,9804 | 0,9848 | 0,0431 | 0,0336 | 4/25 |
| absent | B3 | 3393,2 | 90,0 | 6427,0 | 876,8 | 79,466% | 1,381% | 97,418% | 0,9027 | 0,9625 | 0,9696 | 0,0585 | 0,0151 | 2/25 |
| absent | W50 | 3700,2 | 95,4 | 6496,6 | 596,8 | 86,111% | 1,447% | 97,492% | 0,9319 | 0,9804 | 0,9847 | 0,0431 | 0,0327 | 5/25 |
| empty | B3 | 3388,8 | 92,4 | 6424,6 | 881,2 | 79,363% | 1,418% | 97,347% | 0,9020 | 0,9625 | 0,9697 | 0,0584 | 0,0143 | 3/25 |
| empty | W50 | 3703,6 | 96,0 | 6496,0 | 593,4 | 86,190% | 1,456% | 97,477% | 0,9322 | 0,9805 | 0,9849 | 0,0429 | 0,0337 | 5/25 |
| unknown | B3 | 3383,8 | 88,0 | 6429,0 | 886,2 | 79,246% | 1,350% | 97,465% | 0,9019 | 0,9625 | 0,9697 | 0,0585 | 0,0143 | 1/25 |
| unknown | W50 | 3681,8 | 89,4 | 6502,6 | 615,2 | 85,683% | 1,356% | 97,632% | 0,9306 | 0,9804 | 0,9849 | 0,0430 | 0,0332 | 3/25 |
| external | B3 | 3382,2 | 88,4 | 6428,6 | 887,8 | 79,208% | 1,356% | 97,453% | 0,9017 | 0,9627 | 0,9699 | 0,0584 | 0,0143 | 2/25 |
| external | W50 | 3685,4 | 90,6 | 6501,4 | 611,6 | 85,767% | 1,374% | 97,603% | 0,9309 | 0,9804 | 0,9849 | 0,0429 | 0,0336 | 3/25 |
| hostname | B3 | 3378,2 | 93,0 | 6424,0 | 891,8 | 79,115% | 1,427% | 97,323% | 0,9008 | 0,9623 | 0,9692 | 0,0585 | 0,0143 | 4/25 |
| hostname | W50 | 3711,2 | 96,4 | 6495,6 | 585,8 | 86,367% | 1,462% | 97,472% | 0,9330 | 0,9803 | 0,9847 | 0,0430 | 0,0332 | 5/25 |

## W50 so với đối chứng trên cùng hàng

Cứu và mất là số phishing chuyển quyết định. Thêm và sửa là số báo nhầm xuất hiện và được khắc phục. Khoảng 95% của chênh lệch tính theo điểm phần trăm, bootstrap 2.000 lần trên nhóm liên thông sau khi lấy trung bình chênh lệch từng hàng qua 5 seed. Không coi 5 lần dự báo là 5 mẫu độc lập.

| Thử | Cứu | Mất | FP thêm | FP sửa | ΔFP login | ΔFP payment | Seed tăng TP | ΔRecall và khoảng 95% | ΔFPR và khoảng 95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| orphan | 34,8 | 36,2 | 10,6 | 9,2 | 1,0 | 0,0 | 2/5 | -0,033 [-0,256 đến 0,155] | 0,021 [-0,049 đến 0,089] |
| absent | 34,4 | 41,4 | 10,2 | 7,2 | 0,4 | 0,0 | 1/5 | -0,163 [-0,393 đến 0,080] | 0,046 [-0,012 đến 0,106] |
| empty | 30,8 | 34,4 | 11,6 | 8,0 | 0,2 | 0,2 | 2/5 | -0,084 [-0,342 đến 0,114] | 0,055 [-0,015 đến 0,125] |
| unknown | 22,6 | 48,0 | 8,8 | 11,8 | -0,6 | 0,0 | 0/5 | -0,591 [-0,980 đến -0,229] | -0,046 [-0,109 đến 0,021] |
| external | 27,2 | 49,0 | 9,4 | 11,2 | -2,0 | 0,0 | 1/5 | -0,507 [-0,798 đến -0,207] | -0,027 [-0,097 đến 0,037] |
| hostname | 35,4 | 31,4 | 12,4 | 8,4 | 0,0 | 0,0 | 3/5 | 0,093 [-0,138 đến 0,288] | 0,061 [-0,006 đến 0,131] |

Qua tiêu chí thăm dò 088 (không có). Cần tăng TP trung bình, FP và số fold vi phạm không tăng, đồng thời FP trên các trang hợp lệ có dấu hiệu đăng nhập không tăng. Login và payment là dấu hiệu văn bản 073, có thể chồng nhau. Phân nhóm chỉ dùng báo cáo.

## Cột bổ sung và độ phủ

| Thử | Biến | Trang khác 0 | Nhóm | Nhóm lớn nhất |
|---|---|---:|---:|---:|
| orphan | sensitive_orphan | 321 | 232 | 30 |
| absent | sensitive_action_absent | 489 | 360 | 38 |
| empty | sensitive_action_empty | 60 | 50 | 6 |
| unknown | sensitive_action_unknown | 32 | 23 | 6 |
| external | sensitive_action_external | 38 | 27 | 4 |
| hostname | F70 | 890 | 791 | 17 |

Tín hiệu hostname rộng hơn cờ form nhạy cảm. Lợi ích F70 giảm từ 4 TP còn 1 khi không tính nhóm lớn nhất, tăng 5,2 TP ở đợt sớm và giảm 1,2 ở đợt muộn. Khoảng bootstrap chênh Recall đi qua 0. Không thể khẳng định hiệu quả bền.

[Bản 1 dừng](kaggle-088/v1-error.json) sau fit B1, trước chấm held vì so trực tiếp biểu diễn gốc double với đầu vào float32. Bản 2 kiểm chính xác ở float32 và kiểm chữ ký trước fit. Không dùng kết quả bản 1. Trên 1.172 trang hợp lệ có dấu hiệu đăng nhập, W50 gốc có 17,8 FP trung bình, F70 không đổi tổng này.

## Tái lập và giới hạn

Mã `5547cf9`, Kaggle CPU tắt mạng, 606,73 giây trong script. 175 lần fit CatBoost × 180 vòng, depth 6, learning rate 0,08, seed 42. ROOT LinearSVC 314 vòng và ExtraTrees 400 cây trên 77.243 hàng riêng, một lần cho cả lượt. Không có epoch mạng nơ-ron. 25 phân hoạch, 100 vai trò, 525 pin ngưỡng. Mỗi đối chứng tái lập số đếm 083 ở cả 5 seed. Tách learn, cal, tune và held, ngân sách tune dưới 1,5%, tính dự phòng. Dùng nhóm 065/070 và kiểm pin trước held.

[Tổng hợp](kaggle-088/summary.csv) · [Độ phủ](kaggle-088/coverage.csv) · [Phân nhóm](kaggle-088/slices.csv) · [Bất đồng](kaggle-088/changes.csv) · [Phân hoạch](kaggle-088/splits.csv) · [Bootstrap](kaggle-088/bootstrap.csv). Mỗi thư mục thử lưu folds, metrics, cuts, pins, history, loss, SHA. Kiểm bằng `uv run --locked --group ml python -m phisingml.training.report_088 088 --check`.

Các lát thời gian và ngôn ngữ là kết quả trên các nhóm held, chưa phải phép dự báo tương lai hay xác nhận xuyên nguồn. Pilot đã dùng thăm dò nhiều lần. Không dùng lỗi held để fit, không đọc CompPhish, test hoặc tập xác nhận. G2 mở, giữ nguyên 022, B3, ROOT 083 và chuẩn 020.

089 kiểm riêng vùng thương hiệu trên cùng nhóm, không ghép các cờ form vào mô hình gốc.
