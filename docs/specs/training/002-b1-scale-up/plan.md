# Kế hoạch · Training 002

[Spec](spec.md) · [Tasks](tasks.md)

1. Khóa thí nghiệm 011 trên nhánh `experiment/ml-b1-scale-up`. Dùng các khóa miền đăng ký, URL, nội dung, cụm và snapshot để ghép thành phần liên thông toàn nguồn. Cấm nhóm giao test, calibration và validation pilot hoặc shard 004 và 010. Phần pilot train còn sạch được ghép bằng chỉ số hàng và nhãn đã đối chiếu với dữ liệu Kaggle. Loại mẫu lỗi, xung đột, trùng, ghi thống kê loại.
2. Trên nhóm hoàn toàn mới, xáo trộn nhóm với seed 42, giữ tối thiểu 8.000 hàng xác nhận, 4.000 hàng chọn ngưỡng, 3.000 hàng hiệu chuẩn. Không tách nhóm. Xáo trộn nhóm fit một lần, thử các tiền tố đủ 10.889, 50.000, 100.000 và toàn phần nếu khác nhau. Giữ nhóm cuối nguyên vẹn. Pilot tái lập theo quy mô trên bộ chia mới, không đồng nhất với lượt 008.
3. Fit lại bộ lọc tần suất tối thiểu 2, TF-IDF và scaler trong mỗi phần fit. Dùng LinearSVC C=1, 28 biến số chuẩn hóa chặn ±5 nhân 0,12 và n-gram 2–5 của host/path. Extra Trees 400 cây, min_samples_leaf=2. Hồi quy logistic C=10000 trên calibration kết hợp hai điểm. Giữ cấu hình cố định.
4. Trên validation, chọn ngưỡng đạt recall cao nhất với FPR < 1,5% để có dự phòng sau lượt 010. Xếp theo recall, sau đó FPR thấp hơn, rồi PR-AUC cao hơn. Ghi bảng và khóa ngưỡng trước khi đọc nhãn xác nhận. Chấm một lần ứng viên dẫn đầu. Bootstrap 2.000 lần theo nhóm. Không chạy lại chọn ngưỡng trên xác nhận.
5. Xuất CSV, hash, thời gian, kích thước và báo cáo điều kiện. Lưu model trong output Kaggle riêng tư. Tuân thủ [quy trình](../README.md) và giữ test đóng.
