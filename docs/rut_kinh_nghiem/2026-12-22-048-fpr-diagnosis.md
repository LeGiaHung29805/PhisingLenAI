# 048 · Phân biệt dao động ngưỡng và lỗi dai dẳng

[Kaggle 154077027 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fpr-diagnosis-048/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-048.md) · [Bàn giao](../next_turn/2026-12-22-048-fpr-diagnosis.md)

Ngưỡng nhạy hơn trong 42/50 cặp tỷ lệ–fold, gồm 9/11 trường hợp vượt 2%. Bỏ giả định một nhóm nhiều FP nhất vẫn còn 10/11 vi phạm. Khoảng nửa lượt FP thuộc nhóm lặp cả năm lần. Với 25/75 ở seed 447 fold 2, 990/1.000 lần đổi mẫu chọn ngưỡng vẫn vượt giới hạn.

Cần tách ổn định ngưỡng khỏi xử lý lỗi lặp. Đo lại chi phí Recall trước khi cân nhắc thay cách đặt ngưỡng. Kiểm tra đặc điểm của nhóm khó bằng số liệu tổng hợp, không loại nhóm hay học thuộc định danh. Kết quả có điều kiện theo mô hình, chưa đủ để quy nguyên nhân tuyệt đối.
