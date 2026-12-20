# Kế hoạch · Training 001

[Đặc tả](spec.md) · [Công việc](tasks.md)

1. Nạp lại split và manifest của lượt 001, xác minh hash và phân nhóm. Chỉ lấy train đủ 62 biến khi so mô hình đầy đủ. Dùng toàn bộ URL hợp lệ trong train cho B1.
2. Đo bản đầy đủ, bỏ C, bỏ A kèm C, bỏ B kèm C, bỏ J, bỏ từng cột hằng của lượt 001 và bỏ cả hai. Khi báo bỏ A, B vẫn cần hostname để tính tỷ lệ liên kết ngoài miền. Thử permutation trên fold giữ ra, ghi cặp Spearman có |ρ| ≥ 0,95 trong từng fold fit. Cặp cột giống nhau được ghi riêng.
3. Tiêu chí giữ cấu hình rút gọn cho nghiên cứu là tiết kiệm ít nhất hai cột, p95 model giảm rõ trên cùng quy trình, mức giảm recall trung bình không quá 1 điểm phần trăm và độ giảm ở từng fold không quá 3 điểm phần trăm. Phép đo recall theo ROC từng fold dùng cho sàng lọc. Giữ cấu hình đầy đủ khi chưa đủ bằng chứng.
4. Kiểm TreeSHAP và locator nghiên cứu trên mẫu lưu cục bộ thuộc TP/FP/TN/FN. Chỉ xuất số liệu và mã loại locator. Đo đọc snapshot và dự đoán riêng với triển khai API, ghi các mục chưa đủ.
5. Với mỗi tuyến, so cấu hình hiện hành với 20 cấu hình sinh từ seed cố định. Thử phân bố gốc, trọng số lớp và lấy mẫu 1:1 trong phần fit của từng fold trên cấu hình dẫn đầu. Kiểm thêm seed 2026 và 2027. Chọn seed 42 để fit cuối theo giao thức cố định. Hiệu chuẩn trên calibration, quét ngưỡng validation và công bố các điều kiện G2 còn thiếu.
6. Đo chuyển nguồn trên phần train và val của PhishVN v4, giữ gold/silver và loại miền giao với PhreshPhish đã đọc. Dùng cùng B1 và ngưỡng từ PhreshPhish cho xử lý nguyên trạng, giả định HTTP và giả định HTTPS. Báo kết quả từng chế độ, số thiếu giao thức theo lớp và miền bị loại. Dùng test của tác giả ở bước đánh giá cuối.

**Lượt 004 · B1 và tuyến kết hợp.** So các ứng viên B1 trên fold train với ngân sách FPR < 2%. Giữ CatBoost B3, chọn ngưỡng trên validation cũ theo số lỗi của từng tuyến. Dùng tập xác nhận theo nhóm từ các shard train mới và giữ nguyên ngưỡng. Mỗi lượt xuất recall, FPR, số mẫu, TP/FP/TN/FN, precision, Macro-F1, PR-AUC, ROC-AUC, ECE, Brier và ghi rõ cách chọn ngưỡng.

**Phase 5 · Lượt 005 dự kiến.** Kiểm tra quota và thử GPU trong [Kaggle Notebooks](../README.md). Xác minh nguồn phát triển Việt Nam có giao thức gốc, hai lớp và miền độc lập. Nếu chưa đủ dữ liệu, ghi rõ phần đánh giá bị chặn. Đối chiếu B1 XGBoost với device=cuda và B1 n-gram trên cùng split hợp lệ. Fit preprocessing trong train, hiệu chuẩn riêng và chọn ngưỡng trên validation. Báo riêng B1 và tuyến kết hợp. Không dùng tập xác nhận lượt 004 để vừa tối ưu vừa kết luận.

**Phase 5 · Lượt 010.** Xác nhận riêng B1 quốc tế 008, không fit lại. Chốt trước ba shard train 010, 030, 050 tại revision PhreshPhish của pilot. Loại thành phần liên thông với pilot, chỉ mục chống trùng của test tác giả và cả ba shard lượt 004. Không đọc nhãn test. Khóa mã nhóm, đặc trưng và nhãn xác nhận bằng checksum trước khi chấm. Kiểm tra phát lại trên validation 008 phải đúng 494 TP, 17 FP, 924 TN, 119 FN và Brier 0,059469139132848445. Giữ ngưỡng 0,6648725144289723. Chấm một lần, báo khoảng tin cậy bootstrap theo nhóm và đối chiếu điểm ước lượng với recall ≥ 80%, FPR < 2%. Không chỉnh ngưỡng theo kết quả. Không dùng kết quả này để xác nhận B1 Việt Nam hay toàn tuyến.

**Phase 5 · Lượt 012.** Đánh giá thăm dò PhishVN sau khi loại miền trùng với 011. Giữ nguyên mô hình quốc tế và ngưỡng. Đo riêng HTTP, HTTPS khi thiếu và phần biết giao thức. So sánh VN trung hòa giao thức với VN thêm điểm 011, hiệu chuẩn riêng, khóa ngưỡng tại FPR dưới 1,5% trên operating trước khi chấm val. Cần nguồn độc lập T019 để xác nhận.
