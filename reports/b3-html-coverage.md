# B3 run016 và đoạn HTML chỉ có chữ

## Chẩn đoán

Mẫu tổng hợp đầu tiên trong bộ tham chiếu run016 có một đoạn văn tiếng Việt, 31 byte UTF-8. Lexbor tạo thêm html, head và body, tổng cộng 4 phần tử. F07 cho độ đầy đủ 0,4. Cả 62 đặc trưng khớp dữ liệu tham chiếu. Thay nội dung đoạn văn bằng một câu trung tính khác dài 34 byte vẫn cho cùng điểm. Chưa thấy dấu hiệu lỗi mã hóa hay sai lệch giữa hai bộ trích xuất trên mẫu này.

CatBoost cho 0,782607 trước hiệu chuẩn. Platt với hệ số 1,016525 và hằng số 0,474751 trên logit đưa điểm lên 0,855307, vượt mốc 0,85. Trước đây API dùng B3 khi dựng được DOM, kể cả khi chỉ nhận một đoạn văn.

| Thành phần TreeSHAP trước hiệu chuẩn | Đóng góp vào logit |
|---|---:|
| Mốc của mô hình | −0,7806 |
| Nhóm A | +0,2538 |
| Nhóm B (HTML) | +1,6721 |
| Nhóm C | +0,1357 |

Trong nhóm B, kích thước HTML đóng góp +1,5296 và tỷ lệ liên kết ngoài +0,8145. Tỷ lệ này được mã hóa bằng 0 vì không có liên kết nào. Độ đầy đủ DOM đóng góp −1,6016. Đây là các đóng góp cục bộ trong dự đoán của mô hình, không phải phần trăm rủi ro hay bằng chứng về hành vi của một website.

## Lần đầu kiểm tra qua Mira và API với static-v2

Giữ nguyên URL mẫu đầu tiên cho cả năm lượt. Các con số đã làm tròn.

| Đầu vào bổ sung | Tuyến sau sửa | Điểm | Lý do |
|---|---|---:|---|
| Không có | B1 | 0,0952 | URL_ONLY |
| Đoạn văn 31 byte | B1 | 0,0952 | HTML_INSUFFICIENT |
| Đoạn văn 34 byte | B1 | 0,0952 | HTML_INSUFFICIENT |
| Form mật khẩu 36 byte từ mẫu thứ hai | B3 | 0,7452 | HTML_OK |
| Trang 129 byte có tiêu đề, main, liên kết và footer | B3 | 0,9844 | HTML_OK |

Trên mẫu thứ năm, cùng loại đoạn văn ngắn vẫn cho B1 ở mức 0,9811. Bản sửa chuyển tuyến theo độ phủ đầu vào trước suy luận, không kẹp điểm, không sửa trọng số hoặc ngưỡng, không ghi lại P1 cũ.

## Vì sao mẫu 129 byte đạt 0,9844

Tại cùng URL, B3 dự đoán 0,973614 trước Platt và 0,984366 sau Platt. Mẫu có 8 phần tử DOM. Đóng góp TreeSHAP trước hiệu chuẩn gồm mốc −0,7806, nhóm A +0,5471, nhóm B +3,7186, nhóm C +0,1232. Riêng kích thước HTML đóng góp +1,5856, tỷ lệ liên kết ngoài bằng 0 đóng góp +0,8170, số phần tử DOM +0,5062. Không suy ra quan hệ nhân quả từ riêng các trị số này.

Khi thay liên kết về gốc bằng span cùng kích thước và cùng chữ, cả 62 đặc trưng giống hệt. Khi bỏ hẳn liên kết còn 109 byte, ba đặc trưng thay đổi nhưng điểm vẫn bằng nhau. F07 không đếm riêng liên kết nội bộ. Với trường hợp này, 0 liên kết ngoài trên 1 liên kết và 0 trên 0 cùng mã hóa thành 0. Trình phân tích static-v2 lại coi bất kỳ thẻ a nào là đủ để dùng B3.

Static-v3 giữ mốc dưới 10 phần tử. Chỉ cho phép một số liên kết điều hướng đơn giản trong HTML thụ động. Bỏ qua nút chú thích. Giữ tuyến HTML khi có dấu hiệu cần xem xét như biểu mẫu, chuyển hướng, tài nguyên, đích ngoài, thuộc tính có tác dụng phụ, từ khóa nhạy cảm hoặc tên thương hiệu trong văn bản. Bộ lọc từ khóa chưa bao quát mọi ngôn ngữ và có thể khớp cả văn bản lành. Điểm từ B1 chỉ áp dụng cho URL. Không thay trọng số hoặc hiệu chuẩn.

| Kiểm tra trực tiếp trên Mira | Tuyến | Điểm |
|---|---|---:|
| Trang 129 byte có liên kết về gốc | B1, phân tích hạn chế | 0,0952 |
| Đổi đích thành neo nội trang | B1, phân tích hạn chế | 0,0952 |
| Đổi đích thành miền khác | B3 | 0,9665 |
| Form mật khẩu 36 byte | B3 | 0,7452 |
| Trang 129 byte trên URL thứ năm | B1, phân tích hạn chế | 0,9811 |

## Phase 5 · Kiểm tra lại run016 trên validation có nhãn

Nguồn [PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish/tree/eca603e0ecd4f698f8d4d226c088659e72681239/data), CC BY 4.0. Chỉ dùng 1.554 hàng validation của pilot, 1.314 nhóm, 613 dương và 941 âm. Đã kiểm SHA-256 của 6 shard train 000, 001, 014, 028, 042, 054 và đối chiếu URL, nội dung với phân hoạch đã khóa. Không tải trang web trong mẫu. Không mở test. Tập từng được dùng ở lượt 016 nên kết quả là đối chiếu trên validation cũ. Chưa có tập xác nhận độc lập mới đủ điều kiện và không có hàng ngôn ngữ vi để tính riêng cho Việt Nam.

Ngưỡng phân loại đã khóa là 0,5768211260 cho B1 và 0,8097757217 cho B3. Mốc hiển thị rất cao là 0,85. [Kết quả số đếm](b3-validation-016.json) dùng ngưỡng đầy đủ.

| Phạm vi | Số mẫu | TP | FN | FP | TN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|
| B1 riêng | 1.554 | 490 | 123 | 9 | 932 | 79,93% | 0,96% |
| B3 đủ F07 trước kiểm tra độ phủ | 1.543 | 501 | 110 | 12 | 920 | 82,00% | 1,29% |
| B3 được chọn ở v3 | 1.540 | 499 | 109 | 12 | 920 | 82,07% | 1,29% |
| B1 dự phòng ở v3 | 14 | 4 | 1 | 0 | 9 | 80,00% | 0,00% |
| Toàn tuyến ngoại tuyến v2 và v3 | 1.554 | 503 | 110 | 12 | 929 | 82,06% | 1,28% |
| Qua bước kiểm định URL của API | 1.552 | 501 | 110 | 12 | 929 | 82,00% | 1,28% |

Đã so trực tiếp lý do chọn tuyến với static-v2 tại 56de2f5. Cả 1.554 mẫu gốc giữ nguyên tuyến. 14 mẫu dự phòng gồm 11 trang quá lớn, 2 đoạn thiếu cấu trúc và 1 HTML không hợp lệ. Bộ kiểm tra URL ở API từ chối 2 URL dương trước suy luận. 1.552 hàng còn lại khớp từng đặc trưng float32 sau chuẩn hóa. Nếu tính 2 ca không chấm là bỏ sót, phát hiện 501/613, tương ứng 81,73%. Đây là phát lại ngoại tuyến theo mã kiểm tra đầu vào, không phải 1.554 yêu cầu HTTP.

Trong 4 HTML đủ F07 dài tối đa 512 byte, hệ thống phát hiện cả 3 trang phishing và báo nhầm trang lành duy nhất có script chuyển hướng. Trong 12 cảnh báo nhầm, 8 trang có form hoặc trường mật khẩu/OTP, 4 trang có dấu chuyển hướng, 9 trang có ít nhất một trong hai nhóm tín hiệu. Chỉ 2 trang dưới 4 KiB. Không có bằng chứng giảm FPR chung. Cần kiểm tra bằng dữ liệu ngoài mẫu có cả trang lành cực ngắn và trang phishing cùng kiểu cấu trúc trước khi mở rộng quy tắc.

## Phép thử thay nội dung có kiểm soát

Giữ URL và thay HTML bằng cùng mẫu 129 byte trên 1.554 hàng. Khi ép B3, 1.333 lượt vượt ngưỡng phân loại, trong đó 1.220 lượt đạt mức rất cao. Khi chỉ dùng B1 có 499 lượt vượt ngưỡng. So từng cặp, ép B3 thêm 835 cảnh báo và bỏ 1 cảnh báo của B1. V3 dùng B1 cho đoạn mẫu này. Nhãn thật gắn với HTML gốc nên các chênh lệch giả lập này không phải số ca báo nhầm hay bỏ sót thực tế.

## Tái lập

Dùng [mã đánh giá](../scripts/audit_b3_coverage.py) với ba đường dẫn cục bộ trỏ đến thư mục pilot, thư mục chứa sáu shard train đã xác minh và gói mô hình nghiên cứu run016. Lệnh dưới đây chạy từ gốc repo và chỉ in số liệu tổng hợp.

```powershell
uv run --locked --group ml python -m scripts.audit_b3_coverage --pilot $pilot --raw $raw --models $models
```

[Kiểm thử replay](../tests/integration/test_model_replay.py) so khớp đầu ra mô hình thô, điểm hiệu chuẩn và kết quả qua API. Trong 12 mẫu HTML tổng hợp, 6 dùng B1 và 6 dùng B3. [Quy tắc chọn tuyến](../src/phisinglenai/snapshots/README.md) và [kiểm thử biên](../tests/unit/test_snapshots.py) ghi rõ trường hợp vẫn chấm HTML.
