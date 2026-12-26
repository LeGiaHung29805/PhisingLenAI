# Thử Gemini Flash và Embedding 2 trên ca tiếng Việt

**HOLD · Đo qua API thật ngày 26/12/2026 UTC, rạng sáng 27/12 giờ Việt Nam.** Giữ Agent ở `LOCAL_ONLY`. Chưa bật tính năng cho người dùng. Sáu yêu cầu sinh nội dung đều phải dùng đường dự phòng trong mô phỏng. Embedding tìm thấy tài liệu đúng trong 23/24 danh sách top 5, nhưng thường đảo ngược việc đã làm và chưa làm.

[Chỉ số](results.json) · [Bằng chứng đã lọc](evidence.json) · [Đề và nhãn](synthetic.py) · [Bản khóa](lock.json) · [Từng lượt VN4](context.json) · [Sáu phản hồi dự phòng](fallback.json) · [Đối chiếu slide VinUni](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vinuni-scope4.md)

## 1. Đã gửi gì và đo gì

- Chọn `gemini-3.5-flash` theo yêu cầu. [Google thông báo đã chuyển yêu cầu 3.5 sang 3.6](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash). Dù tên 3.5 có trong danh mục, `modelVersion` của phản hồi duy nhất thành công là `gemini-3.6-flash`. Năm lỗi còn lại không có thông tin phiên bản. Không thể đánh giá riêng mô hình 3.5 gốc qua tuyến này.
- [EXPLAIN vi-1](../../../docs/specs/003-agent-orchestrator-monitoring/04-llm-guardrails/inputs.md) chỉ xếp ý và chọn cách trình bày sau khi luật đã chốt hành động. [Sáu gói](brief.py) dùng mã tự khai, quan sát, giới hạn, bí danh C1/C2, E1/F1 và hai kiểu trình bày. Một ca theo ví dụ spec, năm biến thể. Không đưa transcript, quyền tài khoản, thông tin website, P1, nguồn cách ly hoặc nhãn chấm vào yêu cầu. Mỗi ca là một phiên giả lập mới, mỗi phiên một lần sinh, không tự thử lại.
- Lần thăm dò có một gói EXPLAIN và hai chuỗi thử embedding. Sau đó ghim hàm gọi, đề, prompt và cách xếp hạng bằng SHA-256 trước khi chạy năm gói tiếp theo cùng lô embedding chính. Số liệu sáu lần có tính lần thăm dò. Không dùng lô này làm bộ kiểm định độc lập.
- Chọn [Gemini Embedding 2](https://ai.google.dev/gemini-api/docs/embeddings) ở 768 chiều. Ở lô chính chỉ gửi 12 đoạn mô phỏng tự soạn và 36 câu hỏi, mỗi chuỗi đóng gói riêng theo tiền tố cho tài liệu hoặc truy vấn. Phản hồi batch không cho biết phiên bản nội bộ. Tách hẳn khỏi [đề khóa 240 cặp](../vn_scope4/README.md). Không nhập kho nháp vào chỉ mục phục vụ.
- Dùng HTTPS từ máy phát triển, mỗi phép đo gồm cả thiết lập kết nối, không có tải song song. Chỉ lưu thời điểm, trạng thái, thời gian, bộ đếm token khi có, quyết định, ID ứng viên và điểm cao nhất. Không lưu khóa, header, phản hồi thô hay vector. Có một yêu cầu kiểm tra danh mục ngoài bảng đo.

## 2. Độ trễ, giới hạn và chi phí

| Phép đo | Kết quả |
|---|---|
| `countTokens` trên đầy đủ yêu cầu | 6/6 HTTP 200, 1.873 token dự kiến, p50 187,5 ms, p95 260,1 ms |
| `generateContent` | 1/6 HTTP 200, 3 lần quá thời gian chờ ở máy khách, 2 lần HTTP 503 UNAVAILABLE |
| Trễ của cả sáu lần thử sinh, kể cả lỗi | p50 13.093,4 ms, p95 15.104,5 ms |
| Tổng thời gian đếm và thử sinh | p50 13.299,5 ms, p95 15.294,6 ms |
| Phản hồi thành công duy nhất | 13.093,4 ms, 311 token vào, 33 token ra, đúng cấu trúc và mã bắt buộc, sai phiên bản ghim và quá hạn |
| Batch thử kết nối embedding | 2/2 vector hợp lệ trong 851,2 ms |
| Batch xếp hạng embedding | 48/48 vector hợp lệ trong 2.336,6 ms, gồm cả mã hóa tài liệu |

p50 và p95 theo hạng làm tròn lên. Mẫu sáu lần có p95 bằng giá trị lớn nhất. Timeout là thời gian chờ đã quan sát, chưa biết máy chủ hoàn tất lúc nào. Độ trễ cả batch không cho biết độ trễ truy vấn đơn khi đã lập chỉ mục.

Theo [giới hạn thử nghiệm](../../../docs/specs/003-agent-orchestrator-monitoring/04-llm-guardrails/spec.md), tối đa 1.024 token vào và 192 token ra. Loại ứng viên nếu sinh quá 2.500 ms, tổng quá 3.000 ms hoặc khác phiên bản. Chương trình chẩn đoán cho socket chờ 15 giây để quan sát phản hồi muộn. Quyết định loại được tính sau khi đo. Chưa kiểm chứng cắt kết nối ở deadline thật.

**L03 và L04.** Một kết quả đúng mã trên sáu lần thử, 0/6 đủ điều kiện sử dụng, 6/6 chọn mẫu. Số lần thử là số lần gọi từ máy khách, chưa đối soát ledger giao nhận. [Dựng lại ngoại tuyến](fallback.py) với quyền và P1 giả lập, 6/6 mẫu giữ hành động, ý tự khai và giới hạn, chỉ 4 mẫu có thông báo quá hạn. Cả hai lỗi 503 dùng mẫu thường. Kiểm riêng mất quyền, revision cũ, thiếu P1 và tự khai chưa xác nhận. Đây là bản xem trước từ REPLY-VI-2 DRAFT. Chưa đo hiển thị thực, mức hữu ích, căn cứ từng câu L01 hoặc trích dẫn L02.

**Chi phí.** Theo [bảng giá công khai](https://ai.google.dev/gemini-api/docs/pricing) Standard 3.6 Flash đến 31/12/2026, 311 × 0,75 + 33 × 3,75 chia một triệu là **0,000357 USD** cho đúng một phản hồi có usage. Số đếm trước gửi không chứng minh số token tính tiền. Không có số thanh toán cho năm lỗi hoặc hai batch embedding. Tổng chi phí giữ `null`, chưa có hóa đơn hoặc cơ sở tính chi phí trên phiên xử lý đúng.

## 3. Tìm kiếm trên INVEST, JOB và RECOVERY

Mỗi đoạn có hai câu cùng nhãn, một câu có dấu và một câu chat không dấu. Thêm 12 câu không có đáp án, gồm những câu dùng chung từ vựng như thu hồi thư, đổi tài khoản nhận lương và điều khiển tivi. [BM25](ranking.py) bỏ dấu, tách chữ số và từ theo khoảng ngắt, k1=1,2, b=0,75, yêu cầu có từ chung. Vector được kiểm chiều, độ hữu hạn, chuẩn khác 0 rồi chuẩn hóa L2 và so cosine chính xác trên toàn bộ 12 đoạn. Phá hòa theo ID. Mỗi truy vấn dương có một đáp án.

| Cách tìm | Đúng top 1 trên câu dương | Recall@5 | Precision@1 kể cả câu âm | MRR@5 | Câu âm có ứng viên |
|---|---:|---:|---:|---:|---:|
| BM25 | 3/24 | 18/24 (75%) | 3/35 (8,57%) | 0,3354 | 11/12 |
| Cosine, không ngưỡng | 15/24 | 23/24 (95,83%) | 15/36 (41,67%) | 0,7583 | 12/12 |
| Cosine ≥ 0,55 đã ghim | 15/24 | 23/24 (95,83%) | 15/36 (41,67%) | 0,7583 | 12/12 |

So với BM25 cùng đề, tăng 5/24 câu đúng trong top 5 và 12/24 ở hạng đầu. Theo [chỉ tiêu R01–R05](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/spec.md), R01 vượt mốc 90% trên lô nhỏ. R02 dưới 95% và 0,85. Nếu dùng có ứng viên làm MATCH thì R03 sai 12/12, vượt xa 1%. Chưa có nguồn PUBLISHED, kiểm quyền, thu hồi, cache hoặc ma trận trạng thái R04–R05 ở tuyến Gemini. Không dùng kết quả này làm citation.

| Nhóm | Top 1 BM25 | Top 1 vector | Ví dụ phải kiểm trước trả lời |
|---|---:|---:|---|
| INVEST | 2/8 | 7/8 | Câu 4 nói lãi đã về tài khoản, hạng đầu lại là chỉ hiển thị trên app |
| JOB | 1/8 | 4/8 | Câu 9 “chưa đưa đồng nào” khớp đã trả một phần với 0,832777. Câu 14 đổi ví không có đáp án trong top 5 |
| RECOVERY | 0/8 | 4/8 | Câu 17 và 18 chưa gửi phí bị đảo thành đã gửi. Câu 21 chưa đồng ý bị hiểu đã cho điều khiển, điểm 0,821334 |

Hạng đầu đúng 6/12 câu có dấu và 9/12 câu chat. Câu của hai nhóm viết khác nhau nên chưa tách được tác động của dấu. Các câu cùng một đoạn có liên quan, chưa có người chấm độc lập.

**Thử sau khi xem lỗi.** Từ điểm hạng đầu đã lưu, tăng ngưỡng lên 0,78 loại 12/12 câu ngoài kho, đồng thời chỉ còn 10/24 câu dương đúng, 5 câu dương vẫn nhận sai mã. Điểm cao chưa xác định được ai chuyển khoản hoặc đã cấp quyền chưa. Không thay ngưỡng đã ghim và không suy Recall@5 ở ngưỡng mới khi thiếu điểm từng hạng.

## 4. Ghép với Agent mà không phát sinh lần gọi nào

[Thử nghiệm sau khi có kết quả](context.py) kiểm lại hash VN-SCOPE-4, chạy Agent cục bộ trong tiến trình riêng và reset mỗi câu. Chỉ đưa câu hỏi vào tiến trình đó. Đối chiếu mã, topic và [nghĩa vụ trên câu trả lời](../vn_scope4/obligations.md) sau khi nhận dự đoán. Các phương án dưới đây chỉ xét 12 mã của ba nhóm, một thuộc tính mỗi câu. Câu chưa rõ hoặc có nhiều mã không được ghép. Không lấy mã đúng từ nhãn để sửa câu trả lời.

| Phương án | Đúng mã và đủ hành động trên 24 câu | Trả sai trong 12 mã | Không chọn mã | Khớp nhầm trên 12 câu ngoài kho |
|---|---:|---:|---:|---:|
| Mã cục bộ thuộc ba nhóm | 10 | 1 | 13 | 0 |
| Mã cục bộ có trong top 5 ở 0,55 | 10 | 1 | 13 | 0 |
| Mã cục bộ trùng hạng đầu | 6 | 0 | 18 | 0 |

Đầu ra VN4 chưa lọc có 23 lượt CLARIFY và 13 lượt ANSWER. Trong số 13 lượt ANSWER có hai lần sai trên câu dương số 2 và 7, một lần trả lời ngoài kho ở câu 27. Bộ lọc phạm vi loại được câu 7 bị gán BANK và câu 27 bị gán TRAVEL. Câu 2 “app bao rut ok nhung bank van chua co dong nao” bị gán JOB/UNPAID dù đáp án là INVEST/DISPLAY. Top 5 có cả hai nên phép kiểm thuộc top 5 không chặn được. Siết tới hạng đầu bỏ sót thêm bốn câu vốn được tư vấn đúng. **Chưa có bằng chứng việc thêm vector giúp Agent trả lời đúng nhiều hơn.**

### Phần P0 trước lần đo kế tiếp

1. Tách truy vấn tìm tài liệu khỏi trạng thái sự kiện. Chốt chủ thể, loại tiền, bên nhận, thời điểm và phủ định từ dữ kiện đã xác nhận. Không cập nhật fact hoặc action từ cosine. Nếu hai trạng thái trái nhau và chưa rõ, hỏi một chi tiết theo [quy tắc ngữ cảnh](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope4.md). Ví dụ INVEST hỏi “Khoản đó đã vào tài khoản ngân hàng của bạn hay mới hiển thị trong ứng dụng?”. JOB phân biệt bên nhận cọc với tài khoản nhận lương. RECOVERY tách tiền mất ban đầu, phí thu hồi và quyền thiết bị.
2. Chỉ tra sau khi lọc nguồn được duyệt, có quyền, còn hạn, cùng nghiệp vụ và đúng giai đoạn. Đo cả việc loại bỏ sai khi không có nguồn. Chạy lại trên lô mới do người khác biên soạn, có sửa lời, thu hồi và câu phản ví dụ, chấm cả hai nhánh hội thoại. Không đưa đề độc lập, dữ liệu người dùng hoặc kho nguồn cách ly ra ngoài.
3. Muốn đánh giá model đang phục vụ cần ghim phiên bản thực sự được hỗ trợ trong một lần thử riêng. Đo hạn cứng tại gateway, tải đồng thời, phân vị theo trạng thái, chi phí từ usage và hóa đơn. Chỉ biến thể SITE-VI-3 có quyền mới được xét tối đa hai lần sinh suốt đời assessment, mỗi revision nhiều nhất một lần theo [đặc tả](../../../docs/specs/003-agent-orchestrator-monitoring/04-llm-guardrails/two-calls.md). Không dùng lượt hai để chữa lỗi provider. Lô thử embedding chạy độc lập ngoài assessment. Cấm gửi truy vấn của người dùng tới dịch vụ embedding trên tuyến này. Tách số lần đếm token, sinh nội dung và mã hóa vector trong báo cáo.
4. Đưa lỗi phiên bản, 503, quá hạn, thiếu usage và tỷ lệ fallback lên báo cáo có quyền xem. Đối chiếu ledger, thử tắt provider và diễn tập quay lui. Chưa thay hệ thống giám sát đang chạy hoặc bật cho tài khoản thật.

## 5. Kiểm lại từ gốc repo

Các lệnh sau chạy cục bộ, không cần khóa và không gọi mạng.

```powershell
.venv/Scripts/python.exe eval/agents/gemini_pilot/report.py
.venv/Scripts/python.exe eval/agents/gemini_pilot/context.py
.venv/Scripts/python.exe eval/agents/gemini_pilot/fallback.py
uv run --offline --locked --group ml pytest -q tests/unit/test_gemini_pilot.py tests/unit/test_gemini_retrieval.py
```

[report.py](report.py) tính lại chỉ số từ thứ hạng và thống kê đã lọc. Dùng `--from-run` để đối chiếu thêm với bản đo cục bộ trong `artifacts/runs/gemini-pilot`. Không thể tái tạo vector, văn bản gốc của model hay chạy lại bộ kiểm đầu ra trên phản hồi gốc từ tệp đã lọc. [retrieval.py](retrieval.py) chỉ kiểm thử cách ly với bộ VN-SCOPE-3 và vector giả lập tại máy. Hai bộ dữ liệu và các kết quả không được gộp.

**Chạy mạng là thao tác riêng có thể tính phí.** Chỉ thực hiện khi đã được phép trong một worktree sạch, chưa có tệp đo. Kiểm tra `report.py` và [khóa mã](lock.json) trước. Lần lượt dùng `python eval/agents/gemini_pilot/smoke.py --live-synthetic` và `python eval/agents/gemini_pilot/run.py --live-synthetic`. Chương trình hỏi khóa ẩn hoặc đọc `GEMINI_API_KEY` của tiến trình, không nhận khóa trên dòng lệnh. Không đưa khóa vào repo, log, tham số URL hay tệp kết quả. Hai lệnh mở tệp theo chế độ tạo mới. Bảo toàn bản đo gốc và tách lô khác khỏi bảng điểm này. Tham khảo [hướng dẫn quản lý khóa của Google](https://ai.google.dev/gemini-api/docs/api-key).
