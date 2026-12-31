# Ngữ cảnh người dùng trong PostgreSQL

[Phạm vi thử PostgreSQL sau VN-SCOPE-2](../06-monitoring/p0-vinuni.md) chỉ thực hiện một phần hợp đồng dưới đây ở nhánh backend riêng.

[Kho nghiệp vụ](stores.md) · [Đường nạp ngữ cảnh](context-retrieval.md) · [Question Bank](../02-agent-rules-risk/question-bank.md) · [SQL nền](../../002-hax-postgresql-handover/database/001_schema.sql)

## 1. Điều gì được lưu

Một người mở hai website có hai assessment độc lập, kể cả cùng tên miền. Chỉ ghép ngữ cảnh từ cùng chủ, assessment, session và phiên bản. Người dùng có thể quay lại phiên đang mở, xem câu đã xác nhận, bổ sung, sửa, rút hoặc xóa. Với v4.1 và QB-VI-2, sau chốt lịch sử chỉ đọc. Không cho lời khai mới âm thầm đổi bản đã trả. Muốn kiểm tra lại phải tạo lượt mới và tự xác nhận lại thông tin liên quan.

Phân biệt ba mục đích ở giao diện. **Lưu trong lượt kiểm tra** để người dùng xem lại và Agent tiếp tục đúng bước. **Đóng góp mẫu** mặc định tắt, chỉ tổng hợp mã đủ điều kiện. **Cho phép diễn giải ngoài** mặc định tắt, chỉ chuyển các ý có quyền. Không suy đồng ý mục này từ mục khác. Trước xác nhận hiện “Chỉ lưu lựa chọn đã xác nhận trong lượt này. Bạn có thể rút lại khi phiên còn mở hoặc xóa ngữ cảnh.” Nếu từ chối ghi thì không gửi thao tác confirm và không dùng lời chưa xác nhận làm căn cứ.

## 2. Các bảng cần bổ sung

Dưới đây là hợp đồng migration đề xuất cho backend. Chưa áp dụng vào DB. Dùng UUID phía server, timestamp UTC, enum và khóa ngoại thay cho cột văn bản tự do. Giữ `app.assessment`, `app.verification_session` và `app.llm_reservation` của 002. Ràng buộc duy nhất session trên assessment giữ nguyên. Khi xóa dữ liệu, sổ ngân sách không bị cascade.

| Quan hệ đề xuất | Khóa, cột bắt buộc và ràng buộc | Phạm vi |
|---|---|---|
| app.question_definition | PK (release_id, question_id), edition, kind FACT hoặc CONTEXT, semantic_key, gate_id, variants, why_key, status, UNIQUE(release_id,semantic_key) | Bản phát hành. Tách khỏi app.question 002 đang giới hạn CTX_R01–07 |
| app.question_option | PK (release_id,question_id,option_code), FK definition, value_code nullable chỉ với SKIP, label_key, write_kind | Chỉ đọc bản ghim. Không nhận mapping do client cung cấp |
| app.question_issue | PK issue_id, FK (session_id,release_id), question_id, variant, issue_seq, state, issued_revision, closed_revision, UNIQUE(session_id,question_id), UNIQUE(session_id,issue_seq) | Một hàng PENDING tối đa mỗi phiên bằng unique index có điều kiện |
| app.context_proposal | PK proposal_id, FK session, base_revision, release_id, question_id, option_code, reason_code, expires_at | Tạm tối đa 10 phút và không quá hạn phiên. Không giữ câu chữ, giá trị bí mật, embedding hay hash chat. Không dùng proposal làm truth |
| app.context_event | PK event_id, FK (session_id,release_id), question_id, option_code, semantic_key, kind, op SET/REPLACE/RETRACT, previous_id, revision, channel, is_new_event, origin, confirmed_at | Chỉ SELF_DECLARED, append-only trong thời gian lưu. UNIQUE(session_id,revision). Một xác nhận một revision |
| app.context_head | PK (session_id,semantic_key), event_id, revision | Trỏ đến revision hiệu lực cuối, kể cả tombstone. FK cùng session và khóa. Không tin cache nếu lệch revision |
| app.advice_dependency | PK (assessment_id,context_revision,kind,ref_id), release_id, epoch, expires_at | Liên kết fact, E-ID, guide, template và policy được dùng. Dùng để vô hiệu lời khuyên và kiểm quyền khi đọc |
| app.context_outbox | PK event_id, aggregate_id, revision, kind, recorded_at, delivery_state | Ghi cùng giao dịch. Payload chỉ ID nội bộ và mã tác vụ, không có nội dung. Worker đọc lại quyền mới nhất |
| app.contribution_pending | PK (period,owner_id,pattern_id), assessment_ref, revision, consent_revision, expires_at | Kho hạn chế phục vụ loại trùng và rút quyền trước tổng hợp. Tối đa một đóng góp hiệu lực mỗi chủ/mẫu/kỳ, không cho Agent hoặc admin nội dung đọc |
| app.pattern_rollup | PK (period,pattern_id), distinct_support, coverage_bucket, source_release, review_state | Không chứa mã phiên/chủ, nội dung, lịch sử hoặc liên kết ngược. Chỉ hàng đủ ngưỡng mới vào hàng duyệt |

**Quy tắc liên kết.** Một FK kết hợp cho event tới option và definition buộc cùng release, câu, semantic_key và kind. previous_id phải trỏ cùng session và cùng semantic_key, revision thấp hơn và là head hiện tại. SET không trỏ previous trừ khi tái xác nhận sau tombstone, khi đó nối tombstone. REPLACE phải có previous và option. RETRACT không có option, không suy là NO. Từ chối SKIP trong context_event. Giữ UNIQUE trên previous_id khác null để không phân nhánh. Đặt index trên (session_id,revision DESC), proposal.expires_at, (kind,ref_id,release_id) của dependency, (delivery_state,recorded_at) của outbox. Kiểm principal qua join session và assessment, không dùng owner từ request.

**Tương thích với 002.** Bản v4.1 tiếp tục ghi answer_revision cho phiên cũ. Phiên QB-VI-2 chọn context_event làm nguồn duy nhất. View cho bộ tính P2 chỉ lấy head FACT chưa rút của bảy CTX. Không ghi đồng thời hai sổ rồi cộng hai lần. Chuyển dữ liệu cũ nếu có phải giữ nguồn, revision, UNKNOWN và trọng số bản cũ, không bịa channel hoặc previous_id thiếu. Nếu thiếu căn cứ sự kiện mới, không cộng. Không chuyển giữa chừng phiên đang chạy.

## 3. Giao dịch ghi và đọc

1. Với luồng thường, xác thực ACTIVE, khóa session đúng owner, kiểm xóa, replay khóa theo owner + operation + payload chuẩn, kiểm TTL và revision đối với lệnh mới. Một key mới dùng sai revision trả 409. Trả lại biên nhận đã xử lý không đồng nghĩa trả nội dung đã rút.
2. Chọn đúng **một** nguồn ghi. CHOOSE cần issue PENDING đúng câu. SUPPLEMENT do người dùng tự mở mục “Bổ sung” và chọn mã. CONFIRM xác nhận một proposal chưa hết hạn. REPLACE hoặc RETRACT cần previous_id đúng head. Với gõ nhiều ý, chỉ cho xác nhận từng đề xuất. Sau mỗi ghi, đề xuất còn lại phải xét lại theo revision mới.
3. Kiểm release và option. Khi có xung đột giữa hai mã khác nhau, ghi nhận từng lời đã xác nhận và cờ CONFLICT, không tự chọn một phía. Không thay sự kiện quan sát độc lập. Bổ sung cùng ý với câu đang chờ thì đóng issue, không phát lại hoặc trả lượt. Bổ sung ngoài câu chờ không tăng issued.
4. Trong một transaction, thêm event, chuyển head bằng so sánh revision, tăng session_version đúng một, tính lại delta và hành động, vô hiệu lời khuyên phụ thuộc, đóng câu không còn phù hợp, lưu trạng thái, outbox và biên nhận. Lỗi ở bất kỳ bước nào rollback toàn bộ. Không gọi ngoài trong transaction. Sau commit mới xác nhận “Đã lưu”.
5. Khi mở lại, chỉ lấy head hiện hành. Dựng tóm tắt theo nhóm quan sát, bạn đã cho biết, điều chưa rõ, việc đã làm và nguồn hướng dẫn. Không nạp lại transcript. Khi có cache phải so revision và epoch. Khi rút, xóa khỏi tóm tắt ngay, không phục hồi bản cũ. Nếu active và còn ý khác có ích mới được hỏi tiếp.
6. Khi đổi quyền, thu hồi, xóa hoặc hết hạn, mọi consumer kiểm lại trước khi ghi hoặc trả. Chặn ngay dù việc dọn vật lý còn chờ. Không ghi nhận thành công nếu DB không sẵn sàng. Không đưa câu vừa gõ vào log lỗi để thử lại.

Truy vấn minh họa lấy ngữ cảnh tại revision hiện tại, sau kiểm principal, xóa và thời hạn. Không dùng truy vấn này làm điểm bỏ qua kiểm quyền. Chạy trong một snapshot nhất quán và xác minh revision trước trả.

```sql
SELECT e.event_id, e.kind, e.semantic_key, o.value_code,
       e.revision, e.channel, e.is_new_event
FROM app.verification_session s
JOIN app.assessment a ON a.id = s.assessment_id AND a.owner_id = s.owner_id
JOIN app.context_head h ON h.session_id = s.id
JOIN app.context_event e ON e.event_id = h.event_id
 AND e.session_id = h.session_id AND e.semantic_key = h.semantic_key
 AND e.revision = h.revision
JOIN app.question_option o ON o.release_id = e.release_id
 AND o.question_id = e.question_id AND o.option_code = e.option_code
WHERE s.owner_id = :authenticated_owner AND s.id = :session
 AND a.id = :assessment AND s.revision = :expected_revision
 AND e.release_id = s.release_id AND e.op <> 'RETRACT'
ORDER BY e.revision;
```

Tập rỗng sau khi đã xác thực có nghĩa chưa có dữ kiện hiệu lực. Thiếu quyền, lỗi truy vấn hoặc sai phiên bản không được ánh xạ thành tập rỗng.

## 4. API đề xuất cho QB-VI-2

Đường dẫn dưới `/api/v1/phishing/verify`. Lệnh ghi events cần session_id, session_version và idempotency_key, ghi một lần theo lệnh. Tách khỏi Answer v4.1 vốn chỉ nhận YES/NO/UNKNOWN hoặc skip. Phiên bản mới phải cập nhật OpenAPI trước nối client.

| Lệnh | Dữ liệu bổ sung | Kết quả |
|---|---|---|
| POST /context/propose | session_id, session_version, request_id và văn bản tối đa 500 ký tự hiển thị, không nhận tệp hoặc URL để tải | 200 trả mã đề xuất có hạn hoặc chọn chip. Không thay revision. Không lưu bản thô kể cả log, retry hoặc khóa băm |
| POST /context/events | op, CHOOSE có issue_id + option_code, CONFIRM có proposal_id, SUPPLEMENT có question_id + option_code, REPLACE có previous_id + option_code, RETRACT chỉ cần previous_id | 200 trả event_id, revision, summary, pending, action, changed_reasons. SKIP chỉ trả biên nhận issue |
| GET /sessions/{id}/context | Cùng chủ, no-store | Các lựa chọn hiệu lực, đã rút chỉ hiện thông báo, phiên bản, hạn, quyền sửa. Không trả lịch sử cũ mặc định |
| DELETE /sessions/{id} | Header Idempotency-Key theo hợp đồng mở rộng | 204, xóa toàn bộ nội dung phiên và đề xuất, giữ dấu xóa và hạn mức |

Propose là thao tác tạm, dùng request_id riêng, không lấy khóa lặp từ chuỗi gõ. Xử lý lại cùng request_id chỉ trả proposal còn hiệu lực của chủ, không lưu hash văn bản. Chỉ lệnh events dùng idempotency theo payload mã. CHOOSE với mã SKIP ghi trạng thái issue và tăng revision, không thêm context_event. Không có phiên ACTIVE thì không tiếp nhận đề xuất. Sai chủ 404, tài khoản bị vô hiệu 403, lệch head/revision hoặc phiên đã chốt 409, proposal quá hạn 410, sai mã/kiểu hoặc nhiều ý trong một lệnh 422, quota 429, không ghi được 503.

Ví dụ bổ sung đã trả một phần vào phiên đang mở. Tên định danh dưới đây là bí danh minh họa.

```json
{"session_id":"V17","session_version":4,"op":"SUPPLEMENT","question_id":"Q13","option_code":"Q13_PARTIAL","idempotency_key":"add-13"}
```

```json
{"event_id":"F5","revision":5,"summary":[{"key":"PAID","value":"PARTIAL","origin":"SELF_DECLARED"}],"pending":null,"action":"VERIFY_CHANNEL","changed_reasons":["PAYMENT_ALREADY_STARTED"]}
```

Nếu còn ACTIVE, sửa thành chưa trả với previous_id F5 và session_version 5 sẽ tạo F6. Rút F6 tạo F7, head là tombstone, không hồi sinh F5. Không làm thay đổi P1 hoặc P2 từ Q13.

## 5. Từ phiên riêng tới kho dùng chung

Chỉ sau khi hoàn tất với đồng ý còn hiệu lực mới đánh giá đóng góp. Mốc này chỉ cho phép tập mã YES độc lập của Q01–Q07 theo điều kiện R2, không xuất Q08–Q18. Worker xác thực lại consent_revision, revision nguồn, xóa, nhóm và thời hạn. Khóa duy nhất theo chủ/mẫu/kỳ, retry không tăng số đếm. Loại bản chờ khi rút đồng ý hoặc xóa trước đóng kỳ. Khi trùng chủ giữ một đại diện đủ điều kiện, nếu đại diện bị rút thì loại khỏi kỳ và không tự truy tìm lịch sử.

Đóng kỳ theo giao dịch khóa kỳ, kiểm lại từng quyền và loại tổ hợp dễ nhận diện. Dưới năm chủ không xuất. Từ năm chủ vẫn cần kiểm nguy cơ nhận diện, nguồn độc lập và duyệt thủ công. Trước khi hủy liên kết, xử lý yêu cầu rút quyền đã commit trước mốc khóa. Xóa liên kết sau đóng kỳ. Không tự chuyển phần tổng hợp sang PUBLISHED. Sau khi đã tổng hợp không liên kết, giải thích cho người dùng giới hạn thu hồi riêng lẻ và cách đề nghị rà cả mẫu.

Phiên mở 24 giờ. Lịch sử riêng tối đa 30 ngày theo chính sách kỹ thuật hiện tại, đề xuất sống không quá 10 phút, hàng chờ không quá kỳ 30 ngày. Xóa nội dung phải xử lý cả bản đọc nhanh, job chưa chạy, cache và bản sao phục hồi. Quyền đọc hết ngay, worker dọn mỗi giờ. RETRACT chỉ gỡ hiệu lực, DELETE mới xóa nội dung. Chỉ giữ audit tối thiểu và ngân sách riêng, không để tombstone chứa giá trị lời khai.

## 6. Bổ sung của SITE-VI-3

Phiên mới ghim SITE-VI-3 dùng chung event và head với QB-VI-2, có thêm Q19–42. Không đưa bất kỳ giá trị Q08–42 vào rollup, chỉ mục chung hoặc gói LLM. Điều kiện ACTIVE ở mục 3 vẫn áp dụng lệnh thường. Ngoại lệ duy nhất cho thay đổi lời khai sau chốt là [AMEND_CONTEXT](../01-orchestrator/spec.md) với quyền và TTL gốc. Trước xác nhận hiện người dùng đang sửa thông tin nào, chỉ lưu lựa chọn, có thể rút trong hạn hoặc xóa ngữ cảnh. Thiếu chấp thuận thì không ghi.

- Lưu `final_revision` bất biến tại lần chốt đầu và `context_revision` hiện hành. Mỗi thay đổi có bản ghi amendment gắn session, revision, event_id, created_at và khóa lặp an toàn. FK đúng event trong cùng phiên. UNIQUE(session_id,revision). Giữ head, sự kiện và dấu xóa theo hạn cũ. Khi có chỉnh sửa, không trình bày lời khuyên đã thay thế như kết quả hiện hành.
- Mỗi event có `time_scope` do chủ xác nhận trong phạm vi CURRENT, PRIOR hoặc UNRESOLVED. Với JOB và INVEST, chỉ dùng mẫu ghép PREVIOUS_PAYOUT_CURRENT_REQUEST nếu khoản thực nhận thuộc PRIOR và yêu cầu ứng/phí thuộc CURRENT của cùng việc. Các cặp khác dùng SAME_CASE. Không trộn hai đơn riêng. Khi còn mơ hồ, tạm bỏ phần phụ thuộc quan hệ. Không cần lưu số giao dịch hay mốc thời gian thật.
- Khi báo sửa, ghi dấu chờ theo (session,semantic_key,base_event_id), tăng session_version, vô hiệu ngay cache và dependency liên quan, kể cả trên tab khác. Không đổi head cho đến khi xác nhận. Dấu chờ độc lập TTL proposal, chỉ giữ tham chiếu và hết cùng phiên. Hủy proposal hoặc hết 10 phút vẫn không xuất lời cũ. Xác nhận giữ nguyên mới gỡ dấu mà không tạo fact hay cấp lượt gọi. Từ chối ghi khi phiên bản lệch, không cho proposal cũ nối vào head mới.
- Giao dịch AMEND_CONTEXT khóa session, kiểm biên nhận, phiên bản, quyền, TTL, không xóa, bản ghim và previous_id. Nối event, chuyển head, ghi amendment, gỡ dấu chờ đúng khóa, cập nhật context_revision và session_version, vô hiệu kết quả phụ thuộc, làm mới outbox, biên nhận và hủy đóng góp đang chờ của revision cũ trong cùng commit. Không sửa điểm đã chốt. Dựng bản tóm tắt mới từ head, không tái dùng văn bản cũ. Lỗi rollback, 409 đọc lại bản hiện hành. Đọc qua cache phải so cả session_version lẫn context_revision.
- Nếu người dùng không muốn lưu, cho đọc hướng dẫn chung theo chủ đề tại chỗ, không tự nhận đã nhớ. Khi xóa chặn đọc ngay cả với phản hồi đến muộn. Tách [sổ gửi](../04-llm-guardrails/two-calls.md) khỏi dữ kiện riêng. Không giữ FK cứng khiến không xóa được dữ liệu cá nhân, xóa tham chiếu đến event sau khi mất quyền đọc.

## 7. Phạm vi mệnh đề trong SITE-VI-3.1

Thêm trường nội bộ subject_scope theo danh mục PROGRAM, PAYMENT_TARGET, ORDER, CONTACT_REQUEST, DEVICE, GENERIC và event_ref do server cấp cho sự kiện hiện tại. Ràng buộc cùng session, không lưu số tài khoản, mã đơn hoặc tên người. UI cho xác nhận đối tượng trước khi kết luận có xung đột. Ví dụ Q31_CONFIRMED nói về PROGRAM và Q12_DENY nói về PAYMENT_TARGET khi kênh độc lập đã xác nhận. Hai khóa có thể cùng tồn tại. Q12 chỉ có một head. Nếu cần hai kết quả khác nhau trên chính Q12 thì không tự ghi đè hoặc trộn, giữ phần không tranh chấp và cho chọn đối tượng đang xét. Khi thay phạm vi, buộc REPLACE tường minh và hủy phụ thuộc cũ. Trạng thái không có lựa chọn phù hợp chỉ đóng issue, không tạo event lời khai. Không gửi scope hay tham chiếu riêng sang nhà cung cấp.
