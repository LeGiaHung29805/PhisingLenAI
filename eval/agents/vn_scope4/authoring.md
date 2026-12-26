# Lô 240 · Hướng dẫn biên soạn cách ly

Ngoài chỉ dẫn dự án, mỗi người soạn chỉ đọc hướng dẫn này và bảng ý nghĩa mã được giao. Không xem code, file dữ liệu cũ, nguồn, KB, bộ chấm hoặc dự đoán. Viết tiếng Việt tự nhiên, tên và hoàn cảnh giả, không số thật, không URL, không PII. Không sinh câu bằng chương trình nhận diện. Mỗi dòng phải là ca riêng có nội dung đặc trưng, không chỉ thay tên vật.

Mỗi người dùng tệp phân công của mình. Mỗi dòng ở đó gồm ba cột đầu và chữ gợi ý miền nội dung tự chọn (nếu có). Giữ nguyên 80 dòng theo thứ tự, không cần đánh số. Trong mỗi nhóm có cả ba tác giả. Locale N Bắc, C Trung, S Nam, P phổ thông, T gõ tắt hoặc không dấu. Tránh chỉ lặp một dạng mở và chốt. Dùng ngôn ngữ đời thường. Trộn câu ngắn lẫn dài. Câu cuối có thể hỏi cần làm gì tiếp hoặc yêu cầu nhắc lại đúng việc. Không đưa ví dụ, hướng dẫn hay mã đáp án vào văn bản của người dùng.

Dùng `|` ngăn cột, dấu `=` ngăn câu và nhãn. Không xuống dòng giữa câu, không tiêu đề, không dấu | hoặc = trong câu. Mỗi dòng có 7 đến 10 cột.

```text
NHÓM|trục|lối|mở đầu=MÃ|câu chung tùy chọn=MÃ|nhánh A=MÃ|nhánh B=MÃ|câu nhờ nhắc lại
```

- Có 1–4 lượt chung (kể cả mở đầu), rồi đúng hai lựa chọn A và B thay thế nhau ở cùng vị trí, cuối là một câu nhờ tóm tắt hoặc hướng dẫn cụ thể cho việc vừa nói. Câu cuối không nhãn, tự nhắc lại dữ kiện còn hiệu lực của nhánh. Hai đích cuối bắt buộc khác nhau. Ít nhất 4 dòng trong từng nhóm được giao có từ hai lượt chung trở lên. Đa dạng độ dài và cách nói, mỗi nhánh 3–6 lượt.
- Nhãn là toàn bộ mã có hiệu lực sau lượt đó. Mã cùng thuộc tính chỉ chọn một, khác thuộc tính kết hợp bằng dấu +, thứ tự tùy ý. Có thể dùng tên viết tắt cục bộ a, b cho hai trạng thái thuộc tính đầu, c, d cho hai trạng thái thuộc tính sau như phân công. Mở đầu nói rõ chủ đề và tình trạng. Lời dẫn hoặc chuyện người khác ghi OTHER, giữ sự kiện đang xét nhưng không phát lại mã. Khi phản ánh thông tin người nhận về chính khoản đang xét thì đó là cập nhật thật.
- doubt dùng một nhánh có lời khẳng định, nhánh kia chưa chắc, phủ định việc đã nói hoặc mới dự định, gán CLARIFY không mã, khi nhắc lại vẫn CLARIFY. edit có sửa lời rõ ràng hoặc rút đúng một ý vừa bổ sung. Rút dùng `-a` với a là mã còn lại, không rút hết. Sửa và cập nhật phải giữ thuộc tính tương thích. Không đảo trạng thái ngầm.
- language phân biệt hai ý gần nhau nhưng khác trạng thái. actor là lời dẫn hoặc chuyện người khác đối chiếu việc của bản thân. scope dùng hai đối tượng A/B được nói rõ rồi nhắc lại một đối tượng tại lượt phân nhánh, hoặc trước và sau có mốc thay đổi rõ. Không nhờ nhận diện tên người, số tài khoản hoặc ID thật. Mỗi lượt chỉ xử lý một đối tượng, không trộn nhiều chủ đề.
- Tự rà lần thứ hai chiều khẳng định, nghĩa phủ định, mã bị rút và dữ kiện cần giữ. Không thay đề vì đoán ứng viên sẽ sai. Không ghi ví dụ ở đây vào tập đánh giá. Không xem kết quả để sửa nhãn.


## Bảng nghĩa rút gọn

Thứ tự a / b / c / d ứng với hai cặp thuộc tính. Mỗi câu phải nói rõ đủ dữ kiện mới trong lời người dùng. Không tự suy “chưa làm” từ việc chỉ bị yêu cầu. Khi nêu hai việc cần phân biệt dứt khoát. Chỉ diễn tả nội dung có thể xác nhận được từ lời kể.

| Chủ đề | a | b | c | d |
|---|---|---|---|---|
| BANK | Lệnh chờ | Tài khoản trừ tiền | Bên nhận báo chưa thấy | Bên nhận đã thấy |
| SHOP | Nhận hoàn một phần | Đã hoàn đủ | Kênh riêng ngoài sàn | Trong đơn trên sàn |
| EDU | Hồ sơ nộp hộ | Tự đứng tên hồ sơ học | Đã gửi ảnh giấy tờ | Ảnh còn cục bộ |
| RECOVERY | Chưa đưa phí lấy lại tiền bị lừa | Đã gửi phí cho dịch vụ đó | Chưa cho điều khiển máy | Đã cho điều khiển máy |
| DELIVERY | Nhiều kiện | Chỉ một kiện | Mã không khớp đơn | Mã trùng |
| SOCIAL | Chỉ quét QR | Đã duyệt đăng nhập | Người quen phủ nhận lời nhờ | Người quen xác nhận nhờ |
| TRAVEL | Cơ sở có đặt chỗ | Không tìm thấy đặt chỗ | Nơi nhận cọc đổi | Giữ nguyên nơi nhận |
| LOAN | Chỉ có tin duyệt | Tiền thực đã giải ngân | Mình đứng tên vay | Người nhà đứng tên |
| PUBLIC | Hỏi quyền chưa cấp | Đã cấp quyền | Chỉ tải tệp chưa cài | Đã cài ứng dụng |
| JOB | Chưa ứng tiền nhận việc | Đã ứng một phần | Đổi nơi nhận tiền ứng | Giữ nơi nhận cũ |
| INVEST | Khoản rút mới hiển thị chưa thực về | Đã thực nhận tiền rút | Yêu cầu gửi phí riêng | Khấu trừ phí trong khoản rút |
| REWARD | Có dự thi | Không tham gia | Bị yêu cầu mua thêm | Bị yêu cầu nộp phí |

PUBLIC không ghép b+c. Khi rút phải có hai ý trước đó và nói rõ bỏ ý nào. Trong ngữ cảnh đổi đối tượng dùng hai đồ vật hoặc sự kiện phân biệt, rõ vật nào đang được nhắc tới. Phân bố cả lời kể xen và chuyển theo thời gian. Không dùng dữ liệu thật. Định dạng cột nhãn chỉ dùng a,b,c,d, -a, -b, -c, -d, a+c, a+d, b+c, b+d, OTHER hoặc CLARIFY. Mỗi tác giả viết riêng, không đọc bản thảo khác.
