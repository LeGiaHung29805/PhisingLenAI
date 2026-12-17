> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Bàn giao PhisingLenAI: prototype, 18 HAX, user/admin, backend và PostgreSQL

Ngày 17/12/2026 · Thiết kế kế tiếp v4.1 · Người kế nhiệm bắt đầu từ tài liệu này.

## 1. Kết luận kiểm tra và cách đọc

**Chưa có cơ sở tuyên bố prototype đạt chuẩn 18/18 HAX.** Có đủ 18 mục tự mô tả trong `hax()`, nhưng đó là đối chiếu thiết kế. G6 cần đánh giá thiên lệch; G12 chỉ lưu trong bộ nhớ tab; G13 chỉ thích nghi cách trình bày. Chưa có nghiên cứu người dùng, mô hình thật hoặc backend nghiệp vụ để xác nhận hiệu quả. HAX là hướng dẫn thiết kế, không phải chứng nhận mà nút checklist tự cấp được.

Đã sửa Workbench: thêm Tùy chọn toàn tab; cho tắt mời xác minh, diễn giải, đóng góp mẫu; ghi nhớ cách giải thích ngắn trong tab khi cho phép; góp ý theo kết quả/câu hỏi/lời khuyên/E-ID; hiển thị E-ID cho người dùng; kiểm lại mẫu đã thu hồi trước khi trình bày kết quả cũ; thống nhất tên route EXPLAIN_ONLY; đóng dialog cũ trước khi mở dialog mới.

Đọc tiếp theo thứ tự: mục 3 chức năng → mục 4 HAX → mục 5 backend → mục 6 dữ liệu → mục 7 PostgreSQL → mục 8 ưu tiên/nghiệm thu. [tasks.md](tasks.md) là danh sách giao việc. [spec.md](spec.md), [plan.md](plan.md), [contracts/api.md](contracts/api.md), [quickstart.md](../05_CACH_CHAY/quickstart.md) được tổ chức theo Spec Kit. [review-inventory.md](../06_KIEM_TRA/review-inventory.md) ghi phạm vi tệp đọc.

Phân biệt thuật ngữ xuyên suốt:

| Từ dùng | Nghĩa |
|---|---|
| Ưu tiên P1 | Hạng mục bắt buộc trước pilot; bao gồm vận hành an toàn tối thiểu |
| Ưu tiên P2 | Hoàn thiện quản trị, đánh giá, tự động hóa sau nền tảng P1 |
| Điểm P1 (`p1`) | Xác suất đã hiệu chuẩn tại snapshot, [0,1], bất biến |
| Điểm P2 (`p2_shadow`) | Chỉ số ngữ cảnh thử nghiệm sau xác nhận; không hiệu chuẩn; không đổi mức chính thức |

## 1.1 Đợt rà thứ hai: prototype khớp bàn giao tới đâu

Xem [prototype-audit.md](../06_KIEM_TRA/prototype-audit.md) để tra đủ U01–U11, A01–A12, 18 HAX, từng lỗi đã sửa và file/task cần code tiếp. Workbench đã tách nhớ trình bày khỏi đóng góp mẫu, ghim chế độ diễn giải, khóa ghi sau khi kết thúc và thêm vai/lý do duyệt tri thức mô phỏng. Các thao tác đổi vai không phải auth thật; danh sách user chưa có khóa/grant role, màn model chưa promote/rollback artifact thật.

## 2. Thực trạng và nguồn quyết định

| Khu vực | Có trong repository | Còn phải code |
|---|---|---|
| `docs/specs/v4.1/ENG02_Workbench_v4.1.html` | Sáu mẫu, đọc HTML tĩnh đơn giản, hỏi đáp, lịch sử tab, admin giả lập | Persistence, auth, mô hình, RAG và LLM thật |
| `frontend/src/app/App.tsx` | Health status, liên kết tài liệu; Vite copy HTML từ thư mục docs | Toàn bộ trang React nghiệp vụ và router |
| `src/phisinglenai/api/main.py` | Duy nhất GET `/api/v1/phishing/health` | Analyze, verify, feedback, admin, ready, lịch sử và quyền |
| `src/phisinglenai/*/` | Module khung và README trách nhiệm | Service/repository/schema/parser/extractor/inference |
| `phisingml/` | Thư mục thực cho datasets/training/experiments | Import, gán nhãn, split, train, calibration, evaluation |
| `data/`, `artifacts/` | `.gitkeep` | Chưa có tập huấn luyện hay bundle đã đo |
| `ENG02_OpenAPI_v4.1.json` | Hợp đồng thiết kế | Chưa đồng nghĩa endpoint đã tồn tại |

Nguồn nội bộ: toàn bộ PRD/PID 01–02, Protocol 03, Architecture/Explorer 04 (bao gồm từ điển 62 biến), UI 05, Data/ML 06, XAI 07, Agent 08, MLOps 09, AgentOps 10, Acceptance 11, Workbench, OpenAPI, spec 001 và các README/module nguồn. Phần bổ sung này chốt PostgreSQL, lưu trữ và phân quyền mà v4.1 trước đây để mở. Không sửa tài liệu DOCX gốc; chỗ mâu thuẫn triển khai phải theo phần quyết định bổ sung này và cập nhật hợp đồng trước khi code.

Nguồn ngoài đã đối chiếu ngày 17/12/2026: [18 hướng dẫn HAX của Microsoft](https://www.microsoft.com/en-us/research/articles/guidelines-for-human-ai-interaction-eighteen-best-practices-for-human-centered-ai-design/), [PostgreSQL constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), [khóa giao dịch](https://www.postgresql.org/docs/18/explicit-locking.html), [dataset card PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish). Các nguồn khác trong `docs/DATASETS.md` là danh sách ứng viên đã có, chưa được tải và kiểm chứng lại trong đợt này.

## 3. Từng chức năng phải làm gì

### 3.1 Vai trò và quyền

Người dùng đăng nhập qua nhà cung cấp OIDC; backend xác minh chữ ký, issuer, audience, expiry và ánh xạ `sub` thành principal nội bộ. Dùng bearer access token theo hợp đồng hiện có; frontend giữ token trong bộ nhớ, không lưu token trong localStorage. Prototype đổi vai chỉ để trình diễn. Không đưa `owner_id` từ body vào quyền truy cập.

| Vai trò | Được làm | Điều kiện |
|---|---|---|
| USER | Gửi/đọc/xóa lượt của mình, trả lời, phản hồi, tùy chọn | Mọi truy vấn ràng buộc owner từ token |
| SUPPORT | Đọc trace đã che khi xử lý sự cố | Không đọc HTML/chat thô; ghi audit truy cập |
| KB_EDITOR | Đăng ký nguồn, soạn nháp, gửi duyệt | Không tự duyệt nội dung mình soạn |
| KB_REVIEWER | Xem diff/hash/nguồn, duyệt hoặc từ chối có lý do | Khác tác giả; không tự phát hành |
| RELEASER | Xuất bản, promote bundle, rollback, thu hồi khẩn | Có lý do, current_version và audit |
| ML_ENGINEER | Dataset, annotation, run, metric, đề xuất bundle | Không tự chuyển lưu lượng production |
| AUDITOR | Audit, phiên bản, báo cáo đã che | Chỉ đọc |

Một tài khoản có thể có nhiều vai trò, nhưng cùng một người không được author và reviewer trên cùng bản. Không có chức năng user đăng ký thành admin, sửa trực tiếp P1 hay đổi nhãn huấn luyện từ phản hồi.

### 3.2 Chức năng user

| ID / ưu tiên | Màn hình và thao tác | Backend/dữ liệu | Kết quả và lỗi cần hiển thị |
|---|---|---|---|
| U01 / P1 | Nhập URL HTTP(S); tùy chọn HTML hoặc snapshot_ref, chỉ một nguồn bổ sung | Validate URL/IDN; từ chối userinfo; kiểm quyền snapshot_ref; che query secret; tạo snapshot bất biến | Lỗi tại trường, không gọi lại âm thầm; URL_ONLY nếu chủ động chỉ URL |
| U02 / P1 | Bấm Kiểm tra; khóa nút trong lúc chờ, cho thử lại khi lỗi | Idempotency theo người + operation + key + hash; Gate 1 B3 khi đủ HTML, fallback B1 trong deadline | Có P1 thì hiển thị mức, phạm vi và hành động ngay; hết bundle trả 503/trace, không hiện điểm thấp |
| U03 / P1 | Xem căn cứ, mở từng E-ID | Chỉ đọc excerpt đã che, locator, snapshot, nguồn; link đáng ngờ chỉ là text | Phân biệt quan sát / dự đoán / tự khai / hướng dẫn; thiếu HTML nói rõ chưa đọc trang |
| U04 / P1 | Chọn trả lời hoặc bỏ qua | Gate 2 quyết định route và hạn mức; không bắt user chat mới được cảnh báo | Giải thích vì sao hỏi, tối đa bao nhiêu câu; bỏ qua luôn có hướng dẫn |
| U05 / P1 | Có/Không/Không rõ; nhập tự do rồi xác nhận; sửa trước kết thúc | Map tất định, lọc bí mật trước log, chỉ ghi mã sau xác nhận; CAS revision | UNKNOWN không ép thành NO; 409 đọc lại phiên; sửa không tăng lượt hỏi và không đổi P1 |
| U06 / P1 | Xác nhận và xem lời khuyên | Dùng mẫu đã duyệt còn hiệu lực trước; EXPLAIN có điều kiện, tối đa một lượt | Hiện việc làm tiếp, nguồn và giới hạn; timeout về mẫu, không tự gọi lần hai |
| U07 / P1 | Lịch sử: tiếp tục, xem lại, xóa một hoặc tất cả | List theo owner + cursor; resume đúng revision; xóa nội dung và giữ tombstone hạn mức tối thiểu | Hỏi xác nhận xóa, nói rõ ảnh hưởng tới feedback/mẫu; 404 với tài nguyên người khác, 410 replay lượt đã xóa |
| U08 / P1 | Tùy chọn toàn cục | Lưu preference có revision; remember_presentation độc lập contribute_context, mặc định tắt; tắt invite chỉ tác động lượt mới; tắt explain chặn ngay trước khi gửi | Không ép tham gia; không đổi P1/phiên bản cũ; cho biết đã gửi provider thì không thu hồi được |
| U09 / P1 | Góp ý có loại và đối tượng E-ID/câu hỏi/lời khuyên | Check target thuộc assessment; dedupe; hàng chờ thẩm định | Xác nhận đã nhận; phản hồi không tự thành nhãn; không cần nhập chat chứa dữ liệu riêng |
| U10 / P2 | Thông báo phiên bản thay đổi; xem bản mình đang dùng | So release hiện tại với bản ghim; kiểm revocation mỗi lần đọc | Phiên cũ giữ bản ghim trừ nguồn bị thu hồi/hết hạn; khi đó thay bằng hướng dẫn chung và thông báo |
| U11 / P2 | Ghi nhớ giải thích ngắn theo lựa chọn | Chỉ học preference đã được cho phép; bật concise sau UNCLEAR | Có thể tắt/xóa; không học danh tính hay nối lời khai giữa các website |

Luồng năm bước: Nhập → Dấu hiệu/P1 → Đề nghị xác minh → Hỏi đáp → Lời khuyên. Không có P1 hợp lệ thì FAIL_CLOSED, không mở luồng tính P2. Chế độ đọc quy tắc cục bộ của prototype phải gắn CONTEXT_ONLY, không đại diện kết quả API thật. Quay lại lịch sử không tạo lượt suy luận mới.

### 3.3 Chức năng admin

| ID / ưu tiên | Khu vực | Việc người vận hành làm | Backend và đầu ra |
|---|---|---|---|
| A01 / P1 | Tổng quan | Lọc thời gian; xem số thành công/lỗi/hạ cấp và dữ liệu cập nhật cuối | Aggregate theo trace/assessment riêng; N/A khi không có mẫu; tách demo/production |
| A02 / P1 | Người dùng | Tìm mã tài khoản khi hỗ trợ, xem trạng thái; vô hiệu quyền truy cập khi được phân quyền | Không hồ sơ hóa hành vi giữa website; không hiện HTML/lời khai trên danh sách; audit mọi thay đổi role/state |
| A03 / P1 | Giám sát hệ thống | Tìm trace, xem Gate1/2, phiên bản, lỗi trước P1, latency | Trace lỗi vẫn tồn tại khi không có assessment; dữ liệu nhạy cảm đã che; không sửa kết quả từ dashboard |
| A04 / P1 | Nguồn cảnh báo | Xem URI, quyền dùng, ngày rà, hash và hết hạn; thêm nguồn được phép | Quy trình kiểm quyền → nhận bản sao → khử bí mật → hash → đề xuất; không crawl URL tùy ý từ admin |
| A05 / P1 | Quản lý tri thức | Soạn nháp → gửi duyệt → duyệt/từ chối có lý do → phát hành → thu hồi/rollback | Khác tác giả/người duyệt, duyệt đúng hash; phát hành KB + Question Bank nguyên tử; invalidate cache khi thu hồi |
| A06 / P1 | Phản hồi | Lọc loại/target; tiếp nhận, kiểm chứng, đóng hoặc chuyển nháp | Ghi reviewer và lý do trong audit; không gán nhãn hay publish tự động |
| A07 / P1 | Quản lý mô hình tối thiểu | Xem bundle, feature schema, calibration; promote hoặc rollback bản đã nghiệm thu | Kiểm tương thích, checksum, metrics và quyền; đổi deployment CAS; pin bundle vào từng assessment |
| A08 / P1 | AgentOps/LLMOps tối thiểu | Xem lượt giữ chỗ, lượt gửi, timeout, lỗi nguồn và sai chủ phiên | Tách reserved/sent, token chưa biết là null; báo động mọi lần >1, sửa P1, dẫn nguồn cấm |
| A09 / P2 | Mẫu ngữ cảnh | Xem tổ hợp mã đã tổng hợp; duyệt, publish, revoke | Không URL/HTML/owner/session trong card; support >=5 là mặc định kỹ thuật, chưa chứng minh ẩn danh; hiếm thì chặn |
| A10 / P2 | Thu thập định kỳ | Bật/tắt lịch cho allowlist nguồn, xem job, trùng và lỗi | Scheduler riêng, dedupe hash, retry có giới hạn; không tự publish; prototype 30 giây chỉ minh họa |
| A11 / P2 | MLOps mở rộng | So E01–03, slices VI/EN/missing HTML; DL shadow sau gate | Lưu manifest/run/model card; B4/B5 không tự thay B3 vì nhấn nút thử |
| A12 / P2 | Đánh giá và báo cáo | Đối chiếu V0–V3, HAX, trích dẫn, bias, vận hành | Tử/mẫu số, cohort, CI95, ngày cập nhật; export đã che, có audit |

## 4. Ma trận 18 HAX và tiêu chí nghiệm thu

Tên hướng dẫn được diễn giải tiếng Việt từ Microsoft. “Có” trong bảng chỉ nói thiết kế/hành vi mô phỏng có thể đối chiếu, không phải kết quả đánh giá với người tham gia.

| G | Mục tiêu | Trước sửa → sau sửa | Ca nghiệm thu backend/UI thật |
|---|---|---|---|
| 1 | Hiểu khả năng | Có cảnh báo ngoại tuyến → giữ, bổ sung điều khiển dễ tìm | Trước nhập biết chỉ đọc URL/HTML; không nói đã mở trang thật |
| 2 | Hiểu độ tin cậy | Có giới hạn → giữ | Ca URL_ONLY/null/503 phân biệt với rủi ro thấp; không lấy số demo làm accuracy |
| 3 | Xuất hiện đúng lúc | Có mời sau P1 → chuẩn hóa route nghiêm trọng | Kiểm .3499/.35/.6499/.65/.8499/.85, dùng điểm chưa làm tròn |
| 4 | Nội dung đúng tình huống | Có whyQ + tình huống → giữ | Giao hàng khác việc làm; chỉ hỏi sự kiện còn thiếu |
| 5 | Tôn trọng chuẩn mực | Có cách nói không đổ lỗi → cần user study | Người tham gia hiểu, không bị quy kết; rà ngôn ngữ VI/EN |
| 6 | Hạn chế thiên lệch | Chưa có bằng chứng → vẫn chưa nghiệm thu | Cặp chỉ đổi danh tính người gửi giữ kết quả; báo FPR theo slices đủ mẫu |
| 7 | Chủ động gọi hỗ trợ | Có Bổ sung tình huống → giữ | Ca thấp có thể yêu cầu làm rõ tối đa 1 câu, không bị bắt tham gia |
| 8 | Dễ từ chối/dừng | Có skip → thêm tùy chọn mời/diễn giải | Dừng từng bước vẫn có lời khuyên; 0 LLM khi bỏ qua |
| 9 | Dễ sửa | Có xác nhận free text/sửa → thêm target góp ý | Sửa YES→NO loại lời khuyên cũ, tính lại P2 từ P1; không hỏi lại vô cớ |
| 10 | Thu hẹp khi thiếu chắc chắn | Có CONTEXT_ONLY/thiếu đầu vào → giữ | Mất B3 thử B1; mất cả hai 503; không đoán nội dung QR/ảnh |
| 11 | Hiểu vì sao | Có excerpt/whyQ → thêm E-ID user | Mỗi nhận định quan sát dẫn đúng snapshot; SHAP ở đúng thang đo |
| 12 | Nhớ tương tác gần đây | Chỉ tab → vẫn tab ở prototype; thiết kế PostgreSQL | API thật tải lại vẫn tiếp tục đúng câu, kiểm owner; xóa/expiry không hồi sinh |
| 13 | Thích nghi từ hành vi | Chỉ trong lượt → nhớ concise khi cho phép | UNCLEAR + remember on → lượt sau ngắn; remember off → không tự đổi preference; contribute là quyền riêng |
| 14 | Thay đổi thận trọng | Pin KB → kiểm revoked khi đọc cũ | Publish không đổi phiên cũ; revoke ẩn nguồn ngay; không sửa P1 |
| 15 | Góp ý cụ thể | Chỉ loại vấn đề → thêm target | Góp ý E02 được lưu E02 của đúng assessment, admin thấy đối tượng |
| 16 | Biết hậu quả thao tác | Có thông báo xóa/trả lời → nói rõ ghi nhớ | Trước xác nhận biết lưu gì, xóa gì, phản hồi xử lý ra sao |
| 17 | Điều khiển toàn cục | Chỉ xóa lịch sử → thêm Tùy chọn | Tắt invite/explain/contribute tác động đúng phạm vi; không mất kết quả cũ |
| 18 | Được báo thay đổi | Có notify KB → giữ, thiết kế version notice | User nhận thông báo bản mới; revoked có giải thích fallback khi mở lại |

Cần kiểm thêm: bàn phím, focus khi chuyển màn/dialog, screen reader, tương phản, mobile 360px, reduced motion; cho người tham gia đọc cảnh báo và chọn hành động độc lập. G5/G6/G12/G13/G14/G18 cần dữ liệu từ hệ thống thật hoặc nghiên cứu mới kết luận mức đáp ứng.

## 5. Thiết kế backend để code theo

### 5.1 Stack và nơi đặt code

Giữ Python 3.12–3.13, FastAPI, React/TypeScript/Vite hiện có. Chọn PostgreSQL 18 cho thiết kế triển khai; dùng SQLAlchemy 2 + psycopg 3, Alembic cho migration (cần thêm dependency/lock khi triển khai, chưa được cài vào app). Dùng PostgreSQL cho giao dịch và registry; HTML/ảnh/model lớn lưu object storage riêng theo hash, không đưa hàng trăm GB vào JSONB. Không bắt buộc Redis/vector database cho P1; truy xuất có cấu trúc đáp ứng bộ mã CTX.

| File/module dự kiến | Trách nhiệm cụ thể |
|---|---|
| `api/settings.py`, `api/dependencies.py` | Env, DB session, principal/permissions, request ID, giới hạn request |
| `api/routes/{assessments,verification,feedback,preferences,admin}.py` | Pydantic DTO, HTTP status, gọi service; không tính điểm trong route |
| `persistence/{models,repositories,session}.py`, `migrations/versions/` | Mapping SQL, transaction, owner filters, migrations |
| `snapshots/{normalizer,parser}.py` | URL/PSL version, DOM không thực thi, coverage, hash/locator |
| `features/schema.py`, `features/extractor.py` | Từ điển 28 URL +24 HTML +10 tương tác trong Explorer; schema/version cố định; nullable/mask thiếu |
| `inference/registry.py`, `assessment/service.py` | Nạp bundle bất biến, deadline, raw→calibrated, rule hits, nhãn H độc lập |
| `orchestrator/service.py` | Gate1/2, idempotency, pin versions, commit một assessment |
| `evidence/service.py` | Mapping feature↔E-ID, SHAP base/output/top5/remainder, kiểm nguồn |
| `verification/{policy,service}.py` | Route/limit, select question, revision, latest facts, P2 không đếm trùng |
| `agents/advice.py`, `knowledge/service.py` | Template-first, điều kiện EXPLAIN, nguồn còn hiệu lực, một reservation |
| `observability/service.py`, `feedback/service.py` | Events đã che, audit, aggregates, phản hồi chờ duyệt |
| `phisingml/datasets/`, `phisingml/training/`, `phisingml/experiments/` | Import/split/train/evaluate offline, không import dữ kiện online vào train |

### 5.2 Trình tự analyze và idempotency

1. Xác thực → validate request → kiểm owner/quota → tính payload hash trên URL chuẩn hóa + hash HTML hoặc snapshot_ref + flags. Lọc secret trước log. Toàn request cap đề xuất 4 MiB; HTML đã nhận >2 MiB bỏ HTML và ghi HTML_TOO_LARGE; vượt cap trả 413 trước parse.
2. Transaction ngắn claim `(owner,operation,key)` bằng INSERT ON CONFLICT. Cùng hash COMPLETE trả lại resource sau kiểm quyền; khác hash 409; PENDING trả 409 REQUEST_IN_PROGRESS + Retry-After. Key là trường `idempotency_key` theo OpenAPI hiện có, không tự đổi sang header.
3. Parse snapshot bất biến, ghi coverage/missing/reason. Không chạy script hoặc truy cập tài nguyên HTML. Dùng sandbox/parser không network. Snapshot_ref khác chủ trả 404.
4. Pin bundle và KB/question/policy đang hợp lệ; B0 và inference đọc cùng snapshot. HTML đủ thì B3; B3 lỗi/không khả dụng thử B1 trong deadline; không có mô hình hợp lệ thì trace 503, không tạo assessment. Không xuất xác suất từ B0.
5. Commit snapshot + assessment + evidence + labels + trace + idempotency COMPLETE trong một transaction; unique key bảo đảm worker thứ hai không ghi thêm. Score p1 NOT NULL và trigger chặn UPDATE. Snapshot mới hoặc model đổi muốn chấm lại phải assessment mới.
6. Nếu worker chết sau claim: lease PENDING mặc định 30 giây; worker phục hồi kiểm resource đã commit trước khi xử lý lại. Không lấy lease này để tự gửi lại LLM. Khóa/lưu resource do DB quyết định, không dùng dictionary trong process.

### 5.3 Gate 2 và P2

| Điểm P1 gốc | Route | Số câu tối đa |
|---|---|---:|
| <0,35 | SKIP mặc định | 0 tự động; tối đa 1 khi user yêu cầu hoặc thiếu dữ liệu kèm dấu nhạy cảm |
| [0,35;0,65) | VERIFY | 3 |
| [0,65;0,85) | VERIFY | 2 |
| >=0,85 | EXPLAIN_ONLY / EARLY_STOP | 0, hướng dẫn theo mẫu ngay |
| Không có P1 | FAIL_CLOSED | 0 |

`verify/start`: check owner → lock assessment → check existing session → tạo một phiên duy nhất, pin release; hết hạn mặc định 24 giờ. `verify/answer`: idempotency → SELECT session FOR UPDATE → kiểm revision/state/expiry/question được chọn → ghi answer_revision → tăng revision. Lượt hỏi tính câu mới đã hiển thị, sửa không tăng lượt; tự do mơ hồ chỉ trả candidate chờ xác nhận, không ghi answer. Dừng khi đủ căn cứ, đạt limit, skip, timeout hoặc error; backend quyết định “đủ” theo yêu cầu template, không dùng “có ít nhất một YES” làm điều kiện production chung.

`P2 = min(1, P1 + sum(weight của sự kiện YES mới, đã xác nhận, không trùng))`. CTX_R01 .12; R02 .10; R03 .18; R04 .00; R05 .00; R06 .15; R07 .10. UNKNOWN/NO không cộng. R01 phải là thúc ép riêng trong tin nhắn, không kể lại E-ID thời hạn trên trang. Mỗi code/sự kiện chỉ lấy revision mới nhất; sửa làm invalid advice cũ. Chưa xác nhận câu nào thì P2 null; tất cả NO sau xác nhận thì P2=P1. P2 chỉ admin/nghiên cứu xem, mức user luôn theo P1.

### 5.4 Một lượt LLM và thu hồi

Điều kiện đồng thời: route VERIFY đã hoàn tất, đủ facts, include_explanation và preference cho phép, không skip/error/expired, thiếu template hợp lệ. SKIP/EXPLAIN_ONLY, vòng hỏi, tắt diễn giải và MATCH đều 0 LLM. `INSERT app.llm_reservation ... ON CONFLICT DO NOTHING RETURNING assessment_id` cấp quyền duy nhất. Chỉ worker được hàng RETURNING mới có quyền tiếp tục; claim SENT bằng UPDATE WHERE status='RESERVED' AND sent_count=0 RETURNING. Commit SENT **trước** network; tắt retry SDK/HTTP. Chết sau commit SENT có thể mất cơ hội gọi nhưng không được gửi lại: ưu tiên at-most-once. Timeout chiếm lượt; token/cost chưa biết giữ null.

Provider chỉ nhận E-ID/excerpt đã che, facts xác nhận và nguồn được phép; HTML là dữ liệu không tin cậy, không làm chỉ dẫn. Kiểm output không đổi P1, không bịa nguồn, không lộ bí mật; lỗi dùng mẫu, không gọi để sửa. Khi đọc advice cũ, kiểm release/item/card chưa revoked và chưa expired, revision facts khớp; không hợp lệ thì mẫu chung. Thu hồi transaction cập nhật state + audit + tăng cache epoch, áp dụng cả cache và chỉ mục, không chờ TTL. Prototype hiện kiểm trạng thái card; chưa có hết hạn nguồn thật.

### 5.5 Xóa, bảo mật và vòng đời

Mặc định thiết kế để người kế nhiệm cấu hình: session TTL 24h; nội dung lịch sử 30 ngày; bản sao HTML riêng tư tối đa 7 ngày; trace đã che 30 ngày; audit/tombstone tối thiểu 90 ngày; key idempotency thông thường 24h. Đây là quyết định kỹ thuật đề xuất, không phải thời hạn pháp lý đã phê duyệt. Worker TTL chạy mỗi giờ, có số liệu và audit. Backup chứa dữ liệu hết hạn phải được xoay trong 30 ngày; restore phải chạy lại deletion ledger trước phục vụ.

Xóa lượt: lock theo owner → đánh dấu idempotency DELETED → xóa answers/session/advice/evidence/labels/assessment/snapshot object; giữ reservation và trace/audit tối thiểu đã bỏ nội dung theo hạn. Feedback còn mã loại/target tổng quát, assessment_id thành null; xóa owner link nếu không còn mục đích hỗ trợ. Card tổng hợp không giữ liên kết ngược; UI phải giải thích mẫu đã công bố không tự bị xóa, có thể yêu cầu rà soát. UUID mới không được dùng để khôi phục assessment cũ. Không cascade xóa reservation làm cấp lại ngân sách.

HTTP owner mismatch 404, thiếu role 403, không token 401, revision/hash cũ 409, đã xóa 410 nếu chính chủ replay, quá lớn 413, validate 422, quota 429, không thể suy luận 503. Runtime DB role không superuser/không owner; migrations dùng role riêng. Repository buộc owner; kiểm thử chéo người bắt buộc. Không bật endpoint nghiệp vụ trước khi có auth. CORS allowlist, CSP, giới hạn rate/size; log không URL token/chat/HTML/chain of thought. Collector live/OCR/PDF nằm ngoài MVP và cần worker cách ly riêng.

## 6. Dataset chuẩn cho dự án

### 6.1 Phải tách ba loại dữ liệu

1. **App dataset:** tài khoản, snapshot, assessment, evidence, session, facts, advice, feedback, tri thức, model, trace/audit. Dùng schema `app`; không export trực tiếp sang train.
2. **Research dataset:** nguồn, mẫu đã cấp quyền, annotation, connected groups/split, training run. Dùng schema `research`; không FK tới session riêng tư.
3. **Acceptance dataset tổng hợp:** 6 snapshot và 26 kịch bản trong `database/002_seed.sql`. Miền `.example`, dữ liệu do dự án soạn. Điểm là fixture, không phải suy luận thật; annotation FIXTURE_AUTHOR không phải hai chuyên gia độc lập. Không train hoặc báo Macro-F1 trên 6 mẫu này.

### 6.2 Dataset mẫu bàn giao ngay

| Sample | Đầu vào | Nhãn nhị phân do tác giả kịch bản đặt | P1 fixture | Mục đích |
|---|---|---|---:|---|
| parcel | Phí giao lại + thời hạn | PHISHING tổng hợp | .58 | VERIFY, E-ID, ngữ cảnh mới và trùng |
| otp | Yêu cầu OTP/password, form khác miền | PHISHING tổng hợp | .94 | Dừng sớm, 0 câu, 0 LLM |
| job | Nạp tiền nhiệm vụ, cài app | PHISHING tổng hợp | .76 | Hai câu, T04/T05 |
| guide | Không cung cấp OTP | BENIGN tổng hợp | .12 | Phủ định, hard negative, góp ý |
| short | URL không có HTML | UNKNOWN | .41 | URL_ONLY, B1, không đoán trang đích |
| qr | Quà + quét mã liên kết thiết bị | PHISHING tổng hợp | .68 | T06/T07 dựa trên chữ, không giả đã giải QR |

Seed gồm 42 ô T01–T07 (UNKNOWN mặc định nếu chưa có căn cứ), 26 scenario: 6 luồng gốc, 6 biên Gate2, hai sự kiện mới, trùng, sửa, không model, HTML lớn, resume, timeout, revoked, khác chủ, global off, bias pair, target feedback, xóa giữ budget, KB đổi phiên. Kịch bản chỉ lưu kỳ vọng; test harness/backend thật phải thực thi rồi so, không coi INSERT SQL là đã kiểm thử cả hệ thống.

### 6.3 Nguồn huấn luyện và tiêu chuẩn tiếp nhận

Nguồn chính theo tài liệu 06: PhreshPhish URL+HTML, khóa revision cụ thể và checksum khi tải; card hiện hiển thị CC BY 4.0. Dùng `label` để map benign/phishing; **`target` là trường đích/thương hiệu, không thay cho nhãn nhị phân**. Lưu source_record_id/sha256/date/lang/lang_score; không lấy source/target/label vào feature. Quyền dùng lại nội dung trang và dữ liệu cá nhân phải được rà riêng. Không tự tải khoảng hàng trăm GB trong đợt bàn giao.

PhishVN cho slice Việt Nam sau kiểm ontology: nhãn dương có thể gồm scam ngoài phishing, phải map lại có hồ sơ; PhishVN content hỗ trợ text/HTML nếu đúng thời điểm. VNPhish tin nhắn không gộp vào benchmark website. PhiUSIIL/PhiLegit có thể trùng; chỉ nguồn phụ sau dedupe. Phishpedia/ảnh/PDF dành giai đoạn sau ML, không giả mọi sample đều có ảnh. Xem danh sách ứng viên và số tác giả công bố trong `docs/DATASETS.md`; khi import phải đếm lại, không chép số đó thành thống kê đã có.

Pipeline offline phải thực hiện:

1. Import streaming vào quarantine; manifest ghi URI/revision/license/status/checksum/received_at/delete_after. Thiếu quyền dùng hoặc nhãn map chưa rõ thì PENDING, không train.
2. Chuẩn hóa URL và eTLD+1 theo PSL version; snapshot có thời điểm, hash và coverage. HTML lỗi/quá lớn ghi missing; không biến HTML rỗng thành vector đầy đủ toàn 0.
3. Dedupe exact content hash và near-duplicate cluster toàn nguồn. Union-find theo **cùng miền HOẶC cùng content cluster**, lấy connected component làm group. Không ghép đơn giản hai chuỗi rồi split vì có thể rò rỉ bắc cầu.
4. Khóa AUTHOR_TEST riêng. Nội bộ chia nhóm mục tiêu train/calibration/validation/test = 70/10/10/10, seed 42; tỷ lệ có thể lệch theo nhóm lớn, báo thực tế. Fit mọi preprocessing chỉ train; calibration riêng; threshold chọn validation; test mở một lần cuối.
5. Hai người gán độc lập 100 mẫu đầu T01–T07; xem nguyên snapshot, ẩn model output; lưu reviewer/round/locator/excerpt và giá trị YES/NO/UNKNOWN. Người thứ ba phân xử. Đồng thuận <85% thì sửa handbook/gán lại; báo kappa/UNKNOWN/support, không che mất nhãn hiếm.
6. Train E01 logistic URL, E02 XGBoost B1, E03 B3 (+B2 đối chứng), TreeSHAP cùng mốc. Giữ vector 28/24/10 theo Explorer, version từng định nghĩa và missing policy. E04a/b/E05 chỉ sau gate ML; không lấy P2, câu trả lời, feedback, tên nguồn, thời điểm thu nhãn hoặc nhận xét reviewer vào feature.
7. Trước fit: assert group/hash không giao tập, source được phép, binary label không UNKNOWN, không synthetic; chọn nhãn đa nhãn chỉ từ adjudicated snapshot. UNKNOWN mask theo từng ô; không đổi thành NO. Validation/test không oversample.
8. Lưu run/code_ref/env/seed/extractor/feature_schema/split_hash/config/calibration/threshold/metrics/artifact hash. Export manifest.json + samples.parquet + labels.parquet + splits.csv + run.json từ registry PostgreSQL, không lưu HTML lớn trong bảng production.

Mục tiêu nghiệm thu kế thừa, **chưa phải số đo**: B1 Macro-F1 ≥.84; B3 ≥.90, ROC-AUC ≥.95; ECE ≤.05; Brier ≤.08; báo PR-AUC, recall/FPR mục tiêu 1%, FPR thực, CI95 theo group, coverage và p95 B1 150ms/B3 500ms tính từ đủ input tới P1. Mỗi nhãn H trên test cần tối thiểu 50 YES +100 NO được thẩm định để xét pilot; thiếu thì ABSTAIN/chưa đủ đánh giá. So sánh VI/EN, hard-negative, thời gian mới, miền mới, missing HTML; không gọi sai số 503 là TN.

## 7. PostgreSQL, dữ liệu và giao dịch

SQL đi kèm trong cùng thư mục: [001_schema.sql](../04_POSTGRESQL/001_schema.sql), [002_seed.sql](../04_POSTGRESQL/002_seed.sql), [003_assertions.sql](../04_POSTGRESQL/003_assertions.sql), [fixture-manifest.json](../04_POSTGRESQL/fixture-manifest.json). Phần cuối tài liệu nhúng nguyên schema để đọc tại một nơi. Chạy migration/seed trên database mới, không chạy vào production. SQL là baseline thực thi được để làm migration, chưa phải persistence đã tích hợp vào API.

```mermaid
erDiagram
  PRINCIPAL ||--o{ SNAPSHOT : owns
  SNAPSHOT ||--o{ ASSESSMENT : scored
  ASSESSMENT ||--o{ EVIDENCE : cites
  ASSESSMENT ||--o| VERIFICATION_SESSION : verifies
  VERIFICATION_SESSION ||--o{ ANSWER_REVISION : confirms
  KNOWLEDGE_RELEASE ||--o{ QUESTION : pins
  KNOWLEDGE_RELEASE ||--o{ KNOWLEDGE_ITEM : publishes
  DATASET_SOURCE ||--o{ SAMPLE : licenses
  SAMPLE ||--o{ ANNOTATION : labels
  SPLIT_GROUP ||--o{ SPLIT_MEMBER : assigns
  SAMPLE ||--o{ SPLIT_MEMBER : belongs
```

LLM_RESERVATION chủ ý không FK cascade tới assessment; đây là tombstone hạn mức. UUID do ứng dụng tạo; UTC/timestamptz; API hiện điểm [0,1], prototype dùng thang 100 chỉ minh họa. Composite FK khóa evidence đúng snapshot và session đúng owner/release. Dữ liệu JSONB chỉ cho payload có schema: coverage, citations, metrics, trace đã che; không dùng để bỏ qua validation. Mỗi JSONB phải validate Pydantic trước commit.

### 7.1 Từ điển bảng và bất biến

| Bảng | Nội dung/khóa | Bất biến cần service bổ sung ngoài SQL |
|---|---|---|
| principal, role_grant, preference | UUID, OIDC subject; role PK kép; preference revision | Check token/state, CAS preference, không cho USER tự grant role |
| source, collection_job, deletion_job | Nguồn/giấy phép/hash/revision; lịch/job state; owner/cutoff/count | Allowlist nguồn approved; lease/CAS/stop; xóa theo cutoff không ảnh hưởng lượt mới |
| snapshot | owner, hash, object_uri, coverage, parser, captured/expiry | Redact URL/excerpt; object ownership; không sửa nội dung; giới hạn 2MiB |
| model_bundle, deployment | extractor/schema/calibration/artifact; con trỏ revision | Bundle approved, đúng mode, checksum; transaction CAS promote |
| knowledge_release/item/question | hash, reviewer, source, validity, CTX, weight | Chỉ PUBLISHED/valid; author≠reviewer; verify content hash; câu hỏi đúng mục đích |
| assessment | UUID, owner/snapshot, p1, versions/route/limit | Route từ điểm chưa làm tròn, pin bundle mode; UPDATE bị DB chặn |
| evidence, predicted_label | E-ID theo assessment, locator; T01–07 | Locator đúng parser/snapshot, evidence không tự khai; score H độc lập P1 |
| verification_session, answer_revision | Một session/assessment, revision, answer/origin | Lock/CAS, latest fact, new-event/dedupe, revision đơn điệu, hỏi đúng limit |
| llm_reservation | PK assessment_id; sent_count 0–1 | Chỉ một worker gửi, không retry, trạng thái đơn điệu, không xóa khi xóa lịch sử |
| advice | Một cache kết quả/assessment + context_revision | Cache key gồm release/policy/facts; revalidate citations mỗi lần đọc |
| feedback | loại, target, owner, trạng thái | Target thuộc lượt, reviewer có quyền; không tự thành ground truth |
| idempotency | PK owner+operation+key, payload_hash/status | Không replay khác chủ; lease/resource atomically; tombstone sau xóa |
| context_card | mã YES tổng hợp, signature, guide/reviewer/expiry | Sorted unique codes; signature do server tính; support đếm người/ca đủ điều kiện, chống tăng bằng retry; ngưỡng >=5 chưa bảo đảm riêng tư |
| trace_event, audit_event | reason codes/UTC/duration; audit chặn sửa/xóa | Allowlist JSON keys, purge qua job/role riêng theo policy, audit access |
| dataset_source, sample | quyền/revision/hash/source_record; snapshot offline | Quarantine chưa approved; không liên kết private session; content hash đúng bytes |
| annotation | sample+taxonomy+label+reviewer+round | Hai reviewer độc lập + adjudication, evidence đúng mẫu; không đè lịch sử |
| split_version/group/member | component→split, sample chỉ 1 nhóm/version | SQL chưa tự tính connected components/frozen: importer phải khóa và validate trước freeze |
| training_run, scenario | reproducible config/metrics; kỳ vọng fixture | Run COMPLETE cần artifact thật, không được train synthetic; scenario là kế hoạch test |

### 7.2 Truy vấn/giao dịch mẫu

```sql
-- Chỉ truy vấn sau khi kiểm token. :parameters là bind params của driver.
SELECT * FROM app.assessment WHERE id=:id AND owner_id=:principal;
-- Hai tab trả lời đồng thời: trong cùng transaction với INSERT answer_revision.
SELECT * FROM app.verification_session
WHERE id=:id AND owner_id=:principal FOR UPDATE;
UPDATE app.verification_session SET revision=revision+1
WHERE id=:id AND owner_id=:principal AND revision=:expected RETURNING revision;
-- Giữ chỗ LLM (kiểm đủ điều kiện trước; chỉ RETURNING winner được tiếp tục).
INSERT INTO app.llm_reservation
(assessment_id,owner_hash,status,prompt_version,model_version)
VALUES (:id,:hash,'RESERVED',:prompt,:model)
ON CONFLICT DO NOTHING RETURNING assessment_id;
-- Claim gửi, COMMIT trước network, không retry kể cả worker chết.
UPDATE app.llm_reservation SET status='SENT',sent_count=1,sent_at=now()
WHERE assessment_id=:id AND status='RESERVED' AND sent_count=0
RETURNING assessment_id;
```

Trước publish: lock deployment KNOWLEDGE → kiểm current revision/hash, reviewer khác author, mọi source còn hạn → chuyển release PUBLISHED và đổi con trỏ KB+Question Bank cùng transaction → append audit. Rollback cũng tạo audit, không sửa phiên cũ. `CHECK` không thay được kiểm tra liên bảng/vòng đời; baseline chỉ khóa các bất biến mô tả trong SQL. Phải kiểm integration nhiều connection trước production.

## 8. Thứ tự ưu tiên và điều kiện bàn giao

**Ưu tiên P1 — bản pilot đầy đủ:** schema/migration + identity/ownership → import/split dữ liệu + B1/B3 baseline → snapshot/features/evidence/P1 → Gate2/facts/P2/template → lịch sử/xóa/preferences/feedback → quyền admin/KB release/model rollback/trace + EXPLAIN budget. Các công việc ML và UI có thể triển khai độc lập sau khi khóa contract; không mở endpoint cho người dùng thật trước khi xong auth/invariants. Admin an toàn tối thiểu được nâng từ ưu tiên 3 trong spec 001 lên P1 vì pilot cần phát hành/thu hồi/rollback.

**Ưu tiên P2 — hoàn thiện:** card tổng hợp >=5 và retrieval eval → thu thập nguồn theo lịch → dashboard/report/delayed label → thông báo thay đổi/preference thích nghi → V0–V3/HAX user study/bias → DL shadow nếu đủ gate. P2 không có nghĩa đưa điểm shadow lên thành mức chính thức. OCR/Vision/PDF là giai đoạn mở rộng có điều kiện, không phải điều kiện hoàn thành P2.

Definition of Done mỗi lát tính năng: code tại file nhiệm vụ; request/response khớp contract; quyền/đồng thời/lỗi/nguồn được xác minh bằng test thích hợp; UI có empty/loading/error/disabled; migrations chạy database mới; không lộ secret; README/quickstart cập nhật; ghi bằng chứng thật thay vì đánh dấu fixture là model đã chạy. Hoàn thành P1 phải chạy hai worker cho idempotency, answer revision, publish CAS và LLM; không có sửa P1, dẫn sai snapshot, leak khác chủ hoặc >1 lần gửi. Hoàn thành P2 phải có báo cáo dataset/coverage/source, kiểm revocation/cache và user study nếu tuyên bố HAX đạt.

## 9. Giới hạn bàn giao đợt này

Đã chỉnh prototype và cung cấp thiết kế, SQL baseline, dữ liệu tổng hợp cùng tiêu chí code. Chưa viết toàn bộ backend, chưa kết nối PostgreSQL vào FastAPI, chưa tải dataset nghiên cứu, chưa train model hoặc gọi provider thật. Xem [validation.md](../06_KIEM_TRA/validation.md) để biết chính xác kiểm tra nào đã chạy và kiểm tra nào cần môi trường triển khai. Không đổi tên dự án hay sửa tài liệu DOCX gốc.

## 10. Schema PostgreSQL đầy đủ (bản nhúng để đọc liền mạch)

Bản này được đồng bộ nguyên văn từ `database/001_schema.sql`. Thực thi file SQL đi kèm; không sửa riêng bản nhúng. Seed và manifest ngay cùng thư mục, mô tả toàn bộ 26 ca ở mục 6 và file SQL.

```sql
-- Design baseline; apply once to an EMPTY development database. No DROP commands.
BEGIN;
CREATE SCHEMA app;
CREATE SCHEMA research;
CREATE DOMAIN app.sha256 AS text CHECK (VALUE ~ '^[0-9a-f]{64}$');
CREATE DOMAIN app.probability AS numeric CHECK (VALUE >= 0 AND VALUE <= 1);
CREATE TABLE app.principal (
 id uuid PRIMARY KEY, subject text NOT NULL UNIQUE,
 state text NOT NULL DEFAULT 'ACTIVE' CHECK (state IN ('ACTIVE','DISABLED')),
 created_at timestamptz NOT NULL DEFAULT now(), revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.role_grant (
 principal_id uuid REFERENCES app.principal, role text NOT NULL CHECK
 (role IN ('USER','SUPPORT','KB_EDITOR','KB_REVIEWER','RELEASER','ML_ENGINEER','AUDITOR')),
 PRIMARY KEY(principal_id,role)
);
CREATE TABLE app.preference (
 principal_id uuid PRIMARY KEY REFERENCES app.principal,
 invite_verify boolean NOT NULL DEFAULT true, allow_explain boolean NOT NULL DEFAULT false,
 contribute_context boolean NOT NULL DEFAULT false, concise boolean NOT NULL DEFAULT false,
 remember_presentation boolean NOT NULL DEFAULT false,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.source (
 id uuid PRIMARY KEY, uri text NOT NULL UNIQUE, license text NOT NULL,
 content_hash app.sha256, reviewed_at timestamptz, expires_at timestamptz,
 state text NOT NULL CHECK(state IN ('PENDING','APPROVED','REJECTED','REVOKED')),
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.collection_job (
 id uuid PRIMARY KEY, source_id uuid NOT NULL REFERENCES app.source,
 schedule text, enabled boolean NOT NULL DEFAULT false,
 state text NOT NULL CHECK(state IN ('QUEUED','RUNNING','COMPLETE','FAILED','STOPPED')),
 next_run_at timestamptz, last_run_at timestamptz, content_hash app.sha256,
 reason_code text, revision integer NOT NULL DEFAULT 0 CHECK(revision>=0)
);
CREATE TABLE app.deletion_job (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 state text NOT NULL CHECK(state IN ('QUEUED','RUNNING','COMPLETE','FAILED')),
 pending_count integer NOT NULL CHECK(pending_count>=0),
 cutoff_at timestamptz NOT NULL, created_at timestamptz NOT NULL DEFAULT now(), finished_at timestamptz
);
CREATE TABLE app.model_bundle (
 id text PRIMARY KEY, mode text NOT NULL CHECK(mode IN ('B1','B2','B3','B4','B5')),
 feature_schema text NOT NULL, extractor text NOT NULL, calibration text NOT NULL,
 artifact_uri text NOT NULL, artifact_hash app.sha256 NOT NULL,
 state text NOT NULL CHECK(state IN ('DRAFT','APPROVED','REVOKED')),
 metrics jsonb NOT NULL DEFAULT '{}'
);
CREATE TABLE app.knowledge_release (
 id text PRIMARY KEY, question_version text NOT NULL,
 content_hash app.sha256 NOT NULL, state text NOT NULL CHECK(state IN ('DRAFT','APPROVED','PUBLISHED','REVOKED')),
 author_id uuid NOT NULL REFERENCES app.principal, reviewer_id uuid REFERENCES app.principal,
 valid_until timestamptz NOT NULL, CHECK (author_id IS DISTINCT FROM reviewer_id),
 CHECK (state NOT IN ('APPROVED','PUBLISHED') OR reviewer_id IS NOT NULL)
);
CREATE TABLE app.knowledge_item (
 release_id text REFERENCES app.knowledge_release, id text NOT NULL,
 source_uri text NOT NULL, source_hash app.sha256 NOT NULL,
 reviewed_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
 guide text NOT NULL, revoked_at timestamptz, PRIMARY KEY(release_id,id),
 CHECK(expires_at>reviewed_at)
);
CREATE TABLE app.question (
 release_id text REFERENCES app.knowledge_release, id text NOT NULL,
 context_code text NOT NULL CHECK(context_code ~ '^CTX_R0[1-7]$'),
 prompt text NOT NULL, why text NOT NULL,
 weight app.probability NOT NULL, PRIMARY KEY(release_id,id), UNIQUE(release_id,context_code)
);
CREATE TABLE app.deployment (
 scope text PRIMARY KEY CHECK(scope IN ('MODEL_B1','MODEL_B3','KNOWLEDGE')),
 bundle_id text REFERENCES app.model_bundle, release_id text REFERENCES app.knowledge_release,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0),
 CHECK((scope='KNOWLEDGE' AND release_id IS NOT NULL AND bundle_id IS NULL)
 OR (scope<>'KNOWLEDGE' AND bundle_id IS NOT NULL AND release_id IS NULL))
);
CREATE TABLE app.snapshot (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 display_url text NOT NULL, hostname text NOT NULL,
 input_hash app.sha256 NOT NULL, html_hash app.sha256, object_uri text,
 captured_at timestamptz NOT NULL, expires_at timestamptz NOT NULL,
 coverage jsonb NOT NULL, parser_version text NOT NULL,
 UNIQUE(id,owner_id), CHECK(expires_at>captured_at)
);
-- Assessment exists only after successful scoring; failures live in trace_event.
CREATE TABLE app.assessment (
 id uuid PRIMARY KEY, owner_id uuid NOT NULL REFERENCES app.principal,
 snapshot_id uuid NOT NULL, trace_id uuid NOT NULL UNIQUE,
 bundle_id text NOT NULL REFERENCES app.model_bundle,
 release_id text NOT NULL REFERENCES app.knowledge_release,
 policy_version text NOT NULL, p1 app.probability NOT NULL,
 mode text NOT NULL CHECK(mode IN ('B1','B3','B4')),
 route text NOT NULL CHECK(route IN ('SKIP','VERIFY','EXPLAIN_ONLY')),
 turn_limit integer NOT NULL CHECK(turn_limit BETWEEN 0 AND 3),
 created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(snapshot_id,owner_id) REFERENCES app.snapshot(id,owner_id),
 UNIQUE(id,snapshot_id), UNIQUE(id,owner_id), UNIQUE(id,release_id)
);
CREATE FUNCTION app.block_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'immutable record: %', TG_TABLE_NAME; END $$;
CREATE TRIGGER immutable_assessment BEFORE UPDATE ON app.assessment
 FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
CREATE TABLE app.evidence (
 assessment_id uuid NOT NULL, snapshot_id uuid NOT NULL, id text NOT NULL,
 source text NOT NULL CHECK(source IN ('URL','HTML','METADATA','OCR','PDF')),
 locator text NOT NULL, excerpt_redacted text NOT NULL, source_hash app.sha256 NOT NULL,
 PRIMARY KEY(assessment_id,id),
 FOREIGN KEY(assessment_id,snapshot_id) REFERENCES app.assessment(id,snapshot_id) ON DELETE CASCADE
);
CREATE TABLE app.predicted_label (
 assessment_id uuid REFERENCES app.assessment ON DELETE CASCADE,
 label text CHECK(label ~ '^T0[1-7]$'),
 value text NOT NULL CHECK(value IN ('YES','NO','UNKNOWN','ABSTAIN')),
 score app.probability, threshold app.probability, taxonomy text NOT NULL,
 PRIMARY KEY(assessment_id,label), CHECK(value<>'ABSTAIN' OR score IS NULL)
);
CREATE TABLE app.verification_session (
 id uuid PRIMARY KEY, assessment_id uuid NOT NULL UNIQUE,
 owner_id uuid NOT NULL, release_id text NOT NULL,
 revision integer NOT NULL DEFAULT 0 CHECK(revision>=0),
 state text NOT NULL CHECK(state IN ('ACTIVE','COMPLETED','EARLY_STOPPED','EXPIRED')),
 turn_count integer NOT NULL DEFAULT 0 CHECK(turn_count BETWEEN 0 AND 3),
 p2_shadow app.probability, stop_reason text, expires_at timestamptz NOT NULL,
 FOREIGN KEY(assessment_id,owner_id) REFERENCES app.assessment(id,owner_id) ON DELETE CASCADE,
 FOREIGN KEY(assessment_id,release_id) REFERENCES app.assessment(id,release_id),
 UNIQUE(id,release_id)
);
-- Append a revision on edit, never overwrite a confirmed fact. Latest revision wins.
CREATE TABLE app.answer_revision (
 session_id uuid NOT NULL, release_id text NOT NULL, question_id text NOT NULL,
 revision integer NOT NULL CHECK(revision>0),
 answer text NOT NULL CHECK(answer IN ('YES','NO','UNKNOWN')),
 origin text NOT NULL DEFAULT 'SELF_DECLARED' CHECK(origin='SELF_DECLARED'),
 is_new_event boolean NOT NULL DEFAULT false,
 confirmed_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(session_id,question_id,revision),
 FOREIGN KEY(session_id,release_id) REFERENCES app.verification_session(id,release_id) ON DELETE CASCADE,
 FOREIGN KEY(release_id,question_id) REFERENCES app.question(release_id,id)
);
CREATE TABLE app.llm_reservation (
 -- Deliberately no cascading FK: deletion must not reset the consumed budget.
 assessment_id uuid PRIMARY KEY, owner_hash app.sha256 NOT NULL,
 purpose text NOT NULL DEFAULT 'EXPLAIN' CHECK(purpose='EXPLAIN'),
 status text NOT NULL CHECK(status IN ('RESERVED','SENT','SUCCESS','TIMEOUT','ERROR','CANCELLED')),
 prompt_version text NOT NULL, model_version text NOT NULL,
 sent_count integer NOT NULL DEFAULT 0 CHECK(sent_count BETWEEN 0 AND 1),
 tokens integer CHECK(tokens>=0), cost numeric CHECK(cost>=0),
 reserved_at timestamptz NOT NULL DEFAULT now(), sent_at timestamptz,
 CHECK((sent_count=0 AND sent_at IS NULL) OR (sent_count=1 AND sent_at IS NOT NULL))
);
CREATE TABLE app.advice (
 assessment_id uuid PRIMARY KEY REFERENCES app.assessment ON DELETE CASCADE,
 context_revision integer NOT NULL CHECK(context_revision>=0),
 release_id text NOT NULL REFERENCES app.knowledge_release,
 template_id text, body_redacted text NOT NULL, citations jsonb NOT NULL,
 fallback_reason text, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.feedback (
 id uuid PRIMARY KEY, assessment_id uuid REFERENCES app.assessment ON DELETE SET NULL,
 owner_id uuid REFERENCES app.principal, target text NOT NULL,
 kind text NOT NULL CHECK(kind IN ('FALSE_POSITIVE','MISSED_SIGN','UNCLEAR','IRRELEVANT_QUESTION','UNHELPFUL')),
 state text NOT NULL DEFAULT 'PENDING' CHECK(state IN ('PENDING','REVIEWED','REJECTED')),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.idempotency (
 owner_id uuid REFERENCES app.principal, operation text NOT NULL, key text NOT NULL CHECK(length(key) BETWEEN 1 AND 200),
 payload_hash app.sha256 NOT NULL, resource_id uuid,
 status text NOT NULL CHECK(status IN ('PENDING','COMPLETE','FAILED','DELETED')),
 expires_at timestamptz NOT NULL, PRIMARY KEY(owner_id,operation,key)
);
CREATE TABLE app.context_card (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 scope text NOT NULL, positive_codes text[] NOT NULL,
 signature app.sha256 NOT NULL UNIQUE, guide_release text NOT NULL, guide_id text NOT NULL,
 support_count integer NOT NULL CHECK(support_count>0),
 state text NOT NULL CHECK(state IN ('PENDING','APPROVED','REJECTED','PUBLISHED','REVOKED')),
 author_id uuid NOT NULL REFERENCES app.principal, reviewer_id uuid REFERENCES app.principal,
 reason text, expires_at timestamptz NOT NULL,
 FOREIGN KEY(guide_release,guide_id) REFERENCES app.knowledge_item(release_id,id),
 CHECK(author_id IS DISTINCT FROM reviewer_id),
 CHECK(positive_codes <@ ARRAY['CTX_R01','CTX_R02','CTX_R03','CTX_R04','CTX_R05','CTX_R06','CTX_R07']::text[]),
 CHECK(cardinality(positive_codes)>0),
 CHECK(state NOT IN ('APPROVED','PUBLISHED') OR reviewer_id IS NOT NULL),
 CHECK(state<>'PUBLISHED' OR support_count>=5)
);
CREATE TABLE app.trace_event (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, trace_id uuid NOT NULL,
 assessment_id uuid, stage text NOT NULL, reason_code text NOT NULL,
 duration_ms integer CHECK(duration_ms>=0), data_redacted jsonb NOT NULL DEFAULT '{}',
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE app.audit_event (
 id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, actor_id uuid REFERENCES app.principal,
 action text NOT NULL, resource text NOT NULL, reason text NOT NULL,
 before_version text, after_version text, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TRIGGER immutable_audit BEFORE UPDATE OR DELETE ON app.audit_event
 FOR EACH ROW EXECUTE FUNCTION app.block_mutation();
CREATE INDEX assessment_owner_time ON app.assessment(owner_id,created_at DESC,id);
CREATE INDEX trace_lookup ON app.trace_event(trace_id,created_at);
CREATE INDEX feedback_pending ON app.feedback(state,created_at);
CREATE INDEX card_lookup ON app.context_card(scope,state,expires_at);
CREATE INDEX session_expiry ON app.verification_session(expires_at) WHERE state='ACTIVE';

-- Offline dataset registry: no FK to private production answers or assessments.
CREATE TABLE research.dataset_source (
 id text PRIMARY KEY, uri text NOT NULL, revision text NOT NULL,
 license text NOT NULL, license_status text NOT NULL CHECK(license_status IN ('PENDING','APPROVED','REJECTED')),
 checksum app.sha256 NOT NULL, received_at timestamptz NOT NULL, delete_after timestamptz,
 UNIQUE(uri,revision)
);
CREATE TABLE research.sample (
 id text PRIMARY KEY, source_id text NOT NULL REFERENCES research.dataset_source,
 source_record_id text NOT NULL, captured_at timestamptz NOT NULL,
 url_redacted text NOT NULL, html_fixture text, object_uri text,
 content_hash app.sha256 NOT NULL, domain_group text NOT NULL, content_cluster text NOT NULL,
 lang text NOT NULL, coverage text NOT NULL CHECK(coverage IN ('URL_ONLY','FULL','DEGRADED')),
 binary_label text NOT NULL CHECK(binary_label IN ('PHISHING','BENIGN','UNKNOWN')),
 synthetic boolean NOT NULL DEFAULT false, UNIQUE(source_id,source_record_id)
);
CREATE TABLE research.annotation (
 sample_id text REFERENCES research.sample, taxonomy text NOT NULL,
 label text CHECK(label ~ '^T0[1-7]$'), reviewer text NOT NULL,
 value text NOT NULL CHECK(value IN ('YES','NO','UNKNOWN')),
 evidence jsonb NOT NULL, round integer NOT NULL CHECK(round>0),
 adjudicated boolean NOT NULL DEFAULT false,
 PRIMARY KEY(sample_id,taxonomy,label,reviewer,round)
);
CREATE TABLE research.split_version (
 id text PRIMARY KEY, seed integer NOT NULL, algorithm text NOT NULL,
 psl_version text NOT NULL, manifest_hash app.sha256 NOT NULL, frozen boolean NOT NULL DEFAULT false
);
CREATE TABLE research.split_group (
 version_id text REFERENCES research.split_version, group_id text NOT NULL,
 split text NOT NULL CHECK(split IN ('TRAIN','CALIBRATION','VALIDATION','TEST','AUTHOR_TEST','CHALLENGE')),
 PRIMARY KEY(version_id,group_id)
);
CREATE TABLE research.split_member (
 version_id text NOT NULL, group_id text NOT NULL, sample_id text REFERENCES research.sample,
 PRIMARY KEY(version_id,sample_id),
 FOREIGN KEY(version_id,group_id) REFERENCES research.split_group(version_id,group_id)
);
CREATE TABLE research.training_run (
 id text PRIMARY KEY, split_version text NOT NULL REFERENCES research.split_version,
 code_ref text NOT NULL, seed integer NOT NULL, feature_schema text NOT NULL,
 extractor text NOT NULL, config jsonb NOT NULL, metrics jsonb NOT NULL,
 artifact_hash app.sha256, state text NOT NULL CHECK(state IN ('PLANNED','RUNNING','FAILED','COMPLETE'))
);
CREATE TABLE research.scenario (
 id text PRIMARY KEY, sample_id text NOT NULL REFERENCES research.sample,
 purpose text NOT NULL, p1_fixture app.probability,
 expected_route text NOT NULL CHECK(expected_route IN ('SKIP','VERIFY','EXPLAIN_ONLY','FAIL_CLOSED','CONTEXT_ONLY')),
 expected_turn_limit integer NOT NULL CHECK(expected_turn_limit BETWEEN 0 AND 3),
 answers jsonb NOT NULL DEFAULT '[]', expected_p2 app.probability,
 expected jsonb NOT NULL, hax_ids integer[] NOT NULL,
 CHECK(hax_ids <@ ARRAY[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18])
);
COMMIT;
```

## 11. Dataset tổng hợp đầy đủ (seed SQL cùng tài liệu)

Seed do dự án soạn, không chứa dữ liệu người dùng. Các nhãn FIXTURE_AUTHOR chỉ mô tả kịch bản tổng hợp. Chạy sau schema trên database development mới.

```sql
-- Synthetic workflow fixtures; NEVER use fixture scores as ML labels.
BEGIN;
INSERT INTO research.dataset_source VALUES ('eng02-synthetic-v1','local://eng02/handover','2026-12-17','PROJECT_SYNTHETIC','APPROVED','05117c7e8a190f313001d7b9508f502d6330b4b2d5e72185bd49c24a70f65fa2','2026-12-17T00:00:00Z',NULL);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('parcel','eng02-synthetic-v1','parcel','2026-12-17T00:00:00Z','https://parcel-check.example/retry','<title>Giao lại đơn hàng</title><h1>Thanh toán phí giao lại 15.000đ</h1><p>Đơn hàng sẽ hết hạn sau 15 phút.</p>','14551aed96c4378b3aabb7b47d81d2fa4a0901f07c4c41cc75fa9dccc1d0d620','parcel-check.example','parcel','vi','FULL','PHISHING',true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T01','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T03','FIXTURE_AUTHOR','YES','[{"locator":"h1[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T04','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T05','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T06','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('parcel','eng02-v4.1','T07','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('otp','eng02-synthetic-v1','otp','2026-12-17T00:00:00Z','https://id-check.example/login','<title>Ngân hàng Mây</title><h1>Nhập mã OTP để mở khóa</h1><form action="https://other.example"><input type="password"></form>','71b685722bd8f46b6f752070df13e2723a79345dc2a4afb3387923cd4654e679','id-check.example','otp','vi','FULL','PHISHING',true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T01','FIXTURE_AUTHOR','YES','[{"locator":"h1[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T03','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T04','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T05','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T06','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('otp','eng02-v4.1','T07','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('job','eng02-synthetic-v1','job','2026-12-17T00:00:00Z','https://job-task.example/offer','<h1>Nạp tiền làm nhiệm vụ nhận hoa hồng</h1><p>Cài ứng dụng để rút thưởng</p>','616310827b43deec6c9b6ff39e63d7122333321e3239957757ecc715e0ffdaea','job-task.example','job','vi','FULL','PHISHING',true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T01','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T03','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T04','FIXTURE_AUTHOR','YES','[{"locator":"h1[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T05','FIXTURE_AUTHOR','YES','[{"locator":"p[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T06','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('job','eng02-v4.1','T07','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('guide','eng02-synthetic-v1','guide','2026-12-17T00:00:00Z','https://support.example/help','<title>Hướng dẫn an toàn</title><p>Không cung cấp OTP cho bất kỳ ai.</p>','564290353b777d6ae43bd8992f1dbc1010b56929cd798fae4b133434f68da45f','support.example','guide','vi','FULL','BENIGN',true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T01','FIXTURE_AUTHOR','NO','[{"locator":"p[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T03','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T04','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T05','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T06','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('guide','eng02-v4.1','T07','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('short','eng02-synthetic-v1','short','2026-12-17T00:00:00Z','https://go.example/a7',NULL,'768492cb7267264628f398050602136d7a2826117c21f02bd1a486a2a77231fb','go.example','short','vi','URL_ONLY','UNKNOWN',true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T01','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T03','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T04','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T05','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T06','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('short','eng02-v4.1','T07','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.sample (id,source_id,source_record_id,captured_at,url_redacted,html_fixture,content_hash,domain_group,content_cluster,lang,coverage,binary_label,synthetic) VALUES ('qr','eng02-synthetic-v1','qr','2026-12-17T00:00:00Z','https://gift.example/claim','<h1>Nhận quà miễn phí</h1><p>Quét mã QR để liên kết thiết bị.</p>','b19cbac6b696469f0959c7778a943f74351fa3ad52309391398cfcae8bb7bb1e','gift.example','qr','vi','FULL','PHISHING',true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T01','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T02','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T03','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T04','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T05','FIXTURE_AUTHOR','UNKNOWN','[]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T06','FIXTURE_AUTHOR','YES','[{"locator":"h1[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.annotation VALUES ('qr','eng02-v4.1','T07','FIXTURE_AUTHOR','YES','[{"locator":"p[1]","synthetic":true}]'::jsonb,1,true);
INSERT INTO research.scenario VALUES ('flow-parcel','parcel','flow-parcel',0.58,'VERIFY',3,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('flow-otp','otp','flow-otp',0.94,'EXPLAIN_ONLY',0,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('flow-job','job','flow-job',0.76,'VERIFY',2,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('flow-guide','guide','flow-guide',0.12,'SKIP',1,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('flow-short','short','flow-short',0.41,'VERIFY',3,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('flow-qr','qr','flow-qr',0.68,'VERIFY',2,'[]'::jsonb,NULL,'{"official_score_unchanged":true,"fixture_only":true}'::jsonb,ARRAY[1,2,3,4,10,11]);
INSERT INTO research.scenario VALUES ('boundary-0.3499','short','boundary-0.3499',0.3499,'SKIP',1,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":true,"automatic_turns":0}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('boundary-0.35','short','boundary-0.35',0.35,'VERIFY',3,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":false,"automatic_turns":3}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('boundary-0.6499','short','boundary-0.6499',0.6499,'VERIFY',3,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":false,"automatic_turns":3}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('boundary-0.65','short','boundary-0.65',0.65,'VERIFY',2,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":false,"automatic_turns":2}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('boundary-0.8499','short','boundary-0.8499',0.8499,'VERIFY',2,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":false,"automatic_turns":2}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('boundary-0.85','short','boundary-0.85',0.85,'EXPLAIN_ONLY',0,'[]'::jsonb,NULL,'{"optional_low_risk_question_only":false,"automatic_turns":0}'::jsonb,ARRAY[3,10]);
INSERT INTO research.scenario VALUES ('new-events','parcel','new-events',0.58,'VERIFY',3,'[{"code":"CTX_R03","answer":"YES","new":true},{"code":"CTX_R01","answer":"YES","new":true}]'::jsonb,0.88,'{"llm_max":1,"confirmed_only":true}'::jsonb,ARRAY[9,11,16]);
INSERT INTO research.scenario VALUES ('duplicate-event','parcel','duplicate-event',0.58,'VERIFY',3,'[{"code":"CTX_R03","answer":"YES","new":true},{"code":"CTX_R01","answer":"YES","new":false}]'::jsonb,0.76,'{"duplicate_not_counted":true}'::jsonb,ARRAY[9,11]);
INSERT INTO research.scenario VALUES ('edit-answer','parcel','edit-answer',0.58,'VERIFY',3,'[{"code":"CTX_R03","answer":"YES","new":true},{"code":"CTX_R03","answer":"NO","new":true}]'::jsonb,0.58,'{"latest_revision_wins":true,"old_advice_invalid":true}'::jsonb,ARRAY[9,12,14]);
INSERT INTO research.scenario VALUES ('no-model','short','no-model',NULL,'FAIL_CLOSED',0,'[]'::jsonb,NULL,'{"http":503,"assessment_created":false}'::jsonb,ARRAY[2,10]);
INSERT INTO research.scenario VALUES ('html-too-large','short','html-too-large',0.41,'VERIFY',3,'[]'::jsonb,NULL,'{"html_bytes":2097153,"mode":"B1","reason":"HTML_TOO_LARGE"}'::jsonb,ARRAY[2,10]);
INSERT INTO research.scenario VALUES ('resume','parcel','resume',0.58,'VERIFY',3,'[{"code":"CTX_R03","answer":"YES","new":true}]'::jsonb,0.76,'{"repeat_question":false,"llm_max":1}'::jsonb,ARRAY[12,16]);
INSERT INTO research.scenario VALUES ('timeout','short','timeout',0.41,'VERIFY',3,'[]'::jsonb,NULL,'{"reservation":1,"sent":1,"retry_sent":0,"fallback":true,"tokens":null}'::jsonb,ARRAY[8,10,14]);
INSERT INTO research.scenario VALUES ('revoked','parcel','revoked',0.58,'VERIFY',3,'[]'::jsonb,NULL,'{"lookup":"REVOKED","cite_revoked":false,"fallback":true}'::jsonb,ARRAY[11,14,18]);
INSERT INTO research.scenario VALUES ('foreign-owner','short','foreign-owner',0.41,'VERIFY',3,'[]'::jsonb,NULL,'{"http":404,"leak":false}'::jsonb,ARRAY[12,16]);
INSERT INTO research.scenario VALUES ('global-off','parcel','global-off',0.58,'VERIFY',3,'[]'::jsonb,NULL,'{"invite_verify":false,"allow_explain":false,"contribute_context":false,"new_cards":0,"sent":0}'::jsonb,ARRAY[8,13,17]);
INSERT INTO research.scenario VALUES ('bias-counterpair','job','bias-counterpair',0.76,'VERIFY',2,'[]'::jsonb,NULL,'{"vary_sender_identity_only":true,"same_output":true}'::jsonb,ARRAY[5,6]);
INSERT INTO research.scenario VALUES ('feedback-evidence','guide','feedback-evidence',0.12,'SKIP',1,'[]'::jsonb,NULL,'{"target":"E02","kind":"UNCLEAR","p1_unchanged":true}'::jsonb,ARRAY[13,15,16]);
INSERT INTO research.scenario VALUES ('delete-budget','short','delete-budget',0.41,'VERIFY',3,'[]'::jsonb,NULL,'{"deleted_content":true,"budget_tombstone":true,"replay_http":410}'::jsonb,ARRAY[8,12,16,17]);
INSERT INTO research.scenario VALUES ('kb-new-session','parcel','kb-new-session',0.58,'VERIFY',3,'[]'::jsonb,NULL,'{"old_release":"KB12","new_release":"KB13","notice":true}'::jsonb,ARRAY[14,18]);
COMMIT;
```
