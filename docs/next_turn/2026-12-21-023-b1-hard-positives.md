# Sau 023 · Phase 5

Kaggle 153724116 v1 hoàn tất. Giữ baseline B1 022. H2 chỉ phát hiện lại 1/97 FN chung. Validation đạt 88,13% recall và 1,97% FPR. PhiUSIIL đạt 80,62% và 1,82%. B3 bất biến, test đóng.

1. Đọc lại spec, plan, tasks 003, khóa baseline-b1.json và kết quả 022, 023. Tái lập 022, giữ B3 và chuẩn hóa 020. Không thay 022 bằng H2.
2. Đăng ký trước kiểm tra chất lượng nhãn, trùng biểu diễn URL giữa lớp và độ ổn định theo nhóm đối với mẫu khó chỉ trên train. Tái tạo dự đoán ngoài fold nếu cần. Không đưa FN validation vào train.
3. So sánh cùng trần 61 FP, cần 819 TP validation để đạt 90%. Tách nguồn mới đủ hai lớp theo V05. Không chọn ngưỡng theo PhiUSIIL hoặc RMIT. H05 và V05 còn mở.

[Báo cáo](../../reports/kaggle-023.md) · [CSV](../../reports/kaggle-023/metrics.csv) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-21-023-b1-hard-positives.md) · [Training 003](../specs/training/003-b1-b3-lock/spec.md)
