# 5. Thuật toán chọn câu và xử lý hội thoại

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 5.1. Đường dữ liệu và giới hạn quyền

`URL hoặc bản chụp → Gate 1 → P1 và danh sách căn cứ đã kiểm → trạng thái xác minh → KB chỉ đọc → quyết định hỏi hoặc hướng dẫn → người dùng xác nhận → cập nhật phiên → dựng lại tư vấn`.

- Frontend phân loại câu ngắn tại thiết bị, hiện bản xem trước và chỉ gửi mã được phép. Không gửi nguyên câu tới `GET /mira/chat`, không cho model hay trình duyệt tự chọn thẻ xuất bản. Hệ thống hiện có bộ đọc cục bộ trong bản lắp, cần kiểm đúng nơi xử lý và biên mạng trước khi hứa với người dùng.
- Máy chủ nhận chủ đăng nhập, assessment, phiên, sự việc, lần giao dịch, revision, bản KB đã ghim, epoch thu hồi, câu đang chờ, nhóm từng hỏi, dữ kiện hiện hành, số lượt còn lại, quyền cá nhân và chế độ an toàn. Xác minh quyền từ DB mỗi lần thay vì tin tham số của client.
- Bộ chọn chỉ đọc danh mục bằng giao diện giới hạn `questions_for(scope)`, `get_allowed_cards(scope, fact_codes)`, `get_public_evidence(scope, ids)`. Hợp đồng nội bộ phải tách khỏi GET công khai. Các câu và thẻ sử dụng cùng snapshot quyền, không làm I/O ra ngoài trong vòng mô phỏng lựa chọn.
- Chặn sớm khi mất quyền, phiên đóng, người dùng dừng, có đề xuất chờ, sai sự việc, bản KB lỗi hoặc cần hành động khẩn. Với hành động khẩn cấp, trả hướng dẫn giảm thiệt hại ngay. Không hỏi cho đủ ngân sách. Phiên không có quyền dùng KB vẫn nhận nội dung an toàn cục bộ.
- Không ghi lại P1, tính lại model, thay bằng chứng URL hoặc đưa P2 ra API từ các lượt bổ sung. Phân biệt “Bạn cho biết…” và “Trang có…” ngay ở mô hình dữ liệu hiển thị.

### 5.2. Thứ tự và lợi ích của một câu

1. Dựng trạng thái hiện hành theo revision ở đúng `owner + assessment + session + object + operation`. Tách vai người nói, đối tượng, lần, trạng thái trước/sau. Chỉ đưa sự kiện tự khai đã được xác nhận vào tập dùng cho tư vấn.
2. Lấy các câu thuộc bản đã ghim, đúng miền và chế độ, còn quyền và điều kiện áp dụng. Bỏ câu về trường đã biết, nhóm đã trả lời bằng kênh khác, nhóm đã chọn chưa rõ hoặc bỏ qua trong vòng hiện tại, dấu rút và lựa chọn ngoài ngữ cảnh. Không loại toàn bộ các vụ độc lập chỉ vì đã hỏi một vụ.
3. Nếu còn câu bắt buộc theo chính sách an toàn, tiếp tục luồng M7 hợp lệ. Khi không còn câu nguy cơ bắt buộc, xét câu ngữ cảnh. Một câu phụ tự động phải nằm trong ngân sách còn lại. Câu đã hiển thị vẫn hợp lệ có thể được trả lại khi tải lại, không tiêu lần thứ hai.
4. Tính hành động và thẻ chính hiện tại. Với mỗi lựa chọn có nghĩa, tạo bản sao trạng thái, áp dụng đúng mã giả định vào trường đích, chạy lại quy tắc và bộ chọn thẻ đã lọc theo quyền. Không tạo sự kiện thật, không chạm DB ghi, không tính lượt, không sinh token hoặc thay đổi các dữ kiện đã xác nhận khác.
5. Đánh dấu lựa chọn hữu ích khi nó làm thay đổi mức ưu tiên hành động bảo vệ, bước phải làm hoặc thẻ chính đã duyệt và phù hợp với `card_gates`. Thay câu chữ hoặc ID trong cùng một nghĩa hành động không được tính. Không chọn câu khi mọi lựa chọn cùng dẫn đến một kết quả hoặc không có nguồn đủ điều kiện.
6. Câu đang chờ hợp lệ được giữ trước. Khi chọn mới, ưu tiên nguy cơ đang diễn ra, tiếp theo là bước hành động có thể đổi, độ phù hợp của thẻ rồi thứ tự biên tập. Nếu hòa, sắp bằng ID ổn định. Bản thử dùng ưu tiên biên tập trên các câu đã qua cổng tác động. Sản phẩm cần ghi được lý do thắng và kiểm tra thứ tự khi bản KB thay đổi.
7. Trước khi phát câu, kiểm lại revision, epoch, hạn và quyền. Nếu thay đổi, tính lại trên trạng thái mới tối đa một lần. Nếu vẫn biến động, không phát câu cũ, trả hướng dẫn an toàn và cách tải lại. Ghi lần phát câu và số lượt trong cùng giao dịch. Chỉ trừ ngân sách khi phát một câu mới.

```text
nếu thiếu quyền              → từ chối theo hợp đồng, không kèm dữ liệu
nếu tình huống khẩn          → hướng dẫn ngay trên dữ kiện hiện hành
nếu có đề xuất chờ            → xem trước, xác nhận hoặc hủy
nếu M7 có câu bắt buộc        → phục vụ đúng giới hạn và đúng đích
nếu còn câu hợp lệ đang chờ  → trả lại lần phát đang mở
nếu hết lượt hoặc đã dừng     → hướng dẫn theo phần còn đủ căn cứ
nếu có câu đổi hành động     → phát một câu kèm lý do, trợ giúp và lựa chọn
còn lại                       → kết thúc hoặc cung cấp trợ giúp tự mở
```

**Hai kiểu mất nguồn phải xử lý khác nhau.** Mất quyền của bản hoặc của chính câu hỏi thì loại toàn bộ câu. Khi câu vẫn hợp lệ nhưng một lựa chọn mất thẻ tư vấn, giữ cách mô tả sự thật của lựa chọn ấy nếu có mẫu dự phòng an toàn đã duyệt. Không đưa thẻ mất hiệu lực vào kết quả. Chỉ hỏi khi còn ít nhất một lựa chọn khác đưa được hướng dẫn có ích. Nếu thiếu cả mẫu dự phòng cho lựa chọn nhạy cảm, loại câu và báo thiếu kiến thức. Ca B13 kiểm trường hợp một thẻ được dùng chung giữa nhiều câu.

### 5.3. Vòng đời dữ kiện và chống hỏi trùng

| Tín hiệu | Cách xử lý |
|---|---|
| Người dùng khai một việc của mình | Nhận diện cục bộ. Khi xác định rõ đối tượng và trạng thái, hiển thị “Mình hiểu là…”. Chỉ lưu sau xác nhận. |
| Đã bấm xác nhận rồi nhắc lại cùng nghĩa | Không tạo đề xuất mới, không hỏi lại. Trả hướng dẫn còn phù hợp hoặc hỏi phần thiếu khác. |
| “Chị tôi đã chuyển”, “họ nhắn tôi đã chuyển”, “nếu tôi chuyển” | Không tự gán đã chuyển cho người đang hỏi. Có thể tư vấn theo điều kiện hoặc hỏi ai liên quan nếu có ích. |
| “Tôi chưa chuyển nốt nửa sau, nửa đầu đã nộp” | Gắn phủ định với khoản còn lại. Xem trước nộp một phần. Không dùng kiểm tra phủ định toàn câu. |
| “Lần trước đã về, lần này chỉ hiện trên sàn” | Tách lần rút. Chỉ áp dụng DISPLAY cho lần đang xét. Không ghi đè dữ kiện vụ trước. |
| “Tôi đã chuyển phí để rút tiền đầu tư” | Giữ mục đích đầu tư và trạng thái đã chuyển. Không chỉ dựa vào động từ “chuyển” để đưa hết sang chủ đề chung. Không suy “phí riêng” nếu thiếu chi tiết. |
| “Tôi mới cài, chưa cho điều khiển” | Tách cài đặt, chia sẻ màn hình và quyền điều khiển. Không gộp mọi diễn đạt có chữ điều khiển vào ACCESS_GIVEN. |
| Sửa một ý, giữ ý khác | Hiện giá trị trước và sau. Giữ trường không bị tác động. Nếu người dùng gửi hai ý độc lập, hiển thị cả hai và xác nhận tuần tự bằng revision mới tới khi có API nguyên tử. |
| Rút dữ kiện | Ghi dấu rút đúng trường, bỏ khỏi tư vấn và trích dẫn, không hồi sinh giá trị cũ, không hỏi lại tự động. Phân biệt “ngừng cho điều khiển” và “rút lại lời khai đã cấp quyền”. |
| Chưa rõ, trường hợp khác, bỏ qua câu | Không coi là NO. Chưa rõ giữ trạng thái chưa xác định. Khác có thể mở lựa chọn bổ sung, không bắt nhập văn bản. Bỏ qua chỉ khóa trường trong phiên. Dừng hỏi kết thúc toàn bộ vòng. |
| Hai tab hoặc lỗi mạng | Mã phiên cũ nhận 409. Đọc lại giá trị hiện hành trước khi đề xuất tiếp. Mất ACK thì gửi lại cùng khóa và cùng nội dung. Đổi nội dung phải dùng khóa mới. |
| Nguồn thay đổi khi đang đọc | Xóa câu hoặc thẻ không còn hợp lệ khỏi UI, cả lịch sử trong bộ nhớ. Nói rõ “Nguồn hướng dẫn đã thay đổi. Mình sẽ chỉ dùng phần còn kiểm tra được.” Không tự động khôi phục dữ kiện đã rút. |

`semantic_group` phải độc lập với cách diễn đạt. Ví dụ “đặt cọc”, “ứng trước”, “giữ chỗ” cùng nhóm tiền nhận việc khi chủ thể và khoản trùng. Câu hỏi về **được yêu cầu** và câu về **đã thực hiện** là hai trường khác nhau. Nếu người dùng xác nhận chưa được yêu cầu thì không hỏi tiếp về cách làm theo yêu cầu đó, trừ khi chính họ cung cấp thông tin mới.

### 5.4. Số lượt, hiệu năng và dự phòng

- [M7](../../../../src/phisinglenai/verification/README.md) quyết định giới hạn theo P1 chưa làm tròn. Dưới 0,35 chỉ hỏi tối đa một khi chủ động kiểm sâu. Từ 0,35 đến dưới 0,65 tối đa ba. Từ 0,65 đến dưới 0,85 tối đa hai. Từ 0,85 chỉ giải thích. Không tạo phiên thứ hai để vượt giới hạn.
- Chỉ đề xuất tối đa một câu đang mở. Câu M7 và câu ngữ cảnh tự động dùng chung trần. Dừng khi lợi ích bằng 0. Không thay đổi số lượt vì xem lý do, quay lại, hủy đề xuất, sửa hoặc retry đúng khóa. `skip=true` hiện kết thúc theo M7, không dùng để giả lập bỏ qua một câu mới.
- Lấy tối đa 12 ứng viên từ KB đã lọc và tối đa 6 lựa chọn mỗi câu. Đọc gộp thẻ, tránh 72 truy vấn. Đề xuất ngân sách thử p95 ≤50 ms cho chọn câu trên dữ liệu đã nạp, ≤250 ms cho đáp ứng kế hoạch tại API ở 30 phiên đồng thời, đo riêng nóng và lạnh. Đây là mục tiêu cần đo. Không tiêu ngân sách B1 để chọn câu ở Gate 1.
- Ưu tiên ánh xạ chính xác theo mã, quy tắc và thẻ đã duyệt. Nếu sau này thử BM25 hoặc embedding, chỉ xếp hạng các thẻ đã có quyền trên tập riêng, không dùng độ giống để tự điền sự kiện. Cache dùng ID công khai, khóa theo release, epoch, phiên bản câu, locale và cấu hình. Không cache dữ kiện cá nhân vào danh sách dùng chung.
- Khi mất dịch vụ xếp hạng, tiếp tục theo thứ tự đã duyệt của M7 nếu còn hợp lệ. Mất thẻ thì dùng mẫu dự phòng đúng phạm vi. Mất quyền hoặc không chắc tình trạng thu hồi thì khóa truy xuất. Không gọi Gemini để đoán nguồn, dữ kiện hoặc tạo lựa chọn thay thế.
