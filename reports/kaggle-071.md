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

## HTML ngoài pilot đã hoàn tất

[URL–HTML–Date](https://www.kaggle.com/datasets/nguyenquocvuongvn/url-html-date-phreshphish), [URL–Date](https://www.kaggle.com/datasets/nguyenquocvuongvn/url-date-phreshphish) và [bản rút gọn](https://www.kaggle.com/datasets/janvincentoclarit/phreshphish-dataset) chưa xác minh được đủ shard và SHA. [Thử truy cập từ Kaggle](https://www.kaggle.com/code/thomastedison/phisinglenai-access-071/versions/2) lỗi DNS. Dùng [nguồn gốc](https://huggingface.co/datasets/phreshphish/phreshphish/tree/eca603e0ecd4f698f8d4d226c088659e72681239/data) với 6 shard để đối chiếu DOM pilot và 44 shard train bổ sung. Chỉ chuyển đặc trưng số cùng mã nhóm, vị trí và nhãn train lên Kaggle riêng tư. Giữ 022, 047, B3 và test đóng. Chưa nghiệm thu G2.

[Kaggle 154442985 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-html-scale-071/versions/1) COMPLETE, 50,87 giây trong script CPU offline, mã 9d9bdeb. [Gói riêng tư](https://www.kaggle.com/datasets/thomastedison/phisinglenai-html-071) · [Kiểm kê](kaggle-071/html071.json) · [SHA](kaggle-071/sha256.json) · [Cấu hình](kaggle-071/hyperparameters.json) · [Log](kaggle-071/kaggle-log.json) · [Loss 1/60/120/180](kaggle-071/fits.csv) · [Fold](kaggle-071/folds.csv) · [Chi tiết](kaggle-071/metrics.csv).

50/50 tệp khớp SHA. Sáu tệp pilot tái lập 9.472 nhóm DOM trên 10.787 trang. Trong 77.243 hàng ngoài pilot, 608 thiếu HTML đủ điều kiện, 5.637 bị loại theo nhóm giao DOM, 167 thuộc nhóm không đầy đủ còn lại. Giữ 70.831 hàng, 13.341 phishing, 58.442 nhóm. Đã xóa dữ liệu tải tạm. Kaggle đổi tên script khi tải lại. Đã xác minh SHA theo tên trong metadata và sửa bước kiểm tra. Đối chứng và split khớp toàn bộ. Bộ nạp 070 kiểm đếm cả calibration và validation 011, chỉ lấy train 011 cho học mở rộng. Hiệu chuẩn và chấm ngoài fold trên pilot train. Test và xác nhận 072 đóng.

| HTML học | Phishing | B3 Recall / FPR (%) | W25 | W50 | W50 TP / FN / FP trung bình | Fold W50 ≥ 2% FPR |
|---:|---:|---:|---:|---:|---:|---:|
| 10.008 | 2.225 | 78,993 / 1,633 | 83,239 / 1,459 | 84,608 / 1,350 | 3.635,6 / 661,4 / 89 | 3/25 |
| 30.001 | 6.224 | 80,927 / 1,393 | 83,942 / 1,308 | 84,948 / 1,286 | 3.650,2 / 646,8 / 84,8 | 3/25 |
| 50.003 | 9.805 | 81,808 / 1,449 | 84,645 / 1,289 | **85,446 / 1,289** | 3.671,6 / 625,4 / 85 | 4/25 |
| 70.831 | 13.341 | 81,452 / 1,461 | 84,231 / 1,286 | 85,390 / 1,283 | 3.669,2 / 627,8 / 84,6 | 4/25 |

So với pilot 070, W50 tại 50.003 phát hiện thêm 75,4 nhưng mất 53,6 phishing, sửa 24,4 và thêm 12,4 báo nhầm mỗi seed. Ròng +21,8 TP và −12 FP. Recall tăng ở 4/5 seed. AP giảm nhẹ từ 0,98002 còn 0,97984. FPR fold cao nhất 2,746%. Mốc đầy đủ kém 2,4 TP nhưng ít hơn 0,4 FP. Một thứ tự nhóm và thay đổi tỷ lệ lớp chưa đủ chứng minh 50.003 là tối ưu hoặc đã bão hòa.

W50 tại 50.003 còn bỏ sót 438,4/625,4 mẫu ở HTTPS ngoài gốc (Recall 72,341%, FPR 0,517%). HTTPS gốc có Recall 89,643%, FPR 3,371%. Với 70.831, hai nhóm lần lượt đạt 72,240 / 0,524 và 89,572 / 3,391. 102 mẫu dự phòng giữ nguyên 22 TP, 5 FN và 1 FP. B1 Việt Nam chưa được chấm lại. Giữ baseline, chưa đủ bằng chứng độc lập để tích hợp.
