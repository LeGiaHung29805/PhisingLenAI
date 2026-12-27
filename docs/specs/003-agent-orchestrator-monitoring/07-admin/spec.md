# 07 · Quản trị, phân quyền và hợp đồng cần bổ sung

**VN-SCOPE-7.1 · HOLD** · Đã lập [hàng đợi 94 cặp](../../../../eval/agents/vn_scope7_1/review-queue.md) với 79 cặp trượt và 15 cặp chỉ sai ở lượt đầu hoặc giữa. Báo cáo ngoại tuyến chỉ chứa hội thoại tổng hợp. Xem lại nguồn phải kiểm quyền tại thời điểm chốt và epoch. [Thử thu hồi](../../../../eval/agents/vn_scope7_1/revocation.json) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Diễn tập U04 với 20 trace](vn71-u04.md) · [Kiểm ranh giới quyền và phân trang](../06-monitoring/vn71-operations.md)

**VN-SCOPE-7 · HOLD** · Hai trang so sánh ngoại tuyến, 88 cặp cần rà và hai phiếu chấm mù, mỗi phiếu 708 mẫu. Chỉ dùng dữ liệu mô phỏng. [Công cụ xem lại](../../../../eval/agents/vn_scope7/inspect_cases.py) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · Hai trang so sánh cục bộ và 719 mẫu chấm mù cho mỗi người. Chưa có nhãn người chấm. Quyền rà căn cứ tách khỏi quyền xuất bản, chưa nối giao diện quản trị thật. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md)

**VN-SCOPE-5 · HOLD** · Đã dựng trang tra cứu theo cặp và hai phiếu chấm ẩn tên phiên bản cho 662 mẫu. Phiếu mới tạo còn trống, chưa có quyền duyệt tự động. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**VN-SCOPE-4 · HOLD** · Phiếu mù và trace kỹ thuật có phạm vi quyền riêng. Chưa nối dashboard. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · Không cấp quyền xuất bản theo điểm tương đồng. [Trạng thái nguồn](../../../../eval/agents/vn_scope3/rag.md) · [Chấm độc lập](../../../../eval/agents/vn_scope3/blind.py) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

Đã kiểm tra từ chối vai trò AUDITOR khi không sở hữu phiên trên API thử. [P0 và hạ tầng sau đối chiếu VinUni](../06-monitoring/p0-vinuni.md)

[Phạm vi quyền và audit khi chuyển lên hạ tầng](../06-monitoring/vinuni-infra.md). Bản thử VN-SCOPE-1 không cấp quyền đọc lời khai hay xác nhận thay cho admin.

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Trace và cảnh báo](../06-monitoring/spec.md) · [OpenAPI gốc](../../v4.1/ENG02_OpenAPI_v4.1.json) · [Hợp đồng 002](../../002-hax-postgresql-handover/contracts/api.md) · [SQL gốc](../../002-hax-postgresql-handover/database/001_schema.sql)

## A1 · Danh mục quyền tối thiểu

“Admin” là khu vực làm việc. Cấp quyền theo thao tác cho bảy vai hiện có. Kiểm ở backend với tài khoản ACTIVE, phạm vi môi trường và mục đích hợp lệ trên từng yêu cầu, kể cả liên kết trực tiếp, tải tệp và tiếp tục trang. Vai không liệt kê bị từ chối mặc định. Tài khoản nhiều vai vẫn chịu ràng buộc tách người soạn, duyệt và phát hành.

| Màn hình theo 002 | Ai được xem | Ai thao tác và bằng chứng cần lưu |
|---|---|---|
| A01 Tổng quan | SUPPORT, AUDITOR | Chỉ đọc. Hiện tập lọc, thời điểm, độ phủ và số liệu thiếu |
| A02 Người dùng | SUPPORT tìm mã đã che theo phiếu hỗ trợ, RELEASER quản lý, AUDITOR xem audit | RELEASER đổi trạng thái hoặc vai, kiểm revision, lý do và audit. Cấm tự nâng quyền, cấm vô hiệu người phát hành cuối. Đổi quyền làm mất hiệu lực phiên đặc quyền cũ |
| A03 Trace | SUPPORT theo phiếu, AUDITOR theo mục đích kiểm toán | Chỉ đọc đã che. Ghi cả truy cập thành công và bị từ chối. Không có nút sửa điểm hay gọi lại |
| A04 Nguồn | KB_EDITOR, KB_REVIEWER, RELEASER | Editor đăng ký, reviewer kiểm quyền, releaser kích hoạt. Lưu hash và hạn |
| A05 Tri thức | Ba vai KB ở A04, AUDITOR đọc lịch sử | Editor soạn, reviewer duyệt khác tác giả, releaser khác người duyệt phát hành, rút hoặc quay lui. Duyệt lại khi hash đổi |
| A06 Phản hồi | SUPPORT, KB_REVIEWER | Nhận, xác minh, đóng, từ chối hoặc chuyển nháp. Lưu target, người xử lý và lý do. Không tự tạo nhãn hoặc hướng dẫn |
| A07 Mô hình | ML_ENGINEER, AUDITOR, RELEASER xem hồ sơ cần duyệt | Kỹ sư đề xuất, releaser chuyển bản đủ bằng chứng. Tách quyền đổi lưu lượng khỏi quyền đề xuất |
| A08 AgentOps, LLMOps | SUPPORT, AUDITOR | SUPPORT nhận sự cố, RELEASER cô lập phiên bản qua điều khiển riêng có lý do. Không cấp quyền đọc raw prompt |
| A09 Thẻ ngữ cảnh | KB_REVIEWER, RELEASER | Reviewer duyệt hoặc từ chối, releaser xuất bản hoặc thu hồi. Chỉ thấy nhóm mã qua ngưỡng, không truy về chủ |
| A10 Lịch thu thập | KB_EDITOR, KB_REVIEWER, RELEASER | RELEASER bật hoặc dừng job nguồn cho phép. Xem lần chạy, phát hiện trùng và lỗi. Không tự xuất bản |
| A11 MLOps | ML_ENGINEER, AUDITOR | Đọc run, phiên bản và lát cắt tổng hợp. Không tự đọc trace cá nhân |
| A12 Báo cáo | AUDITOR, nhóm ML chỉ xem phần MLOps | AUDITOR yêu cầu bản tổng hợp đã che. Dịch vụ ghi audit khi tạo và tải. Không cấp quyền sửa nghiệp vụ |
| Nhật ký kiểm toán | AUDITOR | Chỉ đọc theo phạm vi và thời gian. Không sửa, xóa hoặc duyệt thay người khác |

USER chỉ xem lượt của mình qua giao diện người dùng và nhận mã hỗ trợ. Không có quyền admin kể cả khi biết trace_id. Với tài khoản nhiều vai, ghi vai thực hiện trong audit. Đề xuất thay đổi cấp RELEASER cần một RELEASER thứ hai xác nhận ngoài phiên yêu cầu. Khởi tạo người phát hành đầu tiên theo quy trình quản trị danh tính riêng trước khi bật chức năng cấp quyền.

## A2 · Luồng điều tra một sự cố

1. Từ tổng quan chọn môi trường, cửa sổ 1 giờ, 24 giờ, 7 ngày hoặc tùy chỉnh tối đa 7 ngày. Thẻ số liệu cho phép mở đúng danh sách bên dưới, giữ bộ lọc khi quay lại. Nhãn mô phỏng luôn hiện ở dữ liệu demo. Không trộn môi trường chưa biết.
2. Nhập mã tra cứu chính xác hoặc lọc theo stage, route, mode, version, trạng thái, lý do, lookup, lỗi guard và độ trễ. Không tìm theo URL, email, nội dung câu trả lời. Chọn mục đích và mã phiếu đã cấp trước khi xem chi tiết. Không đặt mã phiếu hoặc lý do tự do vào URL.
3. Danh sách hiện thời gian, mã rút gọn, trạng thái, bước cuối, mode, route, p95 của nhóm ở tiêu đề và thời lượng riêng mỗi dòng. Có bộ lọc “Chưa có assessment”. Bảng chi tiết gồm dòng thời gian, cây bước cha/con, bản ghim và phần quyết định. Hiển thị lý do bỏ qua, câu đã phát theo mã, revision, mã nguồn trích, epoch, trạng thái gửi, token/chi phí biết được, mẫu dự phòng và kết quả cuối.
4. Cho đối chiếu hai trace đã che trong cùng phạm vi quyền để tìm khác biệt policy, release, độ phủ, route và thời gian từng bước. Không nối hai người dùng. Khi một trace không còn quyền, chặn đối chiếu. Sao chép mã hỗ trợ riêng, không có chức năng sao chép toàn bộ payload.
5. SUPPORT mở phiếu xử lý gắn mã lỗi, release và ảnh hưởng tổng hợp. Chỉ chuyển đến màn hình có quyền, yêu cầu RELEASER xử lý nếu cần. AUDITOR xem lịch sử thay đổi và đối soát. Ghi cả lần mở chi tiết, so sánh, nhận việc và kết luận. Không chạy lại suy luận từ dashboard. Replay chỉ trong môi trường đánh giá với fixture đã lọc.
6. Không có dữ liệu hiển thị “Không có lượt trong phạm vi”. Thiếu quyền ẩn chi tiết, dữ liệu trễ hiện thời điểm cuối, thiếu span hiện “Thiếu sự kiện”, chưa biết giá hiện “Chưa xác định”. Hỗ trợ bàn phím, focus khi đóng khung chi tiết, danh sách thu gọn ở 360 px và phân biệt lỗi bằng chữ bên cạnh màu.

## A3 · Hợp đồng đọc và điều khiển

Các đường dẫn sau tính từ `/api/v1/admin`. Chỉ dòng đầu đã có trong OpenAPI v4.1 ở nhóm giám sát. Các dòng khác là thiết kế kế thừa 002 hoặc đề xuất mới. [Dịch vụ hiện tại](../../../../src/phisinglenai/api/main.py) mới công bố health.

| Method và path | Yêu cầu | Kết quả |
|---|---|---|
| GET `/monitoring/traces/{id}` | ID chính xác, mục đích và phiếu trong header đã kiểm | Trace v4.1 và đề xuất mở rộng ở A4. Trả cả lỗi trước P1 |
| GET `/monitoring/summary` | view=engine, agent, knowledge, llm, safety hoặc mlops và tập lọc | Số lượng, tỷ lệ, mẫu số, phân vị, chỉ báo chất lượng dữ liệu |
| GET `/monitoring/traces` | Bộ lọc A2, cursor, limit | items đã che, next_cursor, thời điểm cố định của trang đầu |
| GET `/agentops`, `/llmops` | cohort, variant, release, model, prompt | Từ điển M2, đơn vị đo, số thiếu và độ phủ |
| GET `/audit-events` | action, actor_ref, result, resource_ref, thời gian và cursor | AUDITOR đọc sự kiện đã lược, tách khỏi trace nghiệp vụ |
| GET `/monitoring/incidents` | mức, trạng thái, môi trường, phiên bản | Danh sách sự cố, số lần lặp, chủ xử lý, thời điểm đầu/cuối |
| POST `/monitoring/incidents/{id}/transition` | state, expected_revision, reason_code, ticket_ref, idempotency_key | SUPPORT nhận, RELEASER ghi giảm thiểu và đóng theo M3. Trả revision mới |
| POST `/monitoring/controls` | scope LLM hoặc RAG, enabled, current_version, reason, ticket_ref, idempotency_key | RELEASER tắt riêng hoặc mở lại khi có tham chiếu nghiệm thu. Không sửa P1 |
| POST `/monitoring/exports` | AUDITOR, bộ lọc tổng hợp, view, purpose, ticket_ref, idempotency_key | 202, export_id và expires_at. Không nhận danh sách trường tùy ý |
| GET `/monitoring/exports/{id}` và `/monitoring/exports/{id}/download` | Đúng người yêu cầu, kiểm lại quyền và hạn | Trạng thái PENDING, READY, FAILED hoặc EXPIRED. Chỉ tải báo cáo khi READY |

Gửi `X-Access-Purpose` theo danh mục SUPPORT_CASE, INCIDENT, AUDIT hoặc QUALITY_REVIEW và `X-Ticket-Ref` là mã đã xác thực cho truy cập đặc quyền. Kiểm quyền sở hữu phiếu hoặc phạm vi audit. `Cache-Control: no-store`. Khoảng giờ UTC bắt buộc với danh sách. Sắp giảm theo (created_at,id), cursor opaque gắn người, quyền, bộ lọc và as_of, mặc định 20, tối đa 100. Đổi lọc phải lấy trang đầu. Truy vấn chạm trần 2.000 bản ghi nguồn đánh dấu partial và đề nghị thu hẹp, không quảng bá tổng cục bộ thành tổng hệ thống.

Ví dụ kết quả tổng hợp đề xuất cho ba lần thử ở môi trường mô phỏng.

```json
{
  "env":"demo","view":"engine","as_of":"2026-12-24T10:00:00Z",
  "window":{"from":"2026-12-24T09:00:00Z","to":"2026-12-24T10:00:00Z"},
  "coverage":{"observed":3,"expected":3,"partial":false,"stale":false},
  "metrics":[
    {"id":"http_5xx","numerator":1,"denominator":3,"value":0.333333,"unit":"ratio"},
    {"id":"llm_timeout","numerator":0,"denominator":0,"value":null,"unit":"ratio"}
  ],
  "warnings":["LOW_VOLUME"]
}
```

Lỗi dùng Error v4.1 gồm `code, message_vi, trace_id, retryable`. Thiếu đăng nhập 401, sai vai 403, ngoài phạm vi hoặc không tồn tại 404, revision/hash/key không khớp 409, bản xuất hết hạn của chủ 410, sai bộ lọc 422, quá quota 429, kho audit đặc quyền không ghi được 503. Không phản chiếu chuỗi đầu vào.

## A4 · Khoảng cách cần khép trước khi nối giao diện

| Hiện có | Bổ sung đề xuất và test tương thích |
|---|---|
| Trace.stages yêu cầu duration_ms, llm_calls tối đa một phần tử | Giữ stages cho bước đã kết thúc có thời lượng. Bổ sung events cho STARTED, thời lượng null, quan hệ cha/con, attempts, coverage, partial và send_evidence. Trace phiên bản mới có llm_calls tối đa hai quyền logic, kèm slot, revision, cap và trạng thái. Không ép bản mới vào v4.1. Vi phạm gửi lặp hiện bằng bộ đếm và cảnh báo, không cắt mất sự kiện |
| Start có deep_check và resume_session_id. Answer đã có replaces_turn_id dù bảng 002 ghi còn thiếu | Tái sử dụng, kiểm phiên thuộc assessment và lượt thay thế còn hiệu lực. Bổ sung issued_count, confirmed_count, pending_question_id, session_route và mã từ chối. Thêm POST `/api/v1/phishing/verify/end` để dừng khi không có câu chờ, cùng quy tắc revision và khóa |
| Assessment và Session yêu cầu p2_shadow, cho phép null. Citations dạng chuỗi | Trả null cho người dùng, tách điểm nghiên cứu sang báo cáo được phép. Dùng mã chuỗi ánh xạ đến nguồn nội bộ, không đưa nguyên bản ghi SQL ra ngoài |
| DELETE phiên chưa mô tả khóa. Publish thiếu reason. Decision của context chưa có version/key | Bổ sung Idempotency-Key cho DELETE, reason cho publish, current_version và idempotency_key cho quyết định. Kiểm schema mới và client trước khi bắt buộc trường |
| app.verification_session có turn_count, answer_revision chưa lưu issue chờ | Lưu lịch sử phát, hủy, turn_id, quan hệ thay thế, lý do chọn và dấu xóa phiên. Không suy số đã phát từ số answer |
| app.trace_event và app.audit_event tối thiểu, llm_reservation.sent_count là cam kết | Bổ sung ID chống lặp, liên kết span, bằng chứng gửi độc lập, actor_role, purpose, ticket_ref, result, trace_ref và môi trường. Không thay đổi hoặc xóa lịch sử audit |
| Chưa có nơi lưu đầy đủ epoch, phụ thuộc nguồn, sổ đóng góp, cảnh báo hoặc tệp báo cáo | Thiết kế migration và thời hạn riêng, kiểm đồng thời, thu hồi, mất quyền khi tải và mất liên kết khi xóa trước bật tính năng |

### A09 và A12 · Rà mẫu giúp giảm lượt gọi

Trong màn quản lý tri thức, thêm hàng chờ “Tình huống chưa có hướng dẫn” theo kỳ, nhóm công khai và hành động. Chỉ hiện nhóm đã đủ ngưỡng riêng tư. Hiển thị số chủ đủ điều kiện theo khoảng, số lượt thiếu mẫu, lý do dự phòng, ước tính lượt có thể tránh trên cohort tương ứng và ngày rà gần nhất. Không cho mở danh sách người góp hoặc tái dựng lời khai từ đây. Tách lỗi quota khỏi thiếu mẫu chuyên môn.

Editor nhận một nhóm, gắn nguồn, ý được phép nói, ý buộc giữ, slot, ca phải khớp và ca loại. Reviewer xem so sánh trên cùng bộ fixture, thay đổi U01–U03, tỷ lệ nguồn đúng, lần gửi, khoảng chưa xác định và nguy cơ nhận diện. Nếu đạt, releaser ghi lý do rồi phát hành theo version. Màn sau phát hành đối chiếu theo nhóm tương đương và có thao tác rút mẫu. Thay đổi điều kiện hoặc nguồn sau duyệt buộc duyệt lại. Không hiển thị câu trả lời thật của LLM làm bản mẫu.

## A5 · Audit và xuất dữ liệu

Mỗi bản ghi có thời điểm UTC, actor nội bộ theo quyền, vai, hành động, mã tài nguyên đã che, môi trường, mục đích, mã phiếu, lý do theo danh mục, kết quả ALLOW/DENY/ERROR, phiên bản trước/sau nếu đổi và tham chiếu trace. Hành động thay đổi ghi audit cùng giao dịch. Khi bị từ chối ghi riêng ngoài giao dịch thất bại. Nếu không ghi được, chặn đọc chi tiết, tải, xuất hoặc thay đổi đặc quyền. Lỗi dashboard không chặn người dùng nhận kết quả đã lưu hợp lệ.

Chỉ xuất JSON tổng hợp với thời điểm, bộ lọc, đơn vị, độ phủ và số liệu theo nhóm. Ẩn ô dưới 5 chủ và ô bù có thể suy ngược. Không đủ dữ liệu xác minh ngưỡng thì chặn xuất. Loại mọi ID phiên, người, trace, chuỗi tự do và dữ liệu nguồn. Đề xuất hạn tải 15 phút, một lần tải, kiểm quyền và ghi audit trước khi trả, thu hồi ngay khi mất quyền. Ghi hash báo cáo và số dòng để đối soát. Tệp tạm bị hủy khi hết hạn hoặc tải xong.

## A6 · Bàn duyệt kho câu hỏi và phản hồi

KB_EDITOR có ba tab Sự kiện, Câu hỏi và Lời đáp. Mỗi bản nháp có mã, edition, ngôn ngữ, chủ đề, điều kiện được dùng và bị chặn, nguồn, diff với bản trước, người soạn và ngày rà. Tab Sự kiện cho thử câu giả cùng phản ví dụ, không cho mở chat người dùng. Tab Câu hỏi hiển thị hai cách hỏi, lý do, mã từng nút và bản xem trước tác động lên fact, context, lượt còn lại và P2. Tab Lời đáp xem trước SHORT/GUIDED, trạng thái chưa làm, đã làm và lỗi nguồn. Chỉ dùng fixture được phép.

KB_REVIEWER kiểm từng mapping và ý nghĩa hai cách hỏi, ca ngược, mệnh đề bắt buộc, ngôn ngữ và quyền. RELEASER chỉ được công bố cùng gói tương thích sau khi kiểm liên kết và có bằng chứng D01–D08 liên quan. Nếu từ điển đổi nghĩa hoặc xóa lựa chọn đã dùng, phải tạo edition mới. Màn thu hồi hiển thị số câu, guide, thẻ và mẫu phụ thuộc sẽ mất hiệu lực, rồi yêu cầu lý do và xác nhận version. Không cho chỉnh trực tiếp nội dung PUBLISHED. AUDITOR chỉ xem lịch sử thay đổi đã che.

Hàng chờ đóng góp hiển thị thống kê đã đạt điều kiện riêng tư, không mở từng câu, không có liên kết đến người góp. Dữ liệu thử phải phân biệt DRAFT_ONLY với OFFLINE_ONLY. Từ chối thao tác đưa classification hoặc event-evaluation vào chỉ mục ngay cả khi người dùng có vai phát hành.

## Kiểm duyệt SITE-VI-3

Trang chi tiết cho người có quyền hiện dòng thời gian theo revision với nhãn “đang chờ xác nhận”, “đã thay thế”, “đã loại câu cũ”, “dùng mẫu” hoặc “bị chặn gửi”. Hiện trần, slot, căn cứ cho phép theo mã, số gửi thực và phần chưa rõ. Không hiện lời người dùng hoặc nội dung đã xóa. Không có nút chạy lại provider. Thiếu audit thì từ chối truy cập đặc quyền.

Màn hình biên tập chỉ lấy thẻ nháp và ví dụ tổng hợp. So sánh hai phương án, ca phủ định, ca sửa và trạng thái nguồn từng ý. Duyệt độc lập, kiểm quyền sử dụng và hạn trước khi phát hành cùng manifest. Khi thu hồi, xem số mẫu đơn/ghép và cache phụ thuộc bị vô hiệu, thử lại bằng ca giả. Không đưa oracle, trao đổi người dùng hoặc nguồn REFERENCE_ONLY vào bản phát hành.

## SITE-VI-3.1 · [Kiểm soát nguồn](../03-knowledge-rag/vn-reference.md)

Trong bàn duyệt, hiện loại trang, chủ quản, phạm vi mệnh đề, ngày rà, hạn và ảnh hưởng khi rút. Từ chối wildcard, duyệt toàn miền, tự duyệt, thiếu bằng chứng, lỗi audit hoặc quyền đã hết. Trace SUPPORT chỉ thấy mã nguyên nhân và bản ghim. Không cung cấp URL người dùng. Màn hình duyệt 3.1 so hai cách hỏi cạnh nhau, cho xem ca sai giai đoạn và ý bắt buộc bị mất trước khi phát hành.
