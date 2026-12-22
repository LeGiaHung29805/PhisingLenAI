# 048 · FPR vượt 2% do ngưỡng hay do nhóm website?

**FPR thường nhạy hơn với mẫu chọn ngưỡng. Một tập nhóm khó cũng gây lỗi lặp lại.** Với cùng mô hình và điểm nền, thay mẫu chọn ngưỡng gây dao động FPR lớn hơn thay nhóm chấm trong 42/50 cặp tỷ lệ–fold, gồm 9/11 trường hợp vượt giới hạn. 11 trường hợp này nằm trên 7 fold khác nhau. Đây là so sánh độ nhạy, chưa định lượng phần trăm nguyên nhân.

[Kaggle 154077027 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fpr-diagnosis-048/versions/1) · [Log](kaggle-048/kaggle-log.json) · [Cấu hình](kaggle-048/hyperparameters.json) · [Lịch sử 25 lần fit](kaggle-048/history.csv) · [SHA-256](kaggle-048/sha256.json)

## Hai phép thử trên cùng điểm dự đoán

Mỗi fold giữ cố định bản đối chứng B1, B3 và hiệu chuẩn. Phép A lấy mẫu lại nhóm chọn ngưỡng, áp dụng ngân sách FPR <1,5% kể cả dự phòng B1 rồi chấm trên nhóm gốc. Phép B cố định ngưỡng gốc, lấy mẫu lại nhóm chấm. Mỗi phép lấy 1.000 mẫu có hoàn lại theo nhóm, dùng chung lần rút cho hai tỷ lệ. Độ dao động dưới đây là trung vị độ lệch chuẩn FPR qua các fold, đơn vị điểm phần trăm.

| B1/B3 | Phạm vi | A lớn hơn B | A · ngưỡng | B · nhóm chấm |
|---|---|---:|---:|---:|
| 25/75 | Toàn bộ | 22/25 | 0,490 | 0,347 |
| 25/75 | Vi phạm | 5/6 | 0,655 | 0,422 |
| 50/50 | Toàn bộ | 20/25 | 0,450 | 0,352 |
| 50/50 | Vi phạm | 4/5 | 0,538 | 0,434 |

- Seed 147, fold 2, 25/75 có 41 FP trên 1.325 mẫu âm (3,094%). Khi thay mẫu chọn ngưỡng, 542/1.000 lần còn vi phạm. Giữ ngưỡng và thay nhóm chấm, 992/1.000 lần còn vi phạm. Trường hợp này rất nhạy với ngưỡng.
- Seed 447, fold 2, 25/75 có 36 FP trên 1.336 mẫu âm (2,695%). Hai phép vẫn vi phạm 990 và 952 lần. Đổi mẫu chọn ngưỡng trong phạm vi thử nghiệm hiếm khi khắc phục được lỗi ở đây.

[Đối chiếu từng fold](kaggle-048/comparison.csv) · [Phân vị ngưỡng, Recall và FPR](kaggle-048/sensitivity.csv) · [Chỉ số gốc và ngưỡng](kaggle-048/folds.csv)

## Lỗi phân tán trong fold và lặp lại qua các cách chia

Mỗi nhóm đóng góp nhiều nhất 2 FP trong một fold. Trong phép tính giả định bỏ nhóm có nhiều FP nhất và điều chỉnh mẫu số, 10/11 trường hợp vẫn vi phạm. Không loại nhóm khỏi báo cáo gốc.

| B1/B3 | Nhóm từng có FP | Nhóm có FP cả 5 lần | Lượt FP từ nhóm lặp đủ 5 lần |
|---|---:|---:|---:|
| 25/75 | 177 | 57 | 285/538 (53,0%) |
| 50/50 | 172 | 53 | 265/534 (49,6%) |

Các lượt FP tính cả những lần chấm lại cùng dữ liệu. Nhóm được nối theo domain, hash nội dung, hash URL, cluster hoặc snapshot ID theo [mã chia nhóm](../phisingml/datasets/split_groups.py). Lỗi lặp ở cùng nhóm chưa chứng minh cùng URL sai hoặc nhãn sai. Không dùng tên miền làm danh sách ngoại lệ.

[Tập trung FP](kaggle-048/concentration.csv) · [Số lần lặp](kaggle-048/recurrence.csv) · [Hash phân nhóm](kaggle-048/splits.csv)

## Đối chứng và giới hạn

Các hash chia nhóm, ngưỡng, số đếm và chỉ số tại 1,5% khớp 047. Trung bình 5 seed trên cùng 10.889 hàng pilot train, B1 đối chứng đạt Recall 74,68% / FPR 1,465%, 25/75 đạt 84,22% / 1,632%, 50/50 đạt 83,83% / 1,620%. Không xét B1 Việt Nam hay G2. Không đổi 022, chuẩn 020 hoặc B3 016. Pilot validation, confirmation và test đóng.

Kaggle CPU riêng tư offline COMPLETE, script 133,03 giây, phí không có trong log. Đăng ký f8890ac, mã f2ec78e. Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_048 DIR`. Mã tải ngược khớp SHA. Tạo comparison.csv bằng `uv run --locked --group ml python -m phisingml.training.report_048`. Không có bước chọn ngưỡng bằng nhãn chấm. Hai phép bootstrap có điều kiện theo điểm đã học, chưa tách tác động của thay mô hình hay hiệu chuẩn giữa các fold.
