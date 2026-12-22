# 040 · So sánh nguồn huấn luyện B1 qua hostname

**Chưa có phương án đạt đồng thời Recall ≥ 80% và FPR < 2%.** PhishVN riêng gần nhất trên chính nguồn này. Ghép theo số hàng tự nhiên và dùng ngưỡng chung làm giảm Recall trên cả hai nguồn so với học từng nguồn. Giữ [022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3 và test đóng.

[Kaggle 153972856 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-hostname-040/versions/1) · [Log gốc](kaggle-040/kaggle-log.json) · [Cấu hình](kaggle-040/hyperparameters.json) · [Lịch sử](kaggle-040/history.csv) · [Ngưỡng](kaggle-040/splits.csv) · [Metrics](kaggle-040/metrics.csv) · [SHA](kaggle-040/sha256.json)

## Tổng số đếm ngoài fold trên train gốc

PH là PhreshPhish. VN là PhishVN v4. BOTH là hai nguồn kết hợp trong fit và hiệu chuẩn. Mỗi hàng được chấm đúng một lần mỗi phương án.

| Học | Đo | TP | FP | TN | FN | Recall | FPR | Precision | AP |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PH | PH | 15.226 | 1.390 | 65.730 | 7.481 | 67,054% | 2,071% | 91,635% | 88,585% |
| VN | PH | 3.722 | 11.416 | 55.704 | 18.985 | 16,391% | 17,008% | 24,587% | 25,528% |
| BOTH | PH | 10.911 | 197 | 66.923 | 11.796 | 48,051% | 0,294% | 98,227% | 88,349% |
| PH | VN | 617 | 1.137 | 5.087 | 611 | 50,244% | 18,268% | 35,177% | 42,173% |
| VN | VN | 973 | 139 | 6.085 | 255 | 79,235% | 2,233% | 87,500% | 92,052% |
| BOTH | VN | 549 | 130 | 6.094 | 679 | 44,707% | 2,089% | 80,854% | 74,940% |

![Ngoài fold](kaggle-040/comparison.png)

## Kết luận và giới hạn

- Trên 1.228 phishing và 6.224 hợp pháp VN cần ít nhất 983 TP và nhiều nhất 124 FP. VN riêng còn thiếu 10 TP và thừa 15 FP. Recall từng fold 70,83–87,82%, FPR 1,26–3,21%. Không fold nào đồng thời đạt hai điều kiện. Chỉ hạ ngưỡng không thể giảm FP đồng thời tăng TP.
- BOTH giảm 9 FP nhưng tăng 424 FN trên VN. Cả 5 fold, nguồn VN quyết định ngưỡng chung 0,867–0,913 so với mức 0,590–0,609 đủ cho PH trong chính bộ hiệu chuẩn BOTH. Trên PH, AP gần giữ nguyên nhưng mất 4.315 TP. Trên VN, AP còn giảm 17,112 điểm phần trăm so với VN riêng. Cần kiểm cả thứ hạng điểm và hiệu chuẩn. Chưa tách riêng tác động của tỷ lệ nguồn, mô hình và ngưỡng.
- Giảm trọng số bản lặp khi đo để mỗi chữ ký có tổng trọng số 1 cho VN riêng vẫn cho Recall 79,235%, FPR 2,234%. PH riêng trên PH chuyển thành 67,997% và 2,180%. Nhóm cách ly của VN có 2 mẫu dương, VN riêng bắt 1 và báo nhầm 7/181 âm. Không suy rộng từ hai mẫu dương.
- Các thành phần PH dùng khóa miền, URL, nội dung, cluster và snapshot có sẵn. VN chỉ có đối chiếu miền và chữ ký đầu vào xuyên nguồn, thiếu khóa nội dung tương đương. Chưa chứng minh độc lập nội dung hoặc đại diện cho toàn bộ web Việt Nam. Không dùng nguồn làm biến dự đoán hay bộ định tuyến. Chưa có xác nhận G2, số đo mới cho B3 hay tuyến kết hợp B1–B3.

## Thiết kế đã chạy

[Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md) 8fa1008, mã 10049ed. [039](kaggle-039.md) chỉ dựng ma trận nên chưa có metric để so. Kiểm SHA bốn NPZ và đối chiếu từng ma trận, khóa nhóm, hàng với dữ liệu train. Nối 77.012 thành phần theo khóa đã biết rồi băm chia fold seed 42. Ba fold fit, một fold hiệu chuẩn kiêm chọn ngưỡng, một fold chấm. Fit và hiệu chuẩn chỉ lấy ứng viên 039 theo nguồn. Chấm đủ 89.827 PH và 7.452 VN gồm 284 hàng cách ly. Không mở test hay nhãn confirmation.

9 số hostname chuẩn hóa cùng TF-IDF n-gram ký tự 2–5 cho LinearSVC C=4, ExtraTrees 400 cây chỉ dùng 9 số gốc, logistic C=10 ghép spline và tương tác. Trọng số đều, không dùng x3 vì không có path. SVM 82–178 vòng, logistic 15–28 vòng, báo tiến độ mỗi 100 cây, không có epoch. Chạy CPU Kaggle riêng tư offline 142,25 giây, RAM đỉnh tiến trình 858 MiB, không có số liệu hóa đơn. Không xuất model triển khai.

Trong CSV, fold -1 gộp các quyết định đã khóa ở từng fold, all là toàn train, candidate và blocked chia theo 039, unique dùng trọng số nghịch tần suất trong nguồn. n và số lớp là số hàng thô, confusion của unique có trọng số. PR-AUC dùng average precision, ECE dùng 10 khoảng đều. Tái lập bằng `uv run --locked --group ml python -m phisingml.training.stage_040 JOB` rồi `uvx kaggle kernels push -p JOB -t 1800`. Đặt CSV, JSON và log đổi tên kaggle-log.json trong reports/kaggle-040, chạy `uv run --locked --group ml python -m phisingml.training.plot_040`.
