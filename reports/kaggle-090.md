# 090 · Đích tải tệp, rút gọn và dấu hiệu tĩnh

27/12/2026 · Phase 5 · `experiment/ml-static-links-090` → `develop` · [Kaggle 155437182 v1 COMPLETE.](https://www.kaggle.com/code/thomastedison/phisinglenai-static-links-090/versions/1) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-090) · [Log](kaggle-090/kaggle-log.json) · [Cấu hình](kaggle-090/config.json) · [SHA](kaggle-090/sha256.json)

F57 đạt Recall 86,44% và FPR 1,49% ở W50. Tăng 7,2 TP đi kèm thêm 5,6 FP mỗi seed, trong đó thêm 1,8 FP ở trang đăng nhập. Không biến nào qua sàng lọc.

## Kết quả từng tuyến

Trung bình 5 seed. B1 và W50 có dự phòng dùng 10.889 trang. B3 dùng 10.787 trang đủ HTML. B1 giống nhau giữa các nhánh thử. Chưa chấm lại B1 Việt Nam.

| Biến | Tuyến | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold FPR ≥ 2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base | B1 | 3555,8 | 97,4 | 6494,6 | 741,2 | 82,751% | 1,478% | 97,340% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 | 4/25 |
| base | B3 | 3410,4 | 97,4 | 6419,6 | 859,6 | 79,869% | 1,495% | 97,227% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 | 4/25 |
| base | W50 | 3707,2 | 92,4 | 6499,6 | 589,8 | 86,274% | 1,402% | 97,574% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 | 5/25 |
| download | B3 | 3377,0 | 90,8 | 6426,2 | 893,0 | 79,087% | 1,393% | 97,382% | 0,9009 | 0,9627 | 0,9701 | 0,0582 | 0,0139 | 3/25 |
| download | W50 | 3714,4 | 98,0 | 6494,0 | 582,6 | 86,442% | 1,487% | 97,432% | 0,9331 | 0,9805 | 0,9850 | 0,0429 | 0,0336 | 4/25 |
| short | B3 | 3361,8 | 92,0 | 6425,0 | 908,2 | 78,731% | 1,412% | 97,336% | 0,8991 | 0,9620 | 0,9690 | 0,0588 | 0,0152 | 3/25 |
| short | W50 | 3703,8 | 94,2 | 6497,8 | 593,2 | 86,195% | 1,429% | 97,524% | 0,9324 | 0,9803 | 0,9846 | 0,0432 | 0,0331 | 4/25 |
| hidden | B3 | 3376,2 | 92,2 | 6424,8 | 893,8 | 79,068% | 1,415% | 97,343% | 0,9006 | 0,9630 | 0,9701 | 0,0581 | 0,0142 | 4/25 |
| hidden | W50 | 3701,2 | 91,8 | 6500,2 | 595,8 | 86,135% | 1,393% | 97,583% | 0,9324 | 0,9806 | 0,9850 | 0,0429 | 0,0331 | 4/25 |
| script | B3 | 3377,4 | 91,0 | 6426,0 | 892,6 | 79,096% | 1,396% | 97,377% | 0,9009 | 0,9623 | 0,9695 | 0,0587 | 0,0145 | 4/25 |
| script | W50 | 3693,6 | 93,0 | 6499,0 | 603,4 | 85,958% | 1,411% | 97,549% | 0,9315 | 0,9804 | 0,9847 | 0,0430 | 0,0332 | 5/25 |

## W50 so với đối chứng trên cùng hàng

Cứu và mất là số phishing chuyển quyết định. Thêm và sửa là số báo nhầm xuất hiện và được khắc phục. Khoảng 95% của chênh lệch tính theo điểm phần trăm, bootstrap 2.000 lần trên nhóm liên thông sau khi lấy trung bình chênh lệch từng hàng qua 5 seed. Không coi 5 lần dự báo là 5 mẫu độc lập.

| Thử | Cứu | Mất | FP thêm | FP sửa | ΔFP login | ΔFP payment | Seed tăng TP | ΔRecall và khoảng 95% | ΔFPR và khoảng 95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| download | 37,4 | 30,2 | 12,2 | 6,6 | 1,8 | -0,2 | 3/5 | 0,168 [-0,013 đến 0,357] | 0,085 [0,027 đến 0,148] |
| short | 35,2 | 38,6 | 11,0 | 9,2 | 0,2 | 0,0 | 3/5 | -0,079 [-0,287 đến 0,108] | 0,027 [-0,036 đến 0,093] |
| hidden | 31,8 | 37,8 | 9,2 | 9,8 | -0,8 | 0,0 | 1/5 | -0,140 [-0,362 đến 0,108] | -0,009 [-0,076 đến 0,058] |
| script | 30,2 | 43,8 | 9,2 | 8,6 | 0,4 | 0,2 | 2/5 | -0,316 [-0,569 đến -0,059] | 0,009 [-0,055 đến 0,078] |

Qua tiêu chí thăm dò 088 (không có). Cần tăng TP trung bình, FP và số fold vi phạm không tăng, đồng thời FP trên các trang hợp lệ có dấu hiệu đăng nhập không tăng. Login và payment là dấu hiệu văn bản 073, có thể chồng nhau. Phân nhóm chỉ dùng báo cáo.

## Cột bổ sung và độ phủ

| Thử | Biến | Trang khác 0 | Nhóm | Nhóm lớn nhất |
|---|---|---:|---:|---:|
| download | F57 | 259 | 253 | 3 |
| short | F58 | 458 | 433 | 6 |
| hidden | F59 | 8409 | 6712 | 230 |
| script | F61 | 5512 | 4506 | 230 |

Đuôi tệp trong HTML xuất hiện trên 259 trang thuộc 253 nhóm. W50 thêm 6,4 TP đợt sớm và chỉ 0,8 đợt muộn. Khi bỏ nhóm lớn nhất khỏi thống kê vẫn tăng 6,6 TP. Không dùng cờ JavaScript đơn lẻ vì giảm TP ở cả hai đợt.

F59 mất 4,2 TP sớm và 1,8 muộn. F61 mất 9,4 TP sớm và 4,2 muộn. Tỷ lệ khác 0 giữa các đợt đã đổi mạnh ở 087. Từ tần suất và sai khác dự báo chưa thể quy kết cho cách thu thập. F57, F58, F59, F61 có nhóm lớn nhất chiếm lần lượt 3/259, 6/458, 230/8.409 và 230/5.512 hàng khác 0.

## Tái lập và giới hạn

Mã `1f96842`, Kaggle CPU tắt mạng, 383,84 giây trong script. 125 lần fit CatBoost × 180 vòng, depth 6, learning rate 0,08, seed 42. ROOT LinearSVC 314 vòng và ExtraTrees 400 cây trên 77.243 hàng riêng, một lần cho cả lượt. Không có epoch mạng nơ-ron. 25 phân hoạch, 100 vai trò, 375 pin ngưỡng. Mỗi đối chứng tái lập số đếm 083 ở cả 5 seed. Tách learn, cal, tune và held, ngân sách tune dưới 1,5%, tính dự phòng. Dùng nhóm 065/070 và kiểm pin trước held.

[Tổng hợp](kaggle-090/summary.csv) · [Độ phủ](kaggle-090/coverage.csv) · [Phân nhóm](kaggle-090/slices.csv) · [Bất đồng](kaggle-090/changes.csv) · [Phân hoạch](kaggle-090/splits.csv) · [Bootstrap](kaggle-090/bootstrap.csv). Mỗi thư mục thử lưu folds, metrics, cuts, pins, history, loss, SHA. Kiểm bằng `uv run --locked --group ml python -m phisingml.training.report_088 090 --check`.

Các lát thời gian và ngôn ngữ là kết quả trên các nhóm held, chưa phải phép dự báo tương lai hay xác nhận xuyên nguồn. Pilot đã dùng thăm dò nhiều lần. Không dùng lỗi held để fit, không đọc CompPhish, test hoặc tập xác nhận. G2 mở, giữ nguyên 022, B3, ROOT 083 và chuẩn 020.

091 giữ tám tổ hợp đã đăng ký trước, bổ sung đối chứng thời gian B3 riêng cho heading từ 089.
