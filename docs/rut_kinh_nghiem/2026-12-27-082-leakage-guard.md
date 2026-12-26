# 082 · Kiểm toán 001–081

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-split-audit-082/versions/1) · 155266918 COMPLETE · [Báo cáo](../../reports/kaggle-082.md) · [Bản ghi đối ứng](../next_turn/2026-12-27-082-leakage-guard.md)

82 cặp nhật ký kể cả 075B, 554 tệp đối chiếu SHA, 300 vai trò khớp. Trên 54.445 lượt held mỗi phép chia, giao trực tiếp với tune 047 là 0 ở gốc, 5.310 khi gộp DOM và 5.457 sau bridge. Giữ 022, 016, ROOT, 047 lịch sử và 051. Không fit, không chấm CompPhish, test và xác nhận đóng.

Cảnh báo 065 đã có nhưng chưa được chuyển thành điều kiện dừng khi đổi nhóm. Cùng seed và fold có thể khác tập tune. Phải gắn ngưỡng với thành viên, nhóm, model và hiệu chuẩn. Kiểm thử bác bỏ 50 chuyển đổi giả lập. Chưa đo mức ảnh hưởng đến Recall/FPR. Đọc [sổ rủi ro](TONG_HOP.md) trước 083.
