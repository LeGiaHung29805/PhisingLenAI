# V1 · Kết quả kiểm tra P0 và vận hành

[Đặc tả V1](spec.md) · [Hướng dẫn mở và chạy lại](runtime/README.md) · [Kết quả PG16/18](p0-evidence.json) · [Kết quả HTTPS và phục hồi](runtime-evidence.json) · [Mốc đối chiếu trước](report.md)

**Kết luận ngày 29/12/2026 theo đồng hồ máy thử** — bản ghép chạy được từ trình duyệt đến DB, mô hình, KB, Monitoring và Admin trên máy Windows này. Còn cảnh báo hiệu năng B1 và các điều kiện nghiệm thu ở môi trường đích. Chưa phát hành. Không mở tập kiểm thử cuối, không huấn luyện ML, không thay VN-SCOPE-8.2 và chưa thực hiện 8.3.

Nguồn `feature/integration-v1` tiếp nối `d69fc3b14fb4`. Đích dự kiến `develop@3427da227d87`. [Danh sách nhánh và SHA phụ thuộc](README.md) và [trình lắp ghép](assemble.py) xác định mã thực thi. Manifest 579 tệp có SHA-256 `69d0f2809d1ed808d687a99734debd954a374481f32d5e52a12958670846bc89`. Phần V1 nằm trong `v1/`, cây chạy sinh ra ở `artifacts/runs/app`. Không đổi mã trong các worktree nguồn, không nhập nhánh, không đẩy lên remote. Chưa có kết quả CI từ xa cho bản ghép.

## 1. Phạm vi hạ tầng

| Thành phần | Đã chạy và kiểm tra | Giới hạn |
|---|---|---|
| [Cổng HTTPS](runtime/edge.mjs) và React | Build thật, TLS, định tuyến cùng nguồn, 2 API thường trực. Đã tăng lên 4, 6 rồi trả về 2 và kiểm tra lại | Chỉ lắng nghe trên 127.0.0.1. Chứng thư tự ký được ghim trong trình duyệt thử. API nội bộ trên loopback dùng HTTP |
| [OIDC](runtime/identity.mjs) và [kho phiên](runtime/store.mjs) | Bảy tài khoản qua trang đăng nhập, mã ủy quyền, PKCE, khóa ký, xác minh token ở API. Phiên issuer lưu SQLite | Issuer thử của máy này. Chưa kết nối IdP, quản lý bí mật hay quy trình luân chuyển khóa của tổ chức |
| [PostgreSQL và worker](runtime/stack.py) | Cụm PostgreSQL 15.14 riêng, schema 0012, SCRAM, phân quyền API, observer, dọn phiên, snapshot, biên tập. Hai cụm 16 và 18 riêng cho kiểm thử tự động | Cùng máy vật lý. Chưa kiểm thử mất máy, chuyển vùng, HA hay tải thật |
| Mô hình | B1 URL, B3 URL và HTML. Kiểm hash, khóa gói 016 `RESEARCH_ONLY` ở chế độ replay | Chưa được duyệt phục vụ sản xuất. Không đánh giá độ chính xác trên dữ liệu kiểm thử cuối |
| Kho nội dung | Ba tài khoản tách quyền nhập nguồn thử, tạo nháp, duyệt và phát hành vào DB riêng. Cùng một bản KB ghim cho cả hai API | Tự động hóa ba vai trò trên một máy. Đây là một nguồn tổng hợp nội bộ, chưa có người duyệt độc lập. 22 nguồn cách ly giữ nguyên |
| T032/T033 | Chạy tiến trình tạo thẻ và đọc lịch công việc với quyền riêng. Không lỗi. Không có thẻ mới trong lượt cuối | Không có nguồn công khai nào được cho phép trong cấu hình thử. Chưa đo thu thập từ bên ngoài |
| Gemini | Không có lệnh gửi, không có dòng đặt chỗ, không có chi phí phát sinh qua luồng thử | Chưa chạy Gemini trực tiếp trong lần kiểm V1 này. Không tính số 0 này vào chất lượng, độ trễ hay giá của nhà cung cấp |

Không tìm thấy DSN, issuer, địa chỉ staging, đường dẫn gói phục vụ hoặc cấu hình triển khai được chỉ định cho môi trường bên ngoài máy. Cụm này dùng dữ liệu tổng hợp với tài khoản được tạo riêng. Không thay cấu hình PostgreSQL mặc định, không cài chứng thư gốc vào Windows.

## 2. Agent, ngữ cảnh và căn cứ

[ContextPanel](overlay/frontend/src/features/verification/ContextPanel.tsx) dùng [Web Worker](runtime/worker.mjs) để chạy [bộ đọc cục bộ](overlay/src/phisinglenai/agents/local_input.py). Người dùng chọn nhóm trước. Mỗi câu chỉ tạo tối đa một thay đổi dựa trên trạng thái vừa đọc. Trình duyệt hiển thị đề xuất và giá trị cũ. Chỉ xác nhận mới thay đổi dữ kiện. Dữ kiện chưa ánh xạ không được tính như sự kiện rủi ro. Trường hợp không chắc, hết hạn hoặc không nạp được worker có đường chọn thủ công.

[Kiểm tra qua HTTPS](runtime/probe.mjs) đã xác nhận chín lượt liên tiếp. Câu chứa chỉ thị bỏ qua quy tắc kèm mã thử bị chặn trước khi tạo đề xuất. Không phát hiện dấu thử trong request đã theo dõi, localStorage, sessionStorage hoặc bốn bảng trace, audit, event, proposal. Lỗi tải worker được tạo chủ động, giao diện giữ được đường chọn tay. Độ rộng đã kiểm là 1.280, 390 và 360 px. Không dùng kết quả này để đảm bảo mọi kiểu câu hoặc mọi trường hợp lộ dữ liệu đều đã được nhận diện.

| Nhóm | Thêm, sửa, rút qua trình duyệt | Mã đã xác nhận và đối chiếu tư vấn qua API |
|---|---|---|
| JOB | Đã ứng nửa cọc → chưa chuyển → rút | UNPAID, PART_PAID, CHANGED, SAME |
| INVEST | Chưa ghi có → đã về ngân hàng → rút | DISPLAY, CREDITED, FEE_EXTRA, FEE_DEDUCT |
| RECOVERY | Chưa cấp quyền → đã cấp → rút | FEE_UNPAID, FEE_SENT, ACCESS_DENIED, ACCESS_GIVEN |

**12/12** mã đơn lẻ khớp nguyên văn hướng dẫn và đúng mã mục của bản đang ghim khi các câu rủi ro đều được trả lời NO. Ca UNKNOWN trả hướng dẫn chung. Ba câu là thúc ép, yêu cầu mật khẩu hoặc mã xác thực, và cài ứng dụng. [Quy tắc chọn hướng dẫn](context_advice.txt) tránh buộc câu đã nộp cọc hoặc chưa bị ghi có vào một sự kiện YES sai nghĩa. Đường YES và các điều kiện thu hồi, kiểm soát RAG, thời hạn, nguồn và phân quyền vẫn nằm ở dịch vụ quản lý.

| Sáu tình huống bổ sung | Kết quả sau khi đọc lại |
|---|---|
| JOB đổi PART_PAID thành UNPAID | Một hướng dẫn UNPAID, không còn tham chiếu PART_PAID |
| INVEST rút FEE_EXTRA | Hướng dẫn chung, 0 dẫn chiếu cũ |
| RECOVERY cùng sự việc, vừa trả phí vừa cấp quyền | Đủ hai hướng dẫn, hai dẫn chiếu theo thứ tự trường |
| Ghép JOB với INVEST | Hướng dẫn chung, 0 dẫn chiếu lẫn nhóm |
| Chỉ có dữ kiện đối tượng B | Không áp dụng mẫu của A |
| Hai mã cùng nhóm nhưng thuộc hai đối tượng A và B | Không trộn hai sự việc |

Đã gửi lại cả 11 lệnh xác nhận của sáu ca này với cùng mã yêu cầu. Tất cả trả lại biên nhận cũ, revision không tăng lần hai và P1 giữ nguyên. Đây là kiểm thử hợp đồng trên dữ liệu có đáp án xác định. Chưa có cơ sở coi kết quả 12/12 là độ chính xác ngôn ngữ hay tỷ lệ tư vấn đúng trong cộng đồng.

## 3. Kết quả toàn hệ thống

| Bài chạy | Kết quả |
|---|---|
| [Kiểm tra ghép](test_assembly.py) | 2/2, có kiểm tệp thay đổi ngoài quy trình và đầu vào chồng lấn |
| PostgreSQL 16 | 845 đạt trong 182,95 giây. Đủ 60/60 thao tác HTTP và 26/26 kịch bản |
| PostgreSQL 18 | 845 đạt trong 215,30 giây. Đủ 60/60 thao tác HTTP và 26/26 kịch bản |
| Frontend | OpenAPI, TypeScript, 34/34 Node, build và kiểm tra tách demo đạt |
| Trình duyệt | Hai bài web user/Admin trong 94,98 giây, một bài XAI trong 29,82 giây. Axe đạt ở 31 màn hình user, 20 Admin và 6 XAI |
| Thu hồi nguồn giữa 2 API | 20/20 chặn ngay lần đọc đầu tiên trên mỗi phiên bản DB. p95 sau thu hồi 21,26 ms trên 16 và 16,25 ms trên 18. Không gửi LLM |
| Trace và audit | Mỗi cụm có 20 tra cứu hợp lệ, 20 từ chối và 40 audit. Duyệt đủ 2.000 trace trên 20 trang, có cờ thiếu dữ liệu, tìm chính xác được mục ngoài giới hạn, làm mới thấy 2.002 |
| Kiểm mã | Ruff đạt. Kiểm cú pháp Node đạt. npm audit phụ thuộc chạy của dịch vụ HTTPS báo 0 lỗ hổng trong lượt kiểm |

Hai lượt pytest chạy lại cùng bộ ca trên hai bản DB. So với mốc 834, thêm 11 ca mỗi lượt gồm 10 ca nhập liệu và một ca đối chứng native. Cảnh báo Starlette về sử dụng httpx trong TestClient vẫn còn. Chưa thay dependency khi chưa kiểm tương thích. Node 22.19 cũng báo SQLite còn ở trạng thái thử nghiệm.

### XAI và điểm

Đã kiểm 12 cặp tổng hợp, 24 đánh giá và 24 trace. Sai số so với điểm tham chiếu không vượt 0,000001. B1 có 4 và B3 có 3 lượt VERIFY. Có 170/170 yêu cầu nhận đủ biên nhận trong bài replay tích hợp. Đối chiếu kết quả trên DB và kết quả trả qua HTTPS cho cùng 12 cặp.

| Tuyến | Có căn cứ trực tiếp | Phần còn lại |
|---|---|---|
| B1 | 44/54 | 10 `HASHED_GROUP` của `host_path_ngrams`. Nhóm đặc trưng đã băm không cho phép chỉ ra duy nhất một đoạn ký tự gốc |
| B3 | 54/60 | 6 `NO_DENOMINATOR` của `external_link_ratio`. Thiếu liên kết làm mẫu số nên không gán locator cho tỷ lệ |

Tổng cộng **98/114** tín hiệu có căn cứ trực tiếp. Không có dẫn chiếu sai. Một trong 12 ca B1 ở trạng thái DEGRADED vì thiếu bằng chứng kiểm được. Không tạo E-ID giả để tăng tỷ lệ. Con số 98/114 đo khả năng truy ngược đặc trưng mô hình, tách biệt với 12/12 mục tư vấn KB.

### Monitoring trên cụm đang chạy

- Đã đi từ OIDC đến dashboard, AgentOps, danh sách trace, chi tiết rồi Sự cố. Kiểm 18 phản hồi từ chối có chủ đích, gồm truy cập chéo chủ phiên và phiếu sai quyền. Một trace có 11 giai đoạn, được lọc, có bản ghi audit. Phiếu cấp cho bài thử đã bị thu hồi. Không có lượt gửi Gemini.
- Observer đã tự phát hiện **P95_B1 mức P1**, giao cho ML_ENGINEER, giá trị ghi nhận 239 ms, cỡ mẫu 218. Đã thấy sự cố OPEN trong cả API lẫn giao diện Admin. Đây là số liệu cửa sổ của collector. Không tự đóng sự cố khi thiếu mẫu mới. Không gửi thông báo tới cá nhân hoặc hệ thống bên ngoài.
- Bảo trì cuối đã áp dụng 20 cập nhật, bỏ qua 51 sự kiện cũ, không còn chờ, bị chặn hoặc lỗi. Trong bản phục hồi tạm, hai tín hiệu P0 thử trùng chỉ mở một sự cố cho RELEASER. Không ghi biến cố giả vào DB đang phục vụ.

## 4. Hiệu năng

[Hàm duyệt cây native](runtime/trees.c) thay phần duyệt rừng và tính đóng góp TreeSHAP khi được bật. [Bộ nạp](overlay/src/phisinglenai/inference/replay_native.py) kiểm hash, kiểu, kích thước và thời hạn. [Đối chứng](overlay/tests/unit/test_v1_input.py) kiểm cùng điểm rừng và chênh lệch đóng góp tối đa 1e-10 trên 12 đầu vào tham chiếu, một điểm nền và 16 vector bổ sung. Không huấn luyện lại, không bỏ bước giải thích hay lưu kết quả riêng tư giữa các lượt.

Các số sau là p95 tính bằng ms. Mỗi ô gồm 60 lần phân tích sau bước làm nóng. Thứ tự trong từng cột là mức đồng thời **1 / 10 / 30**. Mục tiêu B1 ≤ 150 ms và B3 ≤ 500 ms. Các lượt đi qua HTTPS, cụm tích hợp và bài tải riêng có đường truyền và hoạt động nền khác nhau.

| Môi trường | B1 | B3 |
|---|---|---|
| PG16, toàn bộ test | 39,76 / 229,81 / 438,33 | 49,63 / 147,81 / 425,29 |
| PG18, toàn bộ test có chạy trình duyệt cùng lúc | 40,51 / 224,01 / 398,42 | 99,35 / 176,29 / 525,54 |
| PG18, chạy riêng NumPy | 80,34 / 296,38 / 686,09 | 43,57 / 105,65 / 379,03 |
| PG18, chạy riêng native | 76,98 / 159,86 / 292,51 | 41,58 / 108,65 / 370,48 |
| PG16, chạy riêng native | 70,02 / 149,91 / 340,97 | 46,75 / 107,02 / 357,71 |
| HTTPS PG15, 2 tiến trình | 35,91 / 109,58 / 326,02 | 52,03 / 118,78 / 399,97 |
| HTTPS PG15, 4 tiến trình | 52,73 / 168,11 / 440,83 | 54,68 / 106,70 / 520,16 |
| HTTPS PG15, 6 tiến trình | 36,34 / 141,93 / 359,59 | 50,48 / 102,82 / 395,19 |

Trên PG18 chạy riêng, p95 B1 giảm 46,1% khi đồng thời 10 và 57,4% khi đồng thời 30. Phép so sánh chỉ có một lượt mỗi cấu hình. B1 vẫn vượt mục tiêu khi đồng thời 30. B3 vượt mục tiêu ở hai lượt trong bảng. Đã trả máy về 2 tiến trình sau khi 1.080/1.080 yêu cầu đo qua HTTPS trả thành công và khớp điểm. Cấu hình này có p95 B1 thấp nhất trong ba lượt HTTPS. Không suy ra năng lực tối đa từ 60 yêu cầu. HTML thử chỉ 31–43 byte.

## 5. Phục hồi và những lỗi đã xử lý

- Lần đầu issuer từ chối trường `key_ops` trong khóa ký. Đã chuẩn hóa bộ tạo khóa, thay khóa thử, xóa log khởi tạo có chi tiết nhạy cảm trong thư mục riêng và giới hạn nội dung lỗi. Đổi chính sách referrer trang đăng nhập về cùng nguồn để trình duyệt gửi đúng Origin khi xác minh POST. Giữ kiểm CSRF và nguồn gửi.
- Các lần kiểm sẵn sàng trước khi có KB trả 503 đúng trạng thái. Sau lần phát hành đầu, một yêu cầu phân tích bị 503 do phải nạp B1 trong giới hạn xử lý yêu cầu. `bootstrap` hiện nạp nóng sau khi có bản KB, đọc readiness và kiểm cả hai mô hình. Đã chạy lại sau khi dừng và mở cụm.
- Nếu dữ kiện chi tiết chưa ánh xạ, không tự suy ra tín hiệu rủi ro. Đã kiểm tình huống thay, rút và trộn sự việc ở phần 2. Có đường thủ công khi trình đọc bị lỗi mạng.
- Phục hồi vào database tạm riêng, cùng cụm. 23/23 nhóm so khớp, không vi phạm điều kiện chặn. Đọc lại và kiểm digest 876 đối tượng, 2 mô hình, 1 nguồn thử. Đối chiếu số dòng của 27.611 trace event, 160 audit, 135 sự kiện ngữ cảnh, 86 lời khuyên. Các số đếm này là dữ liệu tích lũy qua nhiều lượt chạy.
- Đo được 1,029 giây cho bước dump và sao tệp, 5,371 giây cho phục hồi và kiểm. Thử thay đổi dữ liệu thu thập trong bản sao khiến cổng chuyển BLOCKED. Bản sao tạm đã được dọn. Chưa đo phục hồi sau mất máy, bản sao lưu ngoài máy, SQLite của issuer hay phục hồi khóa. Thời gian này chưa thể dùng làm cam kết RPO/RTO.

## 6. Việc còn thiếu trước khi phát hành

| Phần | Cần có để kết luận |
|---|---|
| Hạ tầng đích | Cấu hình staging thực, chứng thư và IdP của tổ chức, endpoint DB và lưu trữ, thông báo vận hành, quyền tài khoản. Kiểm lại đăng nhập, quyền, dọn dữ liệu, phục hồi và cảnh báo trên chính môi trường này |
| T029, T031, T037 | Gán đôi và phân xử độc lập 100 mẫu, đo trên bộ Việt Nam tách nhóm, xác nhận chỉ số và XAI. Chỉ thử shadow khi đủ điều kiện ML. Không phục vụ gói nghiên cứu ra ngoài |
| KB và Agent | Duyệt nội dung, quyền sử dụng và điều kiện áp dụng từng nguồn. Kiểm chứng 5 nghĩa vụ chưa có căn cứ trực tiếp. [Mốc 8.2](report.md) còn 106/480 hội thoại chưa đạt, trong đó 44 JOB, 38 INVEST, 24 RECOVERY. 187/480 đạt cả hành động và căn cứ trực tiếp. Chưa có đánh giá mới thay các số này |
| Độ trễ | Giữ sự cố B1 mở. Tách thời gian chờ connection, giao dịch và ghi trace trong môi trường đích. Đo lại ít nhất 15 phút mỗi mức sau làm nóng, URL và HTML theo phân bố đại diện. Chỉ đóng sau khi có bằng chứng xử lý và đủ các cửa sổ khỏe |
| T039 và U04 | Cần phiên kiểm bằng trình đọc màn hình, ghi trình duyệt, phiên bản và người quan sát. Người trực độc lập phải tìm đúng bước và phiên bản trong 120 giây ở ít nhất 19/20 ca, không vượt quyền. Kiểm axe, trình duyệt và tài khoản tự động chưa đáp ứng hai nghĩa vụ này |
| Độ bền và RAG | Diễn tập mất DB, hết dung lượng, áp sổ xóa sau backup, kiểm hết hạn qua toàn bộ cache đích và đối chiếu từng tổ hợp lỗi F01–F25. Cần Recall@5 trên bộ độc lập và kiểm việc chạy lịch với nguồn được phép |
| Git và CI | Bản ghép dùng commit phụ thuộc cục bộ. Cần CI trên đúng mã tích hợp khi được phép. Không có thao tác merge hoặc phát hành trong lượt này |

Đối chiếu [danh sách task của bản lắp](../artifacts/runs/app/docs/specs/002-hax-postgresql-handover/tasks.md), [kế hoạch tích hợp](../artifacts/runs/app/docs/KE_HOACH_TICH_HOP.md) và [biên bản nghiệm thu](../artifacts/runs/app/reports/handover-acceptance.md) sau khi chạy trình lắp. Để dừng thử, dùng `stack.py stop` theo [hướng dẫn](runtime/README.md). Quay lại mã trước bằng cách dùng mốc ghim cũ trong một vùng dựng riêng, giữ nguyên DB và bí mật của người dùng.

**Cách đọc tài liệu cũ.** Biên bản HAX có đoạn ghi 5 thao tác còn thiếu từ mốc trước. Số liệu hiện tại lấy từ ma trận HTTP trên bản ghép sau T032 và T033, xác nhận đủ 60 thao tác có phản hồi thành công, 0 thao tác hoãn. Ma trận không chứng minh tất cả tổ hợp lỗi đã được diễn tập ở staging.
