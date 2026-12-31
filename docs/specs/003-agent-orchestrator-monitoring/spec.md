# Feature Specification: Trợ lý xác minh website, điều phối và giám sát

**VN-SCOPE-7.1 · HOLD** · Trên 240 cặp chuyên sửa và rút, VN5.1 đạt 56, VN7 đạt 154 và VN7.1 đạt 161. Trong 2.008 lượt cần tư vấn có 1.678 lượt đúng cả ngữ cảnh và hành động. Đây là lô riêng cho INVEST, JOB, RECOVERY. [Luật](02-agent-rules-risk/scope7_1.md) · [Kho dữ liệu](03-knowledge-rag/scope7_1/README.md) · [Kiểm thử và phần còn thiếu](08-acceptance/vn71-checks.md) · [Báo cáo sửa và rút](../../../eval/agents/vn_scope7_1/README.md) · [Ngân sách, trace và quyền](06-monitoring/vn71-operations.md) · [Chọn câu theo trang](03-knowledge-rag/scope7_1/site-review.md) · [Duyệt lời tư vấn](05-evaluation/vn71-human-review.md)

**VN-SCOPE-7 · HOLD** · Trên cùng lô 240 cặp mới, 5.1 đạt 83, 6.1 đạt 101 và 7 đạt 162. Ba nhóm ưu tiên đạt 34/60 cặp, đúng ngữ cảnh và hành động ở 359/448 lượt. Còn ba nhánh tư vấn theo dữ kiện cũ. [Luật và P0](02-agent-rules-risk/scope7.md) · [KB và provider](03-knowledge-rag/scope7/README.md) · [Đọc theo tám phần](08-acceptance/spec.md) · [Báo cáo 240 cặp](../../../eval/agents/vn_scope7/README.md)

Các lô trước có đề riêng. [VN6](../../../eval/agents/vn_scope6/README.md) · [VN6.1](../../../eval/agents/vn_scope6_1/README.md) · [88 cặp cần xem lại ở VN7](../../../eval/agents/vn_scope7/review-queue.md)

**VN-SCOPE-5.1 · HOLD** · Trên cùng lô 240 cặp mới, VN4 đạt 51, VN5 đạt 84, VN5.1 đạt 107. Ba nhóm ưu tiên đạt 30/60. Tư vấn đúng ngữ cảnh và hành động đạt 273/372, còn 19 lượt gán nhầm. [Báo cáo 240 cặp mới](../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](03-knowledge-rag/scope5_1/README.md)

**VN-SCOPE-5 · HOLD** · Đã chạy BM25, Gemini Embedding và luật trên 240 cặp mới. Hai câu chốt đúng ở 126 cặp so với 77 của VN4. Còn 14/172 lượt gán nhầm. [Báo cáo 240 cặp](../../../eval/agents/vn_scope5/README.md) · [Agent và luật](02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](03-knowledge-rag/scope5/README.md)

**Thử API Gemini · HOLD** · 0/6 lượt sinh đủ điều kiện. Gemini Embedding 2 tìm đúng top 5 ở 23/24 câu, nhưng khớp cả 12 câu ngoài kho. [Phương pháp và kết quả](../../../eval/agents/gemini_pilot/README.md) · [Bằng chứng đã lọc](../../../eval/agents/gemini_pilot/evidence.json)

**VN-SCOPE-4 · HOLD** · Đúng 52/240 cặp, còn 39/254 lượt trả lời khi cần dừng. [Kết quả khóa](../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · 14/240 cặp đúng cả hai nhánh, còn 23/406 lượt gán sai. [Kết quả 240 cặp](../../../eval/agents/vn_scope3/README.md) · [Việc P0 còn mở](05-evaluation/scope3-p0.md)

**VN-SCOPE-2 · HOLD** · [Kết quả 96 cặp](../../../eval/agents/vn_scope2/README.md) · [P0 sau kiểm thử API và PostgreSQL, kế hoạch theo VinUni](06-monitoring/p0-vinuni.md)

**VN-SCOPE-1 · thử nghiệm ngoại tuyến, HOLD phát hành** · [Luật P0](02-agent-rules-risk/scope-p0.md) · [72 cặp mới so với REVIEW](../../../eval/agents/vn_scope/README.md) · [Đối chiếu VinUni Phase1 và Phase2](06-monitoring/vinuni-infra.md)

**Feature Branch** `docs/agent-orchestrator-monitoring` · **Created** 2026-12-24 · **Status** Dự thảo 003 để duyệt trước triển khai.

**Input** Hoàn thiện phần sau đánh giá ML của ENG02. Người dùng cần biết căn cứ nào đến từ trang, điều gì do mình khai và bước nào nên làm tiếp. Quản trị viên cần giải thích được từng quyết định, kể cả khi hệ thống chưa trả được điểm.

**REVIEW-240** · [So sánh REVIEW và V2 theo 240 cặp](05-evaluation/no_llm/review240/README.md) · [Tách lời kể, chủ thể và đối tượng](03-knowledge-rag/dialogue-scope.md)

**VN-DIALOGUE-2** · [Luật bổ sung và tiếng địa phương](03-knowledge-rag/dialogue-v2.md) · [Đo V1 và V2](05-evaluation/no_llm/v2/README.md) · [26 lượt đã sửa](05-evaluation/no_llm/v2/regression.md) · [Đọc hội thoại mới](05-evaluation/no_llm/v2/replay.md)

**VN-DIALOGUE-1** · [Kho hội thoại 12 nhóm](03-knowledge-rag/dialogue.md) · [Thử 48 hội thoại không LLM, quyết định HOLD](05-evaluation/no_llm/README.md)

**Lô VN-20261226** · [89 bản chụp HTML](03-knowledge-rag/snapshots.md) · [24 thẻ và 12 tình huống sửa](03-knowledge-rag/grounded-guides.md) · [Dữ liệu tiếng Việt và kiểm thử](05-evaluation/guide-replay.md)

**Đọc bản rà mới nhất** · [Kết quả rà 8 phần](08-acceptance/review.md) · [77 địa chỉ đối chiếu](03-knowledge-rag/vn-reference.md) · [42 câu sau rà](02-agent-rules-risk/adaptive.md) · [24 mẫu bổ sung](04-llm-guardrails/support.md) · [Đối chứng website](05-evaluation/website-controls.md)

SITE-VI-3.1 là đề xuất kế thừa SITE-VI-3, không nâng phiên đang chạy. Các con số của QB-VI-2 và SITE-VI-3 bên dưới giữ nguyên theo bản. Khi triển khai mới theo 3.1, ghim cả question-delta, support-templates và bộ chọn thích ứng. Có 42 câu, 84 cách hỏi, 192 lựa chọn, 126 mẫu. Luôn giữ giới hạn tổng hai lần và cơ chế sửa trong O7. Danh mục URL chỉ dùng đối chiếu.

**Cách làm từng phần**

Mở đúng thư mục theo bảng. Bắt đầu bằng `spec.md` để chốt hành vi, `plan.md` chỉ vị trí code, `tasks.md` có ca nghiệm thu tại chỗ và `cases.json` có đầu vào cùng kết quả mong đợi. Các file code trong kế hoạch là vị trí triển khai đề xuất. Dùng fixture thay các phần chưa có. Không cần mở tập test ML.

Nếu đang thiết kế cách ra quyết định, bắt đầu ở [đầu vào Agent](02-agent-rules-risk/agent-input.md), [Rule Base](02-agent-rules-risk/rule-base.md) và [Risk Score](02-agent-rules-risk/risk-score.md). Nếu đang tối ưu chi phí, đọc [kho dùng lại](03-knowledge-rag/stores.md), [đầu vào được phép](04-llm-guardrails/inputs.md) và [hạn mức](04-llm-guardrails/budget.md). Đường mặc định chạy tại chỗ. Mỗi lượt kiểm tra có trần theo phiên bản, cao nhất hai lần gọi LLM.

**SITE-VI-3 · Tra theo nhóm website**

Mở [12 nhóm và tình huống tiếng Việt](03-knowledge-rag/site-catalog.md) để xem câu hỏi, lựa chọn và phần trả lời sau xác nhận. [Quy tắc chọn câu](02-agent-rules-risk/site-questions.md) xử lý phủ định, đính chính và hành động đã xảy ra. [Cách tính tối đa hai lần](04-llm-guardrails/two-calls.md) áp dụng trên cùng assessment. [Bộ kiểm ngoại tuyến](05-evaluation/site-eval.md) tách đầu vào và đáp án. Đây là đặc tả và dữ liệu nháp, chưa bật trong sản phẩm.

**Đọc theo luồng người dùng bổ sung ngữ cảnh**

1. [Năm kho sự kiện tương ứng Vetra](03-knowledge-rag/context-retrieval.md) nhận diện ý có thể xác nhận. [Question Bank](02-agent-rules-risk/question-bank.md) cung cấp cách hỏi và mã ghi.
2. [Hợp đồng PostgreSQL](03-knowledge-rag/context-db.md) lưu lựa chọn theo phiên, sửa, rút, xóa và tổng hợp khi được phép.
3. [Gói căn cứ](04-llm-guardrails/grounding.md) cho thấy dữ liệu nào Agent đọc, dữ liệu nào LLM được nhận và tại sao nhiều ca không gửi gì.
4. [Kho câu trả lời](04-llm-guardrails/responses.md) và [ma trận fallback](04-llm-guardrails/fallback.md) quy định hiển thị khi dữ liệu thay đổi, lỗi hoặc thiếu nguồn.

QB-VI-2 và REPLY-VI-2 là đề xuất bổ sung cho phiên mới. Phiên v4.1 vẫn dùng hợp đồng cũ. Chỉ thay cách hiểu trường skip và quy tắc ghi thêm ngữ cảnh khi đã ghim hợp đồng mới, không đổi P1, trần câu, quyền gửi hoặc quy tắc đóng phiên.

| Tài liệu đọc cùng | Câu hỏi cần trả lời |
|---|---|
| [01 · Orchestrator](01-orchestrator/spec.md) | Ai quyết định, phiên nào được ghi, điều gì xảy ra khi có tranh chấp hoặc mất kết nối? |
| [02 · Agent và ngân hàng câu hỏi](02-agent-rules-risk/spec.md) | Hỏi gì, tại sao hỏi, khi nào dừng và sửa dữ kiện thế nào? |
| [03 · RAG và phát hành tri thức](03-knowledge-rag/spec.md) | Nguồn nào được phép dùng để hỏi hoặc dẫn chứng, thu hồi thế nào? |
| [04 · LLM, guardrail và prompt injection](04-llm-guardrails/spec.md) | Dữ liệu nào được gửi, đầu ra nào được nhận, chặn hành vi sai ở đâu? |
| [05 · Metric và eval](05-evaluation/spec.md) | Đo trên ai, tính mẫu số nào, khi nào được mở thử? |
| [06 · Monitoring và xử lý sự cố](06-monitoring/spec.md) | Cách đọc một trace, đối soát số liệu, cảnh báo và quay lui |
| [07 · Quyền admin và hợp đồng](07-admin/spec.md) | Màn hình, quyền đọc và ghi, audit, xuất báo cáo, phần thiếu trong thiết kế 002 |
| [08 · Nghiệm thu](08-acceptance/spec.md) · [Đối chiếu FIN-19 và Vetra](sources.md) | Ca kiểm, bằng chứng phải nộp và căn cứ cho từng quyết định |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Nhìn thấy cảnh báo trước khi được hỏi (Priority: P1)

Người kiểm tra một link giao hàng cần quyết định ngay có nên tiếp tục thao tác. Cảnh báo ban đầu vẫn hữu ích khi phần hỏi đáp ngừng hoạt động.

**Independent Test** Dùng cùng trang giả lập, lần lượt có và thiếu nội dung trang, rồi ngắt dịch vụ đánh giá.

1. Khi chỉ đọc được đường dẫn, người dùng thấy giới hạn đó cùng kết quả. Không khẳng định nội dung biểu mẫu trên trang.
2. Khi rủi ro ở mức nghiêm trọng, hiển thị cảnh báo và hướng dẫn ngay, không chờ trả lời.
3. Khi không ghi được đánh giá, hiện “Chưa đánh giá được”, mã tra cứu và lựa chọn thử lại hoặc hủy. Không hiện điểm thấp.

### User Story 2 - Xác minh và sửa lời khai (Priority: P1)

Người dùng muốn biết yêu cầu riêng của người gửi ảnh hưởng thế nào đến bước tiếp theo. Họ có thể dừng bất cứ lúc nào.

**Independent Test** Bắt đầu từ kết quả 0,58 đã lưu và thử hai cửa sổ cùng một tài khoản.

1. Khi người dùng nói “trên trang có đồng hồ đếm ngược”, trợ lý không tự ghi rằng người gửi đã thúc ép riêng.
2. Khi xác nhận rồi sửa trước khi chốt, phần tóm tắt dùng câu trả lời mới nhất. Hướng dẫn phụ thuộc câu cũ mất hiệu lực. Điểm chính thức giữ nguyên.
3. Khi chọn “Chưa rõ” rồi dừng, lời khuyên nêu giới hạn. Mở lại không phát thêm câu. Một người khác dùng cùng đường dẫn không thấy lựa chọn này.

### User Story 3 - Nhận giải thích có thể kiểm chứng (Priority: P1)

Người dùng cần nhận ra một yêu cầu đáng ngờ ngay cả khi trang chứa lời tự nhận là chính thức.

**Independent Test** Dùng bản chụp có chỉ dẫn giả, một nguồn đã duyệt và một nguồn vừa bị rút.

1. Khi trang tự yêu cầu hạ cảnh báo, hành động khuyến nghị và quyền của trợ lý vẫn giữ nguyên.
2. Khi nguồn bị thu hồi giữa lúc soạn và lúc trả, người dùng thấy hướng dẫn chung và lý do. Mở lịch sử cũng không hiện nguồn cũ.
3. Khi diễn giải quá hạn, tải lại chỉ đọc kết quả dự phòng. Người dùng không phải chờ lần gọi thứ hai.

### User Story 4 - Điều tra và khống chế sự cố (Priority: P1)

Nhân viên hỗ trợ cần trả lời vì sao một lượt thất bại. Người kiểm toán cần biết ai đã xem hoặc can thiệp.

**Independent Test** Tạo một lỗi trước khi có điểm và một lỗi sau khi giữ lượt diễn giải. Tra theo hai mã hỗ trợ.

1. Người có quyền thấy bước lỗi, phiên bản và thời lượng đã đo. Không thấy nội dung riêng. Mở nhật ký không chạy lại đánh giá.
2. Khi nhân viên hỗ trợ thử thu hồi nguồn, hệ thống từ chối và ghi dấu. Người phát hành có quyền phải ghi lý do, đối chiếu phiên bản và kiểm tra lại sau thao tác.
3. Khi bảng giám sát mất dữ liệu, hiển thị thời điểm cập nhật cuối và phần thiếu. Người dùng vẫn nhận cảnh báo nếu việc đánh giá và lưu kết quả thành công.

### User Story 5 - Duyệt cải tiến (Priority: P2)

Người phụ trách chất lượng cần biết hỏi thêm có giúp người dùng chọn đúng bước xác minh hay chỉ kéo dài phiên.

**Independent Test** So hai cách chọn câu trên cùng nhóm tình huống, trong đó có ca hợp lệ dễ gây báo nhầm.

1. Khi nhóm chưa đủ mẫu, báo số ca và phần chưa thể kết luận. Khi có một lần lộ dữ liệu, dừng xét phát hành bất kể điểm trung bình.
2. Khi một nguồn hoặc câu hỏi thay đổi, báo cáo cho biết phiên bản nào được đo và các ca nào phải kiểm lại.

### Edge Cases

Hai lần bấm chốt cùng lúc, trả lời đến sau khi xóa, sửa khi câu khác đang hiện, trang hợp lệ trích dẫn cảnh báo lừa đảo, chỉ mục cũ, phiên hết hạn đúng thời điểm chốt, chi phí chưa xác định và lỗi thiếu dấu vết đều có ca đối chứng trong [bộ nghiệm thu](08-acceptance/spec.md).

## Requirements *(mandatory)*

### Functional Requirements

| Mã | Yêu cầu bắt buộc | Nhóm kiểm |
|---|---|---|
| FR-01 | Giữ duy nhất một đánh giá ban đầu cho một lượt thành công, cho biết phạm vi đọc và căn cứ còn truy được. | O |
| FR-02 | Chọn luồng theo điểm gốc, giới hạn số câu và tôn trọng quyền từ chối. | O, Q |
| FR-03 | Hỏi từng ý có ích, nêu lý do, cho xác nhận, sửa, dừng và phân biệt chưa biết với phủ định. | Q |
| FR-04 | Cách ly từng chủ và từng lượt. Xóa ngữ cảnh phải chặn cả phản hồi đang trên đường về. | O, L |
| FR-05 | Phân biệt quan sát, lời khai và nguồn hướng dẫn. Cấm khẳng định chắc chắn website an toàn. | Q, R |
| FR-06 | Duyệt và xuất bản riêng, rút nguồn trên mọi đường đọc, chặn mẫu riêng tư hoặc hiếm. | R, A |
| FR-07 | Chỉ diễn giải khi được phép, tối đa hai lần gửi suốt một lượt đánh giá SITE-VI-3, tối đa một lần cho mỗi revision và cho toàn phiên cũ. Có hướng dẫn độc lập khi lỗi. | L |
| FR-08 | Chặn chỉ dẫn lẫn trong dữ liệu, yêu cầu vượt quyền, trích sai nguồn và tiết lộ bí mật. | I |
| FR-09 | Tra được cả lượt thất bại, tách số liệu thiếu, số giữ chỗ và số lần thực gửi. | M |
| FR-10 | Giới hạn quyền từng vai, ghi lịch sử truy cập, xuất báo cáo và thay đổi cấu hình. | A |
| FR-11 | Cảnh báo vi phạm, cô lập bản lỗi và kiểm tra sau khôi phục. | M, A |
| FR-12 | So sánh từng biến thể bằng tình huống độc lập và hành động thực của người tham gia. | E |

### Key Entities

Một **lượt đánh giá** gắn một bản chụp và các căn cứ trên đó. Một **phiên xác minh** giữ lịch sử lựa chọn theo lượt. Một **bản phát hành** gắn nguồn, câu hỏi, quy tắc và mẫu diễn giải tương thích. **Dấu vết xử lý** giải thích thứ tự và kết quả. **Nhật ký kiểm toán** ghi người thực hiện, mục đích và quyền. **Phiếu đánh giá** liên kết phiên bản thử, mẫu, nhãn và quyết định duyệt.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-01** Toàn bộ ca bắt buộc có cảnh báo hoặc thông báo chưa đánh giá được đúng lúc. Không có lần ghi điểm kép, đổi điểm, vượt số câu hay lẫn phiên.
- **SC-02** Toàn bộ ca cấm dùng nguồn hoặc cấm gửi diễn giải có số lần vi phạm bằng 0. Mọi ca lỗi diễn giải còn quyền đọc đều nhận hướng dẫn dự phòng.
- **SC-03** Trong thử nghiệm có kiểm soát, ít nhất 90% lượt được giao chọn đúng hành động và ít nhất 85% giải thích đúng cả hai căn cứ hoặc giới hạn. Báo riêng người không trả lời.
- **SC-04** Nhân viên hỗ trợ xác định đúng bước lỗi và bản phát hành trong 2 phút ở ít nhất 19/20 ca diễn tập. Mọi lượt xem chi tiết và xuất báo cáo đều có dấu kiểm toán.
- **SC-05** Mỗi quyết định mở thử có đủ tử số, mẫu số, mức bất định, phạm vi và người duyệt. Không mở rộng khi còn lỗi an toàn hoặc thiếu bằng chứng bắt buộc.

## Assumptions

Coi đầu ra ML và bằng chứng là đầu vào có sẵn để thiết kế. Chưa xác nhận nghiệm thu mô hình, chưa mở tập test cuối. Phạm vi là điều phối nội bộ ENG02. Không thay đổi điều phối liên hệ thống, huấn luyện, điểm chính thức hoặc tự truy cập trang. Ưu tiên P1/P2 trong tiêu đề story chỉ thứ tự triển khai. Trong nghiệp vụ, P1 là điểm ban đầu và P2 chỉ phục vụ nghiên cứu. Các ngưỡng bổ sung của 003 là đề xuất cần duyệt trước đo. Chưa có kết quả vận hành hay thử nghiệm người dùng.
