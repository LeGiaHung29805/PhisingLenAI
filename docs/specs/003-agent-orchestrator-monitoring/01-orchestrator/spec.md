# 01 · Điều phối từ yêu cầu tới lời khuyên

**VN-SCOPE-7.1 · HOLD** · Xử lý phần đang chờ theo từng vụ và trường. Đổi trường khác không tự giải quyết phần chưa chắc. Xác nhận phải kiểm phiên bản và quyền của chủ phiên. [Sửa và rút](../02-agent-rules-risk/scope7_1.md) · [API và lưu trạng thái](../08-acceptance/vn71-checks.md) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Đọc sau xác nhận](../02-agent-rules-risk/vn71-owner.md)

**VN-SCOPE-7 · HOLD** · Bản thử kiểm từng đề xuất trên trạng thái tách theo vụ. Đúng cả nhánh sửa và rút ở 34/48 cặp, còn 11/48 lượt rút mất phần cần giữ. [Giao dịch cập nhật](../02-agent-rules-risk/scope6.md) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · Giữ trường chờ theo sự kiện, kiểm lời sửa trên bản sao trước khi nhận thay đổi. Xóa lịch sử khiến cả ba phiên bản đạt 0/240 cặp. Chưa nối lưu phiên thật. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md)

**VN-SCOPE-5 · HOLD** · Thử nghiệm giữ lịch sử theo sự kiện và chỉ dùng gợi ý đúng nhóm. Hai phiên bản đều đạt 0/240 cặp khi xóa lịch sử sau từng lượt. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**VN-SCOPE-4 · HOLD** · Đã thử xác nhận hai thuộc tính và rút riêng một ý trên PostgreSQL. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · Tách trạng thái đã xác nhận với ý đang nghi ngờ, kiểm hạn trước ghi. [Đánh giá từng lượt](../../../../eval/agents/vn_scope3/README.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

Đã thử xác nhận qua HTTP, khóa theo revision và chống ghi trùng trên nhánh riêng. [P0 và hạ tầng sau đối chiếu VinUni](../06-monitoring/p0-vinuni.md)

[Phiên xác nhận VN-SCOPE-1](../../../../eval/agents/vn_scope/session.py) · [Thứ tự xử lý, timeout và rút lời](../02-agent-rules-risk/scope-p0.md) · [Thiết kế lưu bền](../06-monitoring/vinuni-infra.md)

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Thiết kế 08](../../v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx) · [Giao dịch và TTL của 002](../../002-hax-postgresql-handover/HANDOVER.md)

[Giao dịch bổ sung, sửa và rút ngữ cảnh](../03-knowledge-rag/context-db.md)

## O1 · Ranh giới quyết định

ORC-01 bên ngoài chỉ truyền đầu vào và tùy chọn. Orchestrator ENG02 gắn chủ thể, thời hạn, phiên bản, quyền gọi và thứ tự ghi. Dịch vụ đánh giá chịu trách nhiệm P1. Bộ xác minh quyết định câu hỏi và dữ kiện. Agent chỉ dùng dữ liệu được cấp để giúp chọn bước kế tiếp. Màn hình, công cụ tìm kiếm và mô hình sinh đều không được gán điểm, sửa phiên bản hoặc tự xác nhận thay người dùng.

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant O as Orchestrator
    participant P as Đánh giá
    participant V as Xác minh
    participant K as Tri thức
    participant L as Diễn giải
    U->>O: Kiểm tra
    O->>P: Bản chụp và cấu hình đã ghim
    alt Không thể chốt
        O-->>U: Lỗi và mã tra cứu
    else Đã ghi P1 một lần
        O-->>U: Cảnh báo, phạm vi, căn cứ, hướng dẫn
        opt VERIFY hoặc người dùng chủ động kiểm tra sâu
            O->>V: Mở hoặc lấy đúng phiên
            loop Còn ý có ích trong giới hạn
                V->>K: Tra gợi ý đã lọc
                V-->>U: Một câu và lý do
                U->>V: Xác nhận, sửa hoặc dừng
            end
            V->>O: Trạng thái và phiên bản vừa chốt
            O->>K: Kiểm lại mẫu và quyền nguồn
            opt MISS đủ điều kiện, đã giữ lượt
                O->>L: Một yêu cầu đã lọc
                L-->>O: Đề xuất có cấu trúc hoặc lỗi
            end
            O-->>U: Lời khuyên qua kiểm tra cuối
        end
    end
```

## O2 · Gate 1 và chống ghi trùng

1. Tạo `trace_id` phía máy chủ trước bước có thể lỗi. Phân biệt mỗi lần nhận HTTP bằng `attempt_id`. Gửi lại thành công tham chiếu trace gốc sau kiểm quyền. Batch có trace cha và trace con theo chỉ số. Tối đa 100 phần tử, giữ thứ tự và lỗi riêng. 101 từ chối cả lô trước suy luận.
2. Xác thực, kiểm trạng thái tài khoản, chủ snapshot và hạn mức. Chỉ HTTP(S) với tối đa một trong HTML hoặc snapshot tham chiếu. Không thực thi trang. Vượt giới hạn truyền trả 413. Riêng HTML trên 2 MiB, hỏng hoặc không đọc được DOM thì ghi lý do và xét URL. Không tải bổ sung theo URL.
3. Khóa logic là `(owner, operation, idempotency_key)`. So dấu vân tay của toàn bộ đầu vào chuẩn hóa có ảnh hưởng, gồm tùy chọn diễn giải và nội dung snapshot. Cùng khóa khác nội dung trả 409. COMPLETE trả biên nhận cũ sau khi kiểm xóa và thu hồi. DELETED trả 410 cho chính chủ. PENDING cùng nội dung chờ trong hạn hoặc 409 `IN_PROGRESS` có thể thử lại cùng khóa. Sau lease 30 giây kiểm tài nguyên trước khi tiếp quản, đổi số thế hệ để worker cũ không thể ghi. FAILED chưa ghi tài nguyên mới được thử lại khi lỗi tạm thời.
4. Ghim snapshot, bundle, extractor, calibration, taxonomy, policy, KB và Question Bank. Cùng snapshot cho B0 và suy luận. B3 khi có URL và DOM hợp lệ, thiếu chữ ghi `TEXT_MISSING`. B1 khi chỉ có URL, hoặc khi B3 lỗi còn thời gian. URL-only được yêu cầu từ đầu là OK, mất kênh đã yêu cầu là DEGRADED. H1–H3 lỗi riêng trả ABSTAIN cho nhãn đó. Không thay P1 bằng luật, P2 hay B4 shadow.
5. Kiểm điểm hữu hạn trong [0,1], phiên bản và liên kết snapshot của mọi E-ID. Ghi snapshot, assessment, route, hạn mức, evidence, nhãn, trace tối thiểu và COMPLETE nguyên tử. Nếu thiếu bundle tối thiểu, quá hạn hoặc ghi thất bại, trả 503 kèm trace lỗi ngoài giao dịch hỏng. Không có assessment dở dang. Dịch vụ tổng hợp dashboard có thể ngừng độc lập.
6. Chỉ trả P1 đã commit. Không giữ khóa trong lúc chờ mạng hay người dùng. Đổi snapshot sau chốt tạo lượt mới. Đính chính cùng sự việc theo O7. Đề xuất hạn xử lý Gate 1 là 1.500 ms từ lúc đủ đầu vào, gồm ghi và nhánh hạ cấp. Chừa 100 ms cho ghi, chỉ thử B1 nếu còn ít nhất 250 ms. Đo riêng p95 theo [Monitoring](../06-monitoring/spec.md).

## O3 · Gate 2

So điểm chưa làm tròn. Dòng đầu đúng thắng. Lưu `reason_code` và giới hạn ngay khi chốt. Không nhận route, mức, trọng số, phiên bản hoặc quyền gọi do client gán.

| Điều kiện | Route và số câu tối đa | Hành vi |
|---|---|---|
| Không có P1 hợp lệ | FAIL_CLOSED · 0 | Không tạo phiên, không ghi route giả vào assessment |
| ≥0,85 | EXPLAIN_ONLY · 0 | EARLY_STOP, cảnh báo ngay, mẫu cục bộ |
| [0,65 tới 0,85) và đã đủ căn cứ | EXPLAIN_ONLY · 0 | Đủ khi có hành động bảo vệ cụ thể được luật duyệt, không còn mục có thể thay đổi hướng dẫn |
| [0,65 tới 0,85) còn mục cần làm rõ | VERIFY · 2 | Cảnh báo trước khi mời |
| [0,35 tới 0,65) | VERIFY · 3 | Có thể dừng trước câu đầu |
| <0,35 và vừa thiếu kênh vừa có dấu nhạy cảm | VERIFY · 1 | Ghi cả hai cờ do backend xác định |
| Còn lại | SKIP · 0 tự động, trần tùy chọn 1 | Nêu phạm vi đã kiểm, không đảm bảo an toàn |

Dấu nhạy cảm là mã đã duyệt có E-ID hợp lệ về yêu cầu đăng nhập, mã xác nhận, thanh toán hoặc cài đặt. `invite_verify=false` ẩn lời mời, vẫn giữ cảnh báo và route đã lưu. Với SKIP mức thấp, `max_turns=1` là trần tùy chọn theo seed 002. Chỉ khi người dùng chủ động chọn `Start.deep_check=true` mới xét một câu phù hợp. Ghi `session_route=VERIFY`, lý do USER_DEEP_CHECK, giữ nguyên route gốc SKIP và cấm LLM. Không nâng trần ở dải khác, không buộc phải có câu.

## O4 · Máy trạng thái và bất biến

| Sự kiện | Điều kiện và ghi nguyên tử | Kết quả |
|---|---|---|
| start | VERIFY hoặc ngoại lệ USER_DEEP_CHECK, chủ hợp lệ, khóa assessment, chưa có phiên và chưa xóa | Tạo một ACTIVE, TTL tuyệt đối 24 giờ. Nếu đã có, đọc trạng thái hiện tại, không gia hạn |
| issue | ACTIVE, chưa có câu chờ, còn ngân sách và câu hợp lệ | Ghi mã câu chờ, lý do, tăng số câu riêng đã phát. Tải lại trả cùng câu |
| answer | Chủ đúng, replay trước so revision, ACTIVE, giờ hiện tại trước hạn, đúng câu chờ, đúng một trong answer hoặc skip | YES/NO/UNKNOWN sau xác nhận tạo revision và turn_id, đóng câu chờ, tính lại dữ kiện. Chọn tiếp hoặc dừng trong cùng lần ghi |
| edit | ACTIVE, replaces_turn_id là bản hiệu lực của cùng câu, đúng revision | Thêm bản thay thế, bỏ phụ thuộc cũ, tính lại. Giữ câu đang chờ nếu còn phù hợp, nếu mất hiệu lực thì hủy, không hoàn số đã phát |
| finish | Đủ theo [luật câu hỏi](../02-agent-rules-risk/spec.md), hết ý hoặc hết lượt | COMPLETED, không còn câu chờ. Chỉ xét EXPLAIN nếu thực sự đủ |
| skip v4.1, dừng, lỗi không phục hồi | Bỏ qua câu đang chờ hoặc chủ động dừng phiên | EARLY_STOPPED, giữ xác nhận trước đó, không sinh fact cho câu bỏ qua |
| timeout | Giờ máy chủ ≥ expires_at trước khi nhận ghi mới | EXPIRED, không gọi ngoài, trả mẫu với giới hạn |
| resume | Kiểm quyền, TTL, xóa, revision và nguồn | Chỉ đọc, không phát câu mới, không chấm lại, không mở phiên đã đóng |
| delete | Khóa cùng tài nguyên với ghi và trả lời muộn | Xóa nội dung, ghi dấu xóa, chặn khôi phục từ cache. Giữ quyền đã tiêu và audit tối thiểu |

**Quy ước đếm cần duyệt.** Tài liệu 08 tính câu xác nhận, 002 giới hạn cả câu đã phát. 003 giữ hai số riêng. `issued_count` đếm ý mới đã cấp một lần, `confirmed_count` đếm ý đã xác nhận kể cả UNKNOWN. `remaining_turns = limit − issued_count` là số câu **mới** còn được cấp. Câu đang chờ vẫn trả lời được khi số này bằng 0. Không tự đóng trước khi xử lý câu cuối. Giới hạn cả hai số theo route. Sửa không tăng hai số. Cần lưu câu chờ và lịch sử phát bền vững, xem [chênh lệch hợp đồng](../07-admin/spec.md).

Mỗi thao tác thay đổi dữ kiện hoặc trạng thái phiên hợp lệ tăng `session_version` đúng một lần, kể cả khi phát câu kế trong cùng giao dịch. Hai tab khác khóa cùng revision chỉ một bên thắng, bên còn lại 409 đọc lại. Cùng khóa và nội dung đã commit trả cùng biên nhận, không đưa lời khuyên lỗi thời vào UI. Sau xóa phiên giữ dấu chặn start riêng theo assessment. Sau xóa cả lượt không trả nội dung dù còn khóa cũ. Không biến tombstone thành trạng thái phiên mới.

## O5 · Chốt và nhận kết quả muộn

Chốt revision trước khi tìm mẫu cuối. Chụp `(owner, assessment, session, revision, release, epoch, policy, purpose)` cho tác vụ. So lại ngay trước khi gửi và trước khi lưu hoặc trả. Nếu mất quyền thì không trả dữ liệu. Nếu nguồn đổi hiệu lực hoặc kết quả muộn, loại kết quả và chỉ trả mẫu độc lập cho chủ còn quyền. Không để tác vụ cũ ghi đè bản mới. Mọi đường chốt đều dùng [cùng ngân sách](../04-llm-guardrails/spec.md).

## O6 · Lệnh bổ sung khi đã ghim QB-VI-2

Chỉ ACTIVE được bổ sung, sửa hay rút trong cùng phiên. Tách chọn câu Agent phát khỏi tự khai chủ động. Với issue đang chờ, CHOOSE ghi một option theo câu. SKIP của QB-VI-2 chỉ đóng ý đó, giữ lượt đã phát, không tạo fact. Lệnh end mới dừng toàn phiên. Với xác nhận đề xuất, kiểm revision và đúng chủ. Mỗi lệnh thành công tăng revision một lần. Giữ lệnh xóa cho cả phiên đóng.

Đếm issued theo issue, confirmed theo số ý đã phát từng được xác nhận, effective_facts theo head đang hiệu lực. Bổ sung chủ động chỉ tác động effective_facts hoặc context, trừ khi trả đúng câu đang chờ. Rút không hoàn lượt. Nếu đủ căn cứ sau bổ sung thì chốt ngay, bỏ đề xuất còn lại. Thời hạn và giới hạn câu vẫn như O4. Không lập lại assessment để xử lý một bổ sung đang hợp lệ.

## O7 · Đính chính cùng việc sau chốt SITE-VI-3

Chỉ với phiên ghim SITE-VI-3 đã COMPLETED, còn quyền và trong hạn 24 giờ tính từ khi mở phiên, nhận AMEND_CONTEXT cho chính chủ muốn bổ sung, sửa hoặc rút một lựa chọn. Không chạy lại start, answer hay FINALIZE cũ. Từ chối phiên kết thúc vì bỏ cuộc, lỗi, hết hạn hoặc xóa. Giữ nguyên P1, snapshot, lịch sử chốt, trạng thái đóng và số câu đã hỏi. Không tự phát thêm câu. Hiện kết quả mới dưới nhãn “Đã cập nhật theo thông tin bạn bổ sung”. Nếu đính chính thay đổi hướng dẫn, nói rõ điều gì vừa đổi.

Yêu cầu gồm khóa lặp an toàn, expected_revision, op, question_id, option_code khi có, previous_id nếu thay hoặc rút, và proposal_id nếu xác nhận. Theo [giao dịch bổ sung](../03-knowledge-rag/context-db.md). Khi chốt bổ sung chỉ đánh giá bản hiện tại. Nếu còn nhiều ý chưa xác nhận thì giữ hướng dẫn có điều kiện. Yêu cầu giải thích lại là lệnh riêng tại revision đã xác nhận, không tự kích hoạt khi ghi. Áp dụng [trần toàn lượt kiểm tra](../04-llm-guardrails/two-calls.md).

## SITE-VI-3.1 · [Điều phối](../02-agent-rules-risk/adaptive.md)

O7 áp dụng cho cả SITE-VI-3.1. Khóa release và mapping trước start. Khi bổ sung làm câu đang chờ hết giá trị, đóng SUPERSEDED cùng giao dịch chuyển head. NO_OPTION đóng như SKIP của QB-VI-2. Không hoàn lượt, không chèn câu mới lúc có cảnh báo khẩn.
