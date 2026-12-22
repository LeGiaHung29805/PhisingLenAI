# 048 · Độ nhạy FPR và báo nhầm tái diễn

[Kaggle 154077027 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fpr-diagnosis-048/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-048.md) · [Bài học](../rut_kinh_nghiem/2026-12-22-048-fpr-diagnosis.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)

Khớp 047 ở 1,5%. Trong 9/11 trường hợp vi phạm, thay mẫu chọn ngưỡng làm FPR biến động mạnh hơn thay nhóm chấm. Tuy vậy 57 nhóm ở 25/75 và 53 nhóm ở 50/50 có FP cả năm lần chia. Chưa đủ G2. Giữ B1 022, chuẩn 020, B3 016, confirmation và test đóng.

Đề xuất 049 so ngưỡng 047 với trung vị ngưỡng bootstrap theo nhóm chỉ trên phần chọn ngưỡng. Đăng ký trước quy tắc đảm bảo ngân sách <1,5% cả dự phòng B1. Đo Recall đánh đổi, số fold vi phạm và FP dai dẳng trên cùng dữ liệu phát triển. Không chỉnh theo fold chấm, không dùng ID nhóm làm feature.
