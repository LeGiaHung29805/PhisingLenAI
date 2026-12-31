# Ngân hàng câu hỏi QB-VI-2

[Đặc tả Agent](spec.md) · [Mã, lời dẫn và ánh xạ lựa chọn](questions.json) · [Lưu câu trả lời](../03-knowledge-rag/context-db.md) · [Diễn đạt](../04-llm-guardrails/responses.md)

[Xem bản ghép 3.1](adaptive.md). Bản nháp nền có 18 ý, 36 cách hỏi và 84 mã lựa chọn. Mỗi dòng còn có “Chưa rõ” và “Bỏ qua ý này”. Nút Dừng là lệnh phiên tách riêng. Mỗi lượt chỉ hiển thị một cách hỏi và lý do trong `why`. Q01–Q07 giữ nghĩa của bảy sự kiện cũ. Q08–Q18 bổ sung chi tiết riêng của ca, không được chuyển thành CTX hoặc cộng điểm. Số thứ tự là định danh, không phải thứ tự hỏi.

| Mã và khóa | Cách A | Cách B | Lựa chọn ngoài chưa rõ và bỏ qua |
|---|---|---|---|
| Q01 · `CTX_R01` | Ngoài thời hạn trên trang, người gửi có giục bạn làm ngay không? | Trong tin riêng, người gửi có thúc bạn thực hiện ngay không? | Có / Không |
| Q02 · `CTX_R02` | Bạn có nhận liên kết từ người chưa quen không? | Người gửi đường dẫn có phải là người lạ với bạn không? | Có / Không |
| Q03 · `CTX_R03` | Trong tin riêng, họ có đòi mật khẩu hoặc mã xác nhận không? | Người gửi có yêu cầu bạn đưa mật khẩu hay mã xác thực cho họ không? | Có / Không |
| Q04 · `CTX_R04` | Người gửi có tự nhận là đại diện một tổ chức không? | Trong tin riêng, họ có nói mình thay mặt một đơn vị không? | Có / Không |
| Q05 · `CTX_R05` | Bạn đã kiểm tra yêu cầu qua kênh độc lập chưa? | Bạn đã tự tìm một kênh khác để đối chiếu yêu cầu này chưa? | Có / Không |
| Q06 · `CTX_R06` | Người gửi có yêu cầu cài ứng dụng từ liên kết khác không? | Trong tin riêng, họ có gửi đường dẫn khác và bảo bạn cài ứng dụng từ đó không? | Có / Không |
| Q07 · `CTX_R07` | Trong tin nhắn riêng, họ có hứa thêm phần thưởng không? | Ngoài nội dung trên trang, người gửi có hứa tặng thêm quà hoặc lợi ích không? | Có / Không |
| Q08 · `ORIGIN` | Bạn mở liên kết này từ đâu? | Bạn thấy đường dẫn lần đầu ở kênh nào? | Tin nhắn / Email / Quảng cáo / Tự tìm / Quét mã |
| Q09 · `RELATION` | Người gửi liên hệ với bạn với tư cách nào? | Họ nói họ là ai đối với bạn? | Người quen / Đơn vị dịch vụ / Bên tuyển dụng / Trường hợp khác |
| Q10 · `EXPECTATION` | Bạn có đang chờ khoản thu này không? | Trước khi nhận link, bạn đã biết sẽ có khoản phí này chưa? | Có dự kiến / Không dự kiến |
| Q11 · `CHECK_PATH` | Bạn đã đối chiếu bằng cách nào? | Bạn dùng kênh nào để kiểm tra lại? | Hỏi lại người gửi / Kênh tự tìm / Chưa kiểm tra / Không liên hệ được |
| Q12 · `CHECK_RESULT` | Kết quả đối chiếu thế nào? | Kênh bạn tự tìm có xác nhận đúng yêu cầu này không? | Trùng khớp / Phủ nhận / Chỉ xác nhận một phần |
| Q13 · `PAID` | Bạn đã thực hiện khoản thanh toán này chưa? | Bạn đã chuyển tiền cho yêu cầu đang kiểm tra chưa? | Đã thanh toán / Đã trả một phần / Chưa thanh toán |
| Q14 · `SHARED` | Bạn đã gửi mã hoặc mật khẩu cho người liên hệ chưa? | Bạn đã chia sẻ thông tin xác thực với người gửi chưa? | Đã chia sẻ / Chưa chia sẻ |
| Q15 · `INSTALLED` | Bạn đã cài ứng dụng được giới thiệu chưa? | Ứng dụng họ yêu cầu đã được cài trên máy bạn chưa? | Đã cài / Chỉ tải / Chưa tải |
| Q16 · `VISIT` | Bạn đã làm gì trên trang này? | Bạn đã thao tác đến bước nào trên trang? | Chưa mở / Chỉ xem / Đã gửi biểu mẫu |
| Q17 · `ORDER` | Bạn có đang chờ đơn giao hàng liên quan không? | Bạn có đơn hàng nào đang chờ nhận trong tình huống này không? | Có đơn đang chờ / Không có đơn |
| Q18 · `CHANGE` | Thông tin nhận tiền có khác thỏa thuận trước đây không? | Bên yêu cầu có đổi nơi nhận tiền so với lần thỏa thuận không? | Đã thay đổi / Không đổi / Chưa từng thỏa thuận |

## Điều kiện chọn và bỏ câu

Tất cả điều kiện dưới đây chỉ tạo ứng viên. Phải có căn cứ hiện tại, quyền, phiên ACTIVE, không có ý đang chờ xác nhận và còn hạn mức trước khi phát. Không tự hỏi chỉ vì trường trống. Khi đủ cảnh báo bảo vệ phải hiện ngay. Những ý sau sự cố có thể do người dùng chủ động bổ sung trong lúc đang xác minh. Không kéo dài phiên khẩn để hỏi.

| Câu | Khi nào có ích | Chặn hoặc dừng |
|---|---|---|
| Q01 | PAY hoặc DEADLINE và có liên hệ riêng | Thời hạn trên trang không phải câu trả lời |
| Q02 | Có người gửi, chưa rõ mối liên hệ | Bỏ nếu tự tìm trang, không có người gửi |
| Q03 | LOGIN, PAY hoặc manh mối có yêu cầu mã riêng | Nếu đã đủ PROTECT thì dừng và không hỏi lại |
| Q04 | BRAND hoặc người dùng nhắc tổ chức | Không suy đại diện từ logo |
| Q05 | Cần xác minh độc lập, chưa rõ đã làm chưa | Nếu đã có CHECK_PATH xác định thì bỏ qua, không tự ghi R05 |
| Q06 | DOWNLOAD hoặc người dùng nhắc yêu cầu cài qua link | INSTALL đã đủ hành động thì dừng |
| Q07 | REWARD hoặc ưu đãi gắn một cuộc trao đổi | Chỉ quảng cáo mà không có liên hệ riêng thì bỏ |
| Q08 | Nguồn chưa rõ và hướng dẫn thay đổi theo cách nhận link | Không hỏi lại kênh mà chủ đã xác nhận |
| Q09 | Biết có người gửi và phân loại vai làm đổi kênh đối chiếu | Không đồng nhất với quen hay lạ, không ghi R02/R04 |
| Q10 | Có PAY và cần phân biệt khoản thu dự kiến với bất ngờ | Q17 đã giải quyết cùng mục tiêu thì bỏ |
| Q11 | Đã nhắc kiểm tra nhưng kênh chưa rõ hoặc mâu thuẫn | Không hỏi chỉ để ép R05 thành YES |
| Q12 | Đã xác nhận CHECK_PATH=INDEPENDENT hoặc R05=YES không có xung đột | Không dùng kết quả khớp để đảm bảo an toàn |
| Q13 | Có PAY và trạng thái đã trả làm đổi hướng dẫn | PARTIAL cũng cần hướng dẫn sau giao dịch |
| Q14 | Có manh mối đã chia sẻ bí mật | Nếu đã dừng khẩn thì chỉ đọc fact đã có, không phát câu mới |
| Q15 | Có yêu cầu cài hoặc tải | DOWNLOADED không tương đương DONE |
| Q16 | Người dùng nhắc đã thao tác và chưa rõ bước | SUBMITTED không tự suy đã đưa mật khẩu |
| Q17 | Có căn cứ giao hàng và cần xác định đơn đang chờ | Không áp dụng cho mọi khoản phí |
| Q18 | Có PAY và nhắc tới thỏa thuận trước | Không yêu cầu nêu số tài khoản. NO_PRIOR không tính là thay đổi |

## Một lượt từ chọn câu tới ghi

1. Lập danh sách câu đủ điều kiện trong đúng release. Loại ý có dữ kiện hiệu lực, đã hỏi kể cả UNKNOWN hoặc SKIP, vừa bị rút, đã giải quyết bằng ý tương đương, hoặc chỉ có HINT không có căn cứ riêng. Trạng thái gợi ý do người dùng vừa nhập cần xác nhận trước khi chọn thêm.
2. Mô phỏng các đáp án có nghĩa trên luật và danh mục hướng dẫn. Giữ câu có ít nhất hai kết quả khác nhau về hành động, bước sau sự cố, kênh đối chiếu hoặc giới hạn phải nêu. Không tính thay đổi câu chữ thuần túy. Với Q01–Q07 giữ V2 theo thứ tự Q3 trong spec. Bản mở rộng dùng V3 ưu tiên bảo vệ ngay, chuyển từ phòng ngừa sang xử lý đã xảy ra, đổi hành động, đổi kênh, rồi giới hạn. Với Q13–Q15 có trạng thái đã thực hiện, ưu tiên xác nhận phần chủ tự bổ sung trước khi phát câu mới nếu chưa có điều kiện dừng khẩn. Trong mỗi nhóm dùng HINT hợp lệ, sau đó thứ tự Q03, Q06, Q14, Q15, Q13, Q01, Q18, Q02, Q04, Q07, Q08, Q11, Q12, Q05, Q17, Q10, Q09, Q16.
3. Nhóm loại trùng phụ thuộc ý định. Nếu Q08 xác nhận tự tìm trang thì không tự tạo người gửi để hỏi tiếp. Q11=SAME cùng R05=YES tạo CONFLICT, nêu chỗ cần kiểm và cho sửa. Không tự sửa R05. Q13=DONE làm mất giá trị câu chỉ hỏi có định trả tiền. Q14=DONE không tự sinh R03. Dữ kiện gỡ đi không phục hồi số câu đã dùng.
4. Chọn biến thể ngắn hơn khi chủ chọn ngắn gọn. Nếu không, luân phiên theo thứ tự phát ý trong cùng phiên. Ghim `issue_id, question_id, variant, allowed_options, release, revision`. “Hỏi cách khác” chỉ chuyển A/B của cùng issue chưa trả lời, không tăng issued, không thay lựa chọn, không dùng LLM. Tải lại giữ nguyên biến thể gần nhất. Bản ghi phân tích dùng mã ý, không đếm A và B thành hai câu.
5. Với bản mới, mỗi issue chọn đúng một mã thuộc câu đã ghim. `Q13_PARTIAL` chỉ ghi CONTEXT.PAID=PARTIAL. `Q03_UNKNOWN` ghi FACT.CTX_R03=UNKNOWN. `Q13_SKIP` đóng issue không tạo fact và không dừng toàn phiên, vẫn tính một ý đã phát. Dừng qua lệnh end. Trường `skip=true` v4.1 vẫn kết thúc theo hành vi cũ. Phân biệt bằng phiên bản hợp đồng, không suy từ văn bản nút.
6. Hạn mức 0/1/2/3 áp dụng chung cả 18 ý. Không cộng ngân sách theo loại câu. Ý chủ tự bổ sung không tính câu Agent phát, không được dùng để tạo vòng hỏi mới. Không tự mở phiên đã đóng. Nếu hết hạn mức mà dữ kiện bắt buộc chưa rõ, dùng hướng dẫn có giới hạn, không gọi ngoài.

## Quyền đọc và duyệt câu hỏi

Editor phải cung cấp lý do, điều kiện, cách A và B, lựa chọn, nhãn, ánh xạ và ca dương/âm. Reviewer đọc mù hai cách hỏi, kiểm cùng nghĩa, cùng phạm vi thời gian và cùng chiều phủ định. Sai ý thì loại biến thể. Đổi nghĩa hoặc tập lựa chọn phải tạo phiên bản mới. Phát hành cùng mapping, rule và template. Phiên cũ dùng đúng bản ghim. Câu bị rút khi đang chờ phải vô hiệu issue, không hoàn lượt, trả thông báo và dừng nếu không còn câu thích hợp. Không tự chuyển mã giữa hai phiên bản.

**Ví dụ.** Trang thu phí giao hàng, P1=0,58 và chưa đủ căn cứ. Q03=NO, Q13=PARTIAL. Hệ thống đổi từ “trước khi thanh toán” sang “bạn cho biết đã trả một phần”. Nếu không còn ý có thể thay đổi hướng dẫn thì dừng ở hai câu. Không hỏi câu thứ ba chỉ để đủ trần. Nếu chủ tự bổ sung đã thanh toán trước Q13 thì loại Q13 ngay.
