# Phase 5 · Lượt 010 · Xác nhận B1 quốc tế

[Kaggle phisinglenai-b1-010 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-010) · [CSV](../../reports/kaggle-010.csv) · [Manifest](../../reports/freeze010.json) · [Nhật ký liên quan](../next_turn/2026-12-20-010-b1-confirmation.md)

Nhánh experiment/ml-b1-confirmation-010, mã chấm 87d1492. Kaggle CPU riêng tư, scikit-learn 1.6.1, seed 42, 5,29 giây trong hàm chấm gồm replay và bootstrap. Không dùng GPU hoặc credit Hugging Face. SHA-256 script 174aaf6f706da7a6c9e9ae4542906d2326d3fd8f29083c8649aeb58bb02c14a4.

Dùng nguyên model 008 và ngưỡng 0,6648725144289723. Replay khớp TP/FP/TN/FN 494/17/924/119 và Brier. Từ 28.344 hàng PhreshPhish train 010, 030, 050, loại 21.012 giao nhóm, 223 không hợp lệ và 29 trùng hoặc mâu thuẫn. Còn 7.080 mẫu thuộc 6.922 nhóm mới trong cùng nguồn. Chỉ dùng chỉ mục khóa chống trùng với test tác giả.

| TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | Brier |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1572 | 154 | 5032 | 322 | 83,00% | 2,97% | 91,08% | 0,9117 | 0,0514 |

Khoảng tin cậy 95% theo 2.000 lần bootstrap nhóm cho recall 81,27–84,72%, FPR 2,51–3,42%. Không đạt FPR < 2%. Giữ nhánh thử nghiệm, G2 chưa đạt, test đóng.

So với validation chọn ngưỡng 008, recall tăng từ 80,59% lên 83,00% nhưng FPR tăng từ 1,81% lên 2,97%. Tập đo khác nhau, cùng model. Cận dưới FPR 2,51% cũng vượt mục tiêu. Cần giảm tối thiểu 51 FP ở cùng mẫu số để đạt. Không chọn lại ngưỡng trên tập 010. Dành nhóm mới cho xác nhận tiếp theo.

Kaggle v1 chưa gắn được dataset khi vừa tạo. Phiên này dừng sau replay, trước khi chấm. Kiểm tra trạng thái ready và metadata các nguồn trước khi chạy lại. V2 dùng cùng mã và chấm tập mới đúng một lần.
