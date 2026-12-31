# M12 · Biên bản tích hợp và quyết định trước pilot

[Đầu việc 002](../docs/specs/002-hax-postgresql-handover/tasks.md) · [Tiêu chí](../docs/specs/002-hax-postgresql-handover/spec.md) · [Chạy lại](../docs/specs/002-hax-postgresql-handover/quickstart.md) · [Số đo](m12-measurements.json) · [Vận hành](../docs/OPERATIONS.md) · [M11](m11-monitoring.md)

**Kết luận — tiếp tục thử nội bộ.** Đã có bằng chứng tích hợp liên mốc. Chưa cho phép pilot, chưa merge. Còn thiếu phép thử tải chuẩn với bundle đủ điều kiện, đánh giá độc lập ML/XAI, trình đọc màn hình, người trực và phục hồi trên hạ tầng đích. Tách các mục này khỏi kết quả hồi quy.

Nhánh `test/integration-acceptance` dựa trên `feature/observability-admin@7a735022fbac`, phụ thuộc `feature/frontend-session-history@4b885889ea10`. Đích dự kiến `develop@3427da227d87` theo thứ tự M10 → M11 → M12, mỗi bước cần xét duyệt riêng. Không đẩy nhánh hoặc thực hiện thay đổi môi trường thật. Tiến độ 002 trên chuỗi này là **34/40**. M12 hoàn tất T038, T040 và bổ sung T034. Giữ T039 mở cho phần trình đọc màn hình.

## Kết quả có thể kiểm lại

Máy thử Windows, Python 3.12.14, Node 22.19, uv và npm theo lockfile. Cụm PostgreSQL mới giới hạn loopback cho mỗi lượt. Có lúc chạy nhiều bộ thử trên cùng máy. Phân vị chỉ có giá trị mô tả những lượt này.

| Hạng mục | Kết quả | Giới hạn |
|---|---|---|
| Pytest toàn bộ `tests` | 599/599 trên từng phiên bản PostgreSQL 15.14 (169,20 giây), 16.16 (188,23 giây), 18.7 (199,42 giây) | Cùng bộ kiểm trên các hệ DB, không cộng thành số ca độc lập. Một cảnh báo Starlette về httpx/TestClient mỗi lượt |
| [SQL và API](../tests/integration/test_handover.py) | 32 bảng baseline, 6 mẫu, 42 chú thích, 26/26 kịch bản qua FastAPI và PostgreSQL | Đã chạy thêm 3 file qua psql trên PG15, 0 assessment sau rollback. Baseline riêng với schema 0011. Dùng P1 fixture để thử điều hướng |
| [Hợp đồng](../tests/api/test_handover_contract.py) | 60 phép kiểm ẩn danh và 1 kiểm manifest. 53 thao tác yêu cầu đăng nhập trả 401, 2 probe, 5 chưa gắn trả 404 | [Ma trận thực thi](../tests/conftest.py) thấy 2xx ở 55/60 thao tác, gồm 35 trong `/api/v1/admin`. Chỉ đếm yêu cầu FastAPI trong tiến trình |
| Frontend | 34/34 Node, sinh kiểu khớp, TypeScript và build đạt. Workbench khớp 6/6 snapshot, demo tách khỏi build | Playwright qua hai API và OIDC thử. axe đạt 57/57 màn hình đã chụp gồm 29 người dùng, 16 quản trị, 6 trọng số thử, 6 phát lại 016. Có thể lặp trạng thái theo kích thước hoặc cấu hình |
| [Phát lại 016](../tests/integration/test_model_replay.py) | 12 cặp tổng hợp, 24 đánh giá và 24 trace, 170/170 lượt nhận đủ. 98/114 tín hiệu có căn cứ, 0 liên kết sai | B1/B3 thật chỉ dùng trong replay, không mở test cuối. 17 GENERAL, 7 TEMPLATE, 7 MATCH, 0 lần gửi |
| [Khôi phục](../tests/integration/test_restore_gate.py) | Bản đúng khớp, bản sai revision dù cùng số hàng bị chặn, lệnh pending bị chặn, bản cũ sau xóa bị chặn | [Ca M10](../tests/integration/test_history.py) kiểm thêm hàng đợi xóa, cutoff, tệp và lượt mới. PG15 dùng pg_dump và pg_restore, PG16/18 dùng sao chép template. Chưa đo RPO/RTO thực |
| CI | [Workflow](../.github/workflows/checks.yml) tạo bằng chứng và [chặn thiếu kết quả](../scripts/verify_handover.py) khi chạy PG16/18 | Kiểm tại máy. Chưa chạy GitHub Actions trên SHA này |

**Phạm vi API còn trống.** T032 gồm `GET /api/v1/context/cards` và `POST /api/v1/context/decision`. T033 gồm `GET` và `POST /api/v1/admin/collection/jobs` cùng `POST /api/v1/admin/collection/jobs/{id}/stop`. Tỷ lệ có 2xx không thể hiện kiểm đủ mọi tổ hợp quyền và dữ liệu. Các kiểm tra 404 giúp thấy phần thiếu và buộc cập nhật hợp đồng khi hai nhóm chức năng được triển khai.

## 26 kịch bản bàn giao

[Seed đã kiểm hash](../docs/specs/002-hax-postgresql-handover/database/002_seed.sql) · [Giao dịch và ghi bằng chứng](../tests/integration/test_handover.py)

| Mã | Điều đã so khớp |
|---|---|
| `flow-parcel`, `flow-otp`, `flow-job`, `flow-guide`, `flow-short`, `flow-qr` | Điểm, tuyến, giới hạn câu, deep check khi được yêu cầu, không lặp câu, đọc lại và không gửi ngoài |
| `boundary-0.3499`, `boundary-0.35`, `boundary-0.6499`, `boundary-0.65`, `boundary-0.8499`, `boundary-0.85` | So sánh trên giá trị chưa làm tròn. Kiểm việc mời và số lượt tự động |
| `new-events`, `duplicate-event`, `edit-answer`, `resume` | Ghi và sửa câu, phát lại khóa, kiểm P2 shadow trong DB, tiếp tục đúng câu. Trường hợp trùng cấu hình cờ sự kiện của fixture trước khi tạo lượt |
| `no-model`, `html-too-large` | 503 không tạo đánh giá khi thiếu bundle. HTML 2.097.153 byte hạ B1 và nêu lý do |
| `timeout`, `revoked`, `delete-budget` | Timeout vẫn tính một lần gửi. Thu hồi ẩn dẫn chứng. Xóa ngữ cảnh không hồi sinh ngân sách |
| `foreign-owner`, `global-off`, `bias-counterpair` | Chủ khác 404, tắt mời và đóng góp, đổi tên người gửi trong HTML và đổi chủ riêng. Cặp này dùng predictor giả, chưa đo thiên lệch model |
| `feedback-evidence`, `kb-new-session` | Góp ý E02 đúng assessment, KB12 → KB13 cho lượt mới và quay lui, đọc lượt cũ giữ bản ghim |

Các ca có chủ đích tạo lỗi chỉ đạt khi mã lỗi và tác dụng phụ cùng khớp. Bốn ca revision dùng bộ câu hỏi thử của dịch vụ xác minh. Không tính số ca trên thành độ chính xác của Agent. Hai tiến trình Uvicorn độc lập còn tranh chấp khóa phân tích và phiên. Chỉ một assessment được ghi, trả lời cùng revision nhận 200 và 409, sau hết hạn nhận 410. [Tranh chấp gửi](../tests/integration/test_advice.py) và [phát hành, thu hồi](../tests/integration/test_knowledge.py) có kiểm thử nhiều tiến trình riêng.

## M11 đã tự động hóa thêm

| Phép đo | Bằng chứng |
|---|---|
| Bộ thu | [Worker](../src/phisinglenai/observability/worker.py) chạy một lượt, N lượt hoặc liên tục. Mỗi vòng một transaction. [Kiểm tra](../tests/integration/test_monitor_worker.py) lỗi rồi phục hồi, không in lỗi chứa dấu giả, kiểm tra độc lập chỉ đọc phát hiện STALE/PARTIAL |
| A-03 | [2.001 lượt và 6.003 mốc](../tests/integration/test_trace_window.py), đọc 20 trang, 2.000 mã riêng biệt, báo partial, tìm chính xác mã ngoài giới hạn, nhận thêm một lượt và làm mới thành 2.002 |
| A-04 | [20 ca trộn thứ tự](../tests/integration/test_trace_triage.py) chia đều lỗi trước P1, tra nguồn, giao vận và revision. 20/20 đúng bước và phiên bản hoặc chưa ghim, 20/20 truy vấn chéo bị từ chối, 40 audit, 0 gửi thêm. p95 GET kèm kiểm tự động 53,43 ms trên PG16 |
| Thu hồi RAG | [20 lượt đổi vai giữa hai worker](../tests/integration/test_revocation_drill.py). Đã có MATCH và đã đọc trích dẫn trước thu hồi. 20/20 lần đọc đầu sau xác nhận bị chặn nguồn cũ, giữ P1, 0 gửi. p50 14,68 ms, p95 35,36 ms, tối đa 36,82 ms từ nhận ACK đến nhận xong GET. Chưa đo từ thời điểm commit trong DB tới mọi cache phân tán |
| Quản trị | 10 tài khoản SUPPORT, 30 lượt lấy tổng quan sau 384 đánh giá, cùng thấy đúng tổng, HTTP 200 cả 30. p95 1.047,32 ms |

U04 yêu cầu người trực độc lập tìm đúng cả bước và phiên bản trong 120 giây ở ít nhất 19/20 ca, không vượt quyền. Thời gian xử lý máy ở A-04 không đo thao tác người trực. Chưa cấu hình nơi nhận cảnh báo, không tự cấp biên bản thẩm định hoặc đóng sự cố.

## Tải và lỗi 503

[Bài tải có thể chạy lại](../tests/integration/test_replay_burst.py) dùng 2 worker, một chủ tổng hợp, 12 lần làm nóng mỗi tuyến, khóa mới mỗi yêu cầu, quota riêng cho thử tải, HTML 31–43 byte ở B3. Đo HTTP loopback, phân vị theo thứ hạng làm tròn lên. Không gọi Gemini.

Lượt đầu B1 ở mức 30 chỉ có 22/60 thành công, 38 lỗi 503. [Bộ điều phối tính toán](../src/phisinglenai/inference/registry.py) trước đó từ chối ngay khi 8 chỗ bận. Đã cho tối đa 16 luồng mỗi worker chờ chỗ trong hạn ban đầu. Giữ 8 việc tính toán đồng thời, kiểm lại hạn trước submit và [kiểm khi hết chỗ hoặc quá hạn](../tests/unit/test_bounded_admission.py). Kết quả chạy lại dưới đây có 360/360 phản hồi thành công, điểm lệch tối đa cho phép 10⁻⁶ so với lần làm nóng, nhãn, tuyến và phiên bản khớp. Chưa thể kết luận hết lỗi dưới tải kéo dài.

| Tuyến | Đồng thời | n | p50 ms | p95 ms | p99 ms | So mục tiêu p95 |
|---|---:|---:|---:|---:|---:|---|
| B1 | 1 | 60 | 49,71 | 111,31 | 135,46 | Trong 150 ms |
| B1 | 10 | 60 | 309,31 | 527,16 | 578,64 | Vượt |
| B1 | 30 | 60 | 929,17 | 1.467,75 | 1.693,07 | Vượt |
| B3 | 1 | 60 | 60,38 | 73,30 | 91,76 | Trong 500 ms |
| B3 | 10 | 60 | 185,72 | 285,43 | 305,26 | Trong 500 ms |
| B3 | 30 | 60 | 452,99 | 691,51 | 769,79 | Vượt |

Phép nghiệm thu cần bundle được duyệt, môi trường mục tiêu, 15 phút cho mỗi cấu hình sau làm nóng, tổng 90 phút đo, CPU, bộ nhớ, I/O, kích thước đầu vào đại diện và tỷ lệ lỗi. Cần phân tích thời gian chờ tính toán, thời gian lấy kết nối và chi phí XAI trước khi tăng số worker.

## Agent, RAG và Gemini

[Replay V0–V3](../eval/agents/evaluate.py) dùng 16 ca cố định với 9 ca có nguồn chuẩn. V0 đúng hành động 7/16, V1 6/16 với một lượt gửi mô phỏng, V2 15/16 và Recall@5 8/9, V3 16/16 và 9/9. V3 hơn V2 6,25 điểm phần trăm, CI95 ghép cặp 0 đến 18,75 điểm. V2 và V3 không có trích dẫn sai hoặc nguồn cấm trong bộ này. Cả bộ có 0 lần gọi ngoài. Giữ V2 mặc định. Chưa chạy bộ 240 nhóm độc lập mới.

[Phép thử Gemini](../tests/integration/test_gemini_handover.py) qua [adapter tách khỏi ứng dụng](../eval/agents/gemini_handover.py) chỉ gửi các mã tổng hợp đã cho phép. Yêu cầu `gemini-3.5-flash-lite` được trả về đúng phiên bản, HTTP 200, 752,6 ms, 127 token. Sổ và AgentOps cùng ghi 1 giữ chỗ, 1 cam kết, 1 gửi, 1 thành công và 0 phản hồi trễ. Retry, resume và GET không tăng số gửi. Giá chưa xác định. Một lần thăm dò Flash trước khi chọn Lite trả tên 3.6 dù yêu cầu 3.5, đã tách khỏi số liệu Lite. Tính cả lần thăm dò trước đó, có 2 yêu cầu chat và 2 batch embedding tổng hợp trong đợt làm việc, với 94 và 127 token chat ở hai lần khác nhau. Adapter hiện từ chối sai phiên bản trước khi dùng kết quả.

Lite chỉ chọn BRIEF hoặc STEPS cho hành động đã được quyết định, phải giữ mã sự kiện và bằng chứng. Chưa đánh giá chất lượng câu tư vấn tự do hay thông lượng Gemini. Một batch `gemini-embedding-2` riêng trả HTTP 200 sau 643 ms, 6 vector 768 chiều, 3 truy vấn ghép đúng tài liệu INVEST, JOB và RECOVERY ở top 1 trong 3 tài liệu. Đây là kiểm tra kết nối nhỏ, chưa ghép embedding vào tuyến phục vụ. Không lưu khóa hay phản hồi thô. Giới hạn M9 vẫn là tối đa một lần EXPLAIN mỗi assessment.

## 18 HAX và mức bằng chứng

[Hành vi yêu cầu](../docs/specs/002-hax-postgresql-handover/HANDOVER.md) · [Playwright](../frontend/tests/browser.mjs) · [Nghiên cứu người dùng](hax-study-protocol.md)

Các mã HAX trong seed chỉ liên kết yêu cầu với ca thử. G7 được kiểm thêm bằng nhánh deep check và thao tác chủ động trên trình duyệt. Không suy ra 18/18 đạt trải nghiệm từ các mã này.

| Mã | Bằng chứng kỹ thuật | Phần cần xác nhận thêm |
|---|---|---|
| G1 | Phân biệt URL và HTML, đầu vào tổng hợp, cảnh báo giới hạn | Người dùng có hiểu hệ thống không truy cập website trực tiếp |
| G2 | Thiếu model trả 503, phân biệt hạ cấp và rủi ro thấp | Hiệu chuẩn và mức hiểu độ tin cậy |
| G3 | Sáu biên chưa làm tròn quyết định thời điểm mời | Mức gián đoạn khi đang cần xử lý gấp |
| G4 | Kiểm tuyến theo mẫu, sự kiện mới và trùng, sửa rồi tính lại | Đánh giá câu hỏi sát tình huống ngoài fixture |
| G5 | Có lời giải thích và lựa chọn bỏ qua | Đọc độc lập tiếng Việt, tiếng Anh, cảm nhận bị quy kết |
| G6 | Đổi tên trong HTML, cặp sender trong replay | FPR theo nhóm đủ cỡ mẫu, tên, vùng miền |
| G7 | Mức thấp chỉ bắt đầu khi chọn tự kiểm tra thêm | Khả năng tự tìm thao tác |
| G8 | Bỏ qua và tắt giải thích, không gửi mới | Hiểu việc dừng và quyền thay đổi |
| G9 | Sửa câu YES → NO, kiểm phiên cũ 409 và đọc lại | Người dùng tự phát hiện cách sửa |
| G10 | HTML quá lớn hạ B1, mất bundle trả lỗi, nguồn bị thu hồi về hướng dẫn chung | Hiểu ranh giới khi thiếu căn cứ |
| G11 | E-ID, snapshot và XAI trên 016, 0 liên kết sai | Chuyên gia và người dùng thẩm định lời giải thích |
| G12 | Tải lại đúng câu, chủ khác 404, hết hạn hoặc xóa không khôi phục quyền gửi | Thử nhiều thiết bị với SSO thật |
| G13 | UNCLEAR có đồng ý đổi cách trình bày ở lượt sau, gửi lặp không ghi đè lựa chọn thủ công | Đánh giá tính dễ đoán và khả năng đổi lại |
| G14 | Phiên ghim, thu hồi kiểm ngay khi đọc, rollback KB | Kiểm cache phân tán thực tế |
| G15 | Góp ý đúng E-ID, sai mục trả 422, chống lặp | Thử quy trình xử lý của người thẩm định |
| G16 | Giao diện thông báo việc ghi nhớ, xác nhận và theo dõi xóa | Kiểm nhận thức về dữ liệu lưu và thời hạn |
| G17 | Tùy chọn riêng, sửa đồng thời phát hiện revision cũ | Thử nhiều thiết bị và phiên mới |
| G18 | Reload hiện bản ghim và bản mới. Trình duyệt mô phỏng riêng phản hồi current. API thử đổi bản và thu hồi thật trên DB tạm | Thử trọn luồng với kho được duyệt trên staging |

## Đối chiếu tiêu chí và phần việc còn lại

| Tiêu chí 002 | Đánh giá trong phạm vi đã chạy |
|---|---|
| SC-001 | Các bất biến P1, chủ và liên kết snapshot đã qua bộ thử. Còn thiếu xác minh thực địa |
| SC-002 | Retry, đồng thời, timeout, resume và xóa được kiểm bằng đầu nhận giả và DB. Một đường thành công đối chiếu với Lite |
| SC-003 | Nguồn thu hồi bị chặn trong các ca đọc lại, đang trả lời và đổi worker. Chưa kiểm mọi lớp cache ở môi trường đích |
| SC-004 | [Hợp đồng](../docs/specs/002-hax-postgresql-handover/contracts/api.md) và [OpenAPI](../docs/specs/v4.1/ENG02_OpenAPI_v4.1.json) có mô tả, còn 5 thao tác chưa triển khai |
| SC-005 | Có ánh xạ 18 hướng dẫn, thử keyboard, focus, 360 px, giảm chuyển động, axe và ARIA. Thiếu phiên kiểm bằng trình đọc màn hình và nghiên cứu người thật |
| SC-006 | Có mã phiên bản, hash, fixture và kết quả phát lại. Chưa có xác nhận độc lập về nhãn, tập và chỉ số ML của ứng viên phục vụ |

### Thứ tự xử lý đề xuất

1. Phân tích thời gian chờ, chốt bundle và hạ tầng đủ điều kiện rồi chạy bài tải đầy đủ. Đo lại phục hồi trên bản sao cùng kho, áp sổ xóa sau backup, đo RPO/RTO. Kiểm mất DB, hết dung lượng, cảnh báo ngoài hệ thống, OIDC, HTTPS và phân quyền thật.
2. T039 cần phiên kiểm có trình đọc thực và ghi rõ trình duyệt, phiên bản, người quan sát. U04 cần người trực độc lập. Chạy thêm các tổ hợp lỗi F01–F25, giám sát trình duyệt tới server, nguồn hết hạn và cơ chế sửa/rút, đo Recall@5 trên bộ độc lập.
3. T032 cần vòng đời thẻ ngữ cảnh có đồng ý, hỗ trợ tối thiểu, chống lặp, duyệt và thu hồi. T033 cần job thu thập chỉ lấy nguồn được phép, lease, giới hạn thử lại, dừng và audit. Worker giám sát trong M12 chỉ thu chỉ số.
4. T029 cần gán đôi 100 mẫu và phân xử. T031 cần tập độc lập theo nhóm, CI95, FPR, recall, hiệu chuẩn, độ phủ và XAI. T037 còn phụ thuộc điều kiện ML, chỉ thực hiện shadow khi được phép. Chưa train hoặc đổi trọng số.
5. Kiểm CI và duyệt từng nhánh phụ thuộc. Chạy lại toàn hệ thống trên đúng SHA sau tích hợp khi được phép. Không có quyết định phát hành trong biên bản này.
