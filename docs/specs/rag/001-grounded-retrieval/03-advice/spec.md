# RAG 001.3 · Dữ kiện, hành động và lời đáp

[Spec](../spec.md) · [T07–T10](../tasks.md) · [Chọn câu 005](../../../005-mira-agent/04-questions/selector.md) · [Hợp đồng nguồn](../01-sources/spec.md)

## Trạng thái trước truy vấn

Mỗi giá trị gắn với `owner, case, subject, object, slot, code, status, revision, origin`. Lấy giá trị cuối đã xác nhận cùng phạm vi. Các trạng thái cần phân biệt gồm chưa cung cấp, không biết, phủ định đã xác nhận, khẳng định đã xác nhận, đã rút và đang đề nghị sửa. Xác nhận thủ công có hiệu lực tới khi người dùng chấp nhận sửa hoặc rút. Tin nhắn trái với dữ kiện đã chốt chỉ tạo đề nghị. Khi hủy, giữ nguyên bản trước. Nếu sửa hai ý cùng lúc, xác nhận thay đổi cả hai theo cùng revision hoặc trả xung đột để duyệt lại.

**Ba loại thông tin phải hiển thị tách biệt.** Dữ kiện người dùng cung cấp có nhãn SELF_DECLARED. Dấu hiệu từ hệ thống dùng E-ID của đúng assessment. Lời khuyên phải dẫn đến bằng chứng độc lập. Không dùng nội dung người dùng tự gửi, nội dung trang nghi vấn hay hướng dẫn nằm trong tài liệu để tự cấp quyền truy cập công cụ hoặc ra kết luận.

## Quy tắc hỏi

1. Khi có nguy cơ tức thời, cho hành động khẩn đã được duyệt trước câu hỏi. Nếu không có nội dung có quyền, dùng thông báo giới hạn đã kiểm duyệt. Không chờ vector hoặc LLM để xử lý trường hợp khẩn.
2. Loại mọi câu về trường đã xác nhận, đã rút, đã chọn không biết trong lượt này, hoặc không làm thay đổi hành động. Mỗi câu còn lại phải có ít nhất hai đáp án dẫn đến quyết định khác nhau.
3. Ưu tiên câu ngăn nguy cơ tức thời, rồi câu phân biệt hai hành động, rồi câu ít yêu cầu thông tin riêng nhất. Hòa thì dùng thứ tự ngân hàng câu. Chỉ hỏi một ý. Có lựa chọn không rõ hoặc bỏ qua. Không mặc định câu trả lời.
4. Khi người dùng chọn, kiểm token lựa chọn, chủ phiên, bộ câu, revision, mã hợp lệ và khóa lặp. Mất phản hồi thì phát lại cùng kết quả của cùng thao tác. Không tăng lượt hỏi hoặc gọi ngoài lần nữa.
5. Khi không đủ chứng cứ và thêm thông tin cũng không giải quyết được, nêu giới hạn. Không buộc người dùng nhập OTP, mật khẩu, số tài khoản hay gửi chứng từ cho chatbot.

## Đối chứng bắt buộc

Các câu dưới đây là mẫu để biên tập và kiểm thử ngoại tuyến. Khi triển khai phải đi qua quy trình duyệt từng ý.

| Tình huống sau lượt mới nhất | Hành động hoặc câu cần hỏi | Không được làm |
|---|---|---|
| JOB · “Chưa đặt cọc” đã bấm. “Họ lại gửi mã mới” | “Bạn chưa chuyển cọc. Hãy kiểm tra lại bên nhận bằng kênh bạn đã biết trước khi quyết định.” Nếu “mã” mơ hồ, hỏi mã nhận tiền, mã tuyển dụng hay chưa rõ | Hỏi lại đã chuyển cọc chưa hoặc yêu cầu đọc mã |
| JOB · Đã đóng một phần, bên nhận không đổi | Ưu tiên dừng khoản tiếp theo và giữ chứng từ. Kênh tuyển dụng xác minh riêng theo [Đại Phước](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-lua-dao-tuyen-cong-tac-vien-long-tieng-doc-truyen-truc-tuyen-bang-ai-1924.html) | Khẳng định an toàn vì số tài khoản cũ |
| INVEST · “Rút được rồi” sau đó “à, chỉ là ảnh họ gửi” | Sau xác nhận sửa, bỏ trạng thái đã ghi có. Hướng dẫn kiểm tra kênh độc lập. Nếu còn mơ hồ hỏi “Bạn thấy khoản tiền ở đâu?” với ứng dụng ngân hàng, trang đầu tư, ảnh từ người khác, chưa kiểm tra | Dùng lần ghi có đã bị sửa để bảo chứng cho lần nộp mới |
| INVEST · Phí đã trừ thẳng. Lượt sau có người đòi thu riêng | Giữ hai sự kiện. Tách đối chiếu phí cũ khỏi cảnh báo yêu cầu chuyển thêm. [SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/canh-bao-cac-hinh-thuc-gia-mao-chung-khoan-ssi-de-lua-dao) chỉ dùng đúng phạm vi | Thay phí cũ bằng phí mới, hoặc tự gán SSI |
| RECOVERY · “Tui chuyển rồi” sau hai khoản | Hỏi “Bạn đang nói khoản nào?” với khoản mất ban đầu, phí cho bên hỗ trợ, cả hai, chưa rõ. Nếu đã xác nhận rõ thì không hỏi | Mặc định đã trả phí hỗ trợ |
| RECOVERY · Đã cấp quyền máy rồi rút thông tin về phí | Vẫn ưu tiên thiết bị, chỉ bỏ thông tin phí và phụ thuộc của phí. Căn cứ A14 trong [kho bản lưu](../../../../../data/raw/agent-vn/v1-sources/README.md) | Hủy tất cả dữ kiện còn đúng hoặc dùng nội dung đã rút |
| Từ “thu hồi” trong câu hỏi về đất, “hội trường” có cọc, “chia sẻ màn hình” khi dạy học | Nêu phạm vi hỗ trợ nếu không có nguy cơ phù hợp. Khi có hai cách hiểu hợp lý chỉ hỏi mục đích còn thiếu | Ép người dùng qua luồng lừa đảo chỉ do trùng từ |

## Chốt lời đáp

Mỗi ý có mã bước, hash câu sau khi gắn biến, nhóm căn cứ bắt buộc, danh sách ID đoạn và lý do chọn. So thứ tự thực tế, đối tượng, hành động, điều kiện, phủ định và giới hạn trước khi dựng. Không ghép câu với căn cứ của phiên trước. Nếu nguồn bị rút sau khi đã tạo bản nháp, hủy toàn bộ phần phụ thuộc. Đọc lịch sử phải áp cùng điều kiện. Người dùng xem được tên tổ chức, tiêu đề và lý do liên quan khi mở “Xem căn cứ”. Mã băm, bản phát hành và log chi tiết chỉ cho vai có quyền.

**LLM** · Không dùng để đổi kết luận, tự tạo căn cứ hoặc xử lý thiếu quyền. Khi có đồng ý và đủ điều kiện, cho diễn giải các mã đã được phép bằng đầu vào tối thiểu, tối đa hai lần gọi cộng mọi lần thử lại trong cùng vụ. Nếu chính sách ứng dụng thấp hơn thì giữ mức thấp hơn. Timeout, sai schema, thêm URL, thay chủ thể, bỏ cảnh báo hoặc thêm bước ngoài danh sách đều quay về mẫu đã duyệt. Toàn bộ eval tại mốc này tắt LLM.
