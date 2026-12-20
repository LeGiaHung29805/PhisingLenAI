# Kế hoạch · Training 001

[Đặc tả](spec.md) · [Công việc](tasks.md)

1. Nạp lại split và manifest của lượt 001, xác minh hash và phân nhóm. Chỉ lấy train đủ 62 biến khi so mô hình đầy đủ. Dùng toàn bộ URL hợp lệ trong train cho B1.
2. Đo bản đầy đủ, bỏ C, bỏ A kèm C, bỏ B kèm C, bỏ J, bỏ từng cột hằng của lượt 001 và bỏ cả hai. Khi báo bỏ A, B vẫn cần hostname để tính tỷ lệ liên kết ngoài miền. Thử permutation trên fold giữ ra, ghi cặp Spearman có |ρ| ≥ 0,95 trong từng fold fit. Cặp cột giống nhau được ghi riêng.
3. Tiêu chí giữ cấu hình rút gọn cho nghiên cứu là tiết kiệm ít nhất hai cột, p95 model giảm rõ trên cùng quy trình, mức giảm recall trung bình không quá 1 điểm phần trăm và độ giảm ở từng fold không quá 3 điểm phần trăm. Phép đo recall theo ROC từng fold dùng cho sàng lọc. Giữ cấu hình đầy đủ khi chưa đủ bằng chứng.
4. Kiểm TreeSHAP và locator nghiên cứu trên mẫu lưu cục bộ thuộc TP/FP/TN/FN. Chỉ xuất số liệu và mã loại locator. Đo đọc snapshot và dự đoán riêng với triển khai API, ghi các mục chưa đủ.
5. Với mỗi tuyến, so cấu hình hiện hành với 20 cấu hình sinh từ seed cố định. Thử phân bố gốc, trọng số lớp và lấy mẫu 1:1 trong phần fit của từng fold trên cấu hình dẫn đầu. Kiểm thêm seed 2026 và 2027. Chọn seed 42 để fit cuối theo giao thức cố định. Hiệu chuẩn trên calibration, quét ngưỡng validation và công bố các điều kiện G2 còn thiếu.
6. Đo chuyển nguồn trên phần train và val của PhishVN v4, giữ gold/silver và loại miền giao với PhreshPhish đã đọc. Dùng cùng B1 và ngưỡng từ PhreshPhish cho xử lý nguyên trạng, giả định HTTP và giả định HTTPS. Báo kết quả từng chế độ, số thiếu giao thức theo lớp và miền bị loại. Dùng test của tác giả ở bước đánh giá cuối.
7. Đo ứng viên B1 Việt Nam với biểu diễn thống nhất giao thức và schema riêng. Chia riêng fit, calibration và chọn ngưỡng trong train của tác giả theo miền. Đánh giá trên val bằng ngưỡng đã chọn. Các ca âm khó từ trang chính thức cần kiểm giao miền trước khi tính số cảnh báo sai.
8. Đo E-ID và thời gian qua tuyến HTTP nghiên cứu từ request đến phản hồi. Ghi riêng phạm vi p95 gồm các bước có chạy, số mẫu hạ cấp tự nhiên và tín hiệu chưa có locator. Lặp lại trên API tích hợp cùng các bước xác thực và lưu P1 để xét G2.
