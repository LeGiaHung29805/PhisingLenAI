# 087 · CompPhish đo thêm được gì so với B3?

27/12/2026 · Phase 5 · `experiment/ml-feature-audit-087` → `develop` · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-087--đối-chiếu-feature-và-khả-năng-ghép) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-087)

**Khoảng trống đáng kiểm tra đầu tiên là quan hệ giữa trường nhập và đích gửi của chính form đó.** Trên 10.787 trang có HTML, F70 và cờ khác miền của B3 bất đồng ở 162 trang. F70 rộng hơn cờ đích ngoài của form nhạy cảm 059 tới 852 trang. Chưa biết các trang này thuộc lớp nào trong phép kiểm 087. Đếm thêm cờ không cho biết sẽ cứu được bao nhiêu mẫu phishing.

## Đối chiếu đủ hai chiều

Theo [CompPhish v5](https://data.mendeley.com/datasets/fmbs4kp9wz/5) và [Data Dictionary](https://data.mendeley.com/public-files/datasets/fmbs4kp9wz/files/fd4547ab-3100-45ca-bd62-171523e8f720/file_downloaded) của Richa Goenka, CC BY 4.0. [Nghiên cứu](https://pmc.ncbi.nlm.nih.gov/articles/PMC13583946/) và từ điển là nguồn định nghĩa của 47 biến URL và 23 biến HTML. Dự án tự triển khai, dùng danh sách nội bộ và ghi sai khác từng mục. SHA của từ điển trong kế hoạch. Không tải bảng mẫu, truy cập nhãn hoặc dùng mô hình phụ của CompPhish.

| Đối chiếu với B3 | Số mục | Cách xử lý |
|---|---:|---|
| Cùng công thức với cùng đầu vào | 7 | F11, F21, F28, F32, F35, F38, F48. Giữ cột gốc. |
| Suy ra từ cột hiện có | 1 | F36 lấy số chữ số của hostname chia độ dài. |
| Gần nghĩa hoặc cần quy ước nội bộ | 41 | Ví dụ F4 chỉ là biến thay thế, F50 gộp nhiều loại đích, F70 so hostname. |
| Chưa có cột trực tiếp trong B3 | 18 | Gồm F5, F41, F57, F65. Chưa chứng minh giá trị dự báo. |
| Loại khỏi đo | 3 | F7/F8 cần trung bình tính theo nhãn phishing. F9 đòi hỏi mô hình phụ. |

- [70 định nghĩa và các lượt liên quan](kaggle-087/mapping.csv) · [62 cột B3 theo chiều ngược](kaggle-087/b3.csv) · [Bảng tổng hợp 70 dòng](kaggle-087/summary.csv). Chỉ số B bắt đầu từ 0. 17 cột B3 không có ánh xạ trực tiếp trong bảng, gồm độ dài path, OTP/PIN, iframe và chất lượng DOM. Nhiều tín hiệu đặc thù hai bên, không thể thay bằng cách cộng số cột.
- [87 cặp nhật ký 001–086 gồm 075B](kaggle-087/history.csv) · [115 mục theo họ biến và phiên bản](kaggle-087/tried.csv). Có cả biến dùng lại, biến chỉ kiểm toán và kênh n-gram, không coi là 115 cột độc lập. Hệ số, tham số, trọng số, biến dùng phân tầng và ngưỡng được ghi theo lượt. 060 đã fit 14/21 cột 059 trên 25 fold, hai cột trên 15 và 12 fold, năm cột không vào fit 060. Các cờ của 086 chỉ dùng kiểm toán. Ưu tiên [bản kiểm toán 082](kaggle-082.md) khi sử dụng bằng chứng lịch sử.

## Kiểm trực tiếp trên train

[Xử lý tĩnh](../phisingml/datasets/features_087.py) · [Ghép đúng bản chụp](../phisingml/datasets/prepare_087.py) · [Dấu vết nguồn](kaggle-087/fields087.json). Đọc đúng sáu shard train PhreshPhish tại revision khóa. Đóng gói cục bộ qua khóa hàng, ID ảnh chụp, hash URL và nội dung, kiểm bảy cột chuẩn. Chỉ tải lên Kaggle bảng số và manifest riêng tư. Đã xóa 6 tệp tải tạm và ma trận tạm sau kiểm SHA. Không gửi HTML, URL hoặc nhãn lên bộ 087.

- [Kaggle 155424364 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-audit-087/versions/1) COMPLETE · [log](kaggle-087/kaggle-log.json) · [cấu hình](kaggle-087/config087.json). Đã ghép trong bộ nhớ 10.889 hàng, 8.321 nhóm, 62 + 67 cột. Trong 102 hàng thiếu HTML giữ trống 23 biến HTML mới. Chỉ 10.787 hàng, 8.232 nhóm đủ HTML dùng để so trùng.
- [Kaggle 155430227 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-pairs-087/versions/1) COMPLETE · [log](kaggle-087/paired-log.json) · [cấu hình](kaggle-087/paired-config.json). Kiểm 67 × 118 cặp gồm 62 cột B3 và 56 biến của 055, 059, 062, 068, 073, thêm một cặp F69/F70. Bảng độ phủ và trùng khớp SHA giữa hai job. Không gắn gói 086 chứa nhãn hoặc target. Không so trực tiếp các kênh n-gram khác không gian đầu vào.
- Cả hai chạy CPU riêng tư tắt Internet. Phần tính trong script lần lượt 2,65 và 7,81 giây, tách khỏi tải, trích biến, đóng gói và xếp hàng. [Bằng chứng mã và kết quả](kaggle-087/sha256.json) · [Dataset 14883576 v1](https://www.kaggle.com/datasets/thomastedison/phisinglenai-fields-087). Từ gốc repo chạy `uv run --locked --group ml python -m phisingml.training.report_087 --check`.

### Kết quả ghép cặp

[7.907 cặp](kaggle-087/pairs.csv) · [Trùng giá trị](kaggle-087/equality.csv) · [804 phân bố](kaggle-087/coverage.csv). Hai bên dương khi giá trị từng biến lớn hơn 0, không phải nhãn phishing.

| Cặp | Cả hai dương | Chỉ F | Chỉ cột so | Nhóm chỉ F | Nhóm lớn nhất trong số chỉ F |
|---|---:|---:|---:|---:|---:|
| F70 và B35 khác miền | 748 | 142 | 20 | 125 | 14/142 |
| F70 và 059 sensitive_action_external | 38 | 852 | 0 | 765 | 17/852 |
| F69 và F70 | 319 | 1.853 | 571 | 1.610 | 51/1.853 |
| F69 và 073 sensitive | 507 | 1.665 | 1.410 | 1.460 | 32/1.665 |
| F50 và 059 usable_links | 9.210 | 1.486 | 0 | 699 | 299/1.486 |
| F68 và 068 heading | 561 | 8.035 | 102 | 6.052 | 509/8.035 |

F70 xét hostname sau phân giải base href. B35 dùng miền đăng ký và quy tắc phân giải khác. 059 giới hạn vào trường nhạy cảm. Chưa tách được bao nhiêu khác biệt chỉ do miền con. F69 trên nút hoặc liên kết ở cấp trang không chứng minh form nhận dữ liệu. F50 có thể chỉ bắt tài nguyên tĩnh. F68 có thể phản ánh thiếu tên miền trong tiêu đề. Không quy kết trang độc từ một cờ.

12 cột có biến thiên trùng giá trị với B3, gồm 7 cùng công thức và 5 gần nghĩa F1, F10, F12, F23, F34. Thêm 5 cột luôn bằng 0 là F3, F4, F13, F30, F47. Còn 50 cột khác giá trị so với từng cột B3 trên pilot, gồm biến suy ra F36. Không có cột thay đổi nào trùng toàn bộ một trong 56 biến bổ sung. Kết quả trùng khớp chỉ đúng trên các hàng so sánh.

### Kiểm nguy cơ học theo nguồn

Ngưỡng mô tả sau đo dùng để đánh dấu rà soát, không dùng xếp hạng mô hình. Có 15 cột dưới 20 nhóm khác 0 kể cả 5 cột hằng, 5 cột có ít nhất một nửa lượt khác 0 thuộc cùng một nhóm. F41 chỉ 3 trang trong 3 nhóm. F57 ở đích HTML có 259 trang trong 253 nhóm. Tỷ lệ khác 0 chênh ít nhất 10 điểm phần trăm giữa hai đợt ở F40 (55,27 → 65,68%), F59 (74,06 → 85,39%) và F61 (46,59 → 59,72%). Đây là cảnh báo theo đợt lấy mẫu trong cùng nguồn, chưa đo được thiên lệch giữa nhiều nguồn.

[Phish360](https://web.cs.hacettepe.edu.tr/~selman/phish360-dataset/) công bố 10.748 trang hai lớp giai đoạn 2020–2023, có cả đăng nhập hợp lệ, URL, HTML và ảnh. [Kho của nhóm tác giả](https://github.com/almakhamreh/Multimodal-Phishing-Benchmarks) nêu tệp Parquet. Chưa xác minh quyền đối với tệp gốc và tải lên Kaggle, thời gian từng bản chụp, giao nhóm và tỷ lệ tiếng Việt. [Zenodo 4922598](https://zenodo.org/records/4922598) chưa xác minh được ánh xạ cùng bản chụp. Giữ riêng cả hai, đối chiếu thêm [nguồn đã rà](independent-sources-075.md). Dữ liệu hiện có đủ trích các biến tĩnh. Chưa thêm hàng ngoài. Chỉ ghép ngang cùng bản chụp, thêm nguồn mới theo hàng bằng cùng bộ trích sau kiểm quyền, nhãn, trùng lặp và vai trò.

## Bàn giao

087 không fit, không có epoch hoặc chỉ số dự báo mới. [ROOT 083](kaggle-083.md) giữ B1 82,75% / 1,48%, B3 79,87% / 1,49%, W50 có dự phòng 86,27% / 1,40% theo Recall / FPR ngoài fold. 5/25 fold W50 có FPR ≥ 2%. Chưa có số mới cho Việt Nam. Giữ 022, B3, chuẩn 020, 75 ngưỡng ROOT và test đóng. G2 mở. Lượt 088 cần so từng quan hệ trên trang đăng nhập hợp lệ và phishing, không đưa đồng loạt cả 67 cột vào mô hình.
