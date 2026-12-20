# Phase 5 · Lượt 010 · Xác nhận B1 quốc tế

[Kaggle phisinglenai-b1-010 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-010) · [CSV](../../reports/kaggle-010.csv) · [Manifest](../../reports/freeze010.json) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-20-010-b1-confirmation.md)

Nhánh experiment/ml-b1-confirmation-010, mã chấm 87d1492. Kaggle CPU riêng tư, scikit-learn 1.6.1, seed 42, 5,29 giây trong hàm chấm gồm replay và bootstrap. Không dùng GPU hoặc credit Hugging Face. SHA-256 script 174aaf6f706da7a6c9e9ae4542906d2326d3fd8f29083c8649aeb58bb02c14a4.

Dùng nguyên model 008 và ngưỡng 0,6648725144289723. Replay khớp TP/FP/TN/FN 494/17/924/119 và Brier. Từ 28.344 hàng PhreshPhish train 010, 030, 050, loại 21.012 giao nhóm, 223 không hợp lệ và 29 trùng hoặc mâu thuẫn. Còn 7.080 mẫu thuộc 6.922 nhóm mới trong cùng nguồn. Chỉ dùng chỉ mục khóa chống trùng với test tác giả.

| TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | Brier |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1572 | 154 | 5032 | 322 | 83,00% | 2,97% | 91,08% | 0,9117 | 0,0514 |

Khoảng tin cậy 95% theo 2.000 lần bootstrap nhóm cho recall 81,27–84,72%, FPR 2,51–3,42%. Không đạt FPR < 2%. Giữ nhánh thử nghiệm, G2 chưa đạt, test đóng.

Lượt 011 ưu tiên nguồn Việt Nam có URL giữ nguyên giao thức, hai lớp, giấy phép và miền độc lập. [VN Malicious Domains Blocklist](https://github.com/curbengh/vn-badsite-filter) gồm nhiều loại rủi ro, thiếu lớp âm. [Phishing Website Detection Dataset](https://data.mendeley.com/datasets/kvpkc4j658/1) có hai lớp nhưng mô tả chưa xác nhận đối tượng Việt Nam. Chưa dùng hai nguồn để nghiệm thu.

Với B1 quốc tế, thử ngân sách FPR thấp hơn và đo độ ổn định theo nguồn trên các fold phát triển. Chỉ đổi một yếu tố mỗi lần. Khóa cấu hình trước khi đánh giá trên các nhóm mới. Thêm ba shard 010 vào danh sách loại trừ của các lượt sau. Tiếp tục CPU Kaggle. B1 Việt Nam và toàn tuyến chưa được đo lại.
