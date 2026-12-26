# 078 · Giảm ảnh hưởng cờ HTTPS

experiment/ml-partial-https-078 → develop · [Kaggle 155207181 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-partial-https-078/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-078.md) · [rut_kinh_nghiem](../rut_kinh_nghiem/2026-12-26-078-partial-https.md). 288 kiểm thử đạt. W50 P05 84,98% Recall và 1,35% FPR trên pilot đủ HTML. Chưa đạt G2, chưa merge.

1. Giữ ROOT làm đối chứng, khóa 022, 016, 047, 051 và test đóng. P05 và P15 đều tăng FPR HTTPS gốc. Không chọn mô hình trên pilot.
2. Đăng ký 079 theo kế hoạch 003. Tách đóng góp giao thức, cấu trúc URL, n-gram và HTML. Theo dõi TP mất ở HTTP và FP phát sinh ở HTTPS gốc, Recall HTTPS ngoài gốc. Không dùng danh sách lỗi để học.
3. 080 kiểm chuyển nguồn trên phát triển, 081 cần nguồn mới đủ điều kiện. Giữ CompPhish cách ly. 076B và 077B chưa hoàn thành.
