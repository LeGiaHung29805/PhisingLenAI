# 071 · Đường học HTML của B3

Phase 5 · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 070](../docs/next_turn/2026-12-23-070-learning-curve.md) · [Bài học 070](../docs/rut_kinh_nghiem/2026-12-23-070-learning-curve.md)

## Kiểm tra trên pilot đã hoàn thành

[Kaggle 154407456 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-pilot-curve-071/versions/1) COMPLETE, CPU riêng tư offline, 93,95 giây trong script. Spec deefe02, mã 04d481a. PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239. SHA-256 splits.csv `8413ffbaeedc9d43c6743c0120de8c9519b0e110122d31a7f7aacfa69213db77`. [SHA mã và kết quả](kaggle-071/pilot/sha256.json) · [Log](kaggle-071/pilot/kaggle-log.json) · [Tham số](kaggle-071/pilot/hyperparameters.json) · [75 lần fit](kaggle-071/pilot/history.csv) · [Fold](kaggle-071/pilot/folds.csv) · [Theo seed và nhóm URL](kaggle-071/pilot/metrics.csv).

Mỗi ô ghi Recall / FPR (%), trung bình 5 seed sau khi gộp 5 fold trong từng seed. Cố định B1 đã học trên 77.243 hàng ngoài pilot, đạt 80,531 / 1,335. CatBoost 180 vòng, 62 biến. Tăng số nhóm học lồng nhau của B3, giữ nguyên phần hiệu chuẩn và phần chấm. B3 chấm 10.787 hàng. W25 và W50 dùng lần lượt 25% và 50% điểm B1, chấm 10.889 hàng với 102 hàng dự phòng bằng B1.

| Nhóm học B3 | HTML mỗi fold | B3 | W25 | W50 | Fold W50 có FPR ≥ 2% |
|---|---:|---:|---:|---:|---:|
| 1.248 (25%) | 1.365–2.284 | 76,164 / 2,437 | 81,173 / 1,933 | 83,184 / 1,608 | 6/25 |
| 2.496 (50%) | 2.824–3.793 | 78,848 / 2,127 | 82,676 / 1,869 | 84,198 / 1,599 | 7/25 |
| 4.992 (100%) | 5.940–6.993 | 80,511 / 1,970 | 83,821 / 1,699 | 84,938 / 1,471 | 3/25 |

W50 từ 50% lên 100% phát hiện thêm ròng 31,8 phishing và giảm 8,4 báo nhầm trung bình mỗi seed. Ở 100%, cả bốn tuyến khớp từng ngưỡng và TP, TN, FP, FN của 070. Vẫn thiếu 5,062 điểm phần trăm Recall so với mục tiêu. Các seed dùng lại mẫu, không cộng thành năm tập độc lập.

## HTML ngoài pilot đang chuẩn bị

[URL–HTML–Date](https://www.kaggle.com/datasets/nguyenquocvuongvn/url-html-date-phreshphish), [URL–Date](https://www.kaggle.com/datasets/nguyenquocvuongvn/url-date-phreshphish) và [bản rút gọn](https://www.kaggle.com/datasets/janvincentoclarit/phreshphish-dataset) chưa xác minh được đủ shard và SHA. [Thử truy cập từ Kaggle](https://www.kaggle.com/code/thomastedison/phisinglenai-access-071/versions/2) lỗi DNS. Dùng [nguồn gốc](https://huggingface.co/datasets/phreshphish/phreshphish/tree/eca603e0ecd4f698f8d4d226c088659e72681239/data) với 6 shard để đối chiếu DOM pilot và 44 shard train bổ sung. Chỉ chuyển đặc trưng số cùng mã nhóm, vị trí và nhãn train lên Kaggle riêng tư. Chưa có kết quả ngoài pilot. Giữ 022, 047, B3 và test đóng. Chưa nghiệm thu G2.
