# Đầu vào Agent và hợp đồng EXPLAIN tối thiểu

[Spec](spec.md) · [Chính sách tiết kiệm](budget.md) · [Schema gói gửi](request.schema.json) · [Ca kiểm](cases.json)

## D1 · Phân lớp dữ liệu

Agent ở đây gồm bộ chọn bước, bộ đọc kho và bộ ghép mẫu cục bộ. Provider chỉ được đề xuất thứ tự ý và cách trình bày ở bước EXPLAIN. Chọn schema bằng phiên bản được backend ghim. Trường lạ trong dữ liệu gửi phải bị từ chối.

| Khối nội bộ | Nguồn và trường | Dùng ở đâu | Được gửi mô hình |
|---|---|---|---|
| Quyền | chủ xác thực, assessment, trạng thái, giờ hết hạn, revision, lựa chọn lúc tạo và hiện tại | Kiểm trước đọc, gửi và trả | Không |
| Kỹ thuật | P1, level, route, mode, coverage, policy, phiên bản và nhãn trạng thái | Giữ cảnh báo, chọn ý còn thiếu | Chỉ mã giới hạn được phép |
| Quan sát | E-ID, nguồn, snapshot, locator, mã nghĩa từ B0, polarity và phiên bản detector | Xác minh mệnh đề tại chỗ | Mã nghĩa và bí danh theo lần gọi |
| Tự khai | context_code, YES/NO/UNKNOWN, origin, revision, channel, is_new_event | Chọn câu và hướng dẫn | Chỉ mã nghĩa YES hợp lệ đã cho phép và bí danh |
| Trạng thái hỏi | limit, issued, pending, confirmed, missing, stop_reason, expires_at | Quyết định còn hỏi hay không | Không |
| Quyết định | winning_rule, matched_rules, action_id, required_safety, required_claims, limits | Khóa hành động và căn cứ | Chỉ action_id, danh sách ý hợp lệ, mã bắt buộc, giới hạn |
| Tri thức | release, epoch, lookup, guide_match, dependencies, rights, template_id, pattern_id | Chọn mẫu, kiểm nguồn, quyết định gửi | Không đưa tài liệu vào EXPLAIN. MATCH, HINT và lỗi đều chặn gửi |
| Chi phí | feature flag, quota, price_version, circuit_state, reservation, deadline | Quyết định và ghi sổ | Không |
| Trình bày | locale đã hỗ trợ, styles có thể dùng, concise | Chọn mẫu, kiểm đầu ra | Chỉ locale và danh mục style hợp lệ |

`allow_explain` và quyền sử dụng dữ liệu phải cùng đạt. Đồng ý đóng góp không cấp quyền gửi ngoài. Không đưa URL, tên miền, HTML, số tiền, tên người, lịch sử, ID thật, hash có thể liên kết, trích đoạn thô, vector, prompt log hoặc điểm vào gói gửi. Thông tin nhạy cảm xuất hiện trong đầu vào tự do phải được xử lý trước truy vết. Dùng mã đã duyệt, không dùng LLM để tóm tắt văn bản trước khi gọi LLM khác.

## D2 · Ví dụ dữ liệu riêng trước khi chiếu

Ví dụ tổng hợp rút gọn. Các tham chiếu có nghĩa trong phạm vi một assessment. Đối với ca này giả định kho biên tập chuyên biệt chưa phát hành, mẫu cơ bản vẫn có và ca thuộc nhánh thử V1.

```json
{
  "assessment":"A17","snapshot":"S17","revision":3,
  "p1":"0.58","level":"MEDIUM","route":"VERIFY","state":"COMPLETED",
  "stop_reason":"SUFFICIENT_EVIDENCE","lookup":"MISS","guide_match":false,
  "observations":[{"eid":"E02","meaning":"DELIVERY_FEE","verified":true}],
  "confirmed":[{"turn":"T3","code":"CTX_R03","value":"YES","channel":"PRIVATE"}],
  "action":"PROTECT","limits":["IDENTITY_UNVERIFIED"],
  "required":["T3"],"locale":"vi","styles":["SHORT","GUIDED"]
}
```

Trong phiên bình thường chỉ cần B01 và căn cứ đã xác nhận. Mặc định trả cục bộ. Gói L2 trong spec minh họa đúng ca trên khi đã vượt mọi cửa gửi của một thử nghiệm được duyệt. Không suy quyền gửi từ bản JSON rút gọn.

## D3 · Từ điển được phép qua ranh giới

| Nguồn đã kiểm | meaning chuyển đi | Điều kiện cấm |
|---|---|---|
| E-ID PAY thuộc nhóm giao hàng | DELIVERY_FEE | Không xác minh được nhóm hoặc vị trí |
| E-ID SECRET | PAGE_SECRET_REQUEST | Câu phủ định, ví dụ khuyến cáo |
| E-ID INSTALL | PAGE_INSTALL_REQUEST | Chưa đủ chứng cứ về kênh |
| CTX_R01=YES | PRIVATE_PRESSURE | Chỉ đọc lại thời hạn trang |
| CTX_R03=YES | PRIVATE_CODE_REQUEST | UNKNOWN, skip, đề xuất chưa xác nhận |
| CTX_R06=YES | PRIVATE_INSTALL_REQUEST | Sửa thành NO hoặc chưa rõ kênh |

Các mã còn lại giữ cục bộ ở bản đầu. Nếu ý bắt buộc nằm ngoài danh mục thì trả mẫu. Không tự loại ý để vừa giới hạn. Gói vi-1 cho tối đa ba claim và tối thiểu một OBSERVED có E-ID còn quyền. Chuyển ánh xạ nội bộ `E02 → E1, T3 → F1`. ID gói C1, C2 do server cấp lại từ 1 cho từng lần, không dùng số thứ tự thật của lịch sử. Bảng bí danh lưu tạm trong bộ nhớ cùng revision, không gửi đi, không ghi vào trace. Xóa ngay khi kết thúc, mất ánh xạ thì bỏ phản hồi.

## D4 · Quy tắc biên dịch gói

1. Kiểm D1 và quyền trên từng ý. Loại dữ liệu ngoài danh mục. Ý bắt buộc thiếu quyền khiến cả ca dùng mẫu. Tách nghĩa của lời khai và quan sát dù cùng chủ đề. Không suy thông tin còn thiếu từ kết quả RAG.
2. Chọn ý bắt buộc trước, sau đó ưu tiên ý về hành động, bằng chứng giới hạn phạm vi và thứ tự mã cố định. Nếu không có hai cách diễn giải hợp lệ khác nhau có giá trị thử, dừng tại chỗ. Ví dụ một ý, một style có thứ tự duy nhất thì không gửi.
3. Xác minh schema đóng và kiểm liên trường. Các ID và ref duy nhất, đúng loại E/F, required_claims là tập con, đủ ý an toàn và đủ giới hạn. Không gửi trường rỗng ngoài hợp đồng. Đếm token trên cả chỉ dẫn và JSON bằng bộ đếm đúng model đã ghim, dùng mẫu nếu không xác định được.
4. Dùng chỉ dẫn cố định L2 và một đối tượng dữ liệu. Tắt lịch sử, công cụ và cơ chế thử lại. Đầu ra phải đúng enum, tập con, hành động, style và danh sách bắt buộc. Từ chối mã lặp, mã sai phiên, mã chưa cấp hoặc giới hạn không khớp.
5. Ghép câu bằng từ vựng nội bộ, ánh xạ về E-ID và fact hiện hành, kiểm lại quyền và tính toàn vẹn. Phản hồi đến sau xóa hoặc đổi revision không được lưu. Nếu E-ID đã mất, không trả lời cũ. Không dùng raw output làm cache dùng chung.

## D5 · Đầu ra không phụ thuộc provider

Với cùng ca trên, đường cục bộ và đường V1 đều phải giữ nguyên thông điệp chính. “Dừng nhập hoặc chia sẻ mã. Bạn cho biết người gửi yêu cầu mã xác nhận. Trang có yêu cầu nộp phí giao lại [E02]. Chưa xác nhận được bên thu phí.” Nếu chỉ còn một lời khai hợp lệ, bỏ mệnh đề về trang. Khi không có bằng chứng quan sát còn hiệu lực, không gửi ngoài. Lời khai vẫn phải mang nhãn tự khai.
