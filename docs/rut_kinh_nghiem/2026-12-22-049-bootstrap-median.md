# 049 · Trung vị giảm nhẹ FPR nhưng chưa sửa lỗi lặp

[Kaggle 154082306 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-bootstrap-median-049/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-049.md) · [Bàn giao](../next_turn/2026-12-22-049-bootstrap-median.md)

Độ nhạy với mẫu chọn ngưỡng ở 048 không đảm bảo trung vị sẽ giảm số fold vi phạm. Mức FPR cao nhất của 25/75 giảm từ 3,094% xuống 2,695%, nhưng mất ròng 11 lượt TP để giảm 7 FP. 50/50 mất 18 TP để giảm 6 FP. Trung vị thô của 25/75 cần điều chỉnh ở 3 fold để giữ ngân sách.

Cùng 57 và 53 nhóm vẫn có FP cả năm lần. Nên kiểm nguyên nhân theo nhóm feature và bằng chứng nhãn trước khi thay mô hình. Tránh kết luận nhãn sai chỉ vì dự đoán lặp.
