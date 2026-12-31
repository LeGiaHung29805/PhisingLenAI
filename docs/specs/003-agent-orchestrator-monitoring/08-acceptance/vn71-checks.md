# 08 · Những gì đã chạy với VN-SCOPE-7.1

**27/12/2026 · HOLD.** Khóa thuật toán tại `051f8965b348` và đề tại `f5207dad5ba7`. Các thí nghiệm dưới đây kiểm tra thêm từng phần sau khi chấm. Không đưa kết quả bên dưới vào tử số của 240 cặp. Không gửi câu cho LLM, không tạo embedding qua API, không merge.

[Đọc điểm trên cùng đề](../../../../eval/agents/vn_scope7_1/README.md) · [94 cặp cần xem](../../../../eval/agents/vn_scope7_1/review-queue.md) · [Danh mục nghiệm thu](spec.md) · [Các mốc còn mở](tasks.md) · [Đối chiếu hạ tầng VinUni](../06-monitoring/p0-vinuni.md)

## Kết luận cần dùng khi triển khai

- **Hiểu câu khác với lưu đúng.** 161/240 cặp đạt tiêu chí sửa, rút và nhắc lại, 146/240 đúng từ đầu đến cuối. Trong 2.008 lượt cần tư vấn, 1.678 lượt đúng cả ngữ cảnh và hành động. Còn 12 lượt gán nhầm và 17 nhánh trả theo ý cũ. Không dùng điểm API hoặc số lần gọi bằng 0 để thay cho đánh giá này.
- **Nguồn còn là bản nháp.** Trong 1.678 lượt đạt, chỉ 353 lượt đủ đoạn trực tiếp dạng nháp cho mọi bước, 1.132 lượt chỉ có căn cứ bối cảnh ở ít nhất một bước và 193 lượt còn thiếu đoạn. Chưa có quyền xuất bản. Thu hồi A13 làm thêm 589 lượt thiếu căn cứ. Xem [nguồn cần bổ sung](../03-knowledge-rag/scope7_1/README.md).
- **Giữ hai nhánh riêng.** Công cụ, đặc tả và kết quả nằm trên `docs/agent-orchestrator-monitoring`. Kiểm API bằng worktree sạch `feature/agent-context-p0@89f426eedfdd`, không sửa hoặc tích hợp nhánh ấy. Đích dự kiến cho mỗi nhánh là `develop`. PostgreSQL 15 cục bộ, tài khoản và API xác thực giả, dữ liệu và nguồn gieo riêng để thử. Chưa nối ứng dụng thật, SSO, hạ tầng theo dõi hoặc dịch vụ bên ngoài.
- **Nghiệm thu toàn tuyến vẫn thiếu.** [Sổ 62 ca](../../../../eval/agents/acceptance.py) gồm 33 ca từ O đến E, 12 CX, 7 SV và 10 RV. Khởi tạo và đọc lại sổ sạch cho 62 `NOT_RUN`, tổng `HOLD`. Chỉ kiểm hợp đồng và các phần riêng trên đây. Sổ không biến biên nhận thiếu thành đạt, không trộn run hoặc version. Cần kiểm nguồn biên nhận, quyền, đối soát thực thi và ký duyệt. Ngay cả sổ đủ trạng thái đạt mới chuyển sang chờ người xét.

## API, phiên và PostgreSQL

[Công cụ tạo môi trường dùng một lần](../../../../eval/agents/vn_scope7_1/run_db_checks.py) kiểm commit và worktree, bỏ DSN kế thừa, tạo cluster loopback riêng, dùng mật khẩu ngẫu nhiên và database thử mới. Giao dịch và ràng buộc là thật. Tắt đồng bộ đĩa trong cluster thử, nên không suy ra độ bền khi máy mất điện. Mỗi nhóm kiểm đếm số test thực chạy và từ chối bỏ qua. Có cảnh báo tương thích giữa Starlette TestClient và httpx tại worktree phụ.

| Bộ kiểm | Kết quả | Ý nghĩa và giới hạn |
|---|---|---|
| [bridges](../../../../eval/agents/vn_scope7_1/test_api_bridge.py) | 28/28 | Gồm test gốc và cầu nối 2, 3, 4, 7.1. Trong 7.1 có Uvicorn qua loopback cho 12 chủ đề với 24 xác nhận, một lần xóa và 121 trace thành công. Ba ca riêng từ Agent tới đề xuất, xác nhận, đọc ở client mới, sửa và rút. Hai ý có thể cần hai xác nhận. Trạng thái đang chờ của Agent vẫn chỉ ở bộ nhớ |
| [replay](../../../../eval/agents/vn_scope7_1/test_context_replay.py) | 480/480 trong 269,90 giây | Hai kết nối PostgreSQL thay phiên, mỗi yêu cầu có giao dịch riêng, không tự thử lại. Chủ mô phỏng chọn theo nhãn chuẩn |
| [fresh](../../../../eval/agents/vn_scope7_1/test_context_replay.py) | 480/480 trong 1.501,29 giây khi chạy lại đủ bộ | Mở kết nối mới theo yêu cầu. Cùng tập và cùng cách chọn mã. Có một lỗi gián đoạn ở lượt chạy trước, xem chi tiết bên dưới |
| `probe` và `smoke` | 1/1 và 6/6 | Tách ca từng lỗi và hai hội thoại đầu của mỗi chủ đề. Đã nằm trong 480 hội thoại |
| [predictions](../../../../eval/agents/vn_scope7_1/test_suggested_context.py) | 960/960 trong 145,61 giây | VN7.1 dự đoán lại từ văn bản, kiểm cả trace, sau đó chạy 480 hội thoại với hai cách xác nhận. 960 là số lần trạng thái PostgreSQL khớp thao tác, gồm cả trường hợp đề xuất sai hoặc thiếu |
| [repair](../../../../eval/agents/vn_scope7_1/manual_repair.py) | 480/480 trong 295,88 giây | Chủ thử chọn rõ trường muốn thay, đọc lại qua client mới rồi dựng câu cuối từ mã đã lưu. Đúng 451/480 câu cuối, còn 29 thiếu ý. Bộ kiểm bắt buộc giữ cả những ca chưa đạt và đối chiếu ID từng ca |
| [history](../../../../eval/agents/vn_scope7_1/test_context_history.py) | 3/3 | Hai chủ, hai phiên, [H01–H10](../03-knowledge-rag/context-history.json), khởi động lại tiến trình Python và kết nối DB, thử sai chủ, hai tab, lỗi outbox và replay |
| [outage](../../../../eval/agents/vn_scope7_1/test_context_outage.py) | 3/3 | Mất kết nối trước khi vào DB, trước khi commit và mất phản hồi sau commit. Chỉ dùng lại cùng request, không tạo revision thứ hai |
| [dispatch](../../../../eval/agents/vn_scope7_1/test_dispatch_lab.py) | 33/33 | Thử sổ giữ quyền gửi trên schema riêng và đầu nhận giả, không bật tính năng gửi trên backend |

### Đọc đúng hai lần phát lại 480 hội thoại

Mỗi lượt chạy có 2.310 lượt hội thoại. Chỉ lưu mã được chủ mô phỏng chọn theo nhãn. Mỗi hội thoại có hai lần SET và một REPLACE hoặc RETRACT. Tổng 960 SET, 240 REPLACE và 240 RETRACT, tương ứng 1.440 xác nhận. Gửi lại đúng 1.440 biên nhận và kiểm không phát sự kiện hoặc outbox lần hai. Đọc ngay sau đề xuất phải trả dữ kiện cũ cho tới khi xác nhận. Đọc sau lượt cuối bằng client mới phải khớp toàn bộ dữ kiện còn hiệu lực.

Kiểm 8.070 trace thành công mỗi lần chạy, bằng 2.310 lượt cộng 12 yêu cầu phụ cho mỗi hội thoại. Kiểm mã trace không trùng trong từng phiên và tồn tại trong DB, 480 lần đọc trái chủ đều bị chặn. P1 giữ 0,4 và không có quyền gửi LLM được cấp. Đây là phép đo lưu trữ với đầu vào chuẩn. Một Agent đoán sai vẫn có thể dùng API này thành công.

**Lỗi chưa giải thích.** Lần đầu mở kết nối mới dừng ở ca thứ 29, INVEST-15 nhánh A (`VD15B1ED5`), do `/confirm` trả 503 sau 28 ca qua. Chạy riêng và chạy lại trọn 480 ca đều qua. Ba phép tiêm lỗi có kiểm soát xác minh cách xử lý biên nhận, chưa chỉ ra nguyên nhân sự cố. Cần quan sát mã lỗi kết nối, thời gian chờ, thời điểm commit và trace đã lọc nếu tái diễn. Không bỏ thất bại đầu tiên khỏi lịch sử.

**Khác biệt hợp đồng.** Sai chủ không được đọc, ghi, xóa hoặc replay. Sau khi xóa, cả GET và replay của chính chủ nhận 404 trên API P0. [O-07](spec.md) yêu cầu 410 cho chính chủ. Chưa xác nhận O-07. H01–H10 dùng bộ chuyển đổi tạm giữa mã Q có số và mã chỉ gồm chữ cùng gạch dưới được schema thử chấp nhận. Cần bản ánh xạ chính thức và quy tắc khôi phục trạng thái chờ qua client.

## Tách lỗi hiểu câu khỏi lỗi ghi nhận

[Chi tiết chủ phiên và đề xuất](../02-agent-rules-risk/vn71-owner.md) · [Mã sự kiện và ngân hàng câu hỏi](../03-knowledge-rag/scope7_1/event-lab.md)

Trong 960 ca kiểm API, chỉ 385/480 trạng thái cuối đúng nếu chủ thử đồng ý mọi đề xuất. Khi đối chiếu từng mã, có 388/480 đúng. Không tự điền phần còn thiếu. Có 71 hội thoại còn giá trị cũ, thường do Agent không tạo được lệnh thay hoặc rút nên DB giữ nguyên dữ kiện đã xác nhận. Kiểm thêm luồng chỉ định một trường sau khi đọc lại. Trong 480 lần có 402 lần giữ nguyên và 78 lần cần ghi. Kết quả 451/480 gồm 150/160 INVEST, 150/160 JOB và 151/160 RECOVERY. Đây là phép đo có chủ phiên mô phỏng **biết đúng sự kiện**. Trong cả hai bộ, kiểm riêng trace DB, outbox và biên nhận, giữ P1 bằng 0,4, E1 và 0 reservation. Không cho API nhận nhãn hoặc văn bản tự do.

[D01](../03-knowledge-rag/scope7_1/event-lab.md) có một lỗi đọc tin mẫu thành yêu cầu thật ở bản đầu. Giữ lỗi và tách bản phát triển đã sửa khỏi kết quả khóa. Đã thử ánh xạ cả A và B trên ba bộ câu hỏi. Các mã CONTEXT không có quyền đổi P2. Duyệt mù ý nghĩa, kiểm chọn câu theo quyền ở runtime và xuất bản nguồn vẫn còn mở.

[Thử tải](../../../../eval/agents/vn_scope7_1/load-protocol.md) dùng 333.300 phiên, 1.513.746 lượt qua Agent với 0 lệch so với chạy riêng. Mỗi tiến trình có tối đa 16 chủ, ba tiến trình. Xử lý xen kẽ và dùng lại hội thoại. Không có bằng chứng chịu tải 100.000 kết nối đồng thời.

## Ngân sách gọi và bảo vệ lời tư vấn

[33 kiểm thử sổ gửi](../../../../eval/agents/vn_scope7_1/test_dispatch_lab.py) gồm 20 [kịch bản](../04-llm-guardrails/dispatch-cases.json), hai lần tranh chấp với 32 yêu cầu cho từng slot và bốn worker thử nhận lặp, tám ca đổi quyền, xóa, thu hồi nguồn hoặc đổi revision trước và sau gửi, ba ca dừng sau giữ chỗ, sau đổi trạng thái hoặc từ chối trả lời. Kiểm đầu nhận riêng không có ràng buộc ẩn lượt gửi trùng. Chỉ một worker thắng trên mỗi slot. Trần suốt assessment tối đa hai, không gửi bù sau khi không xác định được kết quả. Dùng schema `dispatch_lab` trong database thử. Chưa có migration, SDK, proxy hoặc bằng chứng từ nhà cung cấp thật.

[Bộ kiểm hợp đồng](../../../../eval/agents/vn_scope7_1/contracts.py) chạy 47 ví dụ của tám đặc tả, 25 nguyên nhân dự phòng, 300 tổ hợp hai nguyên nhân và 54 kiểm tra kế hoạch diễn giải giả qua bộ hậu kiểm. Giữ thứ tự ưu tiên khi đảo hai nguyên nhân, không hiện dữ liệu riêng nếu một điều kiện cấm. Các ví dụ này không thay kiểm D06 qua cả hệ thống.

[Thử điều tra U04](../07-admin/vn71-u04.md) có 20 trace mô phỏng và hai lượt kiểm tự động trên trình duyệt. Chưa có kết quả của người thật. Đã tạo [hai trang đánh giá độc lập](../05-evaluation/vn71-human-review.md), mỗi phiếu 1.434 mẫu sau khi gộp trong cùng ca. Chưa có điểm đồng thuận hoặc phép đo U01–U04.


## 62 ca cần bằng chứng trên cùng bản tích hợp

[Danh sách kiểm](spec.md) và [SV, RV](review.md) xác định tiêu chí. Cột giữa chỉ ghi những phần đã có phép thử. **Tất cả 62 ca trong sổ toàn tuyến còn `NOT_RUN`**. Số ca thành phần đạt không được cộng vào số ca nghiệm thu. Ưu tiên O-07, CX02–04 và SV02–03 khi xử lý trạng thái cũ, sau đó R-03, I-01, SV06 và các phép đo người dùng.

| ID | Bằng chứng có thể dùng để chuẩn bị | Còn phải thực hiện |
|---|---|---|
| O-01 đến O-08 | Kiểm chủ, xung đột phiên bản, replay, mất phản hồi sau commit và xóa trên API P0 | Chốt 404/410, điều tra 503, kiểm sáu biên điểm, đường hạ bundle, batch, TTL và luồng khởi tạo thật |
| Q-01 đến Q-05 | Ánh xạ A/B, câu đã có thông tin, lời trích, [thử theo mục đích](../03-knowledge-rag/scope7_1/site-review.md) | Chạy trên bằng chứng từ từng trang, kiểm điểm riêng từng điều kiện và câu đang chờ khi hết lượt |
| R-01 đến R-05 | Đối chiếu byte, đoạn và quyền bản nháp, thử rút nguồn, thay provider ngoại tuyến | Kiểm quy trình duyệt và công bố, cách ly lời khai, rút qua cache và rollback thực, lỗi dịch vụ tra cứu |
| L-01 đến L-04 và I-01 | Sổ SQL thử, kế hoạch diễn giải giả, [các giao diện I01–I10](../06-monitoring/vn71-operations.md) | Đối soát từng slot với vận chuyển qua adapter và proxy của bản tích hợp trong môi trường thử được phép. Chạy cả nguồn trang đến câu trả, gồm ca lành tính |
| M-01 đến M-04 | Phát lặp, phát bù, cửa sổ 5xx, mất audit, chi phí thiếu trong [mô phỏng](../06-monitoring/vn71-operations.md) | Gắn mã trace liên dịch vụ, đối chiếu lần nhận thực, thử mất dashboard và diễn tập vô hiệu nguồn |
| A-01 đến A-04 | Kiểm vai, so trace, sai ticket, thu hồi quyền tải, phân trang và [20 ca diễn tập](../07-admin/vn71-u04.md) | Ma trận A1 qua API và UI, SSO, lưu audit bền vững, người điều tra độc lập và thời gian từ máy chủ |
| E-01 đến E-02 | Đề khóa theo thời điểm, tiến trình dự đoán tách nhãn, hàng đợi lỗi, [hai phiếu trống](../05-evaluation/vn71-human-review.md) | Bộ kín do bên độc lập lập và gán nhãn, kiểm nhiễm, so V0–V3, đối chứng lỗi bắt buộc chặn, giải quyết bất đồng U01–U03 |
| CX01–CX12 | H01–H10, ghi/xóa bằng mã, xác nhận từng trường, rút và kiểm lại sau khởi động, 25 đường dự phòng | Hợp đồng mã dùng chung, giữ trạng thái chờ khi đóng ứng dụng, thử toàn luồng câu hỏi đến nguồn và xóa xuyên các bản sao |
| SV01–SV07 | [156 câu, 12 lần sửa, 48 và 36 câu đối chứng](../03-knowledge-rag/scope7_1/site-review.md), trần gửi và quan hệ khi ghép | Kiểm câu được phép hiển thị, sai chủ, thời điểm, không hỏi lại, xuất trace và kiểm tác hại trên bản ghim |
| RV01–RV10 | Dữ liệu mô phỏng, guardrail, câu hỏi, thử thay thế và fallback riêng lẻ | Chạy toàn bộ chuyển tiếp SITE-VI-3 sang 3.1, câu đang chờ, tên miền gây nhầm, thiếu lựa chọn, thay nguồn và phiên cũ |

### Tách tỷ lệ tự trả lời khỏi số lượt bị cắt

[Đo C01–C05 và trace](../06-monitoring/vn71-operations.md) dùng 16 lịch giả. Với 100.000 chủ kiểm hai lần, 1.200 yêu cầu giả đủ điều kiện xét gửi còn 301 khi trải theo thời gian, chỉ còn 10 khi dồn cùng một giây. Không suy ra tiết kiệm thật. Ở 20 trace giả, có một kết thúc đến muộn nên tỷ lệ lỗi đổi từ 4/19 sang 5/20. Cả hai cửa sổ thiếu mẫu. Khi truy vấn chạm 2.000 hàng, danh sách đánh dấu chưa đầy đủ, không cho xuất tổng.

[12 hội thoại bổ sung của phép đo tải](../../../../eval/agents/vn_scope7_1/load-protocol.md) được chấm một lần cho mỗi bản. Có 42 lượt tư vấn. 5.1 đạt 33, 7 đạt 39 và 7.1 đạt 41, gồm 10 lượt có đủ đoạn hỗ trợ trực tiếp dạng nháp. Không có quyền công bố. Các số này tách khỏi 2.008 lượt cần tư vấn trên đề chính.

## Chạy lại từ gốc repository

Dùng [hướng dẫn đo 240 cặp](../../../../eval/agents/vn_scope7_1/README.md) cho khóa, dự đoán, so sánh, xem HTML và sinh phiếu. [Thử tải](../../../../eval/agents/vn_scope7_1/load-protocol.md) và [bài tập U04](../07-admin/vn71-u04.md) có tham số riêng. Không thêm `--write` khi kiểm lại.

```powershell
$p = 'eval/agents/vn_scope7_1'
$py = '.venv/Scripts/python.exe'
foreach ($file in 'check_events.py','check_event_review.py','check_focus.py','proposals.py','manual_repair.py','question_checks.py','quota_lab.py','monitor_lab.py','check_sites.py','check_site_review.py','check_site_scope.py','site_metrics.py','contracts.py') {
    & $py -I -S -X utf8 "$p/$file"
    if ($LASTEXITCODE) { throw $file }
}
foreach ($file in 'check_load_actions.py','guard_coverage.py','evidence_coverage.py','revocation.py') {
    & $py -I -X utf8 "$p/$file" --raw
    if ($LASTEXITCODE) { throw $file }
}
& $py -I -S -X utf8 eval/agents/acceptance.py
& $py -I -S -X utf8 docs/specs/003-agent-orchestrator-monitoring/validate_spec.py
```

Bốn lệnh `--raw` cần bộ ảnh chụp cục bộ đúng phiên bản, ngoài Git, cùng các thư viện trong môi trường Python. Khi thiếu ảnh, đánh dấu chưa kiểm lại byte. Không tải bản mới vào chỗ bản khóa. Có thể chạy không kèm `--raw` để so dữ liệu cấu trúc ở các chương trình hỗ trợ. Sổ trắng in kết quả, không ghi tệp. Muốn có biên bản mới, dùng `--init` với đường dẫn chưa tồn tại và `--review` để đọc lại. Mỗi biên bản chỉ đại diện cho một lượt chạy.

### PostgreSQL cục bộ

Đòi worktree backend sạch ở `89f426eedfdd` có `.venv` và đường dẫn thực tới bộ thực thi PostgreSQL 15. Mỗi lần chạy dùng cluster tạm riêng trên loopback với xác thực SCRAM. Không nhận DSN vận hành. Chạy tuần tự, không thay đổi dữ liệu ứng dụng. `fresh` mở kết nối mới liên tục nên lâu hơn `replay`.

```powershell
$p = 'eval/agents/vn_scope7_1'
$py = '.venv/Scripts/python.exe'
$backend = '../PhisingLenAI-context-p0'
$pg = 'C:/Program Files/PostgreSQL/15/bin'
foreach ($suite in 'probe','smoke','bridges','history','outage','dispatch','replay','fresh','predictions','repair') {
    & $py -I -X utf8 "$p/run_db_checks.py" --backend $backend --pg-bin $pg --suite $suite
    if ($LASTEXITCODE) { throw $suite }
}
```

Khi gặp lỗi, giữ nguyên mã ca, thao tác, HTTP, mốc thời gian và trace đã lọc. Kiểm kết nối, transaction, biên nhận và outbox trước khi quyết định thử lại. Không thay khóa để vượt xung đột. Không lưu DSN, nội dung riêng, mã xác thực hoặc URL thô.


## Đối soát cục bộ ngày 27/12/2026

- Python theo lockfile, gồm các bản phát lại đã khóa của Agent. Lượt toàn dự án đạt **747/747** trong 345,69 giây. Sau khi thêm giao diện chấm độc lập, chạy riêng [9 kiểm thử mới](../../../../tests/unit/test_vn71_review_page.py) đạt 9/9. Kiểm đếm cuối có 756 test trong `tests`. [Bộ cũ không LLM](../05-evaluation/no_llm/README.md) ở thư mục tài liệu chạy riêng đạt 21/21.
- Kiểm mã bằng Ruff 0.17.6 và kiểm định dạng trên 103 tệp Python thay đổi từ mốc VN5.1. Kiểm đặc tả bằng `validate_spec.py`. TypeScript và Vite qua `npm --prefix frontend run typecheck` và `npm --prefix frontend run build`. Các trang xem lại và chấm chỉ dùng cục bộ, không đưa vào bản dựng ứng dụng.
- So khớp trang xem thử với dữ liệu đã khóa. Kiểm bằng trình duyệt ở 390 và 1.440 px cho trang xem lại, 360 và 1.440 px cho U04 và hai phiếu chấm. Đã kiểm lại hai CSV gốc vẫn trống. Chưa có đánh giá độc lập hoặc CI từ xa. Giữ hai nhánh tách riêng.
