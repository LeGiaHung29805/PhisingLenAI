# Hồ sơ căn cứ trước khi diễn giải

[Đầu vào vi-1](inputs.md) · [Đường lấy dữ liệu](../03-knowledge-rag/context-retrieval.md) · [Dự phòng](fallback.md)

## G1 · Agent đọc gì trước khi LLM được xét

Đề xuất thành phần `agents/context_builder.py` thu thập dữ liệu theo năng lực chỉ đọc của phiên. Thứ tự gọi không do mô hình quyết định. Kết quả là bản tạm trong bộ nhớ, không dùng nó làm log hoặc làm cache chung.

| Nguồn gọi | Khóa tra bên server | Trường đi tiếp và điều kiện dừng |
|---|---|---|
| read_assessment | owner, assessment_id | P1, level, snapshot, mode, giới hạn, release. Từ chối nếu chưa ghi hoặc sai chủ |
| read_current_context | owner, assessment_id, session_id, revision | Các head đã xác nhận còn hiệu lực, nguồn và dấu xung đột. Sai phiên bản dừng và đọc lại |
| resolve_evidence | snapshot_id, tập E-ID từ luật | Mã nghĩa, locator đã kiểm, polarity, phiên bản. Gỡ ý không bám được ảnh chụp |
| resolve_guide | release, locale, scope, action, flags, context | Claim có quyền, vị trí đoạn và điều kiện chặn. Bỏ hướng dẫn trước hành động nếu đã hoàn tất |
| rank_context_cards | release, epoch, scope, Y, NO, UNKNOWN | Tối đa 5 thẻ định danh đã lọc, HINT chỉ dành cho chọn câu. Không trả hồ sơ người từng góp |
| resolve_response | action, required_safety, limits, style, usage_stage | Mẫu đã duyệt, trạng thái hoàn tất và cảnh báo phải giữ |
| project_for_explain | Gói vừa kiểm, cờ quyền hiện tại và ngân sách | Chỉ phát sinh khi chốt đủ điều kiện theo [trần từng bản](two-calls.md). Không có đường dẫn từ LLM tới PostgreSQL |

Đọc lại ít nhất quyền, revision, deletion và epoch ngay trước phát. Nếu bước chậm làm gói hết hạn thì bỏ bản tạm. Không trả kết quả từ hai revision. Khóa kỹ thuật gói tạm gồm assessment, revision, release và epoch. Không cho controller tự cung cấp danh sách căn cứ chưa được kiểm.

## G2 · Từ dữ liệu DB đến câu trả lời

Ví dụ giả có cùng một khoản phí. Lời ghi tại web là OBSERVED, lời người dùng là SELF_DECLARED, thẻ là KNOWLEDGE. `source_ref` dưới đây chỉ là mã minh họa, không có quyền phát hành thật.

```json
{
  "scope": "DELIVERY",
  "revision": 4,
  "action_id": "VERIFY_CHANNEL",
  "evidence": [{"ref":"E02","meaning":"DELIVERY_FEE","snapshot":"S17"}],
  "facts": [{"ref":"T1","key":"CTX_R01","value":"YES"},{"ref":"T2","key":"CTX_R02","value":"YES"}],
  "context": [{"ref":"T3","key":"PAID","value":"PARTIAL"}],
  "knowledge": {"release":"KB12","epoch":8,"lookup":"MATCH","card":"C01","guide":"G06","source_ref":"SRC-DEMO-01"},
  "render": {"required":["PART_PAID","PRESS"],"exclude":["PAY_BEFORE_ONLY"],"status":"APPROVED_TEMPLATE"},
  "provider_request": null
}
```

Giả định phiên đã COMPLETED và các quyền còn hiệu lực. Tra C01 được vì nhóm giao hàng và R01, R02 khớp. G06 chỉ dùng cho phần tách bằng chứng thu phí và thúc ép. Hướng dẫn phải đến từ mệnh đề có quyền, không được suy từ tần suất thẻ. Bước đã trả một phần do T3 quyết định. Loại câu khuyên như thể chưa thực hiện khoản nào. Dữ kiện người dùng không được dẫn dưới tên nguồn công khai.

> Bạn cho biết đã trả một phần. Tạm dừng khoản tiếp theo và kiểm tra lại giao dịch. Trang có yêu cầu thu phí giao hàng [E02]. Bạn cũng cho biết người gửi giục làm ngay. Hãy đối chiếu yêu cầu qua một kênh độc lập.

Nếu rút T3 trong phiên còn mở trước chốt, loại PART_PAID và tính lại hướng dẫn. Nếu rút T2 thì C01 cũng mất điều kiện. Rút T1 làm mất cả C01 và G06. Nếu nguồn SRC-DEMO-01 bị thu hồi thì bỏ mệnh đề dẫn từ nguồn đó, vẫn giữ T3 và E02 độc lập nếu còn quyền. Không gửi phần còn lại sang LLM để tìm nguồn thay.

## G3 · Trường hợp LLM thực sự nhận ngữ cảnh

Lấy [gói A17](inputs.md) khi không có thẻ phù hợp, không có khung chuyên biệt đủ và phép thử V1 đã được cho phép. Quy tắc ánh xạ đã phát hành là kho ý nghĩa cố định cho model. Trong chỉ dẫn tĩnh theo prompt_version, cung cấp từ điển sáu mã D3 với định nghĩa tiếng Việt, loại nguồn, cảnh báo và giới hạn diễn đạt. Chỉ dùng định nghĩa đã duyệt cho xử lý ngoài. Không nhúng ví dụ người dùng cũ. Dữ liệu riêng mỗi lần gọi là JSON theo [schema vi-1](request.schema.json). Chỉ dẫn tĩnh và gói đều tính vào ngân sách token.

| Trường trong kho | Sau kiểm quyền | Ý nghĩa model được phép sử dụng |
|---|---|---|
| E02 và dấu PAY có nhóm giao hàng | C1, E1, OBSERVED, DELIVERY_FEE | Trang yêu cầu phí giao hàng, không xác minh bên thu |
| T3 đang hiệu lực, R03=YES riêng | C2, F1, SELF_DECLARED, PRIVATE_CODE_REQUEST | Người dùng cho biết người liên hệ xin mã hoặc mật khẩu |
| A01 của Rule Base | PROTECT và required_claims=[C2] | Cảnh báo bảo vệ cố định, không hạ mức, không tự chọn hành động |
| Thiếu căn cứ định danh | IDENTITY_UNVERIFIED | Không khẳng định danh tính |
| RELATION, PAID, ORDER, VISIT và các mã hỗ trợ khác | Giữ cục bộ | Không chuyển theo vi-1. Nếu bắt buộc cho câu trả lời thì dùng mẫu |

LLM chỉ trả lựa chọn kiểu hiển thị và ID có sẵn. Backend tra ngược C2 thành đúng lời khai của phiên này, C1 thành E02 hiện tại. Không cho model tạo trường source, SQL, truy vấn hay điểm mới. Với câu chốt có MATCH dùng nguyên hướng dẫn đã duyệt và không gửi đi. Chỉ thay prompt hoặc mở thêm loại dữ liệu sau khi có bản schema, đánh giá quyền nguồn và kiểm rò mới.

## G4 · Kiểm được ngữ cảnh nào thực sự tạo ra câu nào

Mỗi ý hiển thị có liên kết nội bộ `claim_instance → {kind, id, revision_or_release, slot_id, policy_version}`. Ví dụ “đã trả một phần” cần T3=PARTIAL, “trang yêu cầu thu phí” cần E02 còn truy được, chỉ dẫn kiểm tra giao dịch cần policy hoặc guide còn quyền. Kiểm quan hệ trước khi hiển thị và mỗi lần đọc lại. Trace công khai cho hỗ trợ chỉ ghi số ý đã kiểm, mã quy tắc, nguồn đã che và lý do loại bỏ. Không ghi toàn bộ hồ sơ căn cứ.
