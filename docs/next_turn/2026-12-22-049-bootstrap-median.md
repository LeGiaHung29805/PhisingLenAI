# 049 · Trung vị ngưỡng bootstrap

[Kaggle 154082306 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-bootstrap-median-049/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-049.md) · [Bài học](../rut_kinh_nghiem/2026-12-22-049-bootstrap-median.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)

Trung vị 25/75 đạt 84,17% / 1,611%, 50/50 đạt 83,75% / 1,602%. Vẫn đúng 6 và 5 fold vi phạm. Giữ quy tắc 047 làm đối chứng với ngân sách 1,5%. Không đổi 022, chuẩn 020, B3 016. Test và confirmation đóng, chưa đủ G2.

Đề xuất 050 phân tích 57 nhóm báo nhầm cả 5 lần của 25/75, đối chiếu 53 nhóm của 50/50. Đếm giao nhóm, phân biệt cùng URL và khác hàng trong nhóm nếu đủ khóa. So với nhóm hợp pháp không bị báo nhầm cùng mức phủ HTML và quy mô nhóm. Đăng ký trước đặc điểm URL, form, chuyển hướng và bất đồng B1/B3. Chỉ xuất tổng hợp, không học ID hoặc loại nhóm.
