# Lượt 033 · Độ nhạy giao thức và độ phủ dữ liệu

Kaggle 153866175 v1 hoàn tất. AVG x3 đạt 85,87% recall và 1,85% FPR. Mỗi fold fit chỉ có 184–198 âm HTTP gốc. Lỗi trải rộng, ít mẫu sát ngưỡng. Đổi giao thức ở cả hai thành phần giúp đảo 1.384/1.540 FN HTTPS ngoài gốc nhưng thêm 10.895 FP. Chiều ngược lại ở HTTP gốc đảo 169/189 FP nhưng thêm 2.008 FN.

Khi chỉ thay điểm SVM, số FN đổi đúng cao hơn khi chỉ thay cây trong cả 5 fold. Đây là độ nhạy trên mô hình đã fit. Cần học lại để kiểm tra lợi ích của việc che riêng cờ ở SVM. Không cộng số lỗi sửa riêng, không áp dụng đổi giao thức hàng loạt. Giữ 022, B3 và test đóng.

[Báo cáo](../../reports/kaggle-033.md) · [Bàn giao](../next_turn/2026-12-21-033-b1-protocol-errors.md)
