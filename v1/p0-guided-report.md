# V1 · B1, câu hỏi sau xác nhận, RAG và tải Gemini

[Đặc tả](spec.md) · [Hướng dẫn chạy lại](runtime/README.md) · [Kết quả toàn hệ thống](p0-guided-evidence.json) · [Tải, nguồn, trace và khôi phục](p0-guided-live.json) · [Mốc trước](p0-app-report.md)

Ngày 29/12/2026 theo đồng hồ máy. Nhánh `feature/integration-v1` tiếp nối `6e3eadf59965`, đích dự kiến `develop@3427da227d87`. Các phần ghép chung vì câu hỏi, nội dung KB và kết quả đo phải dùng cùng phiên bản đang chạy. Không merge, push hoặc mở PR. Giữ nguyên bộ 8.2. Không mở 8.3, không train hay chạy tập test cuối ML.

**Chưa đạt điều kiện phát hành**. Bản lắp 589 tệp, SHA-256 `c36cf0c075ecdd7fbed159b34bebb61572ef135517a3cd8ea77ea2324fd91fe4`. Chạy trên Windows, 6 nhân vật lý, 12 luồng logic, PostgreSQL 15, OIDC, TLS, React và sáu tiến trình API cục bộ. Dữ liệu người dùng và URL đều tổng hợp. B1 và B3 vẫn là `RESEARCH_ONLY`. Gemini được gọi qua mạng thật.

## 1. Agent phải nhớ người dùng đã xác nhận điều gì

Lỗi cũ nằm giữa hai phần của hệ thống. Context P0 lưu mã trong DB. M7 vẫn chỉ chọn trong ba câu hỏi rủi ro và giữ câu cũ nếu chưa có câu trả lời có cấu trúc. Các mã độc lập không tạo ra câu trả lời rủi ro nên M7 không biết khi nào phải đổi câu. M9 còn yêu cầu toàn bộ câu cấu trúc đã trả lời NO mới dùng được hướng dẫn riêng.

[Bộ chọn](overlay/src/phisinglenai/agents/guided.py) đọc lại thông tin đã xác nhận trên đúng phiên và release. [Giao diện](overlay/frontend/src/features/verification/ContextPanel.tsx) hiển thị tư vấn ngay nếu đủ căn cứ. Câu bổ sung chỉ dành cho phần còn thiếu. Chọn một đáp án là mở xem trước. Chỉ sau khi đồng ý mới ghi vào DB. Có thể sửa, rút hoặc dừng mà không tạo câu trả lời rủi ro giả.

| Đã xác nhận | Hỏi điều gì tiếp theo | Lựa chọn cụ thể |
|---|---|---|
| JOB · Đã nộp một phần tiền cọc | Bên nhận có đổi không | Vẫn như cũ hoặc đã thay đổi |
| JOB · Bên nhận vẫn như cũ | Mức cọc đã nộp | Chưa nộp hoặc nộp một phần |
| INVEST · Chỉ thấy số dư trên sàn | Họ thu phí bằng cách nào | Yêu cầu nộp riêng hoặc trừ trong khoản rút |
| INVEST · Phí trừ trong khoản rút | Đã kiểm tra khoản tiền ở đâu | Trên sàn hoặc tài khoản ngân hàng |
| RECOVERY · Đã trả phí hỗ trợ | Đã cho điều khiển máy chưa | Đã cho hoặc chưa cho |
| RECOVERY · Chưa cấp quyền | Đã trả phí hỗ trợ chưa | Đã trả hoặc chưa trả |

Mỗi câu đều có cách kết thúc khi chưa rõ hoặc tình huống khác. Đã đủ hai phần thì không hiện thêm câu. Rút một phần thì không tự hỏi lại phần đó. Hệ thống vẫn cho bổ sung lại chủ động. Khi gộp hai chủ đề hoặc trộn hai đối tượng, giữ hướng dẫn chung. Không tự ghi đè YES hoặc UNKNOWN của M7.

### Kết quả ngữ nghĩa và hành động

| Phép kiểm | JOB | INVEST | RECOVERY | Chung |
|---|---:|---:|---:|---:|
| Đọc câu mới có một mã đã xác nhận, bản trước | 12/16 | 14/16 | 14/16 | 40/48 |
| Cùng đầu vào, bản V1 mới | 16/16 | 16/16 | 16/16 | 48/48 |
| Hiểu đúng và chọn đúng hành động, 8.2 cũ | 104/160 | 116/160 | 131/160 | 351/480 |
| Yêu cầu làm rõ trong bộ 8.2 cũ | 45 | 30 | 26 | 101 |

[48 ca có chủ đích](runtime/guided_eval.py) kiểm một câu mới sau một xác nhận, gồm 24 ca cần thay đổi và 24 ca phải giữ nguyên. Đối chứng bằng mã nguồn đã khóa hash của commit trước. Bản cũ bỏ sót bốn đề xuất và gán nhầm bốn đề xuất. Bản mới khớp hết 48, tăng 16,7 điểm phần trăm **trên bộ hồi quy này**. Đây là những câu do người triển khai chọn để kiểm lỗi, có trùng kiểm thử đơn vị. Không suy rộng thành độ chính xác trên người dùng mới.

[Hồi quy 240 nhóm cũ](runtime/rag_replay.py) có 480 hội thoại, chấm lượt cuối với nhãn và tiêu chí 8.2. Đây là kết quả của Agent 8.2 đứng riêng, không có xác nhận tay, không chạy bộ chọn mới trên toàn hội thoại. Đúng cả ngữ cảnh và hành động 73,13%. Khi có mã đúng, thu được 1.920/1.920 vị trí nguồn cũ cần tìm. Khi dùng dự đoán nội bộ thu được 1.452/1.920, và 178/480 vừa đúng vừa có đủ căn cứ trực tiếp theo tiêu chí cũ. Không thay nhãn cũ sau khi đổi câu tư vấn.

Trên HTTPS, 12/12 mã trả đúng cặp lựa chọn còn thiếu, hướng dẫn, tham chiếu và P1. Kiểm sáu tình huống sửa, rút, đủ hai ý, lẫn nhóm, khác đối tượng và trộn đối tượng. Từ chối 409 với câu đã cũ, câu nhị phân sai loại hoặc sai revision. Gửi lại lệnh hoàn tất không tạo thêm lượt. Giao diện đã qua chuỗi chín lần bổ sung, sửa và rút, thử lỗi Web Worker, xác nhận tay `PART_PAID → CHANGED` rồi dừng. Một phiên khác chọn `SAME`, từ chối suy diễn “chưa chuyển nốt” và “chưa xác nhận là đã trả”, sau đó chấp nhận đề xuất `PART_PAID` từ “tui cọc phân nửa rồi á”. Phép kiểm không làm tăng sổ gọi LLM.

**Giới hạn cần phát triển** gồm nộp đủ cọc, nhiều lần nộp và hoàn cọc, người khác nộp hộ, phân biệt nhiều vụ trong cùng câu, các chủ đề ngoài ba nhóm, và cách chuyển từ hướng dẫn chung sang đúng sự việc khi thông tin đang mâu thuẫn. Chưa có đánh giá độc lập mới về luồng này. Các trường mở rộng của phiên hiện thuộc bản lắp V1. Cần chốt hợp đồng API chính trước tích hợp chung.

## 2. Năm bước RAG được sửa

[Hồ sơ từng câu](overlay/src/phisinglenai/agents/v1_decisions.json) · [Kiểm tra bản lưu](runtime/rag_check.py) · [Trang duyệt nguồn](overlay/frontend/src/features/admin/ReferenceCheck.tsx)

Nội dung cũ có 19 bước được hỗ trợ trực tiếp, bốn bước tổng hợp và một bước có điều kiện. Đã viết lại năm câu ở bốn mã, giữ các đoạn cũ và cách chấm cũ. Bản mới `v1-local-a137f3153d761def` ghim nội dung theo hash. Reviewer xem được câu mới, đường dẫn, khối, khoảng câu và SHA-256. Chỉ số câu trong bảng dưới bắt đầu từ 1 như giao diện. Đối chiếu cụ thể theo các nguồn sau.

| Hành động | Giới hạn của tư vấn mới | Bản lưu và vị trí |
|---|---|---|
| FEE_DEDUCT.terms | Đối chiếu phí với xác nhận giao dịch và sao kê, hỏi lại nếu chưa rõ | [Investor.gov](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/updated), khối 82 câu 2–3 |
| FEE_DEDUCT.limit | Chỉ cảnh báo ngừng chuyển thêm nếu có yêu cầu nộp riêng để mở rút | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html), khối 1 câu 17 |
| SAME.limit | Xác minh vị trí và người tuyển trực tiếp qua kênh chính thức | [Công an Cần Thơ về tuyển dụng](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-nup-bong-tuyen-dung-chay-viec-11350.html), khối 1 câu 19 |
| FEE_UNPAID.separate | Cảnh báo lừa tiếp bằng lời hứa lấy lại tiền, giữ riêng trạng thái chưa trả phí | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html), khối 1 câu 13–15 |
| FEE_SENT.records | Giữ chứng từ, thông tin bên nhận và nội dung trao đổi | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html), khối 1 câu 22 |

Đã kiểm 29 tệp, liên kết 27 tệp vào hồ sơ 12 mục, 24/24 bước có đoạn trực tiếp ở mức `DIRECT_DRAFT`. Cả 13 kiểm thử sai lệch đều bị chặn. Trang duyệt từ chối bốn truy cập không đủ quyền. Dữ liệu công khai vẫn ở `REVIEW_ONLY`. Người dùng thử nhận tham chiếu `ITEM` thuộc KB thử, không tự động nhận trang web chưa duyệt. Cần người duyệt độc lập kiểm tra phạm vi từng câu, quyền sử dụng nguồn, tính còn hiệu lực và quy trình thu hồi trước phát hành.

## 3. Vì sao B1 còn vượt 150 ms

[Đo từng tiến trình](overlay/tests/latency_probe.py) · [Đo PostgreSQL trên cụm HTTPS](runtime/live_waits.py) · [Ghép trace theo tải](runtime/latency_summary.py) · [Tối ưu khi lắp](optimize.py)

Có hai phần đã đo được. Bản ban đầu chờ lấy kết nối nhiều lần. Sau khi bỏ phần lớn thời gian chờ này, tổng thời gian xử lý đồng thời trong API và PostgreSQL vẫn vượt ngân sách. Chưa thể gán toàn bộ phần còn lại cho một truy vấn, khóa hay phép suy luận duy nhất.

### Thử thay từng cấu hình

Mỗi ô thời gian là ms. Cột chờ pool là trung bình cộng dồn trên mỗi yêu cầu tải 30. Cột SQL đếm lệnh đã đi qua hook SQLAlchemy, chưa tính lệnh trực tiếp từ psycopg, ping, commit và rollback. Mỗi dòng có 60 yêu cầu mỗi mức B1. Đây là bài có gắn bộ đo trên PG18.

| Tiến trình × kết nối | Danh tính thử | Lệnh SQL | p95 ×1 | p95 ×10 | p95 ×30 | Chờ pool ×30 |
|---|---:|---:|---:|---:|---:|---:|
| 2 × 5 ban đầu | 1 | 29 | 48,79 | 209,71 | 433,45 | 190,99 |
| 2 × 5 ban đầu | 30 | 29 | 56,17 | 173,92 | 452,25 | 205,21 |
| 2 × 16 nạp trước | 30 | 29 | 48,39 | 121,84 | 347,08 | 0,19 |
| 4 × 8 nạp trước | 30 | 29 | 44,48 | 112,87 | 385,98 | 2,16 |
| 6 × 5 sau gộp truy vấn, kèm đo PG | 30 | 27 | 36,71 | 104,27 | 331,51 | 4,04 |

Hai lượt đầu chạy trước khi bổ sung trường số danh tính vào kết quả, nên `accounts` trong JSON là null. Số 1 và 30 lấy từ cấu hình lúc chạy. Tách tài khoản vẫn tái hiện lỗi. Mỗi yêu cầu mượn kết nối tám lần. Tăng từ 5 lên 16 và khởi tạo trước làm giảm chờ pool từ 205,21 xuống 0,19 ms. Tuy vậy thời gian phía client chờ hoàn tất lệnh SQL trung bình tăng từ 76 lên 161 ms. Công việc dồn sang các truy vấn đồng thời. Không nên tiếp tục tăng pool chỉ dựa vào p95.

Bản chạy dùng sáu API, tám kết nối mỗi API, nạp trước cả dạng đọc và khóa của truy vấn chọn gói. Gom phần đọc lại bằng chứng và nhãn vào cùng snapshot với manifest. Giữ kiểm tra quyền, quota, khóa phiên bản, nguồn, hạn dùng, thứ tự nhãn, hash, niêm phong, commit và đọc lại. Chỉ giữ cấu trúc lệnh, không giữ tham số hoặc kết quả người dùng. Đã loại thử nghiệm ép dùng kế hoạch chung vì không thấy lợi ích ổn định. Client thử HTTP loại bỏ socket rỗi trước thời hạn đóng một giây của Uvicorn. Không tự gửi lại POST thất bại.

### Kết quả không gắn bộ đo chi tiết

Các số dưới đây là p95 từ khi client gửi đến khi đọc xong JSON. Mỗi mức 60 lượt khác idempotency key, sau 12 lượt làm nóng mỗi chế độ. PG16/18 là HTTP với 30 danh tính phân bố trên lượt thử, cụm tạm có `-F` và `jit=off`. PG15 là HTTPS với một tài khoản thử, nhiều phiên, fsync bật. Không dùng chênh lệch giữa các cấu hình này để suy ra hiệu quả riêng của phiên bản PostgreSQL.

| Môi trường | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 |
|---|---:|---:|---:|---:|---:|---:|
| PG16 tích hợp | 46,83 | 109,00 | 180,12 | 63,50 | 87,25 | 202,37 |
| PG18 tích hợp | 75,85 | 130,64 | 190,84 | 70,77 | 120,86 | 276,01 |
| HTTPS PG15 lượt 1 | 85,98 | 565,05 | 1.067,28 | 117,34 | 192,31 | 651,28 |
| HTTPS PG15 lượt 2 | 67,74 | 167,24 | 387,76 | 93,89 | 147,65 | 508,96 |
| HTTPS PG15 lượt 3 | 59,27 | 142,86 | 533,93 | 74,10 | 135,39 | 486,60 |
| HTTPS PG15 lượt 4 sau cập nhật thống kê | 36,32 | 80,66 | 358,49 | 58,18 | 100,29 | 422,89 |
| HTTPS PG15 mở sẵn socket, đo riêng | 77,59 | 111,32 | 439,64 | 99,83 | 135,77 | 466,41 |

Ở bốn lượt HTTPS thông thường, B1 đạt 150 ms cả bốn lần ở tải 1, hai lần ở tải 10, chưa lần nào ở tải 30. Trung vị của bốn p95 ở tải 10 và 30 là 155,05 và 460,85 ms. B3 đạt ngưỡng 500 ms hai trong bốn lần ở tải 30. Tải dashboard SUPPORT ở 10 tài khoản lần lượt 983,21 và 1.236,61 ms trên PG16 và PG18. Cần theo dõi hồi quy dashboard so với biên bản trước.

### Bằng chứng về phần chậm còn lại

- Mỗi lượt ghép 192 trace B1, gồm 12 lượt làm nóng và ba nhóm 60. Khớp thời gian trung bình của nhiều mốc trước khi chấm. p95 phía server ở tải 30 cho bốn lượt lần lượt 953, 343, 485 và 313 ms. Đo riêng mở sẵn toàn bộ socket cho 422 ms phía server, còn client mất 439,64 ms. Trong cả 60 yêu cầu đó, thời gian từ trước khi gửi đến ghi xong có p95 5,42 ms. Chỉ tối ưu TLS sẽ không đủ.
- Xét trung bình của sáu yêu cầu có thời gian server dài nhất tại tải 30. Lượt 1 mất 748,38 ms từ định tuyến đến mốc ghi kết quả, lượt 3 mất 295,60 ms ở cùng đoạn. Lượt 2 mất 115,65 ms ở kiểm bằng chứng. Lượt 4 mất 88,90 ms ở suy luận, 102,60 ms ở bằng chứng và 57,12 ms ở kiểm truy cập. Thời gian mốc bao gồm chờ được lập lịch. Không đồng nhất với CPU thuần hoặc thời gian một lệnh SQL.
- Lượt lấy mẫu PG15 riêng có 95 lần thăm dò thấy hoạt động ở tải 30, tổng 1.540 quan sát tiến trình DB. Trong đó 1.155 quan sát là đang chạy không báo sự kiện chờ và 257 là đang trong giao dịch, chờ client gửi lệnh. Nhóm đang chạy gồm 376 liên quan quyền, 325 liên quan triển khai, 291 liên quan ghi. Có chờ ghi WAL và khóa nội bộ ngắn theo tần suất lấy mẫu. Không quan sát được chờ khóa dòng kéo dài. Lấy mẫu không loại trừ chờ ngắn giữa hai lần đo.
- Trên PG18 với sáu API, mức sử dụng CPU mỗi API trong cửa sổ tải 30 khoảng 0,68–1,00 lõi. Trên PG15 có cạnh tranh tài nguyên từ tiến trình nền của máy. Không có đối chứng cô lập để quy lỗi cho riêng phần mềm nền. Không thay đổi bảo vệ của máy.
- [Thử cập nhật thống kê](runtime/plan_stats.py) cho 11 bảng chưa có thống kê. Đo 100 bộ ba lần kiểm deployment trước và sau, p50 4,011 → 4,037 ms và p95 5,148 → 5,282 ms. Không chứng minh được cải thiện. Lượt HTTPS số 4 nhanh hơn cũng chưa chứng minh quan hệ nhân quả.

**P0 còn lại** là giảm các lần qua lại giữa API và DB ở phần xác thực, ghi và đọc lại, đo CPU theo tiến trình ở cả API và DB trên máy cô lập, rồi chạy tải ổn định dài hơn với nhiều danh tính qua HTTPS. Phải giữ kiểm thu hồi quyền và kiểm lại phiên bản ngay trước commit. Tách đo chi phí lập lịch, ghi WAL, lấy bằng chứng và thời gian SQL thực thi phía DB. Chưa đủ căn cứ để đóng cảnh báo P95_B1.

## 4. Gemini 3.5 Flash-Lite

[Bộ thử giao diện và tải](runtime/probe.mjs) · [Gateway](overlay/src/phisinglenai/agents/gemini_explain.py) · [Đối chiếu sổ DB](runtime/stack.py)

Mô hình `gemini-3.5-flash-lite` chỉ chọn cách trình bày EXPLAIN từ hành động, cờ và số lượng bằng chứng đã kiểm. Không gửi URL, HTML, câu tự do, tên người dùng hay nội dung KB. Các lượt đồng thời là các lần trả lời cuối của những assessment độc lập, cùng một tài khoản thử. Độ trễ tính từ lúc gửi câu trả lời cuối, không gồm đăng nhập hoặc các lượt tạo dữ liệu trước đó.

| Đồng thời | Phiên | Gửi thật | Thành công | Hướng dẫn chung | p50 client | p95 client |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 2 | 2 | 0 | 792 | 954 |
| 2 | 4 | 4 | 4 | 0 | 1.095 | 3.528 |
| 4 | 8 | 8 | 8 | 0 | 1.338 | 1.762 |
| 10 | 10 | 10 | 10 | 0 | 1.024 | 1.439 |
| 30 | 30 | 12 | 12 | 18 | 532 | 1.600 |

- Ba mức đầu chạy trên hai API trước khi đổi KB, tổng 1.063 token. Hai mức còn lại chạy trên bản mới sáu API, lần lượt 745 và 909 token. Tổng 54 phiên tải, 36 lượt thật, 2.717 token. Thêm một lượt React 72 token, 672 ms ở gateway, kiểm bốn trích dẫn, đọc lại và gửi lại cùng khóa. Tổng đợt này **37 lượt thực, 2.789 token**. Ba lượt có từ trước, nên toàn bộ DB ghi nhận 40 lượt đã gửi và 3.020 token.
- Ở tải 30, hai chỗ mỗi API cho phép tối đa 12 yêu cầu đồng thời. 18 lượt trả GENERAL với `CANCELLED` trước khi gửi. Tỷ lệ nhận giải thích là 40%. 12/12 lượt đã ra ngoài trả về hợp lệ, p95 gateway 1.422 ms. p50 client gồm cả trả lời chung nhanh, không đại diện cho tốc độ Gemini. Chưa kiểm 30 lượt đồng thời tại nhà cung cấp.
- Đã đối chiếu đồng ý tài khoản và từng assessment, P1 bất biến, E-ID hợp lệ, phản hồi lưu đúng và đồng ý được trả về tắt. Không có yêu cầu nào gửi lại tự động. Cần theo dõi tỷ lệ từ chối do giới hạn riêng với lỗi provider và đo thêm nhiều đợt trước khi điều chỉnh ngân sách.

## 5. Kiểm thử và bàn giao

- PG16 và PG18 cùng qua 895/895 bài, 60/60 thao tác API và 26 kịch bản. Mỗi bản chặn cả 20 lần đọc ngay sau thu hồi, không gửi LLM. Còn cảnh báo phụ thuộc Starlette TestClient về httpx.
- Lắp đặt hai bài đạt. OpenAPI, TypeScript, 34/34 bài API phía web, build React và kiểm bản demo đạt. Người dùng, admin và XAI qua ba bài trình duyệt, kiểm axe lần lượt 31, 20 và 6 màn hình. Trong 12 mẫu mỗi chế độ, B1 liên kết 44/54 đóng góp, 10 phần thuộc nhóm băm, một đánh giá bị giảm chất lượng. B3 liên kết 54/60, sáu phần thiếu mẫu số. Không gán trích dẫn giả.
- Cụm HTTPS thử bảy tài khoản. Có 22 lượt truy cập bị chặn đúng dự kiến. Đã kiểm 11 mốc trace, che dữ liệu, ghi audit, thu hồi phiếu và không thấy dấu kiểm câu riêng tư trong bốn bảng. Hàng đợi không còn sự kiện chờ hay bị chặn. Giữ nguyên hai incident `P95_B1` và `OUTBOX_AGE`. Cần đánh giá cửa sổ ổn định trước khi đóng.
- Khôi phục vào DB tạm khớp 23 kiểm tra, hai mô hình, hai nguồn thử, 29 bản lưu, 58 bản ghi giữ chỗ và 40 bản ghi giao nhận. Phát hiện bản sao bị sửa. Thử hai báo cáo vi phạm trong DB tạm chỉ mở một incident P0.
- Có lượt chạy bị gián đoạn khi ứng dụng cập nhật. Hai lần trình duyệt ban đầu timeout, một lượt PG18 không khởi động đủ sáu tiến trình trong lúc máy báo thiếu bộ nhớ. Đã giới hạn luồng BLAS trong bộ kiểm thử và chạy lại thành công, giữ nguyên điều kiện đạt. Một lượt tải dọc nhiều đợt bị HTTP 429 tại B3 ×10. Đã xác nhận hạn mức 1.200/phút bị sử dụng hết, bổ sung bước kiểm cửa sổ trước khi bắt đầu, giữ nguyên quota và chạy lại trọn bộ. Lượt dở không tính vào bảng.
- Hoàn tác trên máy thử bằng cách dùng lại bản lắp riêng của commit trước và thực hiện rollback KB qua quyền RELEASER tới bản thử còn hiệu lực. Dừng cụm và khởi động bằng `start` để tắt Gemini. Không sao chép khóa, thông tin đăng nhập hoặc dữ liệu thô vào Git. Chưa kiểm CI từ xa hoặc môi trường triển khai đích.
