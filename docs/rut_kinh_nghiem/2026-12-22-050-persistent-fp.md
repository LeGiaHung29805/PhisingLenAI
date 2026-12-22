# 050 · Tín hiệu URL và HTML cùng đẩy điểm lên

[Kaggle 154112245 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-persistent-fp-050/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-050.md) · [Bàn giao](../next_turn/2026-12-22-050-persistent-fp.md)

Chỉ 37/280 lượt FP đủ HTML ở gần ngưỡng 25/75 trong khoảng 0,05. 163 lượt cả hai điểm đều cao, 106 lượt chỉ B3 cao khi so với cùng ngưỡng ghép. Ở 15 nhóm riêng, HTML tạo chênh lệch SHAP lớn hơn URL. Không thấy tín hiệu ô mật khẩu hoặc chuyển hướng phổ biến hơn đối chứng.

Tỷ lệ liên kết ngoài bằng 0 có thể do thiếu liên kết hoặc chỉ có liên kết nội bộ. Tránh suy ra tác động tuyến tính từ trung bình. SHAP chưa chứng minh nhân quả. Chưa đủ nguồn đối chiếu nhãn. Nên so thêm FN trước khi thử bỏ biến hoặc thay bộ trích xuất.
