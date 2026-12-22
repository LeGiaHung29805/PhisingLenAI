# 043 · Vì sao B1 đầy đủ bỏ sót phishing?

**Giữ 022.** AVG FULL x3 phát hiện thêm 16 phishing và giảm 32 báo nhầm ngoài fold. Hai quy trình cùng bỏ sót 2.995 mẫu, chiếm 93,36% FN của AVG. Phần lớn lỗi chung có điểm thấp ở cả ba thành phần. Khi so với mẫu phishing phát hiện đúng cùng nhóm cấu trúc URL, phần chênh lớn nhất trong SVM 026 nằm ở n-gram hostname.

[Tổng kết 001–042](ml-review-001-042.md) · [Kaggle 154005262 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-errors-043/versions/1) · [Log gốc](kaggle-043/kaggle-log.json) · [Cấu hình](kaggle-043/hyperparameters.json) · [SHA](kaggle-043/sha256.json) · [Lịch sử](kaggle-043/FULL_history.csv) · [Ngưỡng và số đếm](kaggle-043/FULL_metrics.csv)

## Tái lập trên PhreshPhish

| Tập | Mô hình | TP | FP | TN | FN | Recall | FPR |
|---|---|---:|---:|---:|---:|---:|---:|
| Ngoài fold | 022 | 19.483 | 1.272 | 65.848 | 3.224 | 85,802% | 1,895% |
| Ngoài fold | AVG | 19.499 | 1.240 | 65.880 | 3.208 | 85,872% | 1,847% |
| Validation | 022 | 802 | 60 | 3.030 | 108 | 88,132% | 1,942% |
| Validation | AVG | 810 | 61 | 3.029 | 100 | 89,011% | 1,974% |
| Pilot B1 | 022 | 498 | 15 | 926 | 115 | 81,240% | 1,594% |
| Pilot B1 | AVG | 496 | 16 | 925 | 117 | 80,914% | 1,700% |
| Pilot đủ HTML | B3 016 | 501 | 12 | 920 | 110 | 81,997% | 1,288% |

[Phát lại artifact khóa](kaggle-043/replay.csv) · [Gộp ngoài fold](kaggle-043/pooled.csv) · [Theo fold](kaggle-043/FULL_stability.png) · [Đổi quyết định](kaggle-043/FULL_changes.csv).

Ở mức chính, AVG vượt trần FPR ở 1/5 fold và 022 ở 2/5 fold. AVG còn thiếu 938 TP để đạt 90% gộp và chỉ có thể tăng tối đa 102 FP. Validation đã tham gia chọn mô hình, pilot đã dùng nhiều lần. Không suy mức tăng từ 042 vì thay đầu vào, quần thể và cách chia. Chưa có xác nhận độc lập mới, chưa chấm B1 Việt Nam hay tuyến B1–B3 mới. G2 còn mở.

## Phân tích quyết định

[Chữ ký tín hiệu](kaggle-043/signals.csv) mã hóa 4 cho SVM 022, 2 cho SVM 026 P và 1 cho ExtraTrees, cộng khi điểm vượt hoặc bằng ngưỡng thành phần học ở phần chọn ngưỡng. Tầng kết hợp thật dùng điểm liên tục.

| Thành phần cảnh báo trong 2.995 FN chung | Số mẫu |
|---|---:|
| Không có | 2.307 |
| Chỉ ExtraTrees | 355 |
| Chỉ SVM 026 P | 186 |
| Chỉ SVM 022 | 93 |
| Hai thành phần | 54 |
| Cả ba | 0 |

- AVG bắt được 229 mẫu 022 bỏ sót và mất 213 mẫu 022 bắt đúng. Cảnh báo nếu một trong hai bản báo sẽ có 19.712 TP và 1.399 FP, vượt trần 1.342 FP. Nếu tính thêm bất kỳ tín hiệu thành phần nào, đạt 20.400 TP và 2.524 FP, vẫn thiếu 37 TP để đạt 90%. Đây là phép đếm hồi cứu với ngưỡng giữ nguyên, không phải giới hạn lý thuyết.
- Trong 2.377 nhóm có lỗi chung, 77,03% **số mẫu lỗi chung** dưới cả ba ngưỡng. Chỉ đổi phép gộp nhị phân trên các tín hiệu hiện có khó giải quyết được nhóm này.
- [Kiểm chữ ký](kaggle-043/signatures.csv) của 28 số và cả hai ma trận n-gram trước lọc theo fold cho thấy một cặp lặp cùng nhóm, cùng nhãn dương, cả hai bắt đúng. Không thấy chữ ký khác nhãn hoặc trải hai fold. Kết quả không xác minh tính đúng đắn của từng nhãn hay tính độc lập của nội dung HTML.

## Giao thức và cấu trúc URL

| Nhóm | FN chung / phishing | Tỷ lệ bỏ sót chung | FP AVG / hợp pháp |
|---|---:|---:|---:|
| HTTPS ngoài gốc | 1.433 / 6.036 | 23,74% | 311 / 55.094 |
| HTTPS gốc | 1.528 / 9.512 | 16,06% | 577 / 11.132 |
| HTTP ngoài gốc | 18 / 1.174 | 1,53% | 163 / 630 |
| HTTP gốc | 16 / 5.985 | 0,27% | 189 / 264 |

[Bảng giao thức](kaggle-043/protocol.csv) · [Từng tầng](kaggle-043/strata.csv). Trong strata, path 0–3 lần lượt là gốc, 2–10, 11–30, trên 30 ký tự, host 0–2 là ≤12, 13–20 và trên 20. HTTPS ngoài gốc có tỷ lệ lỗi chung cao nhất, HTTPS gốc có số lỗi chung cao nhất. HTTP gốc có FPR AVG 71,59% trên chỉ 264 âm. [030](kaggle-030.md) cho thấy mô hình nhạy với giao thức và [034](kaggle-034.md) cho thấy che HTTPS riêng ở SVM tăng 88 FP để đổi lấy 4 TP. Tránh suy rằng cứ đổi cờ HTTPS sẽ sửa được các lỗi này.

## Phần điểm nào khác biệt khi so với phishing phát hiện đúng?

Ghép theo từng fold, giao thức, dải độ dài path và hostname, có query và có subdomain. Với mỗi FN chung, lấy trung bình các TP chung trong cùng tầng làm đối chứng. Mỗi FN có trọng số 1. Có đối chứng cho 2.977/2.995 FN (99,40%), 18 mẫu thiếu đối chứng được giữ trong tổng lỗi. Đây là ghép theo tầng, không phải 2.977 cặp độc lập.

![Phân rã chênh lệch điểm SVM](kaggle-043/margin.png)

[Theo fold](kaggle-043/attribution.csv) · [Trung bình theo số FN ghép được](kaggle-043/matched.csv).

- SVM 022 có chênh margin FN trừ TP là −1,695. Ký tự hostname và path băm chung đóng góp −1,399, 28 biến số −0,296.
- SVM 026 P có chênh −1,622. Hostname đóng góp −1,056 (65,1% độ chênh), path −0,267 và biến số −0,298. Cả ba phần đều thấp hơn ở cả 5 fold. Trong nhóm biến số, cờ đuôi miền rủi ro có chênh lớn nhất ở cả hai SVM (−0,148 và −0,161). Chênh do cờ HTTPS bằng 0 vì đã ghép cùng giao thức.
- Xác suất trung bình ExtraTrees là 0,357 so với 0,609 ở đối chứng. Không cộng xác suất cây vào margin SVM. Các đóng góp được tính từ hệ số nhân giá trị đã biến đổi, kiểm tổng với intercept từng hàng. Không cộng lại các cột tổng và cột thành phần.
- Nhóm được chọn theo kết quả dự đoán nên chênh điểm là mô tả nội tại của mô hình. Chưa biết do thiếu tín hiệu phân biệt, lệch phân bố ký tự, va chạm hash hay nhãn. Không thể diễn giải 65,1% là tỷ lệ lỗi do hostname gây ra.

## Tái lập

[Spec và kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) đăng ký 25a5af4, mã 6e1db7e. Kaggle CPU riêng tư offline, seed 42, script 228,75 giây, CPU 299,75 giây, đỉnh 3.675 MiB. Không có thông tin hóa đơn. SHA script tải lại khớp. Kiểm [20 hash chia nhóm](kaggle-043/FULL_splits.csv), 5 hash trọng số, quyết định và phát lại như 032 FULL. Không xuất artifact thay thế.

B1 dùng 28 biến URL chuẩn 020 và n-gram ký tự 2–5. Fit lại hai LinearSVC C=4 (252–281 và 234–300 vòng) và ExtraTrees 400 cây dùng chung, x3 dương ngoài gốc rồi chuẩn hóa trọng số. 022 dùng SVM gốc và cây. AVG lấy trung bình hai margin trước khi ghép với cây. Logistic tương tác 19–31 vòng. Tách fit, hiệu chuẩn, chọn ngưỡng và chấm theo nhóm trong mỗi fold. B3 chỉ phát lại. Test và nhãn confirmation đóng.

Chạy `uv run --locked --group ml python -m phisingml.training.stage_043 JOB` rồi `uvx kaggle kernels push -p JOB -t 1800`. Lưu đầu ra tổng hợp ở reports/kaggle-043, đổi tên log thành kaggle-log.json. Chạy `uv run --locked --group ml python -m phisingml.training.summary_043` để tạo pooled, summary, protocol, matched và margin.png.
