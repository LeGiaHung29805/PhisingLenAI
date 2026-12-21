# Lượt 035 · B1 thiếu dữ liệu ở đâu?

**Ưu tiên kiểm tra thiên lệch nguồn và bổ sung mẫu hợp pháp có query, HTTP gốc và đuôi miền bị gắn cờ.** Trong 32 ô URL, 3.139/3.208 FN (97,85%) và 1.161/1.240 FP (93,63%) rơi vào ô có ít nhất 50 nhóm fit mỗi lớp. Mốc 50 chỉ mô tả số lượng, không bảo đảm tính đại diện hay cân bằng. Lấp ô trống chưa đủ giải thích phần lớn lỗi.

[Kaggle 153875130 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-coverage-035) · [Log](kaggle-035/kaggle-log.json) · [SHA](kaggle-035/sha256.json) · [Lịch sử](kaggle-035/FULL_history.csv) · [Tham số](kaggle-035/hyperparameters.json) · [Chi tiết từng fold](kaggle-035/coverage.csv)

## Tái lập kết quả trên 89.827 mẫu train

| Quy trình | TP | FN | FP | TN | Recall | FPR | Log loss |
|---|---:|---:|---:|---:|---:|---:|---:|
| 022 | 19.483 | 3.224 | 1.272 | 65.848 | 85,80% | 1,90% | 0,131092 |
| AVG | 19.499 | 3.208 | 1.240 | 65.880 | 85,87% | 1,85% | 0,129870 |

[OOF](kaggle-035/pooled.csv) khớp FULL 034. Không fold nào đạt đồng thời recall ≥90% và FPR <2%. [Fold 2](kaggle-035/FULL_metrics.csv) có FPR AVG 2,12%. Giữ [022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3, 020, x3 và đủ 28 biến. Không chỉnh ngưỡng theo held, đóng test và nhãn confirmation. [Replay B3 pilot](kaggle-035/replay.csv) TP/FP/TN/FN 501/12/920/110. Chưa có xác nhận mới B1 Việt Nam hay tuyến kết hợp theo V05.

## 32 tổ hợp URL

[Ma trận](kaggle-035/fixed.csv) chia theo HTTP/HTTPS, path gốc, 2–10, 11–30 hoặc >30 ký tự, q1 có query, s1 có subdomain. q0 và s0 là vắng mặt. Từng fold dùng số nhóm trong fit để phân loại ô trước khi tổng hợp lỗi AVG held. Không cộng số nhóm fit giữa fold hoặc giữa ô.

| Số nhóm ở lớp ít hơn trong fit | Ô × fold | Dương held | Âm held | FN | FP |
|---|---:|---:|---:|---:|---:|
| 0 | 67 | 1.608 | 2 | 50 | 1 |
| 1–9 | 13 | 287 | 2 | 6 | 2 |
| 10–49 | 19 | 831 | 286 | 13 | 76 |
| ≥50 | 61 | 19.981 | 66.830 | 3.139 | 1.161 |

[Độ phủ theo lớp](kaggle-035/support.csv). Ô có dưới 50 nhóm âm chứa 143 mẫu âm held, 59 FP (41,26%). Mẫu ít và khác thành phần giao thức giữa dải nên chưa thể kết luận tăng số nhóm sẽ giảm FPR.

- **Query** có 1.895 dương và 4 âm, 3 FP. 13/16 ô có query vắng âm trong toàn train. Cả 16 ô có tối đa 2 nhóm âm mỗi phần fit. Không dùng 4 mẫu để ước lượng FPR thực địa.
- **HTTP gốc** có 189/264 FP. Riêng q0 s0 có 65–69 nhóm âm so với 3.594–3.644 nhóm dương mỗi fit, 90/93 âm held bị báo nhầm. Dù qua mốc 50, hai lớp vẫn lệch mạnh.
- **HTTPS ngoài gốc** có 1.540 FN, trong đó 1.528 không có query. Với path 11–30 ký tự, q0 s1 có 389–419 nhóm dương so với 10.329–10.386 nhóm âm mỗi fit, bỏ sót 302/673 dương (44,87%). Path >30 q0 s1 bỏ sót 189/456 (41,45%).
- **HTTPS gốc** q0 s1 có 1.075 FN trên 6.079 dương dù có 2.317–2.431 nhóm dương mỗi fit. Đây là ô nhiều FN nhất. q0 s0 có 405 FP trên 3.527 âm. Nên kiểm tra loại nguồn và khả năng phân biệt bằng hostname khi path chỉ là dấu /.

## 28 biến và kênh n-gram

[Độ phủ biến số](kaggle-035/numeric_support.csv) đếm held theo số nhóm cùng lớp trong bin fit. Xem biên trong coverage.csv, tách giá trị ngoài miền, gộp mốc phân vị trùng và không so cùng số thứ tự bin như cùng giá trị giữa fold. Các biến chồng lấn, không cộng lỗi giữa biến.

- Với risky_tld=1, mỗi fit có 20–28 nhóm âm và 1.540–1.611 nhóm dương. Trong held, 39/41 âm bị báo nhầm và cả 2.633 dương đều được phát hiện. Đây là dấu hiệu cần kiểm tra theo nguồn, chưa chứng minh cờ này tự gây lỗi. Punycode có 7 FP/22 âm.
- Sau lọc min_df=2, kênh ghép 022 không có mẫu dưới 50% số lượt n-gram được giữ. Kênh hostname 026 chỉ có 11 mẫu dưới 50%. Kênh path 026 có 74 mẫu dưới 50% với 14 FN và 4 FP. 26.893 path gốc không sinh n-gram độ dài 2–5, đây là hệ quả của biểu diễn.
- Với path giữ 50–<90% số lượt, recall 73,18% so với 81,25% ở ≥90%. Các nhóm khác phân bố độ dài và giao thức. Đây là độ phủ cột băm, có thể có va chạm. Không đồng nhất với số chuỗi duy nhất đã thấy.

## Kiểm chứng tiếp theo

Đề xuất 036 rà nguồn, nhãn, mẫu trùng và phân bố của các nhóm trên nếu có metadata nguồn. Ưu tiên âm HTTP gốc, âm có query và âm đuôi miền bị gắn cờ. Giữ riêng nguồn xác nhận Việt Nam đủ hai lớp, không dùng để bổ sung train. Không ép Recall 90% bằng chỉnh theo OOF.

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) 838d325, mã d6b6593. CPU riêng tư offline, seed 42, 256,37 giây, RAM đỉnh 3.579 MiB. SHA mã kéo lại khớp. Kiểm 20 phần chia và 5 hash trọng số. Chạy `uv run --locked --group ml python -m phisingml.training.stage_035 JOB` với thư mục mới rồi `uvx kaggle kernels push -p JOB -t 1800`. Tải output, đổi tên log thành kaggle-log.json, chạy `uv run --locked --group ml python -m phisingml.training.summary_035`.
