# Lượt 038 · Có thể ghép ba nguồn đã chốt đến đâu?

**Có thể thiết kế đối chứng B1 trên hostname giữa PhreshPhish và PhishVN v4. Chưa ghép hàng vào B1 đã khóa.** PhishVN thiếu giao thức và gần như chỉ có hostname trong gói train hiện có. Content Study chỉ kiểm được metadata và mã tác giả. Chưa có thêm hàng đủ 62 biến cho B3.

[Bảng 62 biến và 3 kênh ký tự](kaggle-038/compatibility.csv) · [54 biến theo mã tác giả](kaggle-038/content_crosswalk.csv) · [Giá trị hữu hạn, khác 0 và số giá trị phân biệt](kaggle-038/profiles.csv) · [Kaggle 153885229 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-compatibility-038)

## Phạm vi đã kiểm

| Gói | Train được kiểm | Phishing / hợp pháp | Nhóm | Đầu vào thực tế |
|---|---:|---:|---:|---|
| PhreshPhish 011 + 020 | 89.827 | 22.707 / 67.120 | 72.208 | Đủ 28 biến, n-gram 022 và 026 |
| PhreshPhish pilot 005 | 10.889 | 4.297 / 6.592 | 9.169 | 10.787 hàng đủ 62 biến, 102 chỉ đủ URL |
| PhishVN v4 gói 005 | 7.452 | 1.228 / 6.224 | 4.918 | Đủ 27 biến trung hòa giao thức và n-gram 006 |
| Content Study | 0 hàng đọc | Công bố 207 / 1.712 | Chưa xác minh | Metadata hai phiên bản, không có HTML gốc trong mô tả |

[Phân hoạch](kaggle-038/splits.csv). Không cộng pilot với 011. Gói PhishVN đã lọc gold/silver, bỏ mẫu LLM, xung đột và miền đã biết ở bước tạo pilot. Tổng 13.876 hàng gồm train 7.452, calibration 2.485, operating 2.485, challenge 1.454. Không chuyển ba phần sau sang train. Đã kiểm khóa nhóm trong từng gói. Không đọc test, không dùng nhãn confirmation. Gói 011 chỉ có mã −1 tại confirmation. Chỉ dùng 89.827 hàng train để so 011.

[Số lịch sử 017](kaggle-017.md) trên train và val v4 trước lọc cho thấy 2.100/2.100 dương gold/silver thiếu giao thức. Bronze 29.510 hàng chỉ có nhãn dương, gồm 23.829 train và 5.681 val. Bronze không có trong gói 005, không được kiểm lại hay đưa vào train 038. Không giả định toàn bộ số này có thể dùng, đặc biệt không nhập val hoặc trộn nhãn scam với phishing.

## Khác biệt lớn nhất là path

[Số đếm trên train](kaggle-038/train_slices.csv). PhishVN 005 lưu path rỗng trước 020. PhreshPhish đã quy path rỗng thành dấu /, gồm 2.988 hàng được sửa ở lượt chạy này. So phần ngoài gốc theo độ dài >1 để tránh nhầm khác biệt quy ước.

| Lớp | PhishVN ngoài gốc | PhreshPhish ngoài gốc | PhishVN có query | PhreshPhish có query |
|---|---:|---:|---:|---:|
| Hợp pháp | 2/6.224 | 55.724/67.120 | 0 | 4 |
| Phishing | 3/1.228 | 7.210/22.707 | 0 | 1.895 |

7.443/7.452 hàng PhishVN rỗng path, 4 hàng có dấu / và 5 ngoài gốc. Bổ sung thẳng có thể khiến mô hình nhận diện nguồn qua path, không bù thiếu âm có query. Không đồng nhất giao thức trung hòa với HTTP thực. Trong PhreshPhish 026, 89.827 hàng có n-gram host, 62.934 có n-gram path. Không suy từ ma trận n-gram 006 gộp ra kênh hostname riêng.

## Đọc bảng tương thích

- 22/28 biến URL có cùng công thức trong hai gói. Trong đó 10 biến hằng 0 ở train PhishVN. 12 biến còn biến thiên gồm hostname_length, etld1_length, subdomain_count, dot_count, hyphen_count_domain, at_symbol_present, digit_count_domain, shannon_entropy_domain, is_punycode_xn, is_suspicious_tld, sensitive_kw_count_url và min_brand_levenshtein. Chúng chưa phải bộ feature được chọn. Đặc biệt 3 biến dot_count, at_symbol_present và sensitive_kw_count_url xét URL rộng hơn hostname.
- 5 cột cần chuẩn hóa lại hoặc loại trong nghiên cứu chung gồm url_length, digit_ratio_url, shannon_entropy_url, path_length và path_depth. Cờ is_https không có ở PhishVN. Không chèn cột 0 để suy luận bằng B1 khóa. [Mã 005](../phisingml/training/vietnam_development.py) dùng tiền tố cố định chỉ để phân tích chuỗi.
- 24 biến HTML và 10 biến liên kết của B3 có trong pilot đủ độ phủ. Riêng brand_mentioned_in_subdomain_only có thể tái tính từ host theo mã dự án nhưng thiếu các biến còn lại. Không điền 0 cho HTML bị thiếu.
- [Bảng 54 cột](kaggle-038/content_crosswalk.csv) đối chiếu tên trong mã công khai. verified_on_rows=0 ở mọi dòng, tên gần nghĩa không đảm bảo cùng công thức. [Mã tác giả](https://github.com/vuthainguyen1602/phishvn/blob/610f8d8857f46b4978bcb9237902f3e3fc5b4092/scripts/train_content_fusion.py#L44-L86) đưa trường domain vào [bộ trích xuất](https://github.com/vuthainguyen1602/phishvn/blob/610f8d8857f46b4978bcb9237902f3e3fc5b4092/scripts/compphish_features.py), bỏ is_https. path_len bỏ dấu / ở hai đầu, khác chuẩn 020. [33 biến JS mặc định](https://github.com/vuthainguyen1602/phishvn/blob/610f8d8857f46b4978bcb9237902f3e3fc5b4092/scripts/extract_js_features.py) không thay thế 24 biến HTML. Ví dụ cờ tồn tại iframe khác số iframe.
- [Zenodo 1.1.0](https://zenodo.org/api/records/23634300) và [1.6.0](https://zenodo.org/api/records/24149594) đều trả restricted khi rà 22/12/2026, API tệp 1.1.0 trả 403. Không nhập tệp hạn chế lên Kaggle. [Metadata](kaggle-038/content.json) là bản tóm tắt có SHA phản hồi, được kiểm tra trong job. Không cộng hai phiên bản thành hai nguồn. Văn bản có tiềm năng cho B4 khi được phép và tách capture/miền.

## Quyết định cho 039

Đề xuất thử riêng hostname trên hai nguồn. Tái tạo cùng hostname chuẩn, cùng quy tắc miền và n-gram 2–5 cho cả hai, chỉ học từ điển và scaler trong fit. Dùng 9 biến phụ thuộc host trong danh sách 12 làm ứng viên ban đầu. Kiểm tra 10 biến hằng trước khi chọn. Không thay đổi 022 hoặc B3. Phải đối chiếu lại khóa URL, hostname, miền và cụm nội dung có sẵn với toàn bộ phần cần loại trừ bằng chỉ mục không nhãn. [Kiểm 038](kaggle-038/audit.json) có 7.450 biểu diễn 006 phân biệt trên train PhishVN, không khớp biểu diễn 022 nào ở train PhreshPhish. Hai chuẩn path khác nhau có thể che trùng, nên chưa thể chứng nhận độc lập. Không dùng mã nhóm cục bộ như khóa toàn cục. Giữ riêng các phần đánh giá và nguồn 037.

## Tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) a2404f1. Kaggle CPU riêng tư offline. [V1](kaggle-038/log-v1.json) df5a46d kiểm schema, [v2](kaggle-038/log-v2.json) 41006cd bổ sung số đếm theo nhãn và giao biểu diễn. Hai bản cùng splits và profiles. [SHA](kaggle-038/sha256.json) script tải lại đều khớp, kiểm 13 tệp đầu vào. Chạy `uv run --locked --group ml python -m phisingml.training.stage_038 JOB` rồi `uvx kaggle kernels push -p JOB -t 900`. Hai bảng ánh xạ được lập từ schema và mã đã đối chiếu ngoài job. Không fit, không có metric mới. Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3 và test đóng.
