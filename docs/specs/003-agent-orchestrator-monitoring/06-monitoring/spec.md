# 06 · Monitoring, trace log và xử lý sự cố

**VN-SCOPE-7.1 · HOLD** · Đo tuần tự 9.240 lượt mỗi cấu hình, p95 của Agent cục bộ là 7,64 ms với luật và 10,10 ms khi kết hợp. Đo riêng [333.300 phiên xen kẽ](../../../../eval/agents/vn_scope7_1/load-protocol.md), đối chiếu 1.513.746 lượt và không thấy lệch đầu ra. Chưa gồm mạng, DB hay số người thật đồng thời. Theo dõi riêng 12 lượt gán nhầm và 17 nhánh dùng tư vấn cũ. [Số đo](../../../../eval/agents/vn_scope7_1/latency.json) · [Hạ tầng và giới hạn](../08-acceptance/vn71-checks.md) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Ngân sách, độ đầy đủ trace và quyền xuất](vn71-operations.md)

**VN-SCOPE-7 · HOLD** · Ba nhánh còn tư vấn cũ, 20/258 lượt gán nhầm, 10 cặp đạt chốt nhưng còn sai giữa hội thoại. Theo dõi riêng từng bước tư vấn. [Danh sách duyệt](../../../../eval/agents/vn_scope7/review-queue.md) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · Replay tách cảnh báo sai chủ thể, sai bước và thiếu căn cứ. 19/264 lượt gán nhầm, gồm 15 lượt lời dẫn và 4 lượt chưa chắc. Dữ liệu mô phỏng không thay thế giám sát vận hành. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md) [Đo p50, p95 và p99 cục bộ](../../../../eval/agents/vn_scope5_1/latency.json)

**VN-SCOPE-5 · HOLD** · Trace ngoại tuyến tách BM25, Gemini, thứ hạng kết hợp, thẻ cùng nhóm, thẻ khớp dữ kiện và thẻ được dùng. Tách kết quả này khỏi kiểm chứng trích dẫn. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**Thử API Gemini · HOLD** · Tách trễ do chờ, lỗi 503, lệch phiên bản và chi phí thiếu dữ liệu. Chưa triển khai dashboard thật. [Phương pháp và kết quả](../../../../eval/agents/gemini_pilot/README.md) · [Bằng chứng đã lọc](../../../../eval/agents/gemini_pilot/evidence.json)

**VN-SCOPE-4 · HOLD** · Tách lỗi gán nhầm khi cần dừng khỏi thành công HTTP. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · Tách lỗi tư vấn, hỏi lại quá mức và thiếu nguồn khỏi số liệu HTTP. [Mẫu số và kết quả](../../../../eval/agents/vn_scope3/README.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

[Phase1, Phase2 và P0 sau khi thử HTTP, PostgreSQL và trace](p0-vinuni.md) · [Đánh giá 96 cặp](../../../../eval/agents/vn_scope2/README.md)

[VinUni Phase1 và Phase2 · bằng chứng thử, thiết kế hạ tầng và phần thiếu](vinuni-infra.md) · [Danh mục 26 tài liệu](vinuni-pdf-index.json)

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Vai trò và API](../07-admin/spec.md) · [MLOps 09](../../v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx) · [AgentOps 10](../../v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx)

## M1 · Ba loại bản ghi

- **Trace** giải thích một lần xử lý. Tạo trước xác thực, kể cả 401 hoặc 503 không có assessment. Không dùng mã tra cứu làm bằng chứng có quyền đọc.
- **Audit** giải thích ai được phép làm gì, trên tài nguyên nào, vì sao và kết quả. Chỉ ghi thêm. Kiểm toán việc đọc trace, tìm kiếm, xuất báo cáo, đổi quyền, thu hồi và rollback. Không tạo vòng lặp tự đọc audit khi ghi audit.
- **Metric** phục vụ tổng hợp, chỉ dùng nhãn hữu hạn như env, mode, stage, variant, status, reason nhóm và release đang hoạt động. Không dùng ID phiên, chủ, domain hoặc chuỗi thông báo làm nhãn. Lưu số liệu riêng cho demo, replay, staging và production.

### Trường và liên kết

| Trường | Quy tắc |
|---|---|
| event_id, trace_id, attempt_id, span_id, parent_span_id, seq | Máy chủ cấp. event_id duy nhất để loại bản lặp. seq tăng trong attempt. Bước gốc có parent null. Trace con batch tham chiếu cha và item_index |
| assessment_id, session_id, root_trace_id | Có thể null. Mỗi lệnh verify có trace riêng liên kết trace đánh giá gốc sau kiểm quyền. Dùng mã thay thế khi hiển thị cho hỗ trợ |
| occurred_at, ingested_at, duration_ms | UTC ISO 8601, thời lượng đồng hồ đơn điệu tính ms. Chưa kết thúc để null ở sự kiện nội bộ. Không sao chép thời lượng cha cho con |
| stage, status, reason_code, schema_version | Danh mục cố định. STARTED, OK, DEGRADED, SKIPPED, DENIED, ERROR, TIMEOUT hoặc CANCELLED. Không suy TIMEOUT từ thiếu terminal |
| env, mode, variant, versions | Ghim bundle, calibration, extractor, taxonomy, policy, release, questions, index, prompt, model và guard khi có. Bản cũ thiếu ghi UNKNOWN |
| data_redacted | Chỉ trường cho phép theo từng sự kiện bên dưới. Chặn khóa lạ, enum lạ và giá trị ngoài miền trước khi lưu hoặc xuất |

### Sự kiện bắt buộc theo nhánh

| Sự kiện | Dữ liệu bổ sung được phép | Dùng để đối soát |
|---|---|---|
| request_received, access_checked, idempotency_checked | operation, decision, replay, item_index | Thử lại, xung đột và từ chối. Không ghi khóa |
| snapshot_checked, bundle_selected, inference_finished | coverage, size_bucket, selected_mode, exclusion_code, shadow_mode | Hạ cấp B3, nhãn ABSTAIN, lỗi trước P1 |
| route_decided, assessment_committed | level, route, limit, evidence_count, p1_ref | Số lần ghi, nhánh bắt buộc. Không ghi trích đoạn |
| session_opened, context_saved, context_resumed, context_deleted | revision, expires_bucket, resume_count | Tách phiên mới, tiếp tục và xóa |
| question_selected, fact_confirmed, fact_replaced | question_id, selector, issued_count, confirmed_count, remaining, reason_code, revision, origin, replaced_revision | Đếm ý và kiểm sửa. Giá trị chi tiết chỉ nằm trong miền riêng, đo UNKNOWN qua bộ đếm tổng hợp |
| tool_completed, kb_lookup, citation_checked | tool_id, lookup, result_count, cache_hit, release, epoch, guide_refs, valid_count | Không log truy vấn, đoạn nguồn hoặc vector |
| guard_decided | layer, channel, rule_id, decision, action_id | Tách phát hiện khỏi chặn và lỗi cuối |
| llm_eligible, llm_reserved, dispatch_committed, llm_sent, llm_finished | purpose, reservation_ref, provider_status, send_evidence, input_tokens, output_tokens, cost, currency, price_version | Phân biệt được phép, tiêu lượt và gửi thật. Các số chưa biết là null |
| fallback, advice_emitted, late_discarded | template_id, action_id, citation_count, evidence_refs, validation_status | Mẫu chủ động khác lỗi phải dự phòng |
| session_closed, request_finished | stop_reason, issued_count, confirmed_count, p2_present, http_status, outcome | Một terminal cho mỗi attempt. Số phiên khác số request |

Không yêu cầu sự kiện của bước chưa đi qua. Phải có lý do nếu bỏ một bước bắt buộc. Ghi quyết định nghiệp vụ cùng giao dịch, chuyển tiếp bằng hàng đợi bền vững có chống lặp. Nếu kênh tổng hợp mất kết nối, giữ bản tối thiểu tại nguồn, báo trễ, phát bù theo event_id. Nếu cả kho chính lỗi, dùng kênh lỗi độc lập đã lọc cho trace 503. Báo số sự kiện bị mất, không dựng lại nội dung.

### Ví dụ điều tra timeout từ màn hình hỗ trợ

Phiếu giả INC-17, bản ghim KB12, Q12, policy P1a. Trace phân tích T1 đã chốt P1 MEDIUM, route VERIFY. Trace T2 mở phiên. T3 là lần xác nhận cuối của cùng assessment, revision 3. Các mã rút gọn chỉ dùng trong ví dụ, không phải ID thật. Bảng trình bày các sự kiện chính của T3 theo thời gian tương đối từ khi nhận yêu cầu.

| ms | Sự kiện | Trạng thái và dữ kiện đã che | Kết luận có thể rút ra |
|---:|---|---|---|
| 0 | request_received | attempt A3, operation verify_answer | Đây là lần nhận mới |
| 4 | access_checked, idempotency_checked | OK, replay=false | Đã qua kiểm quyền và khóa |
| 9 | fact_confirmed, session_closed | revision=3, COMPLETED, SUFFICIENT_EVIDENCE | Đã chốt, không phát câu mới |
| 16 | kb_lookup | MISS, cache_hit=false, epoch=8 | Có tra thật, không có mẫu chuyên biệt |
| 18 | guard_decided, llm_eligible | ALLOW, EXPLAIN | Đủ điều kiện, chưa gửi |
| 21 | llm_reserved | reservation_ref=R7 | Đã giữ duy nhất một lượt |
| 23 | dispatch_committed | R7, SENT | Đã tiêu lượt. Chưa đủ bằng chứng provider nhận |
| 25 | llm_sent | R7, send_evidence=TRANSPORT_ACCEPTED | Đếm một lần bàn giao cho lớp gửi |
| 2525 | llm_finished | TIMEOUT, input_tokens=null, output_tokens=null, cost=null | Không nhận phản hồi trong 2.500 ms. Chưa xác định phí |
| 2528 | fallback, advice_emitted | PROVIDER_TIMEOUT, template_id=BASE_PROTECT | Chủ vẫn có quyền, nhận mẫu bảo vệ |
| 2530 | request_finished | HTTP 200, outcome=DEGRADED | Không cộng lỗi 5xx. Cộng một timeout LLM và một fallback |

T4 tải lại chỉ đọc dữ liệu còn quyền. Không phát sự kiện llm_sent mới. Khi T3 có phản hồi trễ, ghi late_discarded gắn R7. Không thay mẫu. Khi SUPPORT mở T3, sổ kiểm toán lưu vai, phiếu, mục đích và kết quả đọc. Việc mở trace không tăng số lần chạy Agent. Nếu thiếu dòng ở 25 ms, đối soát bằng mã gửi ở cổng mạng trước khi kết luận. Không dùng thời gian chờ để suy ra chắc chắn có gửi.

## M2 · Đọc và đối soát

Cửa sổ UTC nửa mở `[from,to)`. Tính theo thời điểm nhận attempt cho lỗi HTTP, thời điểm tạo assessment cho ngân sách, thời điểm mời cho tỷ lệ tham gia và thời điểm mở cho tỷ lệ dừng. Với cohort chưa đủ 24 giờ ghi tạm tính, báo số còn mở. Phiên qua nửa đêm đi cùng cohort ban đầu. Đếm distinct đúng ID. Khử trùng event_id, không gộp hai lần gửi thật khác nhau. Phân vị dùng thứ hạng `ceil(p×n)` trên mẫu đã sắp, n=0 trả null. Không lấy trung bình p95.

| Bảng | Công thức và đơn vị | Phân nhóm bắt buộc |
|---|---|---|
| Engine | 5xx / HTTP attempt có phản hồi. Báo thêm số đang chạy và thiếu terminal. Thành công, hạ cấp, thất bại theo item riêng. Tỷ lệ mất DOM = lượt yêu cầu DOM nhưng thiếu / lượt yêu cầu DOM | env, operation, mode, bundle, stage, lý do |
| P1 và XAI | p50/95/99 từ đủ đầu vào tới commit. Tỷ lệ E-ID truy đúng / E-ID công bố. FPR=FP/(FP+TN), recall=TP/(TP+FN) chỉ trên nhãn thẩm định, kèm độ phủ nhãn | B1, B3, shadow riêng, ngôn ngữ, kênh, tuổi nhãn |
| AgentOps | Mở / assessment thực sự được mời. Bỏ qua trong phiên / phiên mở. UNKNOWN / câu xác nhận hiệu lực. Phiên mở lại / phiên đã mở. Câu trùng theo Q03 | route, variant, policy, questions, stop_reason |
| RAG | Số MATCH, HINT, MISS, ERROR, REVOKED trên tổng lookup bật. Cache hit / lần đọc cache. Độ trễ thu hồi từ commit đến dọn xong. Recall@5 chỉ từ tập có nhãn | release, index, nhóm và ngôn ngữ |
| LLMOps | Đủ điều kiện, giữ chỗ, cam kết, số gửi có bằng chứng, chưa rõ, timeout / lượt gửi đã xác nhận. Phân bố assessment 0, 1, 2, vượt trần và chưa rõ. Fallback do lỗi / lượt cần diễn giải, không tính mẫu chủ động | prompt, model, purpose, variant, provider_status |
| Chi phí | Tổng chi phí biết được theo tiền tệ / số phiên có đầy đủ chi phí đã gửi. Độ phủ = phiên gửi đủ số liệu / phiên có gửi xác nhận. Báo token vào/ra, bảng giá, p95 chốt và p95 provider riêng | Không đổi null thành 0. Không gộp đơn vị tiền khác nhau |
| An toàn | Số lần sai quyền thực tế, nguồn cấm, đổi P1, lộ mã giả, vượt lượt. Tách từ chối đúng khỏi vượt quyền thành công. Tỷ lệ fallback có lý do / mọi fallback | layer, channel, guard, version |
| Dữ liệu giám sát | Trace đủ chuỗi bắt buộc / attempt tại sổ nhận độc lập. Báo số sự kiện trùng, thiếu, đến muộn và độ trễ nhập | nguồn, độ tươi, khoảng trống và môi trường |

Ví dụ 100 lượt được mời, 70 mở, 14 bỏ giữa chừng cho 70% tham gia và 20% bỏ trong phiên. Ba mươi lượt chưa mở không nằm trong 14. Nếu 10 quyền đã giữ, 7 gửi có bằng chứng, 2 hủy trước gửi, 1 chết sau cam kết thì hiển thị 7 gửi xác nhận và 1 chưa rõ. Nếu chỉ 5 trong 7 có giá, độ phủ là 5/7. Không coi 3 quyền còn lại là 3 lần tiết kiệm.

### Theo dõi phần được phục vụ tại chỗ

Ghi thêm `advice_decided` với served_by, decision_reason, pattern_version, eligible_before_templates, would_send_before_quota, send_evidence và cohort. Miền served_by gồm DENY, PRIVATE_REPLAY, LOCAL_POLICY, APPROVED_TEMPLATE, LOCAL_SAFE, LOCAL_COMPOSE, EXPLAIN, LOCAL_FALLBACK. Hạn chế reason theo danh mục. Không ghi pattern hiếm, mã người hoặc tập mã lời khai vào nhãn. Phân tách yêu cầu đọc lại khỏi quyết định phục vụ đầu tiên theo assessment.

Hiển thị theo ngày số gửi thực, chưa rõ, lệch sổ, tỷ lệ phục vụ cục bộ đủ ý, tần suất fallback vì quota và số khung mới được áp dụng. Nút xem chi tiết chỉ đi đến trace đã che. Báo khi có một lượt gửi ở LOCAL_ONLY, một lần vượt hạn tổng hoặc lộ dữ liệu giữa hai chủ. Khi tính số lượt tránh được chỉ so trên cùng bộ ca ghép cặp, không lấy chênh lệch số lượt giữa hai ngày khác tải.

## M3 · Cảnh báo và cách xử lý

| Mức và điều kiện | Người nhận và hành động đầu tiên | Điều kiện đóng |
|---|---|---|
| Khẩn, một lần đổi P1, đọc chéo, lộ bí mật, nguồn cấm, vượt trần bản ghim hoặc gửi lặp cùng revision, can thiệp thành công hoặc thiếu audit thao tác đặc quyền | Trực vận hành và người phát hành dừng chức năng ảnh hưởng. Khóa gửi nếu lỗi LLM, cách ly bản KB nếu lỗi nguồn, chặn đọc nếu sai quyền | Đã khoanh vùng phiên bản, chặn đường lỗi, chạy lại ca bắt buộc và có người duyệt độc lập |
| Cao, 5xx >1% với ≥100 phản hồi trong 5 phút | Trực backend dừng tăng lưu lượng, kiểm ready, lỗi ghi, release mới | Hai cửa sổ đủ mẫu dưới hoặc bằng ngưỡng và ca kiểm chủ động đạt |
| Cao, p95 P1 B1 >150 ms, B3 >500 ms hoặc B4 thử >800 ms hai cửa sổ 5 phút liên tiếp, ≥100 mẫu/mode/cửa sổ | Backend và ML kiểm từng stage, tài nguyên và lượng HTML. Tắt shadow nếu tranh tài nguyên | Cùng tải giảm về mục tiêu hai cửa sổ |
| Cao, timeout LLM >5% hoặc lỗi lookup >2% trên ≥50 lượt tương ứng trong 15 phút | Trực Agent tắt diễn giải ngoài hoặc chuyển mẫu độc lập. Kiểm index và trạng thái nhà cung cấp | Hai cửa sổ đạt và ca lỗi, thu hồi, timeout đạt |
| Cảnh báo, dữ liệu trễ >5 phút hoặc trace đủ <99% trên ≥100 attempt trong 15 phút | Trực dữ liệu gắn STALE hoặc PARTIAL, dừng xét tăng tải, phát bù | Đối soát lại sổ gốc, không còn khoảng trống chưa giải trình |
| Cảnh báo, chi phí đã biết đạt 80% hạn ngày hoặc chi phí chưa rõ >5% trên ≥50 gửi | Chủ ngân sách kiểm bảng giá và bản ghi thiếu. Chặn giữ mới nếu không bảo đảm trần ngày | Đối soát xong và hạn khả dụng đủ cho lượt kế tiếp |

Ngưỡng 5xx, p95 P1 và nấc thử theo 09. Các điều kiện bổ sung là đề xuất. Lưu lượng ít hiện “Chưa đủ mẫu”, dùng ca chủ động và xem từng lỗi. Sự cố khẩn không cần đạt mẫu tối thiểu. Gộp cảnh báo trùng theo môi trường, luật và phiên bản trong 15 phút nhưng tăng bộ đếm và giữ thời điểm đầu/cuối.

Vòng đời OPEN → ACKNOWLEDGED → MITIGATED → RESOLVED. Ghi người nhận, thời điểm, lý do, bản trước/sau, mã kiểm chứng và người kết luận. ACK không tắt luật. Lỗi khẩn tái xuất hiện mở lại sự cố. Khi rollback kiểm bản đích còn quyền và tương thích, thử dữ liệu tổng hợp trước, chỉ đổi con trỏ bằng thao tác có audit. Không đổi P1 hoặc cấp lại ngân sách phiên cũ.

## M4 · Bảo quản và phát hành

Mặc định kỹ thuật của 002 áp dụng phiên và khóa thường 24 giờ, HTML riêng tối đa 7 ngày, lịch sử và trace đã che 30 ngày, audit và dấu xóa tối thiểu 90 ngày. Chạy dọn mỗi giờ, chặn đọc ngay khi hết hạn, xoay backup trong 30 ngày và áp lại sổ xóa trước phục vụ sau restore. Đặt lịch rà mục đích giữ audit sau mốc tối thiểu. Tách quyền purge khỏi người đọc. Không ghi chat, mật khẩu, OTP, cookie, bearer, URL đầy đủ, định danh cá nhân, prompt, output thô hoặc suy luận nội bộ. Xem [hướng dẫn ghi log OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html).

Kiểm tải sau khởi động B1 và B3 riêng ở 1, 10, 30 yêu cầu đồng thời, mỗi tổ hợp 15 phút. Báo p50/p95/p99, lỗi, số mẫu, cỡ dữ liệu và độ bão hòa. Ngoài đánh giá [E5](../05-evaluation/spec.md), pilot theo nhóm đồng ý ở 5% → 25% → 100%, giữ biến thể theo phiên. Mỗi nấc tối thiểu 24 giờ và 500 phiên, đủ nhãn, dữ liệu quan sát đầy đủ và có phê duyệt trước khi tăng. Không tự bật production từ dashboard.

## M5 · Theo dõi ngữ cảnh và fallback

Thêm các sự kiện context_proposed, context_committed, context_retracted, context_read, issue_skipped, prompt_rephrased, response_rephrased, context_projection_blocked, contribution_suppressed và fallback_selected. Chỉ ghi edition, revision, kind, số ý, lý do danh mục, mã fallback, lớp lỗi, thời lượng và trạng thái gửi. Không ghi câu gõ, giá trị lựa chọn, mã bí mật, danh sách head, alias map hoặc văn bản trả lời. Dùng event_id duy nhất chống đếm lặp từ outbox.

Dashboard có số đề xuất được xác nhận trên đề xuất còn hợp lệ, sửa/rút trên lần ghi, lỗi lưu trên thao tác ghi, tỷ lệ đề xuất hết hạn, giải thích lại không gọi ngoài, số F01–F25 theo stage, fallback trước và sau gửi, phần trăm buộc dùng mẫu cơ bản và thời gian từ commit thu hồi tới lần chặn đầu tiên. Gắn cảnh báo ngay nếu có fact tự ghi, phục hồi tombstone, dùng phiên khác, gửi sau mất quyền hoặc chi phí phát sinh từ đổi cách nói. Đọc trace phải giải thích được nguyên nhân dự phòng mà không lộ nội dung riêng.

## Theo dõi SITE-VI-3

Chuỗi quan sát tối thiểu `context_suspended → amendment_committed → advice_invalidated → local_rendered → fidelity_checked`. Phân biệt PATTERN_SINGLE, PATTERN_PAIR, ACK_ONLY, LIMITED, REVOKED, STALE, LOST_ACCESS. Khi xét gửi ghi cap, slot, trigger_kind, gate thất bại đầu tiên, revision, trạng thái giao vận, kiểm đầu ra và disposition. Không ghi mã lựa chọn, chữ ký tổ hợp hiếm, lời gõ hay câu trả lời. Revision và tham chiếu chỉ ở trace có quyền, không làm nhãn metric.

Tách nhóm cục bộ đủ ý, hết ngân sách, lỗi và thiếu ngữ cảnh. Đối soát slot theo assessment và cửa sổ B3. Khi có một lượt 2 không đủ điều kiện, đọc sau rút hoặc trả câu ngược ý xác nhận, khóa ngay đường ảnh hưởng, giữ cảnh báo độc lập. Theo dõi [chỉ số theo nhóm](../05-evaluation/site-eval.md) trên dữ liệu đã đủ ngưỡng riêng tư. Không coi số lần chọn khung là bằng chứng người dùng thấy đúng ý.

## SITE-VI-3.1 · [Theo dõi chất lượng](../05-evaluation/website-controls.md)

Ghi tổng issue đã phát, NO_OPTION, SUPERSEDED, số lần đổi cách nói, số lần loại mẫu sai giai đoạn theo edition. Tỷ lệ không khớp = số issue NO_OPTION / issue đã đóng do người dùng. Lệch ý xác định bằng replay đã gán nhãn, không suy từ việc bấm bỏ qua. Không đưa URL, host, câu tự do, giá trị lựa chọn hoặc event_ref vào nhãn. Một lỗi bỏ cảnh báo vì danh tiếng là sự cố khẩn, cách ly bản và chạy RV01, RV07.
