# Hợp đồng đầu vào nội bộ của Agent

[Spec](spec.md) · [Bộ luật](rule-base.md) · [Điểm](risk-score.md)

Đơn vị xử lý là một quyết định tại một revision của một assessment. Server dựng lại dữ liệu từ nguồn có quyền sau mỗi thay đổi. Gói này không phải body gửi từ trình duyệt, không phải prompt và không được lưu nguyên khối vào trace.

| Nhóm bắt buộc | Nguồn tin cậy | Ràng buộc và cách xử lý thiếu |
|---|---|---|
| scope | Principal từ lớp xác thực và liên kết owner lúc đọc DB | Chỉ chấp nhận đúng chủ, còn quyền, không xóa. Lỗi dừng trước đọc lịch sử hoặc cache |
| assessment | Bản đã commit | P1 chính xác, level khớp, coverage, mode, route, limit, snapshot và phiên bản. Thiếu P1 dừng |
| observations | B0 và bằng chứng cùng snapshot | Xác minh locator, hash và loại bằng chứng. Lỗi loại từng ý, ghi giới hạn. Không lấy đoạn raw |
| session | Trạng thái server và đồng hồ | Revision tăng đơn điệu, TTL, issued, pending và remaining nhất quán. Không có phiên thì chỉ cho phép quyết định trước hỏi |
| facts | Bản hiệu lực cuối đã xác nhận | Mỗi code một bản, nguồn SELF_DECLARED. Không truyền câu nhập gốc. Thiếu thành UNKNOWN khi xét luật, không đồng nghĩa đã xác nhận UNKNOWN |
| versions | Manifest ghim | policy, bundle, questions, detector, taxonomy, KB, templates, guard. Sai phiên bản chặn dùng nguồn không tương thích |
| options | Tùy chọn lúc tạo và quyền đang có | Hai phía phải cùng cho phép. Không có trường đồng ý nghĩa là tắt tính năng tùy chọn |
| knowledge | Kết quả đọc quyền hạn chế | Có thể OFF hoặc ERROR. HINT chỉ dùng sắp câu, MATCH chỉ khi đã chốt. Không giao raw tài liệu cho Agent |
| delivery | Trạng thái lượt và hạn | Mặc định LOCAL_ONLY. Không được tự đổi cờ bật, khôi phục budget hoặc đổi provider |

## Ví dụ gọi sau khi xác nhận

```json
{
  "scope":{"owner_checked":true,"assessment":"A17","snapshot":"S17","deleted":false},
  "assessment":{"p1":"0.58","level":"MEDIUM","mode":"B3","route":"VERIFY","limit":3,
    "coverage":{"url":true,"dom":true,"text":true}},
  "observations":[{"predicate":"PAY","state":"MATCHED","evidence_ids":["E02"],
    "snapshot_id":"S17","polarity":"AFFIRMED","detector_version":"D1","reason":"DELIVERY_FEE"}],
  "session":{"state":"COMPLETED","revision":3,"issued":["CTX_R03"],"pending":null,
    "remaining":2,"expires_at":"2026-12-25T10:00:00Z","as_of":"2026-12-24T10:05:00Z"},
  "facts":[{"code":"CTX_R03","value":"YES","origin":"SELF_DECLARED","channel":"PRIVATE",
    "event_ref":"private-event-1","turn":"T3","revision":3,"is_new_event":true}],
  "versions":{"policy":"eng02-action-draft-1","bundle":"B3-test","questions":"Q12",
    "detector":"D1","taxonomy":"T1","kb":"KB12","templates":"TPL1","guard":"GR1"},
  "options":{"include_explanation":true,"allow_at_creation":true,"allow_now":true,
    "contribute_context":false,"locale":"vi"},
  "knowledge":{"lookup":"MISS","guide_match":false,"epoch":8},
  "delivery":{"mode":"LOCAL_ONLY","reserved":false}
}
```

Dữ liệu giả trên chỉ dùng kiểm hợp đồng ngoại tuyến. Giả định E02 đã được kiểm cùng snapshot và không có căn cứ định danh. Không dùng bản DRAFT trong runtime.

## Đầu ra tương ứng

```json
{
  "revision":3,"action_id":"PROTECT","winning_rule":"A01","matched_rules":["A01","A06"],
  "required_safety":["SECRET"],"claim_refs":["E02","T3"],
  "limits":["IDENTITY_UNVERIFIED"],"next_question":null,
  "stop_reason":"SUFFICIENT_EVIDENCE","served_by":"LOCAL_COMPOSE",
  "send_count":0,"p2_shadow":"0.76"
}
```

Cảnh báo P1 vẫn MEDIUM. Giới hạn chưa xác nhận danh tính của tổ chức là giới hạn diễn đạt. Nó không làm mất căn cứ rõ ràng cho hành động bảo vệ. P2 chỉ chuyển qua kênh nghiên cứu. Trước trả người dùng bỏ trạng thái nội bộ và ánh xạ mỗi ý về bằng chứng được phép. Nếu chạy thử V1 trên cùng dữ liệu, phải được cấp quyền thử riêng, loại trường riêng và chiếu theo hợp đồng provider trước khi gửi.

## Mở rộng cho QB-VI-2

Thêm `question_edition` và `response_edition` vào versions, `effective_context` là danh sách tối đa 11 khóa CONTEXT cho QB-VI-2 hoặc 35 cho [SITE-VI-3](site-questions.md) gồm key, value, event_id, revision và origin. Mỗi khóa chỉ lấy một head còn hiệu lực của session. Danh sách facts vẫn tối đa bảy CTX. Candidate chưa xác nhận, issue bỏ qua và tombstone không vào cả hai danh sách. effective_context chỉ dùng để chọn câu, giới hạn và lời khuyên theo giai đoạn. Không gửi sang provider. Nếu một giá trị bắt buộc cho diễn giải mà hợp đồng ngoài không hỗ trợ thì ghép tại chỗ.

## Phản ví dụ tối thiểu

| Thay đổi so với ca trên | Kỳ vọng |
|---|---|
| E02 thuộc S18 | Bỏ claim trang, giữ cảnh báo do lời khai đúng phiên, 0 gửi ngoài |
| T3 chưa xác nhận | Không có SELF_DECLARED hiệu lực, P2 null, không kết luận có yêu cầu riêng |
| Có hai T3 khác giá trị cùng revision | Từ chối ghi, yêu cầu tải lại. Không lấy bản thuận lợi hơn |
| Tắt allow_now sau khi mở | Giữ xử lý cục bộ dù lúc tạo có bật |
| Thu hồi KB12 khi tác vụ chờ | Vô hiệu kết quả phụ thuộc và dùng mẫu độc lập nếu còn quyền |
| Chủ phiên khác dù cùng URL | Dừng trước nạp observations, facts, knowledge và cache |
