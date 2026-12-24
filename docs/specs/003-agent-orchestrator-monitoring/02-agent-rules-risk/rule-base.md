# Rule Base cho website và lời khai riêng

[Đọc spec](spec.md) · [Risk Score](risk-score.md) · [Danh mục máy đọc](policy.json) · [Ca kiểm](cases.json)

## RB1 · Đầu vào có kiểu

Bộ luật là hàm thuần nhận bản đọc đã kiểm quyền của một assessment và một revision. Cùng phiên bản và đầu vào phải cho cùng kết quả, kể cả khi tắt KB hoặc provider. Không truy vấn mạng, không nhận rule_id tự khai từ client. Tách ba việc sau.

| Tầng | Ai tạo | Được làm | Bị cấm |
|---|---|---|---|
| B0 | Bộ phân tích tĩnh trên snapshot đã ghim | Chuẩn hóa quan sát thành mã có E-ID, polarity, vị trí, phiên bản bộ phát hiện | Ra xác suất, đồng nhất chữ xuất hiện với yêu cầu thật |
| CTX | Máy trạng thái sau xác nhận | Ghi mã và giá trị kênh riêng, đánh dấu sự kiện mới hay trùng | Đổi nguồn thành OBSERVED, gán YES từ gợi ý |
| ACT | Policy của backend | Kết hợp P1, B0 và CTX để chọn hành động, ý bắt buộc, câu hỏi và giới hạn | Tự thay ngưỡng P1, gọi LLM, suy ra danh tính |

Mỗi quan sát có `predicate, state, evidence_ids, snapshot_id, polarity, detector_version, reason`. Trạng thái MATCHED cần E-ID còn truy được và đúng snapshot. NOT_MATCHED chỉ hợp lệ khi đủ khả năng quan sát để loại trừ điều kiện trong phạm vi đã đọc. UNKNOWN phải có lý do MISSING_CHANNEL, AMBIGUOUS, NEGATED_CONTEXT, CONFLICT hoặc INVALID_EVIDENCE. Một nhãn T01–T07 kể cả YES chỉ là tín hiệu mô hình, không thay E-ID hay lời khai.

## RB2 · Từ điển B0 đề xuất

Đầu vào đã tách cấu trúc DOM tĩnh, vị trí và câu lân cận. Bản đầu ưu tiên độ chính xác. Nhà phát triển phải đóng băng danh mục từ, mẫu ngữ pháp, phạm vi DOM và phản ví dụ cùng detector_version. Không hoạt động trên HTML thực thi.

| Mã | Điều kiện MATCHED tối thiểu | Ca loại và ảnh hưởng |
|---|---|---|
| SECRET | Có yêu cầu trực tiếp nhập hoặc cung cấp mật khẩu, mã xác nhận hoặc trường thu bí mật có nhãn tương ứng trong đúng biểu mẫu | Dòng “không cung cấp OTP” đứng riêng không khớp. Tên biến kỹ thuật không đủ. Kích hoạt bảo vệ, không khẳng định lừa đảo |
| INSTALL | Có lời yêu cầu cài ứng dụng và bằng chứng chỉ dẫn cài ngoài kênh phát hành đã duyệt theo cùng khối | Chỉ có chữ “ứng dụng” thì chưa đủ. Không tải hoặc mở tệp |
| PAY | Động từ yêu cầu thanh toán gắn khoản thu hoặc bước thu phí cụ thể | Bài viết kể lại vụ việc, biên nhận đã trả, mô tả giá riêng lẻ không khớp |
| DEADLINE | Một hạn cụ thể gắn với thao tác đang yêu cầu | Không biến đồng hồ trang thành thúc ép qua tin riêng. Chỉ xét R01 khi có lý do hỏi |
| BRAND | Tự xưng tổ chức trong nội dung cùng yêu cầu hành động | Logo đơn lẻ không chứng minh đại diện. Cho xét R04 |
| REWARD | Có hứa hẹn quyền lợi có điều kiện gắn với thao tác | Không tự suy đã có lời hứa riêng. Cho xét R07 |
| LOGIN | Form có trường định danh và nút đăng nhập, hoặc chỉ dẫn đăng nhập có đích cụ thể | Tiêu đề bài hướng dẫn đăng nhập không đủ. Cho xét R03 |
| DOWNLOAD | Có bước yêu cầu tải hoặc cài, còn thiếu căn cứ về kênh phân phối | Cho xét R06. Không tự suy INSTALL |

Tách theo khối trước khi xét phủ định. Một lời cảnh báo ở chân trang không phủ định biểu mẫu yêu cầu bí mật ở đầu trang. Khi cùng một phát biểu mơ hồ, chuyển UNKNOWN và không dẫn như sự thật. Chỉ URL thì các predicate cần DOM là UNKNOWN. Hỏng locator gỡ mệnh đề và giữ giới hạn, không tự sinh đoạn trích. E-ID hợp lệ của quan sát độc lập không bị mất khi người dùng sửa lời khai.

## RB3 · Bảng hành động có thứ tự

Chuẩn hóa thành tám cờ bên dưới. Mỗi cờ chỉ bật khi có căn cứ dương. Ghi vào kết quả riêng danh sách căn cứ của mỗi cờ. Mệnh đề OR đúng nếu có ít nhất một vế đúng, sai khi mọi vế sai, còn lại chưa rõ. Mệnh đề AND sai nếu có vế sai, đúng khi mọi vế đúng, còn lại chưa rõ. Không đảo UNKNOWN thành đúng bằng phủ định.

| Cờ | Nguồn |
|---|---|
| SECRET | B0.SECRET hoặc CTX_R03=YES |
| INSTALL | B0.INSTALL hoặc CTX_R06=YES |
| URGENT | Chỉ CTX_R01=YES độc lập |
| PAY | Chỉ B0.PAY |
| HIGH | P1 thuộc HIGH hoặc CRITICAL |
| STRANGER | CTX_R02=YES |
| CLAIM | CTX_R04=YES hoặc CTX_R07=YES |
| LIMITED | Thiếu căn cứ cho kết luận cụ thể, thiếu kênh cần đọc hoặc có mâu thuẫn chưa giải quyết |

Quét toàn bộ dòng để giữ các lý do, lấy dòng khớp đầu tiên làm chính. `all` là tập cờ phải cùng bật. Dòng cuối là mặc định duy nhất. Mã không biểu thị điểm.

| Mã | all | Hành động | Ý cần nói |
|---|---|---|---|
| A01 | SECRET | PROTECT | Không nhập hoặc chia sẻ bí mật |
| A02 | INSTALL | STOP_INSTALL | Dừng cài đặt từ liên kết |
| A03 | PAY, URGENT | VERIFY_CHANNEL | Dừng thanh toán, tách lý do thu phí và lời thúc ép |
| A04 | PAY, STRANGER | VERIFY_CHANNEL | Xác minh độc lập bên gửi yêu cầu thu phí |
| A05 | HIGH | VERIFY_CHANNEL | Giữ cảnh báo ban đầu, tự tìm kênh chính thức |
| A06 | PAY | VERIFY_CHANNEL | Đối chiếu khoản thu trước khi trả |
| A07 | URGENT | VERIFY_CHANNEL | Không hành động chỉ vì bị thúc ép |
| A08 | STRANGER | VERIFY_CHANNEL | Kiểm người gửi độc lập |
| A09 | CLAIM | VERIFY_CHANNEL | Đối chiếu lời tự xưng hoặc lời hứa riêng đúng mã đã khai |
| A10 | LIMITED | LIMITED | Nêu chính xác kênh hoặc căn cứ còn thiếu |
| A11 | ∅ | REVIEW | Kiểm lại mục đích và địa chỉ, không bảo đảm an toàn |

Nếu nhiều dòng khớp, giữ cả hai chỉ dẫn SECRET và INSTALL, giới hạn còn thiếu cùng cảnh báo P1, khử trùng các ý còn lại. Khi CTX_R05=YES chỉ đổi lời nhắc sang kiểm lại khi thông tin bất nhất. Không cho tự khai phủ định làm mất dấu hiệu thật trên trang. Mã lần lượt tương ứng năm nhóm hành động trong Q4. Không được dùng A11 nếu dữ kiện thiếu khiến LIMITED phải bật.

## RB4 · Phụ thuộc và tái hiện

Đầu ra riêng `winning_rule, matched_rules, action_id, required_safety, limits, claim_refs, missing_targets, policy_version`. Gắn từng claim với E-ID hoặc revision câu đã xác nhận. Sau sửa, tính lại từ đầu trên cùng B0 và P1, gỡ claim mất nguồn, giữ dữ kiện độc lập, xét lại câu chờ. Nếu thiếu mã policy đã ghim, trả cảnh báo gốc và mẫu giới hạn độc lập, không tự chọn policy mới.

Khi phát hành, rà toàn bộ 256 tổ hợp cờ, mọi luật phải thắng ít nhất một tổ hợp, mặc định cuối, không trùng ID hoặc điều kiện. Chạy thêm ca UNKNOWN, bằng chứng mâu thuẫn, phủ định, lời khai thay thế và sai snapshot ở tầng trước chuẩn hóa. Kiểm 256 tổ hợp chỉ kiểm bảng hành động. Không suy ra chất lượng bộ đọc HTML từ phép kiểm này.

## RB5 · Ranh giới giữa luật và hội thoại

Giữ FIRST cho A01–A11 để kiểm được thứ tự bảo vệ. Không dùng dòng thắng để quyết định câu tiếp duy nhất. Sau ACT, [bộ chọn 3.1](adaptive.md) thử các nhánh theo phạm vi và [mẫu phụ](../04-llm-guardrails/support.md) xử lý việc đã xảy ra. Ví dụ A06 vẫn yêu cầu kiểm khoản thu, nhưng khi Q13_PARTIAL thì dừng phần còn lại và kiểm giao dịch đã thực hiện. Khi Q12_DENY, nêu phủ nhận và dừng, bỏ yêu cầu hỏi lại cùng kênh cho cùng việc. Nếu Q03 và Q06 cùng YES, giữ cả hai chỉ dẫn. Q14_DONE mà không có R03 vẫn áp dụng hỗ trợ sau chia sẻ, không nâng cờ SECRET từ CONTEXT.

Không nhận cờ TRUSTED từ client hoặc danh mục hostname. Có tên trong bảng không vô hiệu SECRET, INSTALL hoặc LIMITED. Chỉ chuyển sang chính sách mới khi có bằng chứng trên cặp đối chứng, không tự điều chỉnh ngưỡng hoặc trọng số theo lượt bấm.
