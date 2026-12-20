# P01 · Dữ liệu PhreshPhish cho lượt thử đầu

20/12/2026 · [Quy trình tải và tái lập](../phisingml/datasets/README.md) · [Kế hoạch](../phisingml/KE_HOACH_TRAIN.md)

Sử dụng PhreshPhish v1.0.1, revision `eca603e0ecd4f698f8d4d226c088659e72681239`, CC BY 4.0. Máy i5-11400H, 6 nhân, RAM khả dụng ban đầu khoảng 9 GiB, ổ E còn khoảng 17 GB. Chọn 6/56 tệp train trước khi xem điểm. Đã xác minh SHA-256 của 27 tệp nén, tổng cộng 11.699.417.394 byte, gồm 21 tệp test gốc chỉ để kiểm trùng và tách nhóm.

## Từ 44.764 mẫu đến 15.551 mẫu

Có 24.750 mẫu benign và 20.014 mẫu phish trước lọc. Đã loại 27.993 mẫu thuộc thành phần liên thông có mặt trong AUTHOR_TEST, sau đó 361 mẫu URL lỗi và 859 bản trùng. Trong đó 27.055 mẫu có miền trùng trực tiếp với test gốc. Các nguyên nhân được đếm theo thứ tự ưu tiên, mỗi mẫu một lần. Tỷ lệ loại lớn có thể làm lệch phân bố, nhất là dịch vụ lưu trữ dùng chung miền. Không nới điều kiện chống trùng để lấy thêm mẫu.

| Tập | Mẫu | Phish | Miền | Nhóm | Nhóm lớn nhất | Đủ 62 biến |
|---|---:|---:|---:|---:|---:|---:|
| Train | 10.889 | 4.297 | 9.575 | 9.169 | 214 | 10.787 |
| Calibration | 1.554 | 613 | 1.361 | 1.314 | 29 | 1.548 |
| Validation | 1.554 | 613 | 1.384 | 1.314 | 26 | 1.543 |
| Test nội bộ, khóa | 1.554 | 613 | 1.385 | 1.314 | 26 | 1.536 |

Kiểm tra trước fit không phát hiện giao miền, nhóm, ID, URL, hash nội dung hoặc cụm đã tính giữa các tập và giữa 5 fold train. Không có cột chiến dịch. Hash chuẩn hóa văn bản chỉ phát hiện một phần trang gần trùng. Tập validation không có mẫu gắn mã ngôn ngữ vi. Chưa có bộ âm khó độc lập.

Seed 42, PSL đóng gói với tldextract 5.4.0. Manifest, hash tệp và phân bố ngôn ngữ ở `data/splits/434367634ddb/pilot/manifest.json`. SHA-256 của splits.csv là `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Giữ riêng dữ liệu trên máy. Đây là nghiên cứu cục bộ trước khi tích hợp registry PostgreSQL.
