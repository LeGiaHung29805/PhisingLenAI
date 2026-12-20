# Tổng kết 001–014 · Cơ sở chốt mô hình Phase 5

[Quyết định B1 và B3](../docs/specs/training/003-b1-b3-lock/spec.md) · [Kế hoạch 015](../docs/specs/training/003-b1-b3-lock/plan.md)

Mọi cặp phần trăm dưới đây ghi recall trước, FPR sau. Phân biệt điểm sàng lọc theo fold, điểm chọn ngưỡng, val tác giả đã dùng lại và xác nhận với ngưỡng cố định. Đã kiểm số đếm và các tỷ lệ có mẫu số khác 0 trên 421 dòng CSV metrics của 005–014, gồm các dòng lặp theo cấu hình. Với 001–004 dùng bảng báo cáo gốc. Không mở test hay fit lại.

| Lượt | Bằng chứng | Ý nghĩa đối với quyết định |
|---|---|---|
| 001 | [Benchmark](p02-benchmark.md), [nhóm](p03-groups.md), [baseline](baseline.md). XGBoost dẫn đầu 8 thuật toán URL 28 biến với recall CV 61,14% tại FPR ≤ 1%. CatBoost F07 đạt 80,82% trên 10.787 mẫu đủ HTML. | SVM lúc này chỉ có biến số. Không loại SVM khi bổ sung n-gram. Ưu tiên F07 cho B3. |
| 002 | [Ablation](p04-ablation.md), [tuning](p05-selection.md), [PhishVN](p05-phishvn.md). CatBoost 80,82% CV, bỏ C còn 79,63%, bỏ J còn 79,44%. Validation cùng 9 FP, CatBoost có 485 TP, XGBoost đã tune có 476 TP. | Giữ 62 biến. Không khẳng định ưu thế thống kê. Thiếu giao thức làm méo phép thử chuyển nguồn. |
| 003 | [G2 Việt Nam](g2-vietnam.md), đối chiếu [bảng hồi cứu 004](g2-b1-recall-fpr.md). XGBoost trung hòa giao thức 27 biến trên val PhishVN đạt 37,50% / 0,56% với 9 TP, 8 FP. | FPR thấp nhưng bỏ sót 15/24 mẫu dương. |
| 004 | [Xác nhận 7.309 mẫu](g2-b1-recall-fpr.md). B1 logistic n-gram riêng 79,70% / 2,26%. CatBoost B3 cùng B1 này đạt 88,51% / 1,57%. VN 70,83% / 3,57%. | Có giá trị cho kiến trúc dự phòng. Đây là toàn tuyến cũ, chỉ 61 ca cần B1. |
| 005 | [XGBoost](kaggle-005.md). Trên tập chọn ngưỡng, B1 68,52% / 1,91%, B3 83,80% / 1,82%, toàn tuyến 83,85% / 1,81%. VN val 54,17% / 2,52%. | Không chọn XGBoost dựa trên một tỷ lệ đo với ngân sách FP khác. |
| 006 | [CSV](kaggle-006.csv). SVM quốc tế trên validation 79,77% / 1,81%. VN operating 86,10% / 1,98%, challenge 75,00% / 3,71%. | Chọn ngưỡng và chuyển ngưỡng cho kết quả khác nhau. |
| 007 | [CSV](kaggle-007.csv). SVM C=5 trên validation quốc tế 79,77% / 1,91%, challenge VN 58,33% / 1,26%. | Giảm báo nhầm đi kèm mất recall. |
| 008 | [CSV](kaggle-008.csv). Tổ hợp trên validation quốc tế 80,59% / 1,81%, challenge VN 58,33% / 1,75%. | Đủ điều kiện thử xác nhận quốc tế ở 010. |
| 009 | [CSV](kaggle-009.csv). Thêm CatBoost vào B1 cho 80,26% / 1,91% trên validation quốc tế, 70,83% / 2,80% trên challenge VN. | Không thêm bộ ước lượng thứ ba vào B1. |
| 010 | [CSV](kaggle-010.csv). Chấm lại 008 ở ngưỡng khóa trên 7.080 mẫu mới, 83,00% / 2,97%. | Loại ngưỡng cũ khỏi phương án triển khai. |
| 011 | [Báo cáo](kaggle-011.md), [CSV](kaggle-011.csv). Fit 89.827 mẫu. Trên 8.000 mẫu xác nhận PhreshPhish thuộc 6.683 nhóm, TP/FP/TN/FN bằng 1.614/78/6.055/253. Recall 86,45% và FPR 1,27%. | Bằng chứng mạnh nhất cho B1 quốc tế. CI 95% theo nhóm lần lượt 84,46–88,31% và 0,99–1,57%. |
| 012 | [Báo cáo](https://github.com/LeGiaHung29805/PhisingLenAI/blob/ff96161baabfe0675cc9a9fc482501db40005e54/reports/kaggle-012.md). VN riêng 70,83% / 2,73%, thêm điểm 011 70,83% / 2,80%. Dùng thẳng 011 với giả định HTTP hoặc HTTPS cho FPR 99,78% hoặc 89,83%. | 24/24 dương thiếu giao thức, chỉ 9 âm có giao thức. Không suy rộng kết quả quốc tế sang VN. |
| 013 | [Báo cáo](https://github.com/LeGiaHung29805/PhisingLenAI/blob/f38d851576539b6d63cd4f0c35ab2b07f107820a/reports/kaggle-013.md). Trial 19 dẫn đầu trong 20 cấu hình. Recall CV 76,98%, operating 82,68% / 1,43%. | Tham số 85/15 và 27 biến thuộc thí nghiệm VN. Điểm operating chưa đủ để chốt. |
| 014 | [Báo cáo](https://github.com/LeGiaHung29805/PhisingLenAI/blob/cfadf49ed29695345553fde3a5fa8f9b6e9dd5af/reports/kaggle-014.md). Trên fold tách ngưỡng, SVM 74,80% / 1,39%, tổ hợp 74,36% / 1,46%. Lấy mẫu 1:1 còn 66,72% và 65,82% recall. | Không seed nào đạt cả hai mục tiêu. Giữ đủ mẫu. Chênh lệch 0,44 điểm trên VN chưa đủ để thay kiến trúc 011. |

## Kết luận

**B1** giữ LinearSVC và Extra Trees hiệu chuẩn chung theo 011. Đó là cấu hình đã vượt hai mục tiêu trên xác nhận quốc tế có tách nhóm. Chưa đo được lợi ích riêng của Extra Trees trên cùng tập quốc tế bằng đối chứng ghép cặp. Không gọi kết quả này là bằng chứng B1 đã đạt tại Việt Nam.

**B3** giữ CatBoost F07. XGBoost sau tuning có recall CV cao hơn (81,24% so với 80,82%) nhưng Macro-F1 validation thấp hơn (0,8981 so với 0,9048). Hai mô hình đều có 9 FP. Khoảng tin cậy chênh lệch Macro-F1 chứa 0. Giữ CatBoost vì ưu tiên số TP, Macro-F1 và tính liên tục với tuyến đã đo. B3 riêng tại ngưỡng cũ chỉ đạt 79,38% / 0,966% trên validation. Cần đo lại cặp đã khóa.

**Phạm vi dữ liệu**. Chỉ kết hợp nguồn ở mức hàng đủ điều kiện sau kiểm tra quyền, giao thức, nhãn và trùng nhóm. Không suy ra giao thức từ nhãn hay nguồn. Các lượt 012–014 được dẫn theo SHA của nhánh riêng. T019 và G2 vẫn mở.
