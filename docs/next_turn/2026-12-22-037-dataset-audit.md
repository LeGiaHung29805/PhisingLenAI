# Sau 037 · Kiểm tra nguồn trước khi nhập train

Kaggle 153880637 v1/v2 hoàn tất trên experiment/ml-dataset-audit-037 hướng tới develop. 6 nguồn kiểm tĩnh, 3 dự phòng chỉ xem metadata, 10 loại. Chưa duyệt nguồn nào. F3704, F3705 và V05 còn mở. Không có metric mới. Giữ 022, B3, test và nhãn confirmation đóng.

1. Đọc bộ 003 và hai nhật ký. Dùng [danh mục phát triển](../../reports/kaggle-037/development.csv) tách khỏi [dự phòng](../../reports/kaggle-037/reserve.csv).
2. Đề xuất 038 đối chiếu bản gốc Mowar–Jain, giấy phép, thời điểm và nhãn. Kiểm 1.893 hàng âm có query, 3.816 HTTP gốc, nguy cơ thiên lệch giao thức và giao nhóm cũ. Không dùng dữ liệu dự phòng để tuning.
3. Tìm nguồn Việt Nam có nhãn hai lớp, thời điểm và xuất xứ từng mẫu. Không tự gán âm từ Tranco hoặc báo chí. Chống giao bằng chỉ mục loại trừ không chứa nhãn, không mở test.

[Báo cáo](../../reports/kaggle-037.md) · [Bài học](../rut_kinh_nghiem/2026-12-22-037-dataset-audit.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)
