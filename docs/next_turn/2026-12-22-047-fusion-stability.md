# 047 · Độ ổn định khi siết ngân sách FPR

[Kaggle 154075280 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fusion-stability-047/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-047.md) · [Bài học](../rut_kinh_nghiem/2026-12-22-047-fusion-stability.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)

Ngân sách 1,5% cho 25/75 đạt trung bình 84,22% / 1,632%, 50/50 đạt 83,83% / 1,620%. Cả hai đạt 5/5 lần chia gộp, nhưng FPR vi phạm ở 6 và 5 fold trong 25. Chưa đủ G2. Giữ 022, chuẩn 020, B3 016, test và confirmation đóng.

Đề xuất 048 giữ 1,5% và cả hai tỷ lệ. Cố định nhóm chấm ngoài, khối học, hiệu chuẩn và điểm nền. Chia lại riêng nhóm chọn ngưỡng bằng lấy mẫu lại theo nhóm, đo biến động ngưỡng, FP, Recall và mức tập trung FP theo nhóm trên phần chấm. Không dùng phần chấm chọn ngưỡng. Phân biệt ảnh hưởng của ngưỡng và của mẫu khó trước khi đổi mô hình.
