# Sau 038 · Kiểm tra biểu diễn hostname trước khi ghép

Kaggle 153885229 v1/v2 hoàn tất trên experiment/ml-feature-compatibility-038 hướng tới develop, chưa merge. Không có metric mới. Giữ 022, 020, x3, B3, test và nhãn confirmation đóng. Hoãn Mowar–Jain. F3804 và F3805 còn mở.

1. Đọc bộ 003, hai nhật ký, bảng feature và kiểm toán 017. Không gộp pilot với 011, không nhập bronze hoặc val.
2. Đề xuất 039 tái trích xuất hostname đồng nhất từ train hai nguồn khi có khóa phù hợp. Kiểm giao URL, miền và nhóm qua chỉ mục loại trừ không nhãn trước khi thử 9 biến host và n-gram riêng. Đo theo từng nguồn. Không ép chỉ tiêu qua đặc điểm thu thập.
3. Content Study hạn chế quyền. Chưa đọc hàng hoặc xác minh giao capture. Không thay HTML bằng JS.

[Báo cáo](../../reports/kaggle-038.md) · [Bảng](../../reports/kaggle-038/compatibility.csv) · [Bài học](../rut_kinh_nghiem/2026-12-22-038-feature-compatibility.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)
