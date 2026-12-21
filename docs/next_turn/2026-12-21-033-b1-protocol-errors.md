# Sau 033 · Kiểm tra riêng nhánh SVM

Kaggle 153866175 v1 hoàn tất trên experiment/ml-b1-protocol-errors-033 hướng tới develop, chưa merge. AVG x3 85,87% recall, 1,85% FPR. F3304 và V05 còn mở. Giữ 022, B3, chuẩn hóa 020, test và nhãn confirmation đóng.

1. Đọc bộ 003, baseline, hai nhật ký và báo cáo 030, 032, 033. Giữ 28 biến, x3, chia nhóm và ngân sách 032.
2. Đề xuất 034 học đối chứng FULL với che riêng cờ HTTPS ở đầu vào số của hai LinearSVC. Giữ ExtraTrees nguyên bản. Kiểm thêm tín hiệu gián tiếp nếu cần. Học lại scaler, calibration và ngưỡng nội bộ. Không đổi giao thức khi triển khai.
3. Đo cả FN và FP ở hai lớp theo giao thức, gốc, query và subdomain. Báo chênh lệch ghép cặp theo nhóm, log loss, recall và FPR. Tránh tối ưu theo held. Vẫn cần âm HTTP gốc, âm có query và xác nhận Việt Nam độc lập đủ hai nhãn.

[Báo cáo](../../reports/kaggle-033.md) · [CSV](../../reports/kaggle-033/diagnostic_summary.csv) · [Bài học](../rut_kinh_nghiem/2026-12-21-033-b1-protocol-errors.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)
