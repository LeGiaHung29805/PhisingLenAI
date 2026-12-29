# V1 · Hợp đồng ghép thử

[Danh sách bản ghim](README.md) · [Kết quả P0](p0-app-report.md) · [Cách mở trên Windows](runtime/README.md) · [Kết quả lượt trước](report.md)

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
- [Quy tắc bổ sung](context_advice.txt) chỉ xét phiên đã hoàn thành, tuyến VERIFY, KB quản lý, RAG được bật và có câu trả lời cấu trúc toàn NO. Chỉ dùng một hoặc hai mục đang có hiệu lực của cùng nhóm, cùng sự việc A, chưa ánh xạ sang sự kiện rủi ro. Mã mục phải khớp `context-{topic}-{code}`. Mỗi mục có dẫn chiếu `ITEM:{release}:{item}`. Đọc lại từ bản đã ghim và giới hạn bởi hạn ngắn nhất. Rút dữ kiện thì không lấy hướng dẫn từ đầu cũ. P1 bất biến.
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
