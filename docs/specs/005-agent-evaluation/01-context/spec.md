# 01 · Hiểu và lưu đúng dữ kiện người dùng

[Toàn bộ đặc tả](../spec.md) · [Lỗi tự đọc](../../../../eval/agents/v1_quality/baseline/errors.csv) · [Lỗi sau xác nhận](../../../../eval/agents/v1_quality/baseline/guided-errors.csv)

**P0 · C01–C05.** Người dùng có thể nói thêm, sửa hoặc rút đúng một chi tiết mà vẫn nhận được tư vấn dựa trên phần còn đúng. Trong 129 hội thoại cuối sai, 99 đã sai ở mốc trước câu sửa hoặc rút. Ưu tiên thu nhận đầu phiên trước khi mở rộng mẫu sửa. Mốc quan sát chỉ giúp khoanh vùng.

**Nơi làm** · [Sự kiện tiếng Việt](../../../../src/phisinglenai/agents/vn_scope82/events.py), [Agent tự đọc](../../../../src/phisinglenai/agents/vn_scope82/__init__.py), [bộ hiểu câu của V1](../../../../v1/overlay/src/phisinglenai/agents/local_input.py), [hiệu chỉnh ngữ cảnh](../../../../src/phisinglenai/agents/context_revision.py), [giao dịch phiên](../../../../src/phisinglenai/verification/transaction.py). Giữ nguyên bản thử đã khóa. Đặt thay đổi vào module mới có phiên bản và chạy song song trên bộ hồi quy trước khi đổi đường dẫn của ứng dụng.

## C01 · Hợp đồng đầu vào và đầu ra

- Nhận câu tối đa 500 ký tự trong bộ nhớ cục bộ, mã chủ đề nếu có, sự việc đang chọn, câu vừa hỏi, mã đang có hiệu lực và đánh dấu đã rút. Tách các khóa chủ tài khoản, assessment, session, object và revision khỏi nội dung xử lý. Thiếu quyền hay hết phiên thì dừng trước khi tạo đề xuất.
- Trả quyết định nội bộ `PROPOSE | KEEP | CLARIFY | UNSUPPORTED | BLOCK` với danh sách có thứ tự `{topic, slot, previous, code, retract, reason_code}`. Bộ chuyển đổi tương thích `interpret` chỉ đặt `status=preview` khi thực sự có thay đổi hợp lệ. KEEP không ghi. CLARIFY chỉ khi thiếu thông tin có thể thay đổi hành động. UNSUPPORTED cho sự kiện rõ nhưng chưa có mã. BLOCK giữ nguyên trạng thái, cung cấp lựa chọn thủ công an toàn.
- Phân biệt dữ kiện người dùng mô tả và sự thật đã xác minh bên ngoài. Mã người dùng xác nhận không được coi là bằng chứng độc lập để kết luận một website an toàn. Không suy ra giá trị âm từ im lặng. Điểm URL P1, bằng chứng trích xuất và dữ kiện nguy cơ thuộc các luồng riêng.

## C02 · Thứ tự phân tích

1. Giữ dấu câu, dấu ngoặc và vị trí vế khi chuẩn hóa NFC, khoảng trắng, chữ hoa. Tạo biểu diễn phụ không dấu để nhận `ck`, `chx`, `thui`, `1/2`, `mô`, `ni`, `nghen`. Mở rộng viết tắt trong miền phù hợp. Giữ riêng “bổ sung” và “bỏ”, “rút tiền” và “rút lời”. Nội dung nhạy cảm, chỉ thị lạ hay quá dài quay về chọn thủ công.
2. Phân đoạn theo mệnh đề. Ghi tạm vai người thực hiện, bên nhận, khoản tiền hoặc quyền nào, lần nào, hành động, lượng, thuộc tính phủ định, mức chắc chắn và vế đính chính. Kiểm tra người kể, người được trích và câu điều kiện trước khi rút kết luận. Nếu không tách được vế đáng tin khỏi lời dẫn, không tạo sự kiện.
3. Ghép chủ thể, đối tượng và thời điểm của **cùng sự việc**. Ưu tiên phát biểu tường minh về lần đang hỏi. Không gắn “chưa” của phần còn lại cho khoản đã nộp. Không lấy thời gian, ảnh chứng từ, dự định hay lời mời làm bằng chứng giao dịch.
4. Xác định đích sửa, đích giữ và đích rút. Khi hai vế mâu thuẫn cùng trường, chỉ lấy vế thay thế rõ nghĩa, nếu chưa rõ giữ bản đã xác nhận và hỏi một câu phân biệt. Nếu chỉnh hai trường độc lập thì kiểm đủ cả hai trước khi hiển thị. Không chọn một vế tùy tiện.
5. Thử gắn bằng chứng với đúng trường. Chỉ dùng câu hỏi gần nhất để giải nghĩa câu ngắn nếu nó vẫn đang chờ cùng revision, cùng sự việc và chỉ có một cách hiểu. Nếu người dùng chuyển sang vụ khác, yêu cầu chọn vụ, không mượn giá trị từ vụ trước.

## C03 · Sáu trường phải phân giải

| Chủ đề và trường | Hai mã có thể dùng | Điều kiện phân biệt và phản ví dụ |
|---|---|---|
| JOB 0 · khoản ứng | UNPAID, PART_PAID | Chưa chuyển đồng nào so với đã chuyển một phần của chính mình. “Chưa chuyển nốt nửa sau, nửa đầu nộp rồi” là PART_PAID. Nộp đủ nằm ngoài bộ mã. |
| JOB 1 · nơi nhận cọc | CHANGED, SAME | Người tuyển đổi nơi nhận tiền so với thông tin ban đầu. Đổi tài khoản cá nhân nhận lương, số điện thoại của mình hoặc đổi ca làm không trả lời trường này. |
| INVEST 0 · khoản rút | DISPLAY, CREDITED | Chỉ hiện trên nền tảng so với đã ghi có ở tài khoản thật của lần này. Lần cũ nhận được, lần hiện tại chỉ hiện trên sàn chọn DISPLAY. |
| INVEST 1 · cơ chế phí | FEE_EXTRA, FEE_DEDUCT | Yêu cầu chuyển phí riêng so với khấu trừ vào khoản rút. “Đoán có thể bị đòi” chưa xác lập yêu cầu. Không nêu phí thì để trống. |
| RECOVERY 0 · phí hỗ trợ | FEE_UNPAID, FEE_SENT | Chỉ khoản trả cho bên hứa lấy lại tiền. Không dùng tiền đã mất ban đầu, gửi ảnh hay nhận báo giá để kết luận đã trả. |
| RECOVERY 1 · quyền điều khiển | ACCESS_DENIED, ACCESS_GIVEN | Phải rõ có cho điều khiển hay đã từ chối. Tải ứng dụng hoặc chỉ xem màn hình chưa đủ. Thu hồi quyền sau khi đã cấp cần bảo toàn sự kiện từng cấp, khác rút phát biểu sai. |

## C04 · Ghi nhận và phục hồi

| Thao tác | Hiệu lực |
|---|---|
| Thêm, sửa | Xem trước giá trị cũ và mới. Trùng giá trị thì giữ nguyên. Giá trị khác phải được người dùng xác nhận. |
| Rút | Kiểm giá trị trước còn đúng, lưu dấu rút cho chính trường, xóa ảnh hưởng đến tư vấn, nguồn, bộ nhớ đệm và câu đang chờ. Không tự hỏi lại. |
| Khôi phục | Chỉ tạo đề xuất khi người dùng chủ động khai lại hoặc chọn bổ sung. Không phục hồi từ lịch sử tải lại trang. |
| Hủy hoặc hết thời gian | Hủy đề xuất, không tăng revision, không gọi provider, giữ câu hỏi hợp lệ. |
| Hai tab | Ghi có kiểm revision, khóa theo phiên. Tab cũ nhận xung đột, nạp lại và để người dùng xác nhận lại thay đổi còn phù hợp. Không phát lại tự động trên revision mới. |

Dùng [hợp đồng phiên](../../../../src/phisinglenai/verification/README.md) với `POST /proposals` và `POST /confirm`. Bản hiện tại tạo đề xuất cho **một ý**, sống tối đa 10 phút, không vượt hạn phiên 24 giờ. Khi chưa có giao dịch nhiều ý, hiển thị đủ hai thay đổi, cho xác nhận tuần tự, nạp lại revision và kiểm lại ý còn lại. Giao diện phải chỉ rõ ý nào đã ghi nếu người dùng dừng. Nếu muốn một nút xác nhận cả hai, cần hợp đồng batch nguyên tử và kiểm thử rollback trước.

Khóa ghi lại theo chủ, đối tượng và request. Gửi lại cùng mã, cùng nội dung chỉ trả kết quả cũ. Đổi nội dung cùng khóa bị từ chối. Chỉ ghi mã, nguồn xác nhận, phiên bản, thời điểm, liên kết thay thế hoặc rút theo chính sách của phiên. Tách mã người dùng khỏi KB dùng chung. Không lưu nguyên câu vào log, chỉ mục tìm kiếm hay bộ nhớ đệm toàn cục. Kiểm thử hủy, xóa, hết hạn và khôi phục trên PostgreSQL.

## C05 · Nghiệm thu

- Cặp J01a/b kiểm người làm, J02a/b kiểm lượng và phủ định, J05a/b tách ảnh với chuyển khoản, J06a/b sửa hai ý và rút riêng, J08a/b tách người nhận, I04a/b tách lần rút, I09a/b phân biệt suy đoán. Đọc [đề](../../../../eval/agents/v1_quality/dialogs.json) cùng [nhãn](../../../../eval/agents/v1_quality/expectations.json) sau khi chạy.
- Phải giữ kết quả 480/480 khi cấp sẵn hai dữ kiện. Trong luồng tự đọc, theo dõi riêng số sai trước chỉnh, sau chỉnh và lượt cuối. Mục tiêu cuối ≥432/480, từng miền ≥136/160, tư vấn theo mã cũ bằng 0. Không tự ghi khi mới xem trước, không ghi nhầm chủ hoặc vụ. Mỗi bản sửa kèm một câu phải thay đổi và một câu gần giống phải giữ nguyên ngoài tập khóa.
- Chạy [bộ kiểm tra](../../../../eval/agents/v1_quality/README.md), sau đó kiểm câu tiếp theo theo [02](../02-dialogue/spec.md). Không thêm điều kiện theo ID, nhãn giọng, vị trí trong đề hay cả câu nguyên văn.
