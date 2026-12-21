# 039 · Hostname chung cho B1

[Kaggle 153887781 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-hostname-039/versions/1) hoàn tất trên CPU riêng tư, tắt Internet. [Log](kaggle-039/log.json) · [Số hàng](kaggle-039/summary.csv) · [Chín biến](kaggle-039/features.csv) · [Giao miền và SHA đầu ra](kaggle-039/overlap.json).

## Kết quả trên train

| Nguồn | Ban đầu | Cách ly | Còn lại | Phishing | Hợp pháp | Nhóm còn lại | Biểu diễn phân biệt |
|---|---:|---:|---:|---:|---:|---:|---:|
| PhreshPhish | 89.827 | 101 | 89.726 | 22.674 | 67.052 | 72.167 | 78.501 |
| PhishVN v4 | 7.452 | 183 | 7.269 | 1.226 | 6.043 | 4.742 | 7.266 |

- Trong 4.918 miền PhishVN có 176 miền trùng chỉ mục loại trừ 185.810 miền khác rỗng của PhreshPhish. Cách ly 183 hàng Việt Nam, gồm 2 phishing. Chỉ mục bao phủ cả miền cần bảo vệ. Có 114 hàng liên kết với thành phần chứa train 011 qua đồ thị khóa. Không suy ra 114 URL hay 176 miền trùng trực tiếp giữa hai train.
- Lượt 038 không thấy giao ở biểu diễn có path. Sau khi chỉ giữ host, 20 biểu diễn xuất hiện ở cả hai nguồn. Mỗi biểu diễn dùng toàn bộ 9 số và vector đếm đã băm. Trùng biểu diễn chưa chứng minh URL giống nhau.
- Có 21 biểu diễn mang cả hai nhãn, liên quan 59 hàng PhreshPhish. Một host có thể phục vụ nhiều trang khác nhau. Chưa kết luận sai nhãn. Cách ly toàn nhóm nếu trùng miền phía VN, có biểu diễn khác nhãn hoặc trải nhiều nhóm trên hai nguồn. Các lý do có thể chồng lấn. PhreshPhish mất 41 nhóm gồm 33 hàng phishing và 68 hợp pháp.
- Còn 96.995 hàng ở hai ma trận riêng. Giữ các bản lặp cùng nhóm và cùng nhãn. Không còn biểu diễn trải nhiều nhóm hay mâu thuẫn trong phần giữ lại. Chưa kiểm được toàn bộ nội dung hoặc snapshot xuyên nguồn. Loại nhóm theo nhãn làm thay đổi quần thể, không áp dụng bộ lọc này cho tập đánh giá.

## Đầu vào

Dùng hostname chữ thường IDNA bỏ dấu chấm cuối. Không đưa giao thức, cổng, userinfo, path, query hoặc nguồn vào mô hình. PhreshPhish dùng bản vá 020 khớp 2.988 hàng và tra đúng 89.827 hàng kênh 026. PhishVN chỉ đọc url_train.csv trong bản v4 để tạo gói mới, kiểm khớp 7.452 dấu vân tay của 27 số và n-gram 006 với 005, kiểm quan hệ nhóm một-một. Các gói phát triển hiện có chứa nhiều split, chỉ lấy train để tạo ma trận. Không dùng nhãn confirmation hay mở test.

| Chỉ số gốc | Biến | Số giá trị PhreshPhish | Số giá trị PhishVN |
|---:|---|---:|---:|
| 1 | hostname_length | 78 | 42 |
| 2 | etld1_length | 50 | 42 |
| 6 | subdomain_count | 8 | 5 |
| 9 | hyphen_count_domain | 11 | 5 |
| 14 | digit_count_domain | 33 | 10 |
| 18 | shannon_entropy_domain | 2.904 | 1.282 |
| 20 | is_punycode_xn | 2 | 2 |
| 25 | is_suspicious_tld | 2 | 2 |
| 27 | min_brand_levenshtein | 71 | 37 |

Cả chín biến đều hữu hạn và có biến thiên sau lọc. N-gram ký tự 2–5, 1.048.576 cột, đếm không dấu âm, mọi hàng đều có tín hiệu. Kaggle lưu riêng ph-host.npz và vn-host.npz dạng CSR, ph-rows.npz và vn-rows.npz gồm numeric, row (vị trí gốc 011 hoặc 005), group có tiền tố nguồn. Đã đọc lại kiểm ma trận, số và vị trí. Không đưa khóa, hàng hay nhãn vào Git.

## Tái lập và giới hạn

[Đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) tại 793320e. Dùng uv run --locked --group ml python -m phisingml.datasets.host_039 ARCHIVE INPUTS với chỉ mục cũ, kiểm [manifest](host-039.json) rồi gắn hai NPZ riêng tư. Dùng uv run --locked --group ml python -m phisingml.training.stage_039 JOB và uvx kaggle kernels push -p JOB -t 900. SHA-256 script Windows tải lại khớp 6da68a9cfba9f711f099f169192ac071c32d3a1c4669b7a505bb77e9762540ba.

Chưa fit, chưa có Recall/FPR mới. Giữ 022, B3, x3 và test đóng. Chỉ dùng làm đối chứng phát triển sau kiểm tra nguồn, không coi là xác nhận độc lập.
