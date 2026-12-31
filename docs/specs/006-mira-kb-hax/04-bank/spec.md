# 4. Ngân hàng câu hỏi và lựa chọn

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 4.1. Đề xuất khởi đầu

[Đọc nguyên văn từng câu, trợ giúp, lý do, mã và ánh xạ](../../../../eval/agents/mira_hax/questions.json) · [Hợp đồng lựa chọn để chấm](../../../../eval/agents/mira_hax/targets.json)

12 câu thử, 61 lựa chọn, 6 nhóm. Ký hiệu G1, G2 trong bảng câu hỏi dưới đây là ID nội dung về cơ quan, tách biệt với số thứ tự hướng dẫn HAX ở mục 7. Cả 12 câu có thêm **Chưa rõ** và **Trường hợp khác** trong tổng số trên. Không tính nút bỏ qua, dừng hay sửa vào số lựa chọn. Nội dung là fixture `TEST_ONLY`. Mã thẻ ví dụ biểu thị hướng hành động, không đại diện một nguồn đã duyệt. Không nạp tệp vào kho phục vụ thật.

| ID | Người dùng cần phân biệt | Phương án cụ thể ngoài hai lựa chọn chung | Lý do thay đổi hướng dẫn |
|---|---|---|---|
| J1 · tuyển dụng | Tiến độ chuyển cọc | Chưa chuyển · Một phần · Đủ | Đã chuyển cần giữ chứng từ. Đã trả đủ không được nhắc “đừng trả nốt”. |
| J2 | Nơi nhận cọc | Đã đổi · Vẫn như ban đầu · Chưa có thông tin để so sánh | Đổi nơi nhận cần xác minh qua kênh khác. Đổi tài khoản nhận lương của chính mình không liên quan. |
| I1 · đầu tư | Khoản rút lần này | Chỉ hiện trên sàn · Ngân hàng đã ghi có · Ngân hàng đang xử lý | Phân biệt con số hiển thị với tiền thật, không lấy lần trước suy ra lần này. |
| I2 | Cách thu phí | Nộp riêng · Khấu trừ vào khoản rút · Họ nói không thu | Tách hành vi yêu cầu chuyển thêm với điều kiện khấu trừ. |
| R1 · thu hồi tiền | Phí bên hỗ trợ | Chưa trả · Đã trả · Mới hỏi giá | Không lấy tiền bị mất lần đầu làm phí mới. Cần rà việc “chưa trả” giao với “mới hỏi giá” trước khi công bố. |
| R2 | Quyền với thiết bị | Từ chối · Chỉ cài ứng dụng · Chỉ chia sẻ màn hình · Đã cho điều khiển | Phân biệt nhìn thấy màn hình với điều khiển. Đã cấp quyền cần ưu tiên bảo vệ thiết bị. |
| S1 · mã xác thực | Trạng thái mã | Chưa nhập hay gửi · Nhập vào trang lạ · Đọc hoặc gửi cho người khác | Không yêu cầu nhập mã thật. Đã lộ thì dừng hỏi và hướng dẫn bảo vệ tài khoản. |
| S2 | Kênh nhận yêu cầu | Cuộc gọi · Tin nhắn · Trang đang mở | Xác định kênh cần dừng tương tác. Không hỏi nếu đã biết từ thông tin được xác nhận. |
| D1 · giao hàng | Loại yêu cầu | Đổi địa chỉ giao · Nộp thêm phí · Nhập thông tin thẻ | Phân biệt kiểm tra đơn với nguy cơ lộ thẻ. |
| D2 | Cách đối chiếu | Qua ứng dụng quen dùng · Qua liên kết gửi đến · Không có đơn | Nếu không có đơn, không đề nghị mở lại đường dẫn để xác minh. |
| G1 · giả danh cơ quan | Hành động bị yêu cầu | Cài ứng dụng · Chuyển tiền · Gửi giấy tờ | Cần hỏi về yêu cầu cụ thể. Không thu tên, số định danh hoặc thông tin cơ quan riêng tư. |
| G2 | Nguồn kiểm chứng | Kênh chính thức tự tìm · Kênh họ đưa · Chưa kiểm tra | Không hướng người dùng trở lại số liên hệ do bên đáng ngờ cung cấp. |

Ưu tiên triển khai ba miền JOB, INVEST, RECOVERY. OTP, giao hàng và giả danh cơ quan là phạm vi thử khả năng mở rộng. Phải có mapping được duyệt, thử nội dung và nguồn cho từng miền trước khi nhận dữ kiện mới. Ví dụ mã FULL, INSTALL, VIEW và PENDING chưa phải mã API hiện hữu. Không ép FULL thành PART_PAID hoặc VIEW thành ACCESS_GIVEN.

### 4.2. Định nghĩa câu trong bản vận hành

| Thuộc tính | Kiểu và bất biến |
|---|---|
| release, question_version, schema_version, locale, question_id | Bất biến trong một bản phát hành. ID ngắn không chứa dữ liệu người dùng. Nội dung thay đổi tạo bản mới. |
| topic, target, semantic_group, object_type | Miền, trường cần biết, nhóm chống trùng và loại đối tượng. Hai cách diễn đạt cùng nghĩa dùng chung semantic_group. |
| mode, role, selection, min_choices, max_choices | ACTIVE hoặc ON_DEMAND. Phân biệt RISK, CONTEXT, HELP. Phiên bản đầu chỉ cho SINGLE với đúng một lựa chọn. |
| prompt, why, help, variants | Một câu hỏi, một lý do về tác động, trợ giúp cụ thể. Biến thể ngắn và đầy đủ cùng nghĩa, cùng mã. Không luân phiên để hỏi lại. |
| requires_all, requires_any, blocks | Điều kiện trên mã đã xác nhận và dấu hiệu bằng chứng cho phép. Không chạy biểu thức tùy ý từ KB. Mảng rỗng nghĩa là không hạn chế thêm. |
| priority, impact, card_gates, evidence_policy | Thứ tự đã duyệt, loại tác động, ID thẻ và các điều kiện nguồn. priority của bộ thử càng cao càng ưu tiên. M8 cũ ngược chiều, adapter phải ánh xạ, không sắp trực tiếp hai thang. |
| choices | 2–6 lựa chọn hiển thị. Mỗi lựa chọn gồm ID ổn định, nhãn, vị trí, loại ASSERTION/UNKNOWN/OTHER, mã dữ kiện tùy chọn, phạm vi, thẻ tác động và mẫu dự phòng. Không dùng chỉ số mảng làm ID. |
| source_ids, valid_until, content_hash, review | Mọi hướng dẫn cụ thể có nguồn còn hạn hỗ trợ đúng mệnh đề. Bản nháp hoặc nguồn thu hồi không được đưa ra từ cache. |

Các câu và lựa chọn thiếu quyền sử dụng không được nạp vào bản phát hành. Điều kiện biên tập trước phát hành gồm thứ tự ổn định, không trùng mã, không chứa liên kết theo dõi, không yêu cầu bí mật, giá trị phân biệt được với nhau, mỗi câu có đường từ chối và mỗi lựa chọn có kết quả xác định. Ví dụ R1 cần đổi “Chưa trả” thành “Được yêu cầu trả nhưng chưa chuyển” và “Mới hỏi giá” thành “Chỉ hỏi giá, chưa có yêu cầu trả”. Với S1 có cả nhập và gửi, nêu chọn mức lộ cao nhất hoặc thiết kế thêm phương án kết hợp. Nếu câu có thể có nhiều hành động độc lập như G1, tách từng yêu cầu hoặc thêm chọn nhiều ở ấn bản API sau. Không dùng checkbox trước khi có quy tắc loại trừ, kiểm thử tổ hợp và cách giải quyết xung đột.

### 4.3. Bốn kho cần tách

1. **Bộ câu hỏi** lưu điều kiện và lựa chọn. Chỉ dữ liệu đã công bố đúng phiên bản được cấp cho bộ chọn. Các câu không nhúng địa chỉ liên hệ chưa kiểm chứng.
2. **Thẻ hướng dẫn và nguồn** lưu hành động, điều kiện, đối tượng, câu được phép nói, đoạn đối chiếu, băm nội dung, tổ chức, ngày rà, phạm vi Việt Nam và hạn. Không lấy tên miền uy tín để bảo đảm mọi khẳng định. Không suy từ một thẻ tương tự rằng sự việc đã xảy ra.
3. **Ngữ cảnh phiên riêng** lưu mã đã xác nhận, dấu rút, cách xác nhận, lần thao tác và phiên bản. Không đưa hội thoại thô vào KB, kho vector chung hoặc nhật ký. Nếu người dùng không đồng ý đóng góp, vẫn được dùng đầy đủ chức năng cá nhân.
4. **Danh sách thiếu kiến thức** chỉ nhận sự kiện tổng hợp đã lọc theo quyền. Ví dụ nhiều người chọn “Khác” cho J1. Biên tập viên soạn ứng viên mới từ ví dụ giả lập, hai người rà nghĩa, gắn nguồn, thử đối chứng, duyệt và phát hành. Không lấy một câu tự khai làm mẫu đúng chung cho mọi người.
