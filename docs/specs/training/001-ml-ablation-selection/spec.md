# Training 001 · Loại thử đặc trưng và chọn ứng viên

[Đặc tả tích hợp](../../002-hax-postgresql-handover/spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Kế hoạch huấn luyện](../../../../phisingml/KE_HOACH_TRAIN.md)

## Phạm vi

Đối chiếu XGBoost B3, CatBoost F07 và tuyến dự phòng XGBoost B1 trên lượt thử PhreshPhish. Kế thừa FR-009, SC-006 và các task T012/T031 của bộ 002. Giữ hai bộ test khóa cho tới khi chốt G2.

## Tình huống và tiêu chí

- **US1** Người huấn luyện cần biết nhóm và biến nào thực sự đóng góp. Dùng cùng snapshot, năm fold, ngân sách và thuật toán để đo khi loại biến. Cột hằng, tương quan Spearman và permutation AP trên fold giữ ra là bằng chứng sàng lọc. Các biến đã nhận diện từ lượt trước được thử theo danh sách cố định.
- **US2** Người rà soát cần kiểm được dấu và vị trí bằng chứng. TreeSHAP phải cộng lại thành raw margin với sai số dưới 0,001 cho cả hai estimator. Mỗi vị trí được báo phải trỏ tới cùng snapshot và tái tạo được giá trị liên quan. Báo số tín hiệu chưa có vị trí. Ca không hỗ trợ vẫn có thể được kiểm TreeSHAP.
- **US3** Người nghiệm thu cần biết khi nào chuyển sang test. Tuning dùng fold train. Fit Platt trên calibration. Từ lượt 004, tiêu chí ưu tiên của lượt train là recall ≥ 80% và FPR < 2%. Chọn ngưỡng trên validation phát triển rồi giữ nguyên khi chấm tập xác nhận theo nhóm. Báo riêng B1 và tuyến dùng B3 khi đủ HTML. Mốc FPR 1% được giữ để đối chiếu các báo cáo cũ. Tiếp tục báo các chỉ số chất lượng và điều kiện tích hợp của bộ 002.
- **SC-001** Kết quả truy từ cấu hình đến revision, split, code, seed, kích thước từng fold và số liệu đối chứng.
- **SC-002** Mốc G2 yêu cầu kết quả B1/B3, đối chiếu tiếng Việt, âm khó, ca thiếu HTML, bằng chứng đúng vị trí và độ trễ toàn tuyến. Việc đạt chỉ tiêu trên validation pilot cho phép giữ ứng viên để nghiên cứu tiếp.
- **SC-003** Trước khi diễn giải kết quả chuyển nguồn, báo độ phủ hai lớp và kiểu URL theo nguồn. Khi URL thiếu giao thức, đo riêng độ nhạy với giả định HTTP và HTTPS ở cùng ngưỡng đã khóa. Dùng dữ liệu có giao thức đã xác minh để nghiệm thu B1 tại Việt Nam. Giữ nhãn dương gốc và các giới hạn kiểm toán nhãn trong báo cáo.

## Môi trường và bằng chứng từ lượt 005

Mọi lượt train phải tuân thủ [quy định Hugging Face Jobs](../README.md). Chấp nhận bất kỳ GPU phù hợp. Để xác nhận một lượt train GPU, cần link job hoàn tất, bằng chứng estimator dùng GPU và báo cáo CSV kèm bảng chỉ số theo từng tuyến. Phân biệt các bước CPU trong job. Giữ nguyên tiêu chí G2.
