# 050 · Báo nhầm dai dẳng

[Kaggle 154112245 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-persistent-fp-050/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-050.md) · [Bài học](../rut_kinh_nghiem/2026-12-22-050-persistent-fp.md) · [Spec](../specs/training/003-b1-b3-lock/spec.md)

57 nhóm có 57 hàng lặp đủ 5 lần. 42 nhóm chung với 50/50, 15 nhóm riêng có B3 trung bình 0,914. Tỷ lệ liên kết ngoài và path nổi bật. Giữ 047 ở 1,5%, B1 022, chuẩn 020 và B3 016. Confirmation và test đóng. Chưa đủ G2.

Đề xuất 051 phân tích phishing bị cả hai thành phần bỏ sót qua 5 seed. Đăng ký rõ ngưỡng từng thành phần trước khi chạy. Đối chiếu theo độ phủ HTML và quy mô nhóm, kiểm tra chiều tác động của path, HTTPS và liên kết ngoài với cả FP 050. Trước khi thử feature mới, kiểm xem có thể phân biệt trang không có liên kết với trang chỉ có liên kết nội bộ. Không đổi nhãn hoặc học thuộc ID.
