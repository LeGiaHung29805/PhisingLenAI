# Rà soát 003 · SITE-VI-3.1

**VN-SCOPE-4 · HOLD** · Chưa đủ E2, U01 hoặc quyền nguồn. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · 14/240 cặp đạt. Chưa đạt E2 và U01. [Kết quả khóa](../../../../eval/agents/vn_scope3/README.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

**VN-SCOPE-2 · HOLD** · [Đánh giá 96 cặp](../../../../eval/agents/vn_scope2/README.md) đạt 81/96 cặp theo nhãn khóa và còn 8/228 lượt gán sai. [P0 và hạ tầng sau đối chiếu VinUni](../06-monitoring/p0-vinuni.md). Chưa xác nhận E2, danh tính thực hoặc đối soát provider.

**VN-SCOPE-1 · HOLD** · [Kết quả](../../../../eval/agents/vn_scope/README.md) đạt 62/72 cặp cuối nhưng còn 8/120 lượt gán sai khi cần tránh gán. Chưa đạt E2, chưa có [bằng chứng hạ tầng thật](../06-monitoring/vinuni-infra.md). Bản sửa sau đo chỉ tính hồi quy.

**Kết luận ngày 24/12/2026 — HOLD phát hành.** Hồ sơ đủ để triển khai bộ chọn và kiểm thử ngoại tuyến có kiểm soát. Chưa đủ bằng chứng về chất lượng hội thoại, nguồn phát hành, migration và hành vi đồng thời. Không có chứng nhận độc lập. Các mức dưới đây là kết quả rà tài liệu, không phải nghiệm thu hệ thống.

**Cập nhật 26/12/2026** · [Kết quả kiểm nguồn](../03-knowledge-rag/snapshots.md) và [replay câu tiếng Việt](../05-evaluation/guide-replay.md). Đã có bằng chứng nội dung theo đoạn, vẫn HOLD do chưa đủ duyệt quyền và đánh giá kín.

## Đọc lần lượt

1. [Nguồn Việt Nam](../03-knowledge-rag/vn-reference.md) và [ca đối chứng](../05-evaluation/website-controls.md). Tách 77 hostname khỏi số website thực đã xác nhận.
2. [Cả 42 câu sau rà](../02-agent-rules-risk/adaptive.md) và [bảng luật](../02-agent-rules-risk/rule-base.md). Đọc Q26, Q30, Q31, Q33, Q36 trước.
3. [24 phản hồi bổ sung](../04-llm-guardrails/support.md), [mẫu theo nhóm](../03-knowledge-rag/site-catalog.md) và [trần hai lần](../04-llm-guardrails/two-calls.md).
4. [Kiểm thử bắt buộc](spec.md), [chỉ số](../05-evaluation/spec.md) và [cách đọc trace](../07-admin/spec.md).

## Rà theo phần

| Phần | Điểm thiếu hoặc dễ làm sai | Quyết định cho bản nháp | Bằng chứng còn thiếu |
|---|---|---|---|
| [01 Điều phối](../01-orchestrator/spec.md) | Câu đang chờ có thể lấn cảnh báo mới. Chốt giữa lúc có nhiều ý | Ưu tiên an toàn, vô hiệu câu đã thừa, nối O7 đúng bản | Hai tab, crash, TTL và khóa DB thật |
| [02 Agent](../02-agent-rules-risk/spec.md) | Chỉ thử YES/NO và ưu tiên ID có thể bỏ qua trả một phần. Một số cặp A/B khác ý | Giữ ACT xác định, mô phỏng mọi phương án có nghĩa, sửa 32 cặp, thêm 12 lựa chọn | Duyệt mù 42 cặp, thử cách nói vùng miền và câu lược chủ ngữ |
| [03 Tri thức](../03-knowledge-rag/spec.md) | Sáu nguồn chỉ gợi ý chủ đề. Tên tuổi dễ bị dùng làm bằng chứng an toàn | Xếp theo thẩm quyền, tách kho tham chiếu, chỉ mục và dữ liệu chấm | Kiểm độc lập từng nguồn, snapshot có phép, diễn tập thu hồi |
| [04 Phản hồi](../04-llm-guardrails/spec.md) | Không có khung cho chờ nhận công, đối chiếu một phần và sửa chưa xác nhận | Giữ bảo vệ bắt buộc, thêm 12 mẫu lựa chọn và 12 phụ. Không gọi để đổi câu chữ | So nghĩa sau render, thử lỗi kết hợp và ledger thật |
| [05 Đánh giá](../05-evaluation/spec.md) | D03/D04 còn đếm 84 lựa chọn và 18 câu. Ca âm ít và không đo nhầm nguồn | Mẫu số theo bản, 12 cặp kiểm cả hai chiều, không tính lặp hostname thành bằng chứng độc lập | Bộ kín, người chấm và CI theo cụm |
| [06 Giám sát](../06-monitoring/spec.md) | Ít gọi có thể do bỏ ý hoặc hết quota | Theo dõi ý chưa khớp, hỏi thừa, bỏ mẫu cũ và thiếu chỉ dẫn theo cohort | Kiểm chống đếm trùng, bảo mật nhãn và cảnh báo thật |
| [07 Quản trị](../07-admin/spec.md) | Dễ duyệt hàng loạt cả miền hoặc xem lời khai từ trace | Duyệt từng phạm vi, khóa xuất và kiểm hai người khác nhau | Ma trận API, tách quyền, xóa và xuất thử |
| [08 Nghiệm thu](spec.md) | Kiểm mã đúng chưa biết người dùng hiểu đúng hay không | Kiểm bổ sung giữa hai phiên bản và các ca đổi nguồn, sửa, rút | Chạy đầy đủ ứng dụng, DB, provider giả và kiểm người dùng |

## Căn cứ chuyên môn

Đối chiếu hướng dẫn công khai, không phỏng vấn chuyên gia. Đây là quyết định áp dụng cho ENG02, không gán các ngưỡng nội bộ cho tác giả.

- [Anthropic · Building effective agents](https://www.anthropic.com/research/building-effective-agents) khuyến nghị khởi đầu với giải pháp đơn giản có thể kiểm tra. Giữ workflow cục bộ, không thêm một Agent thứ hai để quyết định câu tiếp.
- [Anthropic · Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) phân biệt kết quả thực với đường đi và nhấn mạnh bộ thử cân bằng. Kiểm cả khi phải cảnh báo và khi phải tránh suy diễn. Cho phép nhiều thứ tự tương đương ngoài các bất biến bắt buộc.
- [OpenAI · Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals) hướng dẫn biến lỗi quan sát qua trace thành ca hồi quy. Ở đây tái tạo bằng fixture giả, không đưa nội dung người dùng vào tập chung.
- [Google · Confirmations](https://developers.google.com/assistant/conversation-design/confirmations) và [xử lý khi không hiểu](https://developers.google.com/assistant/conversation-design/errors) giúp phân biệt hiển thị lại, xác nhận và sửa. Áp dụng nguyên tắc hội thoại vào chip và phương án ngoài danh sách. Không tự lặp vô hạn.
- [OWASP · Prompt injection](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) được dùng để rà ranh giới nội dung từ website và lệnh hệ thống. Đối chiếu nguồn vẫn phải qua kiểm tra như các dữ liệu ngoài khác.
- Vetra Vee v4 tại a6a22a4, thư mục specs/agent, đặc biệt 003-agent-rule-base, 004-agent-question-bank và 006-agent-response-templates. Giữ cách chỉ hỏi khi có thể đổi hỗ trợ, kiểm hành động đã hoàn tất và tách thông báo trạng thái. ENG02 giữ trần hai lần theo assessment và chính sách riêng của website.

## Ca phải chạy khi triển khai

| ID | Dữ kiện | Kết quả bắt buộc |
|---|---|---|
| RV01 | Đọc bài cảnh báo mã trên trang ngân hàng rồi bổ sung tin riêng đòi mã | REVIEW ở vế đối chứng đủ dữ liệu. Sau xác nhận Q03_YES chuyển PROTECT, không gán tin riêng cho ngân hàng |
| RV02 | Q17 đang chờ, người dùng xác nhận Q21 khớp cùng đơn | Đóng issue thừa, không hoàn lượt, không tạo Q17 tự động |
| RV03 | Q26 chưa nhận cũng chưa bị đòi nạp | T_Q26_WAIT, không nói đã được trả |
| RV04 | Xác nhận chương trình học bổng, phủ nhận đúng tài khoản thu phí | Tách đối tượng, dừng chuyển, không báo trường phủ nhận cả chương trình |
| RV05 | Đã tải, chưa cài và đã trả một phần | Hai hướng dẫn đúng giai đoạn, không cắt một ý để vừa giới hạn lý do |
| RV06 | Người dùng đổi cách nói rồi chọn không có đáp án phù hợp | Không thêm issue, không có fact, không gọi model, giữ đường bỏ qua |
| RV07 | Tên miền tham chiếu chỉ nằm trong query hoặc liên kết đổi host | Không kế thừa thẩm quyền, không đổi P1 hay xóa cảnh báo |
| RV08 | Rút đầu mối, cache vẫn còn lời cũ, worker đang chạy | Gỡ mệnh đề và citation phụ thuộc, không gọi thay thế, trace không có dữ liệu gốc |
| RV09 | Đã dùng hai slot và bổ sung trạng thái mới | Dựng lại cục bộ đúng head, không hiện lại lời cũ hoặc gửi lần ba |
| RV10 | Câu trước thuộc 3, con trỏ mới 3.1 | Pin bản cũ, từ chối mã lựa chọn chỉ có ở 3.1. Không tính thêm P2 |

Đề xuất chỉ chuyển sang pilot sau khi hoàn thành các điều kiện của E5 và từng mốc 08, có báo cáo độc lập về độ phủ nguồn cùng lỗi còn mở. Khi rollback ngừng phát hành bản mới, giữ bản ghim của phiên cũ, quyền thu hồi và sổ lượt. Không tự nhập nội dung nháp vào production.


## Bổ sung VN-DIALOGUE-1 · HOLD

[Thử nghiệm tham chiếu](../05-evaluation/no_llm/README.md) phát hiện gán ảnh sai hồ sơ, nhầm lệnh rút ý thành đổi chủ đề, bỏ sót cấp quyền và gán hành động cho người chỉ đọc tin. Giữ cờ tắt. Để xét lại phải đạt hồi quy theo từng lỗi, có kết quả lô độc lập, nguồn đã duyệt và số lần thử gọi model bằng 0 trên tuyến cục bộ. Không dùng kết quả kiểm cấu trúc thay quyết định an toàn.


## VN-DIALOGUE-2 · Đối chiếu luật tiếng Việt

[Kết quả và những điểm lùi](../05-evaluation/no_llm/v2/README.md) · HOLD. Đã sửa đủ 26 lượt trước. V2 còn gán nhầm 8/24 câu trung tính mới. Bản REVIEW đã xem các ca này nên chỉ dùng làm hồi quy. Chưa có lô kín hoặc nghiệm thu sản phẩm.


## REVIEW-240 · Phân biệt lời kể và hành động

[REVIEW và V2](../05-evaluation/no_llm/review240/README.md) · HOLD. REVIEW đúng cả hai câu cuối ở 150/240 cặp. Cần xử lý bỏ sót lời khai trong câu pha trộn và gán nhầm đối tượng, rồi đánh giá độc lập trên bản mới trước khi xét lại.
