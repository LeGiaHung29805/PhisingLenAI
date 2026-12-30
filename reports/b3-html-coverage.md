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

## Thử lại qua Mira và API

Giữ nguyên URL mẫu đầu tiên cho cả năm lượt. Các con số đã làm tròn.

| Đầu vào bổ sung | Tuyến sau sửa | Điểm | Lý do |
|---|---|---:|---|
| Không có | B1 | 0,0952 | URL_ONLY |
| Đoạn văn 31 byte | B1 | 0,0952 | HTML_INSUFFICIENT |
| Đoạn văn 34 byte | B1 | 0,0952 | HTML_INSUFFICIENT |
| Form mật khẩu 36 byte từ mẫu thứ hai | B3 | 0,7452 | HTML_OK |
| Trang 129 byte có tiêu đề, main, liên kết và footer | B3 | 0,9844 | HTML_OK |

Trên mẫu thứ năm, cùng loại đoạn văn ngắn vẫn cho B1 ở mức 0,9811. Bản sửa chuyển tuyến theo độ phủ đầu vào trước suy luận, không kẹp điểm, không sửa trọng số hoặc ngưỡng, không ghi lại P1 cũ.

## Cách kiểm tra và giới hạn

- [Kiểm thử replay](../tests/integration/test_model_replay.py) dùng PostgreSQL thử nghiệm riêng qua `CONTEXT_TEST_DSN` và bộ run016 cục bộ qua `M5_REPLAY_ROOT`. Chạy `uv run --locked --group ml pytest tests/integration/test_model_replay.py`. So khớp điểm mô hình trước khi kiểm tra 12 lượt chỉ URL và 12 lượt có HTML. Trong 12 lượt có HTML, 3 dùng B1 và 9 dùng B3.
- Để đối chiếu đóng góp ở mẫu đầu, dùng vector F07 float32 theo thứ tự [schema](../src/phisinglenai/features/schema.py) với CatBoost `get_feature_importance` loại `ShapValues`. Phần tử cuối là mốc. Tổng cả mốc qua sigmoid phải khớp điểm trước hiệu chuẩn.
- [Quy tắc chọn tuyến](../src/phisinglenai/snapshots/README.md) giới hạn ở DOM nhỏ, thụ động. Mốc 10 phần tử lấy từ F07, chưa tối ưu theo nhãn. Điểm B1 bỏ qua nội dung đoạn văn. Mẫu 129 byte cho thấy B3 vẫn có thể chấm cao khi trang ngắn có liên kết.
- Các mẫu tổng hợp chỉ kiểm tra cơ chế. Chưa thể suy ra thay đổi FPR hay recall. Cần đánh giá riêng theo độ dài, cấu trúc và độ đầy đủ trên tập xác nhận có nhãn trước khi điều chỉnh mô hình. Chưa mở tập kiểm thử cuối.
