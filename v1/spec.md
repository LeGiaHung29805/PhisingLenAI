# V1 · Hợp đồng ghép thử

[Danh sách bản ghim](README.md) · [B1 dùng chung tài khoản](p0-shared-report.md) · [B1 và phục hồi trace](p0-queue-report.md) · [P0 INVEST, RECOVERY](p0-financial-report.md) · [P0 JOB](p0-job-report.md) · [Cách mở trên Windows](runtime/README.md) · [Kết quả lượt trước](report.md)

[Trạng thái dễ hiểu trên giao diện](trang-thai.md) · [Bảng lọc theo mã](trang-thai.csv) · [Kiểm thử tiếng Việt](kiem-thu-tieng-viet.md)

## Từ đầu vào đến hành động

1. Người dùng qua OIDC mở lượt đánh giá. Backend kiểm quyền, chống ghi lặp và tách URL với snapshot. Tải B1 cho URL hoặc B3 cho URL kèm HTML khi ở chế độ replay. Khớp hash và phiên bản gói. Lưu P1 một lần, cùng nhãn, bằng chứng, XAI, câu hỏi, phiên bản KB và định tuyến.
2. Chỉ mở phiên khi chính chủ thao tác. Khi phiên đang hoạt động, người dùng có thể trả lời câu hỏi hoặc mở **Bổ sung hoặc rút dữ kiện**. Giao diện [ContextPanel](overlay/frontend/src/features/verification/ContextPanel.tsx) luôn hỗ trợ chọn mã. Bản HTTPS riêng bật thêm cách diễn đạt bằng lời. Cả hai đều phải xem trước và xác nhận. Một câu chỉ được dùng cho một lượt đề xuất.
3. Client cục bộ khác có thể dùng [Conversation](overlay/src/phisinglenai/agents/context_bridge.py) để lấy đề xuất từ VN8.2. Phải tạo đối tượng riêng cho từng chủ, assessment, session và object. Không chia sẻ instance hoặc credentials. Nạp chỉ mục của ứng dụng, gọi `consider`, hiển thị giá trị cũ và mã đề xuất. Chỉ khi người dùng chấp thuận mới gọi `confirm(preview, approved=True)`. Không dùng văn bản nháp làm kết quả điều tra. Không gửi nội dung trò chuyện từ React tới backend. Python trong Web Worker chạy ngay trên thiết bị. Hai client gặp nhau tại cùng giao thức mã P0.
4. Đọc `GET /api/v1/phishing/assessments/{assessment}/sessions/{session}/context` và kiểm revision. Gửi `POST …/proposals` với topic, object_key, code, retract, revision, idempotency_key. Không có quyền ghi bản chính khi chỉ xem trước. Đề xuất cũ mất hiệu lực khi có đề xuất khác. Nếu mã cũ không khớp khi thay hoặc rút, đọc lại. Chỉ lưu sau `POST …/confirm` với proposal_id, revision và request_id. Đọc lại trạng thái chủ sở hữu. UI yêu cầu đọc lại nếu mất phản hồi, không tự gửi lại.
5. Topic JOB dùng UNPAID, PART_PAID, SAME, CHANGED. INVEST dùng DISPLAY, CREDITED, FEE_EXTRA, FEE_DEDUCT. RECOVERY dùng FEE_UNPAID, FEE_SENT, ACCESS_DENIED, ACCESS_GIVEN. Server phải kiểm mã trong bản KB của phiên. Giao diện chỉ thao tác object A và chỉ hiện mã khớp tập trên. Mã ngoài kho hoặc đã bị thu hồi không được tự thêm. Tránh nhập trường hợp trả đủ vào mã trả một phần.
6. Sau xác nhận, truy xuất theo mã và bản đã duyệt của phiên. Căn cứ trả về phải truy được từ mã và phiên bản. Giữ hướng dẫn dự phòng khi thiếu nguồn. Không đưa 22 nguồn kiểm tra của VN8.2 vào bản phát hành qua đường này. Dữ kiện tự khai không thay P1. Đóng hoặc xóa phiên giữ nguyên kết quả đánh giá ban đầu và sổ ngân sách.
7. Quyền đóng góp cho kho chung tách khỏi lưu dữ kiện của phiên. T032 chỉ xử lý mã đủ điều kiện theo chính sách đồng ý và duyệt. T033 xử lý lịch và trạng thái riêng. Lần ghép chạy nguồn tổng hợp. Không chạy thu thập công khai, gửi nội dung người dùng hoặc phát hành tài liệu thật.
8. Theo dõi qua trace đã lọc, vai trò và phiếu hợp lệ. AgentOps đo preview, ghi thành công, rút, sửa, từ chối, số gửi và trạng thái nguồn. Admin không được đọc ngữ cảnh riêng chỉ vì có phiếu chẩn đoán. Sổ gửi phía ứng dụng tách khỏi 38 biên nhận của phép đo bên ngoài.

## Điều kiện kiểm và lỗi

| Tình huống | Phản ứng bắt buộc | Bằng chứng |
|---|---|---|
| Phiên thay đổi, đề xuất cũ, thay nhầm trường | Từ chối, đọc lại và cần xác nhận mới | [Kiểm tra tích hợp](overlay/tests/integration/test_v1_connected.py) và M7 |
| Người dùng thay đổi ý định | Xem trước giá trị trước và sau, hủy không ghi | [Máy tính và mobile](browser-flow.mjs) |
| Phân quyền | Không cho người khác xem dữ kiện, SUPPORT cần quyền và phiếu cho trace | M11 và ca nối ba miền |
| XAI và lời khuyên | Khớp điểm replay, giữ nguyên P1, truy cập căn cứ bản đã duyệt | [Bài chạy mô hình](overlay/tests/integration/test_v1_model.py) |
| Mất nguồn | Tra lại sau thu hồi, ngăn hiển thị căn cứ cũ | M12 thu hồi giữa hai worker |
| Hết ngân sách, mất kết nối | Không tự gửi tiếp, tách giữ chỗ và biên nhận | M9 và M12 |
| Đếm theo khoảng | Lấy từ đầu khoảng đến trước cuối khoảng. Tính quyết định cùng cohort đề xuất và lệnh ghi theo thời điểm nhận riêng | [Điểm cắt kiểm thử](cutoff.txt) |

## Phạm vi P0 trên hạ tầng máy thử

### Nhập câu tiếng Việt

1. Chỉ bản build bật `VITE_LOCAL_AGENT=1` mới có ô nhập. Chọn JOB, INVEST hoặc RECOVERY. Chấp nhận tối đa 500 ký tự. Câu không được gắn vào URL, lịch sử trình duyệt của ứng dụng, log hoặc nội dung request. [Worker](runtime/worker.mjs) nạp Python, giao diện phân tích và hai từ điển cùng nguồn. Dữ liệu được truyền qua biến JSON. Không thực thi câu người dùng như mã.
2. [Bộ đọc](overlay/src/phisinglenai/agents/local_input.py) khởi tạo đối tượng VN-SCOPE-8.2 mới cho từng lần xem trước. Chỉ nạp mã đã xác nhận của sự việc A, đúng nhóm từ ảnh chụp trạng thái máy chủ. Không sử dụng câu trước nếu bị hủy. Không đưa bản nháp vào RAG. Đường này chỉ gọi `ingest`. Không dựng chỉ mục nghiên cứu hay dùng đầu ra văn bản của Agent để tư vấn.
3. Chặn câu riêng tư, chỉ thị bỏ qua quy tắc, trích dẫn, khác nhóm, còn tranh chấp, nhiều thay đổi, không phát sinh thay đổi hoặc rút sai trường. Khi chưa chắc chắn hoặc không tải được bộ đọc, yêu cầu nói rõ một ý hoặc chọn tay. API chỉ nhận mã sau kiểm tra danh sách cho phép. So lại giá trị cũ máy chủ trả về. Khi chủ phiên xác nhận, đọc lại phiên cùng revision mới.
4. [Kiểm thử bộ đọc](overlay/tests/unit/test_v1_input.py) bao phủ thêm, sửa, rút ở ba nhóm, rút nhầm đối tượng và câu không được tạo đề xuất. [Kiểm thử giao diện thật](runtime/probe.mjs) đối chiếu các trường mạng, chín lần thêm, thay hoặc rút thuộc ba nhóm, trường hợp mất worker và câu chứa dấu thử. Đối chiếu bảng trace, audit, event và proposal sau khi chạy. Không suy rộng kết quả sang mọi cách diễn đạt.

### Kho câu hỏi và RAG

Bản thử có ba câu độc lập về thúc ép, yêu cầu mật khẩu hoặc mã xác thực, và yêu cầu cài ứng dụng. Mỗi câu có lời giải thích. Cả ba đặt `separate_event=false`. Một mã khai báo về tình trạng trả cọc, nhận khoản rút hay quyền điều khiển máy không đồng nghĩa với câu trả lời YES của ba câu đó. Bản thử để trống mappings cho cả 12 mã.

- Nội dung gốc tổng hợp gồm mã, nhãn xác nhận, hành động và câu hỏi. Tính SHA-256 trên JSON chuẩn hóa, giữ bản gốc riêng tại máy. URI dưới tên miền `v1.test` là định danh thử. Không tải nội dung từ URI này. Một editor tạo nháp, tài khoản reviewer duyệt đúng hash, tài khoản release phát hành đúng phiên bản. Các tài khoản được tự động hóa trên cùng máy. Thời hạn bản thử 28 ngày.
- [Quy tắc bổ sung](context_advice.txt) chỉ xét phiên đã hoàn thành, tuyến VERIFY, KB quản lý, RAG được bật và có câu trả lời cấu trúc toàn NO. Bản V1 có câu hỏi theo dữ kiện ở dưới cho phép tập trả lời cấu trúc rỗng nếu đã xác nhận mã độc lập. Không thêm câu trả lời âm để đạt điều kiện này. Chỉ dùng một hoặc hai mục đang có hiệu lực của cùng nhóm, cùng sự việc A, chưa ánh xạ sang sự kiện rủi ro. Mã mục phải khớp `context-{topic}-{code}`. Mỗi mục có dẫn chiếu `ITEM:{release}:{item}`. Đọc lại từ bản đã ghim và giới hạn bởi hạn ngắn nhất. Rút dữ kiện thì không lấy hướng dẫn từ đầu cũ. P1 bất biến.
- YES đi theo logic rủi ro đã có của M9. UNKNOWN, thiếu căn cứ hoặc ghép lẫn nhiều sự việc phải giữ đường an toàn, không gán căn cứ của một trường hợp khác. Mất hiệu lực nguồn thì không trả lại hướng dẫn cũ. Không tự phát hành nguồn cách ly, không dùng bản thử để khẳng định đã kiểm tra quyền tái sử dụng hay độ đúng ngoài thực tế.

### Đo tải và khôi phục

[Quy trình vận hành](runtime/README.md) mô tả dịch vụ và dữ liệu riêng. Lần chạy đầu tạo cặp model và KB rồi nạp trước cả hai mô hình. GET readiness kiểm tra B1, phép thử từng chế độ mới kết luận B3. Kiểm tra gói B1 bằng đối chứng NumPy trước khi sử dụng đường native. Tắt tăng tốc bằng cách dùng cấu hình mặc định chưa cấp thư viện. Có kiểm deadline, giới hạn chiều sâu, chỉ số nút và tính cộng của XAI. Không lưu cache ngữ cảnh giữa các chủ phiên.

Tách kết quả tải ngắn với kết quả nghiệm thu trên máy đích. So p95 với 150 ms cho B1 và 500 ms cho B3. Dùng cùng dữ liệu khi so sánh, ghi số tiến trình, cỡ mẫu, phản hồi lỗi và sai khác điểm. Các vòng đời nguồn, vai trò, phiếu và khôi phục phải vượt các cổng riêng, bất kể tốc độ. Chỉ diễn tập tạo sự cố và làm sai lệch dữ liệu trong bản sao tạm.

## Bổ sung V1 ngày 29/12/2026

[Biên bản kiểm thử và giới hạn](p0-app-report.md) · [Mở ứng dụng và chạy lại](runtime/README.md#kiểm-tra-gemini-và-nguồn-rag)

### B1 và tính nhất quán

- [Trình lắp](optimize.py) chỉ sửa những điểm đã xác định trên cây ghim. Tái sử dụng cấu trúc câu lệnh SQL trong bộ nhớ tiến trình, tối đa 32 mẫu, hai cặp tên model cố định. Giữ kiểm kết nối khi lấy từ pool và ưu tiên kết nối vừa dùng. Mỗi lần chọn gói vẫn truy vấn PostgreSQL. Không giữ kết quả của truy vấn, nội dung người dùng, quyết định quyền hay trạng thái nguồn trong bộ nhớ đệm này.
- [Lệnh ghi](assessment_write.txt) dùng các CTE ghi snapshot, assessment, evidence, nhãn và liên kết trên cùng kết nối trong giao dịch hiện hữu. ID dùng cho các nhánh con lấy qua `RETURNING`. Không dựa vào thứ tự chạy hai nhánh cùng cấp. Khóa ngoại kiểm tra cuối câu lệnh. Bằng chứng rỗng vẫn lưu được đánh giá có hạn chế. Đọc đồng ý, niêm phong manifest, ghi mốc commit, đối chiếu gói khi đã khóa, kiểm lại thời hạn và hoàn tất idempotency vẫn là các bước riêng. Lỗi phải rollback. Phản hồi đọc từ dữ liệu đã ghi như đường gửi lại.
- [Đo cặp](runtime/measure.py) đảo thứ tự hai phiên bản trên một kết nối, kiểm cùng tuple gói cả ba lần đọc. [Đo HTTPS](runtime/probe.mjs) tính từ client, gồm thời gian chờ, mỗi ô 60 yêu cầu riêng. `capacity` so chênh lệch sổ gửi và tổng hợp riêng các mốc B1. Mốc `access_checked` bao gồm thời gian từ khi tiếp nhận, không đo riêng xác thực. Không cộng các p95 để ước tính toàn trình.

### Giới hạn gọi Gemini

1. API chỉ cấu hình [bộ kết nối](overlay/src/phisinglenai/agents/gemini_explain.py) khi được bật rõ ràng ở máy chủ. Sau OIDC, người dùng cần bật tùy chọn tài khoản và chọn thêm trên chính lần phân tích đó. Phải ghim được phiên bản đồng ý lúc lưu P1. Không cấp quyền hồi tố.
2. Hoàn thành VERIFY, có tín hiệu dương đã xác nhận và bằng chứng đã kiểm tra. Ưu tiên hướng dẫn trong KB. Nếu không khớp, kiểm trạng thái điều khiển, quyền, phiên, KB, phiên bản đồng ý và giới hạn ngân sách của M9. Không gửi với thông tin chưa chắc chắn, thiếu bằng chứng, khóa tính năng hoặc thiếu một trong hai lựa chọn.
3. Gateway giữ chỗ trước khi gửi. Riêng EXPLAIN tối đa **một lần gửi trên mỗi assessment**, hai tác vụ đồng thời mỗi tiến trình, thời hạn 4.500 ms. Không tự thử lại hoặc chuyển hướng. Đối chiếu mô hình, trạng thái hoàn tất, số ứng viên, kiểu JSON, khóa trùng, phần tử thừa và số token. Phản hồi quá hạn hoặc sai không được thay lời khuyên. Khi đọc lại kiểm quyền, release, revision, epoch và bằng chứng hiện tại.
4. Nội dung ra ngoài chỉ gồm hướng dẫn cố định, mã hành động, danh sách cờ xác nhận và số lượng bằng chứng. ID chứng cứ, URL, HTML, câu trả lời gốc, người dùng và bản chụp ở lại máy. Gemini chọn `BRIEF` hoặc `STEPS`. Server dựng lời khuyên từ mã đã kiểm tra và gắn lại E-ID. Mô hình không được sửa P1, tạo sự kiện, gợi ý nguồn, quyết định chuyển tiền hoặc sinh lời khuyên tự do. [Ca kiểm tra biên](overlay/tests/unit/test_v1_gemini.py) chạy ngoại tuyến.
5. `gemini-probe` dùng tài khoản thử chuyên biệt, bắt đầu khi đồng ý đang tắt. Kiểm trường hợp đã phân tích trước khi bật, thiếu xác nhận riêng, đồng ý đủ hai tầng, thu hồi trước gửi, thử lại lệnh cuối, đọc lại phiên và phục hồi lựa chọn tài khoản. Đối chiếu `llm_reservation` với `ops_delivery`. `probe` và `capacity` yêu cầu số bản ghi và số lần gửi không tăng. Các số hiển thị 15 phút ở Admin có thể khác tổng lịch sử.

### Nguồn RAG và giới hạn truy cập

- [Màn hình Nguồn dữ liệu](overlay/frontend/src/features/admin/ReferenceCheck.tsx) gọi `GET /api/v1/admin/knowledge/reference-check` trên replay có cấu hình kho. Chỉ ba quyền KB_EDITOR, KB_REVIEWER và RELEASER được đọc. Dùng cùng kiểm quyền, hạn mức và audit `SOURCE_LIST`, không thêm thao tác vào OpenAPI công khai. Đóng khi RAG bị cách ly, release không còn hoạt động hoặc không có đủ 12 mục.
- [Bộ đọc](overlay/src/phisinglenai/agents/reference_review.py) đọc trạng thái live trước và sau xác minh. Khi trả dữ liệu phải khóa lại epoch và kiểm grant. Khớp digest nguồn thử, release, mã, slot và toàn bộ nội dung chỉ dẫn. Kiểm [bản bổ sung](overlay/src/phisinglenai/agents/v1_review.json) và hai bản ghim cũ, kích thước giải nén, SHA-256 nội dung, số khối, hash khối và hash câu. Bất kỳ tệp bị sửa, mất, trùng mã, sai hành động hoặc thiếu bước đều chặn hồ sơ. Không tự tải lại mạng. Bộ chỉ mục phân biệt `DIRECT_DRAFT`, `CONDITIONAL` và `SYNTHESIS`. Địa chỉ, tiêu đề, ngày chụp, digest và vị trí đủ để người duyệt đối chiếu, không nhúng nguyên văn trang.
- Kho đối chiếu có trạng thái `REVIEW_ONLY`. Không dùng đường Admin để đưa trang công khai vào lời khuyên. Muốn áp dụng một nguồn cần hồ sơ quyền, thời hạn và phạm vi, editor và người duyệt độc lập, phát hành qua M8 và thử thu hồi. Lời khuyên hiện dùng ITEM của KB thử đang hiệu lực hoặc E-ID theo M9.
- [Bộ kiểm nguồn](runtime/rag_check.py) đối chiếu 24 bước với mã nguồn kỳ vọng và gây sai lệch trên bản sao. [Hồi quy trên bộ 8.2 cũ](runtime/rag_replay.py) lấy input, nhãn và tiêu chí từ commit tách riêng. Với từng bước bắt buộc, kiểm năm vị trí đầu tiên, khớp chính xác mã nguồn, khối, đầu, cuối và digest câu. Báo riêng mức có mã đúng và mức ghép theo mã Agent tự dự đoán. Không coi một tham chiếu có điều kiện là trực tiếp.

### Hàng đợi và phục hồi

[Worker hàng đợi](runtime/outbox.py) kiểm lịch sử, đối tượng và xử lý tối đa 100 sự kiện theo thứ tự ưu tiên của bộ dọn dữ liệu hiện hữu. Hiệu ứng và ACK trong một giao dịch. Bỏ qua revision cũ, giữ xử lý lại và giới hạn của hàng đợi. Lặp sau 30 giây hoặc một giây sau lô đầy xử lý thành công. Heartbeat quá 90 giây, tệp lỗi hoặc bản ghi bị chặn làm kiểm trạng thái thất bại. Bảo trì tổng hợp tiếp tục theo lịch 15 phút. Kiểm phục hồi bổ sung 29 tệp nghiên cứu, khóa nội dung hai sổ Gemini và đối chiếu với bản chính trong cửa sổ tĩnh. Không tự đóng incident.

## V1 · Chọn câu hỏi sau khi xác nhận

[Bộ chọn phía server](overlay/src/phisinglenai/agents/guided.py) · [Nội dung và đoạn nguồn](overlay/src/phisinglenai/agents/v1_decisions.json) · [Web Worker](overlay/src/phisinglenai/agents/local_input.py) · [Màn hình xác minh](overlay/frontend/src/features/verification/ContextPanel.tsx) · [Kiểm thử](overlay/tests/unit/test_v1_guided.py)

### Điều kiện vào và dữ liệu

Chỉ áp dụng cho release thử `v1-local-a137f3153d761def`, xác minh đang mở và đã có thay đổi. Sau khi lưu, cả thao tác xác nhận tay lẫn xác nhận đề xuất cục bộ đều tải lại assessment. Server dùng revision hiện tại, các đầu `context_head` đang trỏ tới `context_event` của cùng phiên và cùng release. Bản nháp, đoạn chat, nguồn hết hiệu lực và giá trị đã thay thế đều không được dùng làm chứng cứ.

| Nhóm | Khi thiếu thông tin thứ nhất | Khi thiếu thông tin thứ hai |
|---|---|---|
| JOB | Chưa nộp cọc hoặc đã nộp một phần | Bên nhận ban đầu hoặc đã thay đổi |
| INVEST | Số dư trên sàn hoặc đã kiểm tiền vào ngân hàng | Phí trừ trong khoản rút hoặc phải nộp riêng |
| RECOVERY | Chưa trả hoặc đã trả phí cho dịch vụ lấy lại tiền | Chưa cho hoặc đã cho điều khiển máy |

- Chỉ dùng các mục độc lập cùng nhóm và đối tượng A. Kiểm mã, trường thông tin, nội dung, mã mục, hash nguồn và ánh xạ sự kiện. Chủ đề lẫn nhau, đối tượng khác, rủi ro đã trả lời YES hoặc UNKNOWN tiếp tục qua M7/M9. Không suy ra đã lộ mã, đã chuyển tiền hay đã cài phần mềm từ một câu về phí.
- Với một trường còn thiếu, trả câu hỏi kèm lý do, hai lựa chọn phù hợp và cách kết thúc nếu chưa rõ hoặc không có đáp án phù hợp. Khi đã đóng đủ tiền cọc, không gán `PART_PAID`. V1 chưa có mã khẳng định nộp đủ. Người dùng có thể kết thúc với phần đã biết.
- Xem một trường vừa rút là đã xử lý trong cùng chủ đề. Không chọn lại trường đó, không dùng giá trị cũ. Rút hết thì bỏ tư vấn riêng và cho phép bổ sung hoặc kết thúc với hướng dẫn chung. Hai trường đủ thì chỉ còn hoàn tất, chỉnh sửa hoặc rút. Bổ sung lại bằng tay vẫn được.
- Câu trả lời ngắn chỉ được diễn giải theo đúng mã câu hỏi khi có đúng một trường cùng nhóm, cùng đối tượng đã xác nhận. Ví dụ sau khi xác nhận bên nhận như cũ, “tui cọc phân nửa rồi á” có thể mở bản xem trước cho `PART_PAID`. Không lấy “có”, “không”, “chưa chuyển nốt” hoặc “chưa xác nhận là đã trả” làm câu khẳng định. Một thay đổi luôn cần người dùng đồng ý.

### Giao thức phiên

1. `session.context_plan` là phần mở rộng của bản lắp V1, không thay schema OpenAPI chính. Trả `topic`, `confirmed`, `options`, `question`, `prompt`, `why`. Trường `text` và `refs` chỉ xuất hiện nếu tra cứu qua kiểm soát M9 trả được mẫu. Có thể xem hướng dẫn ngay khi còn thiếu một ý. Không tạo bản ghi gửi LLM từ bản xem trước.
2. Trên giao diện, thay bộ nút Có/Không của câu rủi ro chưa trả lời bằng lựa chọn có nhãn cụ thể. Vẫn có thể sửa câu rủi ro đã trả lời trước đó. Bấm một lựa chọn mới chỉ mở đề xuất. Mỗi lượt ghi có kiểm revision, mã yêu cầu và quyền sở hữu. Thông tin chữ tự do ở trong trình duyệt.
3. Khi người dùng muốn kết thúc, gửi `skip=true`, `question_id` của kế hoạch hiện tại, `session_id`, `session_version` và khóa chống ghi lặp qua `/verify/answer`. Với câu hỏi V1, thao tác này bỏ qua **phần bổ sung tùy chọn**. Server tính lại kế hoạch trong giao dịch, khép phiên bằng `ENOUGH_FACTS`, không tạo `answer_revision` hoặc sự kiện YES/NO. Câu hỏi cũ, phiên cũ, gửi giá trị nhị phân vào câu V1 đều bị từ chối 409. Gửi lại đúng lệnh đã hoàn tất không tăng revision. Câu hỏi thông thường giữ nguyên ngữ nghĩa bỏ qua của M7.
4. Đường quyết định, phiên bản và kiểm hạn nằm trên máy chủ. Không cộng lượt rủi ro khi sửa dữ kiện. Không cập nhật P1. Ép đổi release trong lúc đọc, dữ liệu khác chủ, đầu vào có chỉ thị hoặc dữ liệu riêng tư đều phải thất bại an toàn.

### Kiểm nguồn và đánh giá

Đối chiếu 24 bước theo tên hành động, mã nguồn, hash tệp, khối, khoảng câu và hash câu. Đối với 5 bước đổi nội dung, lưu riêng `basis`, `action`, `sha256` mới và `prior_level`, `prior_sha256`, `refs` của bản cũ. Trang duyệt hiển thị căn cứ mới trước phần lịch sử. `DIRECT_DRAFT` cho biết có đoạn trực tiếp chờ duyệt. Nguồn ngoài không tự được cấp quyền phát hành. Giữ nguyên cách chấm 8.2 theo hành động cũ và tách riêng số lượt người dùng xác nhận đúng mã khỏi kết quả đọc văn bản tự do.

### Đo tải

Dùng 60 yêu cầu mỗi mức 1, 10, 30 sau 12 lượt khởi động. Ghi p50, p95 và p99 phía client cho từng B1, B3, số lỗi và kiểm kết quả. Không gộp lượt chạy có bộ đo vào kết quả nghiệm thu. Ghi tách biệt HTTP trên PG18 với nhiều tài khoản và HTTPS trên PG15 với các phiên cùng tài khoản. Không bỏ ghi trace, quyền, khóa, xác minh phiên bản hay đọc lại để đạt mục tiêu.

Gemini có tối đa hai lượt EXPLAIN đang xử lý trên mỗi API. Phép thử tạo phiên và assessment độc lập, đồng ý riêng, chuẩn bị tới câu cuối rồi gửi đồng thời. So sánh số lượt giữ chỗ, đã gửi, thành công, bị hủy trước khi gửi với sổ DB. Không tự thử lại. Phải đọc lại cùng tư vấn và P1. Nếu không có chỗ, trả hướng dẫn chung không kèm căn cứ giả và không phát sinh token. Sau phép thử, trả tùy chọn tài khoản về tắt.

## V1 · Câu có nhiều ý và cập nhật dữ kiện JOB

[Báo cáo kiểm thử](p0-job-report.md) · [Bộ đọc cục bộ](overlay/src/phisinglenai/agents/local_input.py) · [Xác nhận trong React](overlay/frontend/src/features/verification/ContextPanel.tsx) · [Giao dịch B1](hotpath.py)

### Đầu vào, trạng thái và quyền quyết định

Đầu vào của worker gồm chủ đề người dùng chọn, câu tự do tối đa 500 ký tự, mã đã xác nhận của sự việc A và ID câu đang mở. Không lưu câu vào localStorage, gửi qua mạng hay đưa vào trace. Không gọi LLM. Nếu worker không tải được, dùng lựa chọn thủ công. Không cho phép đề xuất khi câu chứa dữ liệu riêng tư bị chặn, chỉ thị điều khiển hệ thống, đối tượng B, tình huống khác, lời kể của người ngoài hoặc trạng thái mâu thuẫn chưa có yêu cầu sửa.

1. Kiểm tra ngữ cảnh trước khi bỏ dấu. Giữ đơn vị phân số và phần trăm. “50 nghìn” không có nghĩa là một nửa. “Chừ” chỉ thời điểm. “Y chang” mô tả sự giống nhau. Loại tình huống khác trước khi diễn giải tắt.
2. Phân biệt yêu cầu rút thông tin với hành động rút tiền. Chỉ thay đổi trường được nêu trong yêu cầu. Giới hạn bằng các vế “còn”, “giữ nguyên”, “đừng xóa”. Không xóa khi người dùng nói chưa muốn rút, hoặc một câu rút cùng lúc cả hai trường. Nếu nhận ra đính chính, đề xuất giá trị mới kèm giá trị cũ. Không suy ra khoản cọc từ lời giục, hồ sơ, mã xác thực, số điện thoại hay tài khoản đăng nhập.
3. So sánh giá trị xác định được với trạng thái hiện tại. Gặp cùng giá trị thì loại khỏi tập thay đổi. Trùng hết trả `known`. Có mâu thuẫn chưa xác định là sửa trả `conflict`. Đã nộp đủ trả `unsupported` nếu đọc được chắc chắn và không có mã tương ứng. Trường hợp thiếu chứng cứ trả `unclear`. Các trạng thái này đều có mảng thay đổi rỗng và không tạo đề xuất lên server.
4. Với `preview`, trả một thay đổi hoặc hai thay đổi có thứ tự. Mỗi thay đổi gồm `topic`, `code`, `previous`, `retract`. Hai ý mới cùng sự việc mở phần cọc trước, bên nhận sau. Nếu đã xác nhận một ý, chỉ mở phần còn thiếu. Không tự động ghi, không tự động gửi xác nhận thứ hai. Giao diện chỉ gửi mã. Chữ tự do không trở thành lệnh gọi công cụ.
5. Sau khi duyệt ý thứ nhất, đọc lại bản lưu. Chỉ đề xuất ý thứ hai khi revision tăng đúng một, thấy đúng mã vừa xác nhận và chưa có mã bên nhận. Nếu đã có thay đổi từ tab khác, quyền hết hạn, kết quả đọc sai hoặc không chắc lệnh trước có thành công, dừng và đọc lại. Hủy ý thứ hai vẫn giữ ý thứ nhất. Tải lại trang sẽ bỏ phần nháp chưa duyệt. Không cộng lượt rủi ro hoặc ghi câu trả lời giả.
6. Khi đã đủ hai thông tin, chấm dứt hỏi thêm. Sau khi rút, dùng dấu rút ở đầu lịch sử để bỏ câu đã xử lý. Giữ quy tắc trên máy chủ cho nguồn đã thu hồi, câu hỏi rủi ro, lời khuyên và nhóm trộn. Phần kế hoạch đang áp dụng cho ba chủ đề, hai trường mỗi chủ đề, mã độc lập trên phiên của bản KB được ghim. Không ghép các sự việc khác nhau.

| Người dùng nói | Đã lưu | Phản hồi cần kiểm |
|---|---|---|
| “Bên nhận vẫn như cũ, mình mới chuyển 50% tiền cọc.” | Chưa có | Hai đề xuất cần duyệt riêng. Khi đã đủ, hiện cả hai hướng dẫn cùng nguồn. |
| “Tui nộp nửa cọc rồi, giờ họ đổi tài khoản.” | PART_PAID | Chỉ đề xuất CHANGED. |
| “Mình chưa nộp hồ sơ ứng tuyển.” | SAME | Giữ nguyên. Không suy ra UNPAID. |
| “Chưa nộp nốt phần còn lại.” | CHANGED | Không kết luận đã nộp bao nhiêu. |
| “Đính chính, em chưa đặt cọc dù họ nhắc liên tục.” | PART_PAID và SAME | Chỉ đề xuất sửa PART_PAID thành UNPAID. |
| “Xóa riêng ý về đầu mối thu tiền cọc, giữ phần đã ứng.” | PART_PAID và SAME | Chỉ rút SAME. Không hỏi lại bên nhận. |
| “Đã đóng đủ tiền cọc.” | SAME | Báo giới hạn của kho mã. Không tự gán PART_PAID. |

### Kiểm độ chính xác và độ trễ

- Dùng [60 ca JOB có chủ đích](runtime/job_eval.py) để đo tập thay đổi có thứ tự, kể cả khi không nên đề xuất mã nào. Đo riêng [480 lượt thay đổi](runtime/job_replay.py) từ 240 cặp 8.2 cũ. Mỗi nhánh nhận đúng hai mã người dùng từng xác nhận, cùng câu sửa hoặc rút. Nhánh và nhãn đích chỉ phục vụ chấm. Một đề xuất đúng phải giữ nguyên trường còn lại. Kiểm câu hỏi kế tiếp sau khi giả lập duyệt. Đây là hồi quy đã dùng khi phát triển. Duy trì riêng phép [đọc toàn hội thoại không có xác nhận sẵn](runtime/rag_replay.py).
- Phải xác thực hạn mức, chủ thể, thế hệ giữ chỗ, quyền giải thích, tính toàn vẹn nguồn, thời hạn, sự đồng nhất phiên bản và hash trước khi chấp nhận bản ghi. Quyền đã khóa chỉ có hiệu lực trong chính giao dịch và chính đối tượng claim. Luôn kiểm lại hạn giữ chỗ khi hoàn thành. Không đưa điểm hay kết quả đánh giá cũ vào bộ nhớ đệm dùng chung. Không gửi lại POST khi mất kết nối.
- Đo lại M12 với 60 yêu cầu mỗi mức. Bổ sung [phép thử kết nối riêng](steady.py) cho mỗi người một danh tính, một kết nối HTTP, 20 yêu cầu nối tiếp, cùng xuất phát và không nghỉ giữa các yêu cầu. Chạy lần lượt 10, 20, 30 người. Tính p95 trên toàn bộ mẫu từng mức, gồm chi phí gửi và nhận, tính cả lượt đầu. Đo riêng thời gian từ trace. Đề xuất đạt khi từng mức đều dưới 150 ms, không mất mẫu, sai điểm, nhãn, tuyến, phiên bản, ID hoặc trace. Không lấy số trung bình qua các mức hay bỏ lượt chậm. Giữ riêng đường HTTPS trên PostgreSQL 15 có cùng tài khoản.

### Điều kiện nghiệm thu B1

- Hai lượt bắt buộc trên PG18 dùng sáu tiến trình, pool tám kết nối mỗi tiến trình, kế hoạch SQL tự động. Một lượt HTTP trực tiếp, một lượt HTTPS qua cùng mã gateway V1, kiểm chứng chỉ máy chủ và xác minh `fsync=on`, `synchronous_commit=on`. Cấp danh tính thử trước giờ đo. Phép thử PostgreSQL 15 có OIDC thực hiện riêng trên cụm thử ở máy cục bộ.
- Với mỗi lượt mới, đối chiếu từng trace kết thúc có thời gian, đúng ID và biên nhận đầu vào cùng attempt. Không đưa lượt lỗi vào thay lượt hoàn tất. Ghi rõ mẫu thiếu, dừng khi mất trace hoặc sai kết quả. Chỉ ghi mã lỗi DB an toàn, không ghi câu lệnh, tham số, token hoặc hồ sơ người dùng.
- [Bộ chấm](runtime/job_proof.py) phải phân biệt kiểm thử chức năng và điều kiện p95. Không thay kết quả thông thường bằng lượt có gắn bộ đo, ép kế hoạch SQL hay tăng số tiến trình. Khi xét phát hành dùng `--require-slo` và kiểm riêng các lượt dở dang. [Các bài kiểm biên](runtime/test_job_proof.py) xác nhận đúng 150 ms vẫn trượt, từ chối mẫu thiếu và cấu hình không ghi bền vững. [Kết quả thực đo](p0-job-report.md).

## V1 · Sửa và rút ý về đầu tư và dịch vụ thu hồi tiền

[Báo cáo và quyết định](p0-financial-report.md) · [Bộ đọc](overlay/src/phisinglenai/agents/local_input.py) · [Đối chứng](overlay/tests/unit/test_v1_guided.py) · [Luồng trình duyệt](runtime/financial_replay.mjs)

### Điều kiện đề xuất

1. Đầu vào duy nhất của bộ đọc trên máy khách là câu vừa nhập, nhóm tình huống, các mã của cùng sự việc A đã xác nhận và câu hỏi đang mở. Không lưu câu vào DB hay log. Không truyền nhãn đúng, nhánh chấm, mã đích hoặc trích dẫn vào bộ đọc. Luôn đòi xác nhận trước khi ghi.
2. Nhận diện hành động sửa, rút, giữ hoặc phủ định hành động trước khi dùng từ khóa chủ đề. Cụm “rút lại chi tiết” có danh từ chỉ dữ kiện là một thao tác hội thoại. Cụm “rút lại quyền vào máy” mô tả một hành động ngoài đời, không tự xóa lịch sử. Phân biệt “khoản rút” với “khoan rút lại ý” khi bỏ dấu.
3. Khi rút chỉ chọn trường được chỉ rõ sau động từ. Tách mệnh đề giữ dù đứng trước hay sau. Nếu vừa rút vừa giữ cùng một trường, tên trường không rõ, có hai trường cùng bị rút, khác người hoặc khác sự việc, không ghi. Lời yêu cầu của bên thứ ba và câu giả định không phải xác nhận sự việc. Với trạng thái chịu nhiều cách hiểu, giữ dữ kiện đã biết và để người dùng chọn thủ công.
4. Nếu giá trị mới bằng giá trị hiện hành, không tạo đề xuất lặp. Khi đổi, đề xuất chứa đúng mã đang thay thế. Kiểm lại revision sau xác nhận. Trường còn lại và P1 giữ nguyên. Rút ý phải lưu mốc rút và bỏ nguồn của ý đó khỏi câu trả lời. Không đưa trường đã rút vào danh sách câu hỏi thiếu.
5. Không suy ra đã chuyển phí từ việc bên thu hồi báo chưa nhận. Tách riêng trường hợp người nói cho biết mình đã chuyển, giao dịch đang chờ hoặc hai bên mô tả trái nhau. Trạng thái chưa trả phí chỉ là đề xuất cho người dùng kiểm tra. Không dùng suy luận đó để xác nhận an toàn.

| Trường | Tín hiệu kết hợp khi sửa | Phản ví dụ phải chặn |
|---|---|---|
| INVEST, tiền thực nhận | Lĩnh khoản rút kèm ngân hàng ghi nhận. Hoặc chỉ ứng dụng hiện lãi trong khi tài khoản ngân hàng đứng yên. | Sàn tuyên bố ngân hàng đã trả. Ảnh chụp hoặc sự việc giả định. |
| INVEST, cách thu phí | Phải nộp khoản bảo chứng để rút. Hoặc khoản rút giảm đúng bằng phí và người nói không phải nộp riêng. | Phí bảo hiểm hợp đồng khác, đồng thời vừa yêu cầu nộp vừa khấu trừ. |
| RECOVERY, phí | Người nói sửa lời về bên thu hồi chưa nhận được đồng nào từ mình. | Đã chuyển nhưng đang chờ hạch toán. |
| RECOVERY, truy cập | Chính người nói đã từ chối yêu cầu điều khiển từ xa. | Bên kia mới đề nghị cấp quyền, người khác thao tác hoặc phủ định lệnh sửa. |

Chạy lại 240 nhóm ghép cặp có hai dữ kiện ban đầu đúng, thống kê riêng 240 sửa và 240 rút. Chạy tiếp [33 lượt bỏ sót của bản trước](runtime/financial_cases.py) với worker trên trình duyệt và các phiên độc lập qua API cục bộ. Giả lập duyệt có chủ đích ở bước ghi. So sánh mã cuối, không lặp câu hỏi, không thay P1, xác nhận trùng không ghi hai lần, đúng hướng dẫn và đúng tập mã nguồn của phiên. Không dùng kết quả này suy ra độ chính xác với hội thoại bắt đầu từ trạng thái trống.

### Ghi bù trace và ngân sách B1

- [Chính sách ghi](trace_delivery.py) giữ biên nhận đầu vào, trace và giao dịch nghiệp vụ độc lập. Giữ event_id, attempt_id, seq và thời điểm gốc khi chuyển lại. Lỗi mốc đầu đã có đường gửi kèm lô cuối. Không thêm vòng lặp cho mốc đó.
- Tối đa hai lần ghi cho ingress hoặc lô trace cuối, mỗi lần dùng giao dịch mới. Chỉ thử lại với lỗi DB nằm trong danh sách đóng, gồm khóa, hủy câu lệnh, deadlock, xung đột tuần tự hoặc mất kết nối đã nhận diện. Không thử lại khi lỗi ràng buộc hoặc lỗi không nhận diện. Hết lượt thì tăng đúng một bộ đếm mất. Ghi mã trạng thái DB, số lần giao và loại kết quả. Không ghi nội dung lỗi, SQL, tham số hoặc dữ liệu người dùng. Không gửi lại POST, thao tác nghiệp vụ, mốc commit P1 hoặc cuộc gọi nhà cung cấp. Không đảm bảo ghi bù khi mất cả tiến trình.
- [Diễn tập riêng](overlay/tests/integration/test_v1_trace.py) trên PostgreSQL tạm. Mô phỏng khóa thoáng qua và kéo dài, chậm vượt giới hạn câu lệnh, vi phạm ràng buộc và ba vị trí mất xác nhận sau commit. Kiểm cả dữ liệu cuối trong DB, bộ đếm, không trùng và không lộ dấu văn bản thử.
- [Đo tải](steady.py) đối chiếu đủ 11 mốc theo đúng thứ tự và một biên nhận cho mỗi đánh giá. Báo riêng trung bình của từng khoảng trong 5% yêu cầu chậm nhất theo phía client. Không cộng phân vị các khoảng. Ghi tỷ lệ CPU chung của máy ngay trước và trong mỗi mức. Giữ ngưỡng nghiêm ngặt dưới 150 ms ở cả 20 và 30 người.

### Điều tiết yêu cầu phân tích trong replay ở bản `83ab641`

- Chỉ áp dụng cho `POST /api/v1/phishing/analyze` khi môi trường là `replay` và `PLA_REPLAY_POOL=1`. Sáu tiến trình mỗi tiến trình cho phép tối đa hai tác vụ xử lý đồng thời ở đường này. Dùng cùng giới hạn cho B1 và B3 theo route. Không giảm mức tải thực của client. Nhận đủ 20 hoặc 30 người đồng thời và không thử lại POST.
- [Giới hạn phía máy chủ](replay_io.py) lấy mốc bắt đầu trace trước khi đợi lượt ghi biên nhận. Trả lượt rồi mới chờ tải nội dung, xin lại lượt trước khi vào FastAPI và trả lượt sau ghi mốc cuối, kể cả khi gặp ngoại lệ. Không giữ kết nối DB trong khi xếp hàng. Không chiếm lượt của health, các API quản trị hoặc xác nhận ngữ cảnh. Không áp dụng cho môi trường khác.
- [Kiểm hủy và tách luồng](overlay/tests/unit/test_v1_admission.py) chặn một lượt đang tải lên, làm đầy hai lượt xử lý, kiểm health vẫn phản hồi, hủy một lượt đang xử lý và kiểm tất cả lượt được giải phóng. Kiểm cả khi không bật biến replay.
- Chấm độ trễ p95 tại client, tính cả hàng đợi, lần kết nối đầu và đọc JSON. Điều kiện nghiêm ngặt là `< 150 ms`, giữ nguyên cả các kết quả vượt ngưỡng. [Chạy chẩn đoán](p0-financial-study.json) trước khi tích hợp không dùng để xét đạt. [Biên bản](p0-financial-report.md) ghi riêng kết quả kéo dài với mỗi người một tài khoản và trường hợp dùng chung một tài khoản. Các số từ [bản mới](p0-financial-live.json) phải khớp mã lắp, biên nhận, trace cuối và thứ tự 11 mốc cho từng đánh giá trong bài tải kéo dài.

## P0 V1 · Hàng đợi và ghi trace bền vững

[Đo trước và sau](p0-queue-report.md) · [Dịch vụ và cách diễn tập](runtime/README.md) · [Mã kiểm chứng](runtime/queue_proof.py)

Phần này cập nhật cách điều tiết và ghi trace của `83ab641`. Phạm vi kích hoạt gồm cụm V1 replay do launcher quản lý và các tiến trình thử tương ứng được cấp đường dẫn riêng. Không thay thiết lập máy chủ khác và không bật nhà cung cấp LLM.

### Vòng đời yêu cầu

1. [RequestBoundary](replay_io.py) mở trace trước khi xếp hàng. Với `PLA_REPLAY_POOL=1`, mỗi API replay có một vị trí ghi biên nhận và hai vị trí xử lý `POST /api/v1/phishing/analyze`, dùng cho cả B1 và B3. Nhả vị trí đầu trước khi đọc nội dung. Không chiếm vị trí xử lý trong lúc chờ tải lên. Ghi biên nhận cho cả yêu cầu thất bại, trừ health như trước.
2. [Đường ghi](overlay/src/phisinglenai/persistence/wire.py) ghép việc gửi hai giao dịch trên một kết nối khi driver hỗ trợ pipeline. Bản ghi `ops_ingress` và `request_received` có hai COMMIT riêng. Nếu xác nhận không rõ, ghi từng phần bằng khóa cũ. Chỉ ghi bù thành phần thiếu. Từng kết nối phải trở về trạng thái ban đầu hoặc bị loại. Chỉ thay đường PostgreSQL replay đã bật hỗ trợ này.
3. Khi đã đọc đủ nội dung, đợi vị trí xử lý. Giữ xác thực, hạn mức, chống trùng, chọn model và kiểm phiên bản. Không giữ kết nối DB khi chờ vị trí. Với POST URL mới, đọc lại kết quả đã commit qua một câu lệnh kiểm lại quyền đang hiệu lực, chủ sở hữu và sự tồn tại của phiên. Nếu có phiên, tiếp tục kiểm phiên như khi đọc lại. Quyền bị thu hồi phải trả 403. Chủ khác không thể đọc kết quả.
4. Khi ứng dụng đã chọn phản hồi, nhả vị trí xử lý. Trước khi chuyển header cho máy chủ HTTP, chờ PostgreSQL xác nhận lô cuối hoặc [nhật ký dự phòng](overlay/src/phisinglenai/observability/durable.py) xác nhận đã commit trên đĩa. Khi cả hai không ghi được, không gửi 2xx. Không tự phát lại thao tác người dùng. Khóa chống trùng ban đầu vẫn là căn cứ để đọc lại thao tác có thể đã commit.
5. `request_finished` biểu thị trạng thái ứng dụng đã chọn trước khi gửi. Không dùng mốc này để chứng minh thiết bị đã nhận đủ phản hồi. Một tiến trình dừng giữa chừng có thể chỉ có biên nhận và mốc nghiệp vụ. Báo PARTIAL, không tự dựng mốc kết thúc. Mốc `assessment_committed` luôn nằm trong giao dịch P1, không vào nhật ký dự phòng.
6. Mục tiêu p95 được chấm từ phía client, gồm thời gian chờ vào API, ghi trace cuối, TLS và đọc JSON. Mốc phía máy chủ không bao gồm thời gian ghi chính nó. Không dùng mẫu chẩn đoán thay lần đo chính thức.

### Điều kiện ghi đánh giá B1

Áp dụng cho replay khi đang giữ đúng khóa của yêu cầu, giao dịch nghiệp vụ đang mở và driver hỗ trợ pipeline. Trên cùng kết nối READ COMMITTED, gửi tuần tự ba lệnh kiểm tra gồm khóa hàng điều phối kho tri thức, chọn và khóa phiên bản đang áp dụng, rồi đọc lại phiên bản bằng ảnh chụp dữ liệu mới sau khi đã khóa. So cả hai kết quả với cặp model và KB đã ghim khi suy luận. Yêu cầu đúng một hàng mỗi lần đọc, đúng revision và snapshot còn hạn theo giờ DB ở lần đọc cuối. Nếu sai, dừng với 503 và rollback cả đánh giá lẫn mốc giao dịch P1. Luôn kiểm lại thế hệ và hạn thuê trước COMMIT. Không xếp COMMIT vào cùng pipeline. Khi thiếu điều kiện, dùng các câu lệnh gốc. Không lưu kết quả truy vấn giữa các yêu cầu. [Kiểm sai phiên bản và hết hạn](overlay/tests/integration/test_v1_journal.py).

### Quy tắc lưu và phát lại

- PostgreSQL là nơi ghi chính. Nhật ký SQLite riêng nằm ngoài web root, tách theo cụm. Mỗi cụm dùng một tệp chia sẻ cho các worker có cùng DB và cùng môi trường. Không trỏ nhiều DB vào cùng một tệp. Dùng `synchronous=FULL`, xóa an toàn trong SQLite, đường dẫn tuyệt đối và phân quyền tài khoản chạy dịch vụ. Không tự tạo SQLite nếu thiếu cấu hình đường dẫn. Launcher V1 đặt cấu hình khi khởi động.
- Mỗi mục chứa loại giao, định danh sự kiện, môi trường, thời điểm, số lần thử, thời hạn khóa, trạng thái cách ly, lô sự kiện theo schema đóng và mã tham chiếu quyết định nếu có. Kiểm danh sách trường, UUID, thời gian, thứ tự, loại mốc và tham chiếu cả trước khi ghi lẫn khi đọc. Không lưu câu nói, URL, HTML, token, DSN, thông báo lỗi DB, P1 hoặc đầu ra LLM. Không dùng lại tham chiếu khi phiên không còn hợp lệ.
- Tối đa 8.192 mục, mỗi nội dung tối đa 128 KiB và 128 sự kiện. Không xóa mục cũ còn hạn để nhận mục mới. Từ chối khi đầy. Hết hạn 30 ngày thì loại và báo lỗi. DB và tệp cùng không ghi được là lỗi vận hành cần xử lý ngay.
- Khi mở ứng dụng và mỗi ba giây, mỗi worker nhận tối đa 32 mục đến hạn. Đặt khóa có thời hạn 30 giây trong SQLite rồi nhả khóa tệp trước khi giao cho PostgreSQL. Chỉ xóa bằng đúng khóa sau khi DB xác nhận. Nếu worker chết, worker khác lấy lại sau hạn. Khi mất xác nhận, khóa chống trùng DB ngăn tạo sự kiện thứ hai. Lỗi tạm thời chờ tăng dần từ 2 đến 300 giây. Mục sai schema hoặc SQLSTATE nhóm 22 và 23 chuyển cách ly. Phần còn lại tiếp tục được giao.
- `stack.py journal` chỉ in số mục chờ, bị chặn, tổng lần thử lại của các mục còn lại và tuổi lớn nhất. `status` không đạt nếu tệp không đọc được, có mục bị chặn hoặc còn mục từ 90 giây. Khi nghiệm thu phải hết cả mục chờ và mục bị chặn. Bản sao lưu DB không bao gồm phần còn tồn trong SQLite.
- Giới hạn bảo vệ gồm hỏng cả hai kho, mất đĩa cục bộ và lỗi tiến trình trước khi có mốc cuối. Không dùng bản sao từ cụm khác để tự bù. Quy trình này không thay thế sao lưu, phục hồi máy hoặc đối soát độc lập.

### Các tình huống bắt buộc

[Diễn tập với tiến trình riêng](restart_check.py) dùng PostgreSQL tạm có ghi bền vững. Dừng cưỡng bức khi gửi body, giữ khóa trên cả hai bảng đến khi worker thoát, rồi mở lại hai lần. Trong hai bài này, bộ phục hồi chạy tự động khi mở. Cần đúng một biên nhận, đúng ba mốc theo thứ tự và không còn mục chờ. Bài thứ ba mô phỏng dung lượng một mục và tiến trình bị dừng sau khi nhận việc. Trước hạn khóa, worker mới phải đợi. Khi đầy, không được ghi đè. Sau hạn, chỉ có một lần ghi vào DB. [Kiểm thử bổ sung](overlay/tests/integration/test_v1_journal.py) bao gồm mất ACK, hai consumer, cách ly mục bị sửa, hết hạn, trục trặc đồng thời DB và nhật ký, dừng sau biên nhận, lọc quyết định và kiểm quyền khi đọc lại. Giữ nguyên bảy bài ghi trace cũ.

## V1 · Trạng thái dễ hiểu trên giao diện

[Bảng đối chiếu đầy đủ](trang-thai.md) · [Bảng tra theo mã](trang-thai.csv) · [Biên bản kiểm thử](kiem-thu-tieng-viet.md)

Áp dụng cho bản ghép V1 trên `feature/integration-v1`, tiếp nối `8d5daf85c40d`. Đích dự kiến là `develop`. Mọi thay đổi ở lớp trình bày và kiểm thử. Không thay giao thức, dữ liệu lưu, phép tính điểm, ngưỡng cảnh báo, quyền truy cập, dữ kiện đã xác nhận hay số lần gọi mô hình.

### Quy ước hiển thị

1. Chọn nhãn theo **phạm vi và mã** trong [từ điển dùng chung](overlay/frontend/src/services/statusVi.ts). Sử dụng cùng chữ trên thẻ, bộ lọc và hộp xác nhận của cùng một nghiệp vụ. Các bộ lọc tiếp tục gửi mã gốc qua `value`. Giữ nguyên mã truy vết, mã bằng chứng, phiên bản, mã băm và mã HTTP.
2. Mỗi trạng thái chỉ diễn đạt điều đã biết. Nếu dữ liệu chậm cập nhật, không báo bình thường dựa trên lần đo cũ. Nếu thiếu mẫu, báo chưa đủ mẫu. Nếu chỉ xử lý một phần, phân biệt với chưa có đủ nhật ký. Đạt dưới ngưỡng cảnh báo không bảo đảm an toàn.
3. Ở trang người dùng, hiển thị lời giải thích trước. Chỉ hiện mã tình trạng đầu vào khi mở **Thông tin kỹ thuật**. Trang nhật ký quản trị có phần **Liên kết và phiên bản** để tra mã gốc. Hiển thị “—” khi không có giá trị, “Chưa xác định” hoặc thông báo tương ứng khi chưa nhận diện mã, “Đã ẩn thông tin” với dữ liệu bị che.
4. Ở trang sự cố, tiếp nhận, giảm ảnh hưởng và đóng sự cố là các mốc riêng. Mức P1 ở đây là ưu tiên cao. Ở trang đánh giá, điểm P1 là điểm ban đầu. Không đồng nhất xác nhận nhận việc với phản hồi hợp lệ của nhà cung cấp.
5. Ở kho tri thức, ưu tiên trạng thái phát hành hoặc thu hồi hơn quyết định phê duyệt trước đó. Chỉ dùng quyết định để làm rõ trạng thái của bản thảo. Xác định “Đang dùng” theo phiên bản hiện hành. Nguồn đối chiếu trong bản nghiên cứu vẫn cần thẩm định.
6. Nhật ký thay đổi phân biệt mã trạng thái và tên phiên bản theo loại thao tác. Ví dụ, với `KB_REVIEW` có thể diễn giải tiền tố `APPROVED@`. Giữ nguyên cả chuỗi nếu đó là mã phiên bản dùng cho `MODEL_PROMOTE`. Không đưa dữ liệu thô từ log vào nhãn.

### Kiểm tra khi bổ sung trạng thái

- Bổ sung vào đúng nhóm và thêm ca kiểm tra trong [bài thử nhãn](overlay/frontend/tests/status-vi.test.mjs). Đối chiếu các tập giá trị với OpenAPI. Nếu thêm nhóm, cập nhật danh sách nhóm của [công cụ lập bảng](status_report.mjs). Điền chữ cũ khi vị trí đó từng có nhãn riêng.
- Trong [bước ghép giao diện](status_vi.py), xác nhận mỗi vị trí chỉnh sửa xuất hiện đúng số lần trên bản ghim. Chỉ sửa nguồn ở `v1`. Chạy lại `v1/assemble.py` để tạo thư mục ứng dụng.
- Tạo lại bảng bằng `node --experimental-strip-types v1/status_report.mjs`. Dùng thêm `--check` để so sánh nội dung hai bảng với từ điển mà không ghi lại tệp.
- Kiểm thử màn hình hẹp với tên nhãn dài, tên truy cập của ô lọc, nội dung trước và sau thao tác, trạng thái lỗi, dữ liệu trống, thông tin đã che và mã gửi qua API. Xác minh phiên bản đã chạy trên HTTPS trùng với bản dựng.

## P0 V1 · 30 người dùng chung một tài khoản qua HTTPS

[Phân tích và kết quả](p0-shared-report.md) · [Cách tái hiện](runtime/README.md#b1-qua-https-với-một-tài-khoản) · [Đối chứng](account_study.py) · [Bộ chấm](runtime/queue_proof.py)

### Điều kiện đo

- Giữ đúng bài `capacity`. Dùng PG15, sáu API, mỗi API hai lượt xử lý và một lượt ghi biên nhận, tám kết nối DB. Bật `fsync` và `synchronous_commit`. Đo từ trước khi gửi POST đến lúc client đọc và giải mã xong JSON. Không trừ thời gian TLS, gateway hoặc hàng đợi.
- Chỉ dùng tài khoản thử `member`. Chạy 12 lượt đối chiếu rồi mỗi mức 1, 10 và 30 đồng thời có 60 lượt với khóa chống ghi trùng riêng. Giữ cả B1 và B3, đối chiếu điểm với bộ replay. Mức 30 dùng lại 40 kết nối và mở mới 20 lần tính theo lượt yêu cầu. Không mở trước kết nối mới. Không gửi lại yêu cầu đã thất bại. Giữ lại cả lượt chạy dở và lý do.
- Đo ít nhất hai đợt độc lập, cùng bản dựng. p95 B1 từng đợt tại mức 10 và 30 phải nhỏ hơn 150 ms. Một mức không đạt là chưa đạt. Điều kiện này bổ sung cho kiểm thử API, trình duyệt, trace, khôi phục và tải kéo dài PG18. Không lấy trung bình để thay điều kiện từng đợt.

### Xác định khâu chậm

1. Trên cụm thử tạm, cố định máy khách, gateway, chứng chỉ, 6 tiến trình, PostgreSQL, cấu hình hàng đợi, dữ liệu tham chiếu và tỷ lệ kết nối. Đổi số danh tính theo thứ tự 1, 30, 30, 1, 1, 30. Giữ nguyên kiểm quyền, khóa hàng và hạn mức theo người dùng. Ghi CPU nền trước đợt và CPU trong đợt. Đọc bộ đếm WAL ở cấp cụm, không gán thời gian ghi WAL của cả cụm cho từng yêu cầu.
2. Đối chiếu dấu thời gian đơn điệu của client, gateway và API qua mã băm có muối riêng từng thí nghiệm. Chỉ trừ các khoảng thời gian, không so trực tiếp mốc đồng hồ giữa hai tiến trình. Đo riêng nhận biên nhận, chờ xử lý, kiểm quyền, nhận quyền ghi, suy luận, lưu P1 và đọc lại. Phép đo câu lệnh hạn mức nằm trong bước kiểm quyền. Không cộng các thành phần lồng nhau hoặc cộng các p95.
3. Mỗi đợt phải có 192 đánh giá, đủ dấu tại gateway và API, đúng điểm số và trace phản hồi. So sánh trung vị của ba p95 cho từng cấu hình. Tách các bản ghi từ sáu yêu cầu lâu nhất. Kết quả gắn đồng hồ chỉ dùng chẩn đoán. Chỉ công bố số tổng hợp.
4. Nếu độ trễ vẫn cao khi tách danh tính, chưa đủ cơ sở thay hạn mức hoặc bỏ khóa. Nếu riêng thiết lập kết nối đã vượt 150 ms ở nhiều lượt, báo riêng phần ngoài API. Không kết luận lỗi PostgreSQL từ thời gian tường của một hàm gồm nhiều công đoạn.

5. Khi thấy khoảng từ mốc ghi P1 đến hoàn tất kéo dài, đo riêng các khoảng chuẩn bị, gửi lệnh ghi, chờ nhóm ghi và đọc kiểm, cập nhật khóa, xác nhận giao dịch và phần còn lại. Kiểm thứ tự từng mốc và tổng các khoảng khớp thời gian giao dịch trong sai số làm tròn. Không gán toàn bộ thời gian chờ đồng bộ cho `COMMIT`.

### Hợp đồng khi ghi P1

- Chỉ áp dụng tối ưu giao thức trên kết nối replay hỗ trợ pipeline. SQLAlchemy giữ giao dịch. Có thể gửi `BEGIN` cùng truy vấn đầu tiên nhưng phải nhận và kiểm kết quả quyền, generation và lease trước khi ghi. Không lưu lại quyền hoặc kết quả giữa các lần gọi.
- Chỉ hoãn lệnh đặt thời hạn vào đầu nhóm ghi khi B1 không có tham chiếu hoặc đối tượng HTML phải khóa trước. Hạn chót tổng vẫn áp dụng. Đối tượng được bảo vệ, thứ tự khóa và số lần kiểm phiên bản giữ nguyên.
- Gửi các lệnh ghi bất biến, mốc trace, đọc khóa điều khiển, khóa phiên bản và đọc lại bằng ảnh chụp giao dịch mới theo đúng thứ tự. Kiểm kết quả sau đồng bộ, trước khi đánh dấu hoàn tất. Không gửi `COMMIT` cùng nhóm. Bất kỳ lỗi nào, hết hạn hoặc lệch phiên bản đều phải hủy toàn bộ giao dịch. Nếu không đủ điều kiện, dùng đường kiểm thông thường.
- Đọc lại sau khi ghi bằng một giao dịch mới, kiểm lại người dùng, chủ sở hữu và phiên làm việc. Trường hợp dùng lại khóa chống ghi trùng không được chấm điểm lần hai. Kiểm người dùng bị vô hiệu hóa, truy cập chéo, đổi phiên bản KB hoặc mô hình, hết hạn, số hàng sai và dùng lại kết nối giữa hai người trong [bộ kiểm thử](overlay/tests/integration/test_v1_journal.py).
