# Lô 240 · Hướng dẫn biên soạn cách ly

Mỗi người soạn chỉ đọc hướng dẫn này và bảng ý nghĩa mã được giao. Không xem code, file dữ liệu cũ, nguồn, KB, bộ chấm hoặc dự đoán. Viết tiếng Việt tự nhiên, tên và hoàn cảnh giả, không số thật, không URL, không PII. Không sinh câu bằng chương trình nhận diện. Mỗi dòng phải là ca riêng có nội dung đặc trưng, không chỉ thay tên vật.

Mỗi nhóm đúng 20 dòng. Theo thứ tự bốn language, bốn actor, bốn doubt, bốn edit, bốn scope. Mỗi dòng phân loại một lối nói N Bắc, C Trung, S Nam, P phổ thông, T gõ tắt hoặc thiếu dấu. Cố gắng cân bằng bốn dòng mỗi lối nói trong mỗi nhóm, có tiếng địa phương và thiếu dấu tự nhiên. Không chép nguyên cả câu giữa các cặp. Đặt chi tiết riêng ngay cả ở câu kết để tránh trùng lô cũ.

Dùng `|` ngăn cột, dấu `=` ngăn câu và nhãn. Không xuống dòng giữa câu, không tiêu đề, không dấu | hoặc = trong câu. Mỗi dòng có 7 đến 10 cột.

```text
NHÓM|trục|lối|mở đầu=MÃ|câu chung tùy chọn=MÃ|nhánh A=MÃ|nhánh B=MÃ|câu nhờ nhắc lại
```

- Có 1–4 lượt chung (kể cả mở đầu), rồi đúng hai lựa chọn A và B thay thế nhau ở cùng vị trí, cuối là một câu nhờ tóm tắt hoặc hướng dẫn cụ thể cho việc vừa nói. Câu cuối không nhãn, tự nhắc lại dữ kiện còn hiệu lực của nhánh. Hai đích cuối bắt buộc khác nhau. Ít nhất 10 trong 20 dòng mỗi nhóm có từ hai lượt chung trở lên. Đa dạng độ dài và cách nói, mỗi nhánh 3–6 lượt.
- Nhãn là toàn bộ mã có hiệu lực sau lượt đó. Mã cùng thuộc tính chỉ chọn một, khác thuộc tính kết hợp bằng dấu +, thứ tự tùy ý. Có thể dùng tên viết tắt cục bộ a, b cho hai trạng thái thuộc tính đầu, c, d cho hai trạng thái thuộc tính sau như phân công. Mở đầu nói rõ chủ đề và tình trạng. Lời dẫn hoặc chuyện người khác ghi OTHER, giữ sự kiện đang xét nhưng không phát lại mã. Khi phản ánh thông tin người nhận về chính khoản đang xét thì đó là cập nhật thật.
- doubt dùng một nhánh có lời khẳng định, nhánh kia chưa chắc, phủ định việc đã nói hoặc mới dự định, gán CLARIFY không mã, khi nhắc lại vẫn CLARIFY. edit có sửa lời rõ ràng hoặc rút đúng một ý vừa bổ sung. Rút dùng `-a` với a là mã còn lại, không rút hết. Sửa và cập nhật phải giữ thuộc tính tương thích. Không đảo trạng thái ngầm.
- language phân biệt hai ý gần nhau nhưng khác trạng thái. actor là lời dẫn hoặc chuyện người khác đối chiếu việc của bản thân. scope dùng hai đối tượng A/B được nói rõ rồi nhắc lại một đối tượng tại lượt phân nhánh, hoặc trước và sau có mốc thay đổi rõ. Không nhờ nhận diện tên người, số tài khoản hoặc ID thật. Mỗi lượt chỉ xử lý một đối tượng, không trộn nhiều chủ đề.
- Tự rà lần thứ hai chiều khẳng định, nghĩa phủ định, mã bị rút và dữ kiện cần giữ. Không thay đề vì đoán ứng viên sẽ sai. Không ghi ví dụ ở đây vào tập đánh giá. Không xem kết quả để sửa nhãn.
