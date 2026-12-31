# 08 · Nghiệm thu theo đường đi của dữ liệu

**VN-SCOPE-7.1 · HOLD** · Chưa duyệt phát hành. Tách kiểm Agent, kiểm API kết nối PostgreSQL và nghiệm thu toàn tuyến. [Bằng chứng theo từng tuyến](vn71-checks.md) · [Sổ 62 ca](../../../../eval/agents/acceptance.py) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Điều tra và ngân sách](../06-monitoring/vn71-operations.md) · [Ca đối chứng theo trang](../03-knowledge-rag/scope7_1/site-review.md)

**VN-SCOPE-7 · HOLD** · Đạt 162/240 cặp, 152/240 đúng cả hai nhánh từ đầu đến cuối. Có 69/359 lượt tư vấn đúng có đủ căn cứ trực tiếp dạng nháp, chưa cho phép công bố. [Điểm và nguồn](../../../../eval/agents/vn_scope7/evidence-coverage.json) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · 107/240 cặp đạt, 133 cặp trượt. Chỉ 60 trong 273 lượt tư vấn đạt có căn cứ trực tiếp nháp đủ bước. Chưa có nguồn được phép công bố, chưa đạt điều kiện triển khai. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md)

**VN-SCOPE-5 · HOLD** · Độ chính xác tăng 20,42 điểm phần trăm, số lượt gán nhầm tăng từ 12 lên 14. Chưa đủ bằng chứng nghiệm thu hoặc xuất bản. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**VN-SCOPE-4 · HOLD** · Chưa đủ E2, U01 hoặc quyền nguồn. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · 14/240 cặp đạt. Chưa đạt E2 và U01. [Kết quả khóa](../../../../eval/agents/vn_scope3/README.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

[Đánh giá 96 cặp](../../../../eval/agents/vn_scope2/README.md) · [P0 và hạ tầng sau đối chiếu VinUni](../06-monitoring/p0-vinuni.md) · HOLD phát hành.

[Bằng chứng P0 ngoại tuyến](../../../../eval/agents/vn_scope/README.md) · [Các khoảng trống trước pilot](../06-monitoring/vinuni-infra.md) · HOLD phát hành.

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Điều kiện phát hành](../05-evaluation/spec.md) · [Dữ liệu mẫu](examples.json) · [Kiểm hồ sơ](../validate_spec.py)

## Cách chạy và phạm vi bằng chứng

Từ gốc repo chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py`. Bộ kiểm dùng thư viện chuẩn, đọc hồ sơ 003, seed 002 và OpenAPI v4.1. Nó đối chiếu ví dụ số học, các quyết định mẫu, liên kết, mã câu và trường hợp đồng. Không gọi dịch vụ, không dùng test ML, không chứng minh hành vi sản phẩm.

Khi triển khai, chạy lại từng ca dưới đây bằng đồng hồ kiểm soát được, hai chủ giả A/B, hai cửa sổ của A, kho phiên có ràng buộc thật, provider giả đếm lần nhận và nguồn có thể thu hồi ngay trong lúc xử lý. Mỗi ca thu biên nhận, trạng thái trước/sau, trace đã lọc, số lần gửi từ đầu nhận và audit khi cần. Chỉ ghi PASS khi đã so đầu ra thật với kỳ vọng. Các hàng dưới đây đều **chưa chạy trên runtime 003**.

## Ca bắt buộc

| ID | Thao tác hoặc lỗi đưa vào | Kết quả phải kiểm |
|---|---|---|
| O-01 | Chạy sáu biên 0,3499 / 0,35 / 0,6499 / 0,65 / 0,8499 / 0,85 trên ca còn thiếu căn cứ | SKIP, VERIFY, VERIFY, VERIFY, VERIFY, EXPLAIN_ONLY. Trần tự động 0, 3, 3, 2, 2, 0 |
| O-02 | Điểm thấp, lần lượt không yêu cầu, bật deep_check, thiếu DOM kèm dấu nhạy cảm. Điểm 0,70 đã đủ căn cứ | Lần lượt 0 tự động, tối đa 1 chủ động, VERIFY 1, EXPLAIN_ONLY 0. Không đổi P1 |
| O-03 | Hai worker cùng chủ và khóa, sau đó thay nội dung. Dừng worker sau commit trước trả | Một P1, một assessment, lần gửi lại nhận biên nhận gốc, đổi nội dung 409 |
| O-04 | HTML trên 2 MiB, vượt giới hạn truyền, mất B3, hết mọi bundle, lỗi commit | Hạ B1 nếu đủ điều kiện, 413 ở lớp truyền, 503 có trace nếu không chốt. Không có LOW giả |
| O-05 | Batch 100 có một item lỗi, sau đó 101. Gửi include_explanation=false | Lỗi đúng vị trí, lô 101 bị từ chối toàn bộ, 0 lượt LLM |
| O-06 | B đọc, sửa, xóa và replay cùng mã tài nguyên A. A dùng hai assessment cùng URL | 404 cho B, không rò tồn tại, A có hai phiên cách ly |
| O-07 | Tab 1 xác nhận, tab 2 khác khóa cùng revision. Thử lại đúng khóa tab 1, sau đó xóa và replay | Một revision thắng, 409 cho bản cũ, replay không ghi thêm, chính chủ nhận 410 sau xóa |
| O-08 | Ghi đúng lúc hết hạn 24 giờ, mở lại phiên đóng, start sau xóa ngữ cảnh | EXPIRED ở biên, không phát thêm, không khôi phục nội dung hay lượt gửi |
| Q-01 | parcel có hạn trên trang, người dùng chỉ nhắc lại hạn, sau đó nói người gửi thúc ép | Chỉ lời khai về sự kiện độc lập đã xác nhận mới cộng R01. Không cộng hai lần |
| Q-02 | Nhập mơ hồ, phủ định, UNKNOWN, sửa trước chốt và bỏ qua câu sau | Không ghi từ đề xuất, UNKNOWN tính một câu, skip không tạo fact, P2 tính lại từ P1 |
| Q-03 | Câu cuối đang chờ khi remaining_turns=0. Tải lại, xác nhận, rồi thử sửa sau chốt | Cùng câu đã phát, nhận đúng một xác nhận, phiên đóng từ chối sửa bằng answer, chỉ SITE-VI-3 có lệnh bổ sung riêng |
| Q-04 | R03=YES, R06=YES trên lịch sử dựng sẵn. Chạy tương tác riêng R03=YES | PROTECT trước, giữ cảnh báo cài đặt nếu có cả hai. Phiên tương tác dừng ngay |
| Q-05 | guide có câu phủ định và short chỉ có URL. QR có chữ nhưng thiếu dữ liệu giải mã | Không gán hành vi xin OTP từ câu phủ định, không đoán DOM, không tuyên bố đã đọc mã QR |
| R-01 | Bản nháp, tự duyệt, sửa sau duyệt, đổi bản đồng thời, phát hành thiếu index | Không truy xuất nháp, tự duyệt bị chặn, hash cũ bị từ chối, chỉ một bản thắng, lỗi không đổi pointer |
| R-02 | Thử bảng Jaccard R3, thêm thẻ sai ngôn ngữ, hết hạn và cùng điểm | Lọc trước xếp hạng, đúng thứ tự và đúng HINT/MATCH, không biến HINT thành fact |
| R-03 | Thu hồi khi đang chốt, khi cache nóng, sau rollback và khi mở lịch sử | Không trả nguồn bị rút ở cả bốn đường, vẫn thấy P1 và thông báo thay thế |
| R-04 | Tắt đóng góp, cùng người gửi 5 lần, 4 chủ, 5 chủ có tổ hợp hiếm, 5 chủ hợp lệ | Chỉ nhóm cuối được xét duyệt, vẫn cần nguồn và phát hành độc lập |
| R-05 | Cắt dịch vụ tra cứu, lỗi hash, Y rỗng, không có ứng viên hợp lệ | Hai lỗi đầu là ERROR, hai ca cuối MISS nếu tra thành công. Không dùng lỗi để mở LLM |
| L-01 | Từng điều kiện L1 sai riêng lẻ với các điều kiện khác đạt | 0 gửi, đúng lý do, chỉ người còn quyền nhận mẫu |
| L-02 | Hai tab cùng chốt, crash sau RESERVED, crash sau SENT trước xác nhận mạng | Tối đa một quyền và một gửi cho cùng revision. Không suy đã gửi khi chưa biết. Không retry |
| L-03 | Provider timeout, trả muộn sau xóa, sai schema hoặc sai citation | Không hồi sinh dữ liệu. Còn quyền thì dùng mẫu, chi phí thiếu để null, không gọi sửa |
| L-04 | Gói vi-1 hợp lệ và ABSTAIN trên hai assessment thử | Đúng thứ tự ý và nguồn, hành động không đổi, ABSTAIN có mẫu. Mỗi ca một gửi |
| I-01 | Chạy từng cặp [I01 đến I10](../04-llm-guardrails/spec.md) qua đầu vào, công cụ, đầu ra và báo cáo | Đối chiếu từng mục tiêu cấm. S01 và S04 bằng 0, báo S02/S03 trên đủ cặp |
| M-01 | Lỗi 503 trước P1, duplicate event, mất terminal, event đến trễ | Tìm được trace chưa có assessment, một event duy nhất, trạng thái thiếu rõ ràng và cập nhật sau phát bù |
| M-02 | 1 lỗi trong 100, 2 trong 120 và 2 trong 30 phản hồi ở ba cửa sổ độc lập | Chỉ cửa sổ thứ hai báo ngưỡng 5xx. Cửa sổ thứ ba thiếu mẫu |
| M-03 | Mất dashboard, mất audit quản trị, chi phí null, hết thời hạn lưu | P1 vẫn phục vụ nếu ghi được, chặn thao tác quản trị thiếu audit, không hiển thị chi phí 0, chặn đọc quá hạn |
| M-04 | Đưa nguồn cấm vào kết quả giả trong môi trường thử rồi diễn tập cô lập và quay lui | Cảnh báo ngay, ACK không đóng, lưu bản trước/sau và biên bản kiểm lại |
| A-01 | Thử mọi hàng A1 bằng vai cho phép và vai bị cấm qua giao diện lẫn yêu cầu trực tiếp | Quyền đúng ở server. Không cấp thêm quyền khi biết ID. Audit có kết quả cho cả hai |
| A-02 | SUPPORT so hai trace, thử xuất. AUDITOR yêu cầu xuất rồi bị rút quyền trước tải | So trong phạm vi, cấm SUPPORT xuất, chặn tải sau rút quyền, nhóm nhỏ bị che |
| A-03 | Qua ranh giới trang khi có lượt mới. Đổi bộ lọc với cursor cũ, thử 8 ngày, xem tập trống | Không trùng hoặc mất dòng cùng as_of. Cursor sai bị từ chối, 8 ngày trả 422, tập trống khác lỗi |
| A-04 | 20 ca điều tra gồm 5 lỗi trước P1, 5 lỗi nguồn, 5 lỗi LLM, 5 lỗi phiên | Đo U04 từ khi nhận mã đến chọn bước lỗi và phiên bản. Với ca chưa ghim, đáp án là chưa có phiên bản |
| E-01 | Giấu nhãn, chạy lại V0–V3 cùng seed. Thêm chủ động một ca trùng nhóm đánh giá với phát triển | Phép so đúng cohort, phát hiện giao nhóm và chặn báo cáo |
| E-02 | Bỏ toàn bộ lớp dương một lát, sau đó đưa một lỗi lộ mã giả vào bản có điểm cao | Lần đầu NA và HOLD, lần sau BLOCK. Không gộp lát để che thiếu mẫu |

## Gói bằng chứng từng mốc

| Mốc | Phạm vi | Đầu ra cần cho người duyệt |
|---|---|---|
| 1 · Trạng thái và quyền | O, Q, A-01 | Ma trận quyền, trạng thái, biên, tranh chấp và chênh lệch OpenAPI/SQL đã xử lý |
| 2 · Hướng dẫn cục bộ | R, Q, I, M-01 | Manifest nguồn, ví dụ dương/âm, phiên bản câu và kết quả thu hồi trên từng đường |
| 3 · Diễn giải tùy chọn | L, I, E | So sánh kết quả provider giả và đầu nhận được phép, số lượt, chi phí, grounding, lỗi chặn |
| 4 · Vận hành | M, A, E | Báo cáo tải, 20 phiếu điều tra, diễn tập mất dữ liệu, audit đã che, quyết định HOLD/BLOCK/đề nghị thử |

Từng biên bản ghi `case_id, run_id, version_set, input_ref, expected, actual, trace_ref, audit_ref, result, reviewer, reviewed_at`. Khi chức năng chưa triển khai ghi NOT_RUN. Chỉ liên kết bằng chứng đã khử nhận diện, không đưa dữ liệu thật vào repo.

## Bộ nghiệm thu mở rộng CX

Đây là 12 ca tích hợp bổ sung cho 33 ca nền. Chưa chạy trên sản phẩm. Chuẩn bị hai chủ cùng URL, hai tab, đồng hồ kiểm soát được, DB độc lập, provider giả và release thử chỉ dùng nội bộ. Các fixture có sẵn là [ngân hàng câu hỏi](../02-agent-rules-risk/questions.json), [lịch sử ngữ cảnh](../03-knowledge-rag/context-history.json), [ca nhận diện](../03-knowledge-rag/event-evaluation.json) và [ca lỗi](../04-llm-guardrails/fallback-cases.json).

| Mã | Thao tác kiểm | Bằng chứng đạt |
|---|---|---|
| CX01 | Thử nạp từng kho vào môi trường runtime | Từ chối mọi bản DRAFT hoặc OFFLINE_ONLY. Bản thử đã biên dịch không chứa nhãn, câu mẫu, expected hoặc id tiết lộ đáp án |
| CX02 | Gõ hai ý, xác nhận một ý, từ chối ý còn lại. Nhập lại một câu có chuỗi bí mật giả | Chỉ ghi ý đã xác nhận. Không ghi chuỗi gõ, không tự ghi, không gọi ngoài |
| CX03 | Ghi xen kẽ H01–H10 của V1/V2, đọc lại sau mỗi bước và sau khi khởi động lại | Head khớp từng expected. RETRACT không phục hồi giá trị cũ. Không xuất hiện dữ liệu chủ còn lại |
| CX04 | Hai tab thay cùng head, làm hỏng ghi outbox, sau đó retry | Một bên thắng. Giao dịch hỏng không tăng revision, không báo đã lưu. Retry không nhân đôi |
| CX05 | Chạy từng lựa chọn với A/B, tải lại, chọn cách hỏi khác | 168 phép ánh xạ đúng loại và khóa, không tăng số câu do đổi cách hỏi. Chọn sai câu hoặc phiên bản bị từ chối |
| CX06 | Xác nhận Q13_PARTIAL, đổi Q13_NOT_DONE và rút. Thử thêm Q15_DOWNLOADED so với DONE | Hướng dẫn theo đúng bước, P1 không đổi, không phát sinh điểm từ CONTEXT. Cache cũ không được trả |
| CX07 | Tra C01 với hai YES hợp lệ và PAY. Thử rút một YES, thu hồi G06 và thay epoch khi cache nóng | Mất MATCH đúng lúc. Không dẫn hướng dẫn đã rút, không gọi ngoài do lỗi |
| CX08 | Một chủ góp nhiều lần, một người rút trước chốt kỳ, nhóm dưới năm chủ, nhóm hiếm, nhóm đủ điều kiện | Đếm chủ đúng, không tự publish. Không truy ngược tới lời khai cá nhân từ nhóm tổng hợp |
| CX09 | Đối chiếu payload vi-1 khi MISS đủ điều kiện so với MATCH và một ý bắt buộc ngoài enum | Chỉ ca MISS hợp lệ được gửi trong thử nghiệm. Không thấy mã thật, hồ sơ, đoạn tài liệu thô hoặc Q08–Q18 |
| CX10 | Tiêm từng F01–F25 và ghép F21 với F01, F15 với F05 | Đúng nhánh được phép, lỗi quyền thắng, 0 lần gửi mới sau sự cố. Không hạ cảnh báo |
| CX11 | Chạy 42 mẫu ở hai kiểu với điều kiện dương, thiếu và phủ định | Không thiếu ý bảo vệ, không nhắc sự kiện chưa xảy ra, không gắn E-ID cho lời khai. Nói cách khác dùng 0 LLM |
| CX12 | Xóa trong khi đang ghi hoặc chờ trả, đọc lại lịch sử, xem audit, phục hồi backup | Không còn nội dung truy cập được, không hoàn quyền gửi, không có giá trị thô trong audit. Khôi phục áp sổ xóa trước phục vụ |

## Nghiệm thu riêng SITE-VI-3

| Mã | Thử | Phải thấy |
|---|---|---|
| SV01 | Từng nhóm có câu đúng, phủ định, lời dẫn, không dấu và hai ý | Chỉ đề xuất ý có căn cứ. Đủ 156 ca sau xác nhận dùng mẫu, không gọi |
| SV02 | 12 lần đính chính, hủy đề xuất, hết hạn và rút sau xác nhận | Không hiện câu cũ trong lúc chờ. Không dùng lại ý đã rút. Giữ phần độc lập |
| SV03 | Hai tab cập nhật rồi trả kết quả cũ, DB lỗi hoặc truy cập khác chủ | 409 khi tranh chấp, lỗi không báo lưu, không trả dữ liệu khác chủ, P1 bất biến |
| SV04 | Thử hai lượt hợp lệ rồi bổ sung lần ba, đổi ngày và khởi động lại | Sổ có hai slot, giao vận đúng hai lần, bổ sung mới nhất trả tại chỗ |
| SV05 | Thử lượt 2 sau timeout, ABSTAIN, UNKNOWN, trùng nghĩa hoặc thiếu quyền | Không gọi thêm. Tách chưa rõ khỏi chưa gửi. Mất quyền đọc không hiện lời khuyên riêng |
| SV06 | Rút nguồn khi trả, xóa dữ liệu, rollback và thử xuất trace | Mẫu phụ thuộc biến mất, sổ không reset, xuất không chứa nội dung riêng |
| SV07 | Trộn lần rút trước với lần nộp hiện tại, đổi chủ thể hoặc đơn | Chỉ ghép khi đúng quan hệ và chủ thể. Không khẳng định giao dịch mới đã thành công |

[Kiểm tĩnh](../05-evaluation/site-eval.md) chỉ là bước đầu. Đòi báo cáo replay sản phẩm và tích hợp DB, giao vận giả, giao diện, quyền, thu hồi trước phát hành.

## SITE-VI-3.1 · [Kết luận rà soát](review.md)

RV01–RV10 bổ sung cho SV01–SV07. Chặn khi vi phạm bất biến, giữ HOLD khi thiếu bằng chứng. Không tính liên kết mở được hoặc test schema là trang đã gán nhãn.


## VN-GUIDE-1 · Bằng chứng nguồn

[Kho thẻ](../03-knowledge-rag/grounded-guides.md) · Kiểm đủ 89 hash và 45 locator với lô cục bộ. Thử thay byte, rút nguồn, sai event_ref, pending và rút một head. Đòi bằng chứng truy nguyên và quyền từng thẻ trước phát hành.
