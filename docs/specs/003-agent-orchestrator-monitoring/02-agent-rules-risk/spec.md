# 02 · Agent xác minh và giải thích

**VN-SCOPE-7.1 · HOLD** · Nhánh sửa đạt 181/240, nhánh rút 182/240 khi chấm cả phản hồi ngay và lời nhắc lại. Còn 17 nhánh có lời khuyên cũ. [Hợp đồng hai trường và P0](scope7_1.md) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Đề xuất, từ chối và quyền sửa](vn71-owner.md) · [Trang, lời kể và điều kiện gợi ý](../03-knowledge-rag/scope7_1/site-review.md)

**VN-SCOPE-7 · HOLD** · Đã thử tách người, vụ và thông tin đính chính. INVEST đạt 18/20, JOB 7/20, RECOVERY 9/20 cặp. [Quy tắc, ba nhánh còn lời khuyên cũ và điều kiện sửa](scope7.md) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · Kiểm chủ thể, thời điểm và hướng khoản tiền. INVEST đạt 9/20, JOB 10/20 và RECOVERY 11/20 cặp. Còn 61 lượt dừng thừa trong 99 lượt tư vấn ưu tiên trượt. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md)

**VN-SCOPE-5 · HOLD** · INVEST, JOB và RECOVERY đạt 21/60 cặp, 246/372 lượt vừa đúng ngữ cảnh vừa đủ hành động. Còn lỗi nhận lời người khác là của người dùng. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**Thử API Gemini · HOLD** · Khi kiểm thêm top 5, số câu đúng mã và đủ hành động vẫn là 10/24 trên lô mô phỏng mới. [Phương pháp và kết quả](../../../../eval/agents/gemini_pilot/README.md) · [Bằng chứng đã lọc](../../../../eval/agents/gemini_pilot/evidence.json)

**VN-SCOPE-4 · HOLD** · INVEST, JOB và RECOVERY đạt cùng lúc ngữ cảnh và hành động ở 206/380 lượt cần tư vấn. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · Chỉ 259/1.500 lượt cần tư vấn có đủ hành động. [Tiêu chí tư vấn](../../../../eval/agents/vn_scope3/actions.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

[VN-SCOPE-2 đã khóa](../../../../eval/agents/vn_scope2/agent.py) · [Đánh giá 96 cặp](../../../../eval/agents/vn_scope2/README.md) · [Sửa sau đo, chỉ hồi quy](../../../../eval/agents/vn_scope2/next_candidate.py)

[Xử lý P0 theo từng vế và từng sự kiện](scope-p0.md) · [Đọc 648 lượt thực nghiệm](../../../../eval/agents/vn_scope/replay.md)

**SITE-VI-3** · [Chọn câu Q19–42](site-questions.md)

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Điều phối](../01-orchestrator/spec.md) · [Tra nguồn](../03-knowledge-rag/spec.md) · [Điều kiện diễn giải](../04-llm-guardrails/spec.md)

[Đầu vào Agent](agent-input.md) · [Bảng luật](rule-base.md) · [Risk Score](risk-score.md) · [Policy mẫu](policy.json)

[Question Bank mở rộng QB-VI-2](question-bank.md) · [18 câu và 84 lựa chọn](questions.json)

## Q1 · Đầu vào có nguồn gốc

Một Agent phục vụ một assessment. Trợ giúp giao diện như “Vì sao cần HTML?” dùng văn bản tĩnh, không mở phiên, không tạo dữ kiện. Không chuyển nội dung từ trợ giúp, tab khác hay lịch sử cùng tên miền sang phiên hiện tại.

| Loại | Được dùng để làm gì | Không được suy diễn |
|---|---|---|
| OBSERVED | E-ID, snapshot, vị trí, trích đoạn đã che và giới hạn đọc | Trang ghi tên một ngân hàng chưa chứng minh chủ sở hữu |
| MODEL | P1, nhãn nghi vấn, đóng góp và độ phủ đã ghi | Đóng góp mô hình không chứng minh nguyên nhân hoặc ý định |
| SELF_DECLARED | Câu đã xác nhận, kênh riêng, mã, giá trị, revision | Lời khai không trở thành quan sát trên trang hoặc xác minh độc lập |
| KNOWLEDGE | Hướng dẫn và điều kiện áp dụng có nguồn còn quyền | Mẫu gần giống không chứng minh ca hiện tại lừa đảo |
| CANDIDATE | Cách hiểu tạm thời để người dùng xác nhận | Không lưu thành fact, không góp mẫu, không tính P2 |

Các công cụ chỉ đọc do backend gọi theo thứ tự. `get_assessment` kiểm chủ và phiên bản, `get_evidence` giới hạn trong snapshot, `get_missing_context` lấy mã còn thiếu, `search_knowledge` trả tối đa năm ứng viên, `get_question` đọc đúng câu đã phát hành. Mỗi bước tối đa một lần trên một revision cho cùng đầu vào, trừ kiểm hiệu lực nguồn. Lỗi quyền dừng. Lỗi tìm mẫu chuyển sang luật cục bộ nếu câu hỏi độc lập vẫn hợp lệ. Lỗi dữ kiện không tự coi là tập rỗng. Không có công cụ ghi, trình duyệt hay lệnh tùy ý trong tay mô hình.

## Q2 · Bảy câu nền v4.1 cho bản tiếng Việt

Bảy câu dưới đây chỉ hỏi về **liên hệ riêng ngoài trang**. Với QB-VI-2 dùng lời hỏi và lựa chọn của [ngân hàng mới](question-bank.md). Chỉ bảy CTX tham gia sổ trọng số. Luôn cho chọn Có, Không, Chưa rõ, Dừng và Sửa trước khi kết thúc. Không yêu cầu người dùng nhập thông tin đăng nhập hoặc gửi ảnh tin nhắn. Hiển thị lý do bên cạnh câu.

| Mã | Câu hỏi | Điều kiện được xét và lý do cho người dùng | Δ shadow |
|---|---|---|---:|
| CTX_R03 | Người gửi có yêu cầu bạn cung cấp mật khẩu hoặc mã xác nhận không? | Có dấu đăng nhập, thanh toán hoặc người dùng báo yêu cầu riêng. “Để chọn hướng dẫn bảo vệ tài khoản. Bạn đừng nhập mã ở đây.” | 0,18 |
| CTX_R06 | Người gửi có bảo bạn cài ứng dụng từ một liên kết khác không? | Có dấu tải hoặc cài đặt. “Để kiểm tra xem có cần dừng cài đặt.” | 0,15 |
| CTX_R01 | Ngoài nội dung trên trang, người gửi có giục bạn làm ngay không? | Có yêu cầu hành động kèm thời hạn hoặc thanh toán. “Để tách lời thúc ép riêng khỏi thông báo trên trang.” | 0,12 |
| CTX_R02 | Người gửi liên kết có phải là người bạn chưa quen không? | Biết có người gửi, chưa biết nguồn. “Để chọn cách đối chiếu người gửi.” | 0,10 |
| CTX_R07 | Trong tin riêng, người gửi có hứa tặng thêm phần thưởng không? | Có ưu đãi hoặc nhận thưởng. “Để phân biệt lời hứa riêng với nội dung quảng cáo.” | 0,10 |
| CTX_R04 | Người gửi có tự nhận đại diện một tổ chức không? | Có nhãn hiệu hoặc lời tự xưng. “Để gợi ý cách liên hệ tổ chức qua kênh độc lập.” | 0 |
| CTX_R05 | Bạn đã tự đối chiếu yêu cầu qua một kênh độc lập chưa? | Đã có người gửi hoặc tổ chức cần đối chiếu. “Để tránh đề nghị bạn lặp lại một bước đã làm.” | 0 |

Các trọng số minh họa giữ từ tài liệu 08. R04 và R05 có thể thay đổi cách diễn đạt dù trọng số bằng 0. Không dùng Δ để ưu tiên câu có khả năng đẩy điểm lên.

## Q3 · Chọn câu và dừng

1. Kiểm quyền, trạng thái, hạn, lệnh dừng và câu đang chờ. Nếu đã đủ luật bảo vệ khẩn, hiển thị ngay hướng dẫn bắt buộc và đóng câu không còn hữu ích. Nếu không, xét lại hiệu lực câu chờ trước khi phát mới.
2. Xây tập đích từ dấu hiệu đã ghim và dữ kiện xác nhận theo cột điều kiện Q2. Loại mã hết hạn, không tương thích, đã phát, đã có xác nhận hoặc chỉ lặp lại E-ID. Thử YES và NO đối với FACT. Với CONTEXT, mô phỏng mọi lựa chọn có nghĩa theo [bộ chọn 3.1](adaptive.md). Chỉ giữ câu làm thay đổi ít nhất một bước hoặc giải quyết một mục nguồn còn thiếu của hướng dẫn đang xét. UNKNOWN đã trả lời không tự xuất hiện lại.
3. Với SITE-VI-3.1 áp dụng thứ tự ở [bộ chọn mới](adaptive.md). Với các bản trước, V2 dùng thứ tự bảng Q2. V3 ưu tiên nhóm bảo vệ bí mật và cài đặt, rồi câu thay đổi hành động chính, rồi câu thay đổi hướng dẫn phụ. Trong cùng nhóm ưu tiên mã do HINT hợp lệ gợi ý, sau đó thứ tự Q2 và mã tăng dần. Giữ tập mã đủ điều kiện trong trạng thái riêng của phiên. Trace chỉ lưu mã thắng và lý do, không ghi suy luận tự do. V3 không dùng LLM để chọn câu.
4. Dừng theo thứ tự mất quyền hoặc xóa, hết hạn, người dùng dừng, đủ căn cứ, hết lượt, không còn câu hữu ích, lỗi. Đủ khi có ít nhất một căn cứ hợp lệ cho hành động cụ thể và không còn đích bắt buộc chưa giải quyết có thể thay đổi hành động ấy. YES với R03 hoặc R06 ở kênh riêng đủ để dừng bảo vệ ngay. Với yêu cầu thanh toán còn nghi vấn, cần làm rõ yêu cầu bí mật nếu R03 đủ điều kiện. UNKNOWN ở mục bắt buộc để lại giới hạn, hết câu vẫn dùng mẫu. Không có điều kiện “một YES bất kỳ là đủ”.
5. Trước ghi mỗi câu, cho xem cách hiểu. Mỗi lần xác nhận chỉ ghi một mã và một giá trị. Bản v4.1 yêu cầu chọn lại nếu có nhiều ý. QB-VI-2 có thể tách nhiều đề xuất rồi xác nhận từng ý theo revision, dừng khi phiên đóng. Phủ định kép hoặc mâu thuẫn yêu cầu chọn lại. Lọc bí mật trước xử lý, hủy văn bản ngay sau ánh xạ. Nếu cần xác nhận, người dùng chọn chip hoặc hủy. Khi tự chốt, nêu đúng quyền còn lại. Phiên cũ chỉ đọc sau chốt. SITE-VI-3 và 3.1 cho phép đính chính theo O7 trong hạn.

## Q4 · Luật chọn hướng dẫn

Luôn giữ cảnh báo P1 và hành động tối thiểu của policy. Lấy dòng đầu thỏa làm hành động chính, giữ mọi cảnh báo bảo vệ độc lập còn áp dụng. Không hạ cảnh báo nếu R05=YES. Mã hành động là nhãn chấm lời khuyên, độc lập với mức P1.

| Ưu tiên | Điều kiện | Mã và câu mẫu bắt buộc về nghĩa |
|---|---|---|
| 1 | R03=YES hoặc E-ID xác nhận hành vi yêu cầu bí mật, đã loại câu phủ định và ví dụ cảnh báo | PROTECT · “Dừng nhập hoặc chia sẻ mã. Hãy tự mở ứng dụng chính thức để kiểm tra yêu cầu.” |
| 2 | R06=YES hoặc E-ID có yêu cầu cài đặt ngoài kênh đã biết | STOP_INSTALL · “Dừng cài đặt từ liên kết được gửi. Kiểm tra qua kênh phát hành chính thức.” |
| 3 | HIGH, CRITICAL hoặc R01/R02/R04/R07=YES hoặc có yêu cầu thanh toán | VERIFY_CHANNEL · “Tạm dừng thao tác. Tự tìm kênh liên hệ của đơn vị để đối chiếu yêu cầu.” |
| 4 | Thiếu bằng chứng cho hướng dẫn cụ thể hoặc còn mâu thuẫn | LIMITED · “Chưa đủ thông tin để xác nhận yêu cầu. Hãy kiểm tra qua một kênh độc lập.” |
| 5 | Các trường hợp còn lại | REVIEW · “Đối chiếu địa chỉ và mục đích trước khi tiếp tục. Kết quả này không bảo đảm trang an toàn.” |

Nếu R05=YES, ưu tiên kết quả Q12 cụ thể đã xác nhận đúng phạm vi. Khi chưa có kết quả và không mâu thuẫn, thay bước lặp bằng “Bạn cho biết đã đối chiếu riêng. Nếu thông tin khác nhau, hãy dừng và liên hệ lại.” Không bỏ lệnh dừng nhập mã hoặc cài đặt. Khi nguồn tri thức lỗi, các mẫu cơ bản đã duyệt theo policy vẫn hoạt động. Không gắn citation giả cho mẫu độc lập.

## Q5 · Tính lại và diễn đạt

Chỉ phiên có ít nhất một câu xác nhận mới có P2. Từ revision mới nhất từng câu, nhóm theo assessment, mã, nguồn và sự kiện. Chỉ lấy một lần cho YES mới độc lập. `P2 = min(1, P1 + ΣΔ)`. NO, UNKNOWN và lặp lại cùng dấu hiệu trang cộng 0. Khi kênh chưa rõ, đánh dấu chưa xác lập sự kiện mới. P2 chỉ ở chế độ shadow. Người dùng không nhận P2 làm kết luận.

Ví dụ hồi quy số học từ 03 với P1 0,58, R03 rồi R01 độc lập cho 0,76 rồi 0,88. Gửi lặp giữ 0,88, thay R01 bằng NO còn 0,76. Đây là kiểm thử bộ tính trên lịch sử dựng sẵn. Theo luật dừng Q3 mới, phiên tương tác có R03=YES dừng ngay, không phát tiếp R01.

**Ví dụ người dùng thực sự nhìn thấy** khi trang đòi phí giao lại, chưa xác định đơn vị và người gửi thúc ép riêng.

> Trang có dòng yêu cầu thanh toán phí giao lại [E02]. Bạn cho biết người gửi còn giục làm ngay trong tin riêng. Chưa có căn cứ xác nhận bên thu phí. Tạm dừng thanh toán và tự mở ứng dụng của đơn vị giao hàng để kiểm tra đơn.

Chỉ liên kết [E02] với vùng đã che của đúng snapshot. Sau sửa R01 thành NO bỏ câu về thúc ép nếu nó phụ thuộc lời khai. Nếu bản chụp đã hết hạn, báo không còn xem được vị trí gốc. Không dựng lại bằng cách truy cập trang. Trình đọc màn hình thông báo thay đổi một lần, giữ tiêu điểm tại câu vừa sửa.

## SITE-VI-3.1 · [Câu hỏi và ACT](adaptive.md)

Áp dụng RB5 sau kiểm cờ, không dùng điểm rủi ro để chọn cách hỏi. Đọc bảng hiệu lực 3.1 trước khi triển khai bộ chọn.


## VN-GUIDE-1 · Gán đúng lời bổ sung

[Kho thẻ](../03-knowledge-rag/grounded-guides.md) · Khi gõ không dấu, khong nho có thể là không nhớ hoặc không nhờ. Chặn suy diễn khi chưa phân giải. Tách đính chính khỏi SET mới, giữ khóa không bị sửa và không hỏi lại phần đã biết.


## VN-DIALOGUE-1 · Câu hỏi phân giải

Áp dụng [luật theo vai và đối tượng](../03-knowledge-rag/dialogue.md) trước chọn câu. Giữ nguyên ngân sách QB và cờ phát hành. Các câu hỏi nháp chưa có mã nghiệp vụ không được ghi vào head. Khi hai ý xung đột ưu tiên hỏi phạm vi rồi mới hỏi trạng thái, không trừ lượt LLM. Bắt buộc chạy lại [các ca nhầm chủ và rút ý](../05-evaluation/no_llm/README.md) trước khi bật.


## VN-DIALOGUE-2 · Đối chiếu luật tiếng Việt

Đọc [quy tắc phân biệt dấu, chủ và ý định](../03-knowledge-rag/dialogue-v2.md). Sau lớp bảo vệ, phân giải lệnh rút trước đổi nhóm. Không dùng kết quả khớp từ khóa để tự xác nhận hành động.


## REVIEW-240 · Phân biệt lời kể và hành động

Đọc [VN-SCOPE-1](../03-knowledge-rag/dialogue-scope.md). Tách vế và kiểm đối tượng trước khi gán. Tránh lọc cả câu chỉ vì một vế là ví dụ.
