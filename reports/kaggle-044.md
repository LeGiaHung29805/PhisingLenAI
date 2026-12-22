# 044 · N-gram hostname có khái quát sang nhóm miền mới?

**Có dấu hiệu học thuộc ở các ô băm hiếm, nhưng chúng giải thích rất ít chênh lệch điểm hostname của các mẫu bỏ sót.** B1 nhạy với ký tự ở đuôi miền. Bỏ chúng ở cả hai SVM làm giảm số phishing phát hiện được và tăng báo nhầm ở cả 5 fold. Giữ 022, B3 và test đóng.

[Kaggle 154052562 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-hostname-044/versions/1) · [Log](kaggle-044/kaggle-log.json) · [Tham số](kaggle-044/hyperparameters.json) · [Lịch sử](kaggle-044/FULL_history.csv) · [Đối chứng](kaggle-044/FULL_metrics.csv) · [Từng fold](kaggle-044/impact.csv) · [Tổng hợp](kaggle-044/pooled.csv) · [SHA](kaggle-044/sha256.json)

## 1. Kiểm tra học thuộc

Với SVM 026 P, đếm số nhóm liên thông khác nhau trong phần fit chứa mỗi ô băm hostname. Một nhóm lặp nhiều hàng vẫn tính một lần. Đóng góp là hệ số nhân giá trị TF-IDF đã biến đổi. Điểm dương nghiêng về phishing. Mỗi cột dưới là trung bình theo hàng của từng lớp, gồm cả hàng không có ô tương ứng. Một hàng có thể nằm trong fit nhiều fold, ngoài fold đúng một lần.

| Số nhóm fit | Hợp pháp fit | Hợp pháp ngoài fold | Phishing fit | Phishing ngoài fold |
|---|---:|---:|---:|---:|
| 1 | −0,00209 | +0,00021 | +0,01806 | +0,00121 |
| 2–5 | −0,02452 | −0,00218 | +0,10875 | +0,02464 |
| 6–49 | −0,05019 | −0,02619 | +0,20296 | +0,11881 |
| ≥50 | −0,34974 | −0,34822 | +0,44064 | +0,43632 |

![Đóng góp vào điểm SVM theo số nhóm fit](kaggle-044/support.png)

- Với ô 1–5 nhóm, chênh điểm trung bình phishing trừ hợp pháp giảm từ 0,15341 xuống 0,02782, mất khoảng 82% độ phân tách. Xu hướng xuất hiện ở 5/5 fold. Ô ≥50 nhóm giữ chênh lệch 0,79038 → 0,78454. Ô chưa gặp có đóng góp 0 vì không có trong từ vựng fit. Xem [theo fold](kaggle-044/support.csv) và [gộp](kaggle-044/support_summary.csv).
- Trên 2.977 FN chung có đối chứng theo tầng như [043](kaggle-043.md), chênh điểm hostname FN trừ TP là −1,0563. [Phân rã](kaggle-044/matched.csv) cho thấy ô 1–5 nhóm đóng góp −0,0281 (2,66%), 6–49 nhóm −0,1487 (14,08%), ≥50 nhóm −0,8795 (83,26%). Đây là tỷ trọng chênh lệch điểm, không phải tỷ lệ lỗi có nguyên nhân từ từng loại n-gram.
- Đơn vị là ô băm, có thể chứa nhiều chuỗi. Dữ liệu fit tự nhiên có lợi thế so với nhóm mới. Không chứng minh mô hình ghi nhớ nguyên hostname, cũng chưa kiểm được độ ổn định trên nguồn khác.

## 2. Mức phụ thuộc vào đuôi miền

Đuôi là dấu chấm cuối và nhãn cuối của hostname, ví dụ .vn trong .com.vn. Loại đúng số lần xuất hiện của n-gram chạm đuôi, kể cả n-gram đi qua ranh giới, trước TF-IDF. Giữ path, 27 biến khác và ngưỡng gốc trong từng fold. Tắt cờ là đặt is_suspicious_tld bằng 0 ở cả SVM và cây. Kết quả đo độ nhạy sau fit, có cả ảnh hưởng chuẩn hóa lại vector. Không suy ra hiệu quả nếu huấn luyện lại.

| Phương án ngoài fold | TP | FP | Recall | FPR | Số quyết định đổi |
|---|---:|---:|---:|---:|---:|
| 022 gốc | 19.483 | 1.272 | 85,802% | 1,895% | 0 |
| 022 tắt cờ | 19.308 | 1.242 | 85,031% | 1,850% | 205 |
| 022 bỏ n-gram đuôi | 18.295 | 1.846 | 80,570% | 2,750% | 3.256 |
| 022 bỏ cả hai | 17.955 | 1.816 | 79,073% | 2,706% | 3.626 |
| AVG gốc | 19.499 | 1.240 | 85,872% | 1,847% | 0 |
| AVG bỏ ô hiếm ở 026 | 19.475 | 1.195 | 85,767% | 1,780% | 251 |
| AVG bỏ cả kênh host ở 026 | 19.021 | 1.218 | 83,767% | 1,815% | 1.408 |
| AVG tắt cờ | 19.306 | 1.211 | 85,022% | 1,804% | 222 |
| AVG bỏ n-gram đuôi ở cả hai SVM | 18.500 | 1.967 | 81,473% | 2,931% | 3.212 |
| AVG bỏ n-gram đuôi và tắt cờ | 18.184 | 1.938 | 80,081% | 2,887% | 3.557 |

Bỏ ô hiếm chỉ tác động SVM 026 vì 022 băm chung hostname và path. Cứu 65 TP nhưng mất 89, thêm 26 FP và sửa 71 FP. FP giảm ở cả 5 fold. Bỏ đuôi ở cả hai SVM cứu 578 TP nhưng mất 1.577, thêm 892 FP và sửa 165 FP. Không so hai can thiệp như thể chúng tác động cùng số kênh.

### Nhóm cần lưu ý

- **Đuôi gắn cờ rủi ro** có 2.633 phishing và chỉ 41 hợp pháp. AVG gốc bắt 2.633 nhưng báo nhầm 39/41. Tắt cờ còn 2.440 TP và 10 FP. Chỉ bỏ n-gram đuôi còn 2.631 TP và vẫn 39 FP. Có lệch nhãn mạnh và ít mẫu âm, chưa thể suy ra FPR thực tế. Không dùng cờ làm quy tắc chặn.
- **Đuôi chưa gặp** trong phần fit có 87/107 TP và 6/131 FP (4,58%). Nhóm 1–49 nhóm fit có 100/1.831 FP (5,46%), nhóm ≥50 có 1.134/65.158 FP (1,74%). Có 136 hàng ngoài phạm vi đuôi, toàn dương, không tính FPR. Các nhóm này xét đuôi cụ thể, khác với độ phổ biến ô băm ở mục 1.
- **HTTPS gốc** chịu thay đổi lớn nhất khi bỏ n-gram đuôi ở cả hai SVM, mất ròng 884 TP và thêm 489 FP. HTTPS ngoài gốc mất 120 TP, thêm 186 FP. HTTP gốc tăng 2 TP nhưng FP tăng từ 189 lên 211 trên 264 âm. Không cộng các lát chồng lấn.

## 3. Kiểm tra tái lập

[Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md) 90437ae, mã e242cfa. Kaggle CPU riêng tư offline, seed 42, script 309,04 giây, CPU 416,18 giây, RAM đỉnh 3.556 MiB. Không có thông tin hóa đơn. SHA script tải lại khớp. Dùng chỉ mục nhóm đã có, khôi phục cột URL của shard train theo revision 011 trong bộ nhớ, kiểm SHA URL. [Gói dẫn xuất](suffix-044.json) có 91.748 hàng trước lọc, 91.736 khóa biểu diễn. Kaggle đối chiếu chính xác 89.827 hàng train, 89.691 có đuôi, 528 đuôi khác nhau.

Kiểm 20 hash chia nhóm, 5 hash trọng số, số đếm, đóng góp và [phát lại B3 pilot](kaggle-044/replay.csv) như 043. B3 giữ 501 TP, 12 FP, 920 TN và 110 FN. Thiết kế 5 fold tách nhóm với fit, calibration, chọn ngưỡng, đánh giá riêng. Chưa có xác nhận độc lập mới cho B1, Việt Nam hoặc toàn tuyến. Giữ G2 mở và test đóng.

Tái lập bằng gói riêng tư đã khóa, chạy `uv run --locked --group ml python -m phisingml.training.stage_044 JOB` và `uvx kaggle kernels push -p JOB -t 1800`. Nếu cần tạo lại đầu vào, dùng `uv run --locked --group ml python -m phisingml.datasets.suffix_044 DIR` với split011.npz đúng SHA và chỉ mục cũ. Sau khi lấy bảng tổng hợp và log đổi tên kaggle-log.json vào reports/kaggle-044, chạy `uv run --locked --group ml python -m phisingml.training.summary_044`.
