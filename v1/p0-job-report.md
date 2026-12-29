# V1 · Sau khi người dùng xác nhận và đo độ trễ B1

[Đặc tả](spec.md) · [Bộ thử tích hợp](p0-job-evidence.json) · [Kết quả Agent và hạ tầng](p0-job-live.json) · [Hướng dẫn chạy lại](runtime/README.md) · [Bản trước](p0-guided-report.md)

Nhánh `feature/integration-v1` tiếp nối `d1e16abf1540`. Trong lúc kiểm tra, đích `develop` đã chuyển qua M12 đến `57fe68b5dd93` và chứa bản cũ `d1e16abf1540`. Đối chiếu Git cho thấy toàn bộ `v1/` ở đích trùng với bản cũ. Phần thay đổi lần này chỉ nằm trên nhánh nguồn. Bản lắp thử có 589 tệp, SHA-256 `3a4bd644105ae9593abe9f36ac3edab29537406586b057e91d0ff204f3ea6b1e`. Mọi thay đổi nằm trong `v1/`. Chưa merge, chưa phát hành. Không huấn luyện, không mở test cuối ML, không tạo VN-SCOPE-8.3. Không có cuộc gọi LLM hoặc embedding mới trong bộ thử này.

**Kết luận** · Chưa đạt điều kiện độ trễ B1 ở 30 người. JOB tăng 34 lượt xử lý đúng sau khi có hai dữ kiện đã xác nhận. Kiểm thử tính năng, tốc độ và duyệt nguồn có kết quả riêng. Chưa đủ điều kiện phát hành.

## 1. Cách hiểu câu JOB

- Trước đây bộ đọc có thể lấy “bắt em nộp nửa cọc” làm bằng chứng chuyển tiền hoặc lấy “chưa nộp hồ sơ” làm trạng thái chưa trả. [Bộ đọc](overlay/src/phisinglenai/agents/local_input.py) kiểm đối tượng, người nói, hành động đã xảy ra, số tiền và phạm vi phủ định. Phân biệt chuyển tiền với gửi hồ sơ, người nhận tiền với người nhận tin nhắn, “chưa nộp nốt” với “chưa nộp lần nào”.
- Câu “rút lại ý về cọc đã trả hay chưa” là yêu cầu gỡ một thông tin. Cách lọc ban đầu đã làm giảm JOB từ 126 xuống 98 lượt đúng trong 160 lượt sửa hoặc rút. Đã tách xác định thao tác và trường đích ra trước khi nhận diện câu mới, chặn phủ định của chính thao tác, giữ phần người dùng muốn giữ. Các cụm “đầu mối thu cọc” và “người đứng tên” được xét theo bên nhận. “Chừ”, “y chang”, phân số và phần trăm được xử lý trước khi chuẩn hóa.
- [Worker](runtime/worker.mjs) đọc ngay trên máy người dùng. [Giao diện](overlay/frontend/src/features/verification/ContextPanel.tsx) so sánh với dữ kiện đã lưu. Nhắc lại thì không gửi đề xuất. Nếu câu có cả ý cũ lẫn ý mới, chỉ mở ý mới. Hai ý mới cần hai lần đồng ý, đọc lại đúng revision ở giữa. Người dùng có thể hủy ý thứ hai. Dữ kiện đã xác nhận lần đầu vẫn còn. Mất kết nối thì đọc lại phiên. Không tự xác nhận câu trả lời nhị phân hoặc tự phát lại lệnh ghi.
- [Bộ kiểm trình duyệt](runtime/probe.mjs) chạy cả hai nhánh duyệt và hủy. Hồ sơ không sinh mã cọc, nhắc lại không tạo yêu cầu ghi. Sau khi hủy, đổi riêng bên nhận thành CHANGED và kiểm hướng dẫn cho đúng cặp PART_PAID + CHANGED. Ở nhánh đồng ý cả hai, kiểm PART_PAID + SAME. Khi đủ cả hai, chỉ còn nút hoàn tất, không còn câu hỏi phần cọc hoặc người nhận.

### Kết quả đọc ngữ cảnh

| Bài hồi quy | Trước | Sau | Còn thiếu |
|---|---:|---:|---:|
| [60 ca JOB](runtime/job_eval.py) | 27/60 | 60/60 | Cần tập mới do người khác soạn |
| [48 câu ngắn cũ](runtime/guided_eval.py) | 48/48 ở bản trước | 48/48 | Phủ một câu sau một xác nhận |
| [Sửa hoặc rút JOB](runtime/job_replay.py) | 126/160 | 160/160 | Không kiểm việc tự tìm hai mã đầu |
| Sửa hoặc rút INVEST | 144/160 | 144/160 | 16 lượt chưa có đề xuất |
| Sửa hoặc rút RECOVERY | 143/160 | 143/160 | 17 lượt chưa có đề xuất |
| Tổng 240 cặp cũ | 413/480 | 447/480 | 33 lượt chưa có đề xuất |

Kho 60 ca gồm năm nhóm 12 câu. Lần lượt là số tiền 6 lên 12, bên nhận 10 lên 12, nhầm đối tượng 0 lên 12, câu chưa khẳng định 7 lên 12, câu nhiều ý và sửa đổi 4 lên 12. Bản cũ có 20 đề xuất sai và 13 lượt bỏ sót. Phép thử 48 câu còn ghi đối chứng xa hơn tại `6e3eadf59965` đạt 40/48. Mốc liền trước ở bảng lấy từ báo cáo đã lưu.

Phép đo 480 lượt mới **giả định hai dữ kiện ban đầu đã được xác nhận đúng**. Hai nhánh cùng gốc khác nhau ở đúng một câu sửa hoặc rút. Chỉ cung cấp hai mã cũ theo thứ tự trường và câu đó cho bộ đọc. Không cấp nhãn cần sửa. Đúng 220/240 lần sửa và 227/240 lần rút. Khi giả lập chấp nhận, 447/447 trường hợp đúng giữ đúng tập mã và không hỏi lại trường đã xử lý. Đây là kiểm tra bộ chọn trong Python. Chỉ các kịch bản trình duyệt nêu trên mới kiểm cả giao dịch thực. Tỷ lệ chung tăng từ 86,04% lên 93,13%, tăng 7,08 điểm phần trăm. Dữ liệu đã dùng để sửa lỗi, không phải bài kiểm độc lập mới.

[Chạy lại hội thoại 8.2 cũ từ đầu](runtime/rag_replay.py) vẫn đạt 351/480 đúng cả ngữ cảnh và hành động, riêng JOB 104/160. Có 101 lượt làm rõ. Đây là Agent 8.2 đóng băng, không qua quy trình V1 có xác nhận. Cần kiểm độc lập toàn bộ vòng đời hội thoại V1. Chưa thể suy ra tỷ lệ giảm hỏi lại trên người dùng thực từ 447/480.

## 2. B1 và điểm nghẽn

[Thay đổi lúc lắp](hotpath.py) · [Bộ đo chi tiết](overlay/tests/latency_probe.py) · [Tải nhiều tài khoản](steady.py)

1. Với tuyến chỉ nhận USER, ghép tra quyền và tính hạn mức. Chỉ tính khi tìm được người có quyền. Quá hạn mức thì rollback và trả 429. Giữ kiểm thời điểm thay quyền cho quản trị.
2. Ghép kiểm quyền đang hiệu lực vào lúc tạo và khóa claim bằng CTE. Khi lưu, dùng lại khóa chỉ với đúng kết nối, giao dịch gốc và đối tượng claim hiện còn hiệu lực. Luôn hủy dấu trong `finally`. Khi vào qua đường khác, vẫn kiểm quyền và khóa như cũ. Sau ghi vẫn kiểm generation và hạn giữ chỗ.
3. Khóa tùy chọn chia sẻ và tạo bản ghi niêm phong trong cùng lệnh. Không có consent hợp lệ thì không gắn model giải thích. Khóa phiên bản trước commit, rồi đọc mới sau khi khóa và kiểm hạn với giờ DB. Không lưu kết quả quyền, KB, điểm hay XAI để dùng lại ở lượt khác.
4. Giới hạn phép kiểm `live_knowledge` trong release đang dùng. Trên PG15, kế hoạch truy vấn ban đầu xét cả hai release. Đo riêng 72 lần thực thi đã chuẩn bị cho từng biến thể, trung vị một truy vấn từ 1,03 còn 0,63 ms. Đây là chẩn đoán từng lệnh. Không dùng kết quả này thay thời gian toàn API.
5. B1 replay dùng autocommit cho đúng một truy vấn chọn phiên bản trước suy luận. Các bước ghi vẫn dùng giao dịch. Kết nối loopback thử nghiệm kiểm trạng thái driver khi mượn, kiểm bằng ping khi qua 250 ms, không tự gửi lại POST. Kết nối đứt trong khoảng này có thể khiến yêu cầu đầu tiên báo lỗi. Đọc lại kết quả đã ghi và bỏ lượt đọc lại bản cha khi không có phiên. Không bỏ trace hoặc thay thiết lập độ bền của DB ứng dụng.

### Kiểm thử ngắn theo M12

HTTP loopback, sáu API, tám kết nối DB mỗi API, 30 danh tính tổng hợp phân bổ trong 60 yêu cầu mỗi mức, 12 lượt tham chiếu cho mỗi mô hình. PostgreSQL 16 và 18 trong thư mục tạm dùng `-F`. Mỗi mức kiểm cả trạng thái HTTP, ID, phiên bản, điểm P1 trong sai số 0,000001, nhãn và tuyến. Mỗi lượt chạy cần đủ 384 đánh giá trên dashboard. Kết quả p95 phía client tính bằng ms.

| Lượt | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 |
|---|---:|---:|---:|---:|---:|---:|
| PG18, đo lại trước sửa | 38,80 | 102,93 | 301,96 | 49,68 | 89,97 | 371,69 |
| PG16, toàn bộ tích hợp bản mới | 50,21 | 184,16 | 172,58 | 118,03 | 135,54 | 156,23 |
| PG18, toàn bộ tích hợp bản mới | 28,20 | 88,83 | 224,72 | 34,75 | 78,78 | 225,46 |
| PG18, chạy lại riêng không gắn bộ đo | 26,18 | 82,91 | 208,57 | 45,49 | 78,61 | 276,06 |

- So với lượt đo lại riêng PG18 ngay trước khi sửa, p95 mới giảm 14,10 ms ở ×10 và 77,24 ms ở ×30. So với [kỳ tích hợp trước](p0-guided-evidence.json), PG18 ×30 lại tăng từ 190,84 lên 224,72 ms, PG16 ×30 giảm từ 180,12 còn 172,58 ms. Lượt PG16 trùng một phần với kiểm web. Máy dùng chung có nhiều tải khác. Chưa đủ bằng chứng để kết luận giảm ổn định, cũng chưa đạt mục tiêu dưới 150 ms. B3 dưới 500 ms trong cả hai bộ tích hợp.
- Chẩn đoán bản thử có gắn bộ đo ghi 20 lệnh qua SQLAlchemy mỗi đánh giá so với 27 trước đó. Cả hai mượn kết nối tám lần. Tại tải 30, bản thử dùng bốn kết nối mỗi API và giới hạn hai yêu cầu xử lý trong mỗi API. Chờ lấy kết nối trung bình 0,14 ms mỗi đánh giá. Tổng thời gian chờ lệnh SQL 51,15 ms, xử lý đánh giá 73,63 ms và tới lúc bắt đầu phản hồi 178,96 ms. Các khoảng lồng nhau. Độ trễ dồn vào chờ lượt xử lý. Không giữ giới hạn hai yêu cầu. Thử cấu hình ba kết nối từng mất một yêu cầu. Không chấp nhận lượt đó.
- Các lỗi đã loại khi thử gồm sai cú pháp SQL ở điều kiện khóa, chuẩn bị sớm cả lệnh migration có nhiều câu, áp lực tài nguyên lúc nạp đồng thời và nạp nhầm fixture khi gọi pytest từ ngoài bản lắp. Lượt tải kéo dài đầu tiên sau khi nạp đủ bị lỗi tính phân vị trên iterator. Đã sửa cách đếm sau khi sắp xếp và bỏ cả lượt dở. Không lấy thời gian của phản hồi 503 làm chỉ số đạt.

### Chẩn đoán theo tiến trình và thời gian ở DB

[Đối chiếu số đo](p0-job-live.json) có hai mục `profile`. Mục đầu là bản thử giới hạn hai yêu cầu, mục cuối là bản lắp đã chốt với sáu tiến trình, tám kết nối mỗi tiến trình. Lượt gắn bộ đo cuối cùng vẫn có 20 lệnh SQLAlchemy và tám lượt mượn kết nối. Không tính riêng BEGIN, COMMIT và lệnh dùng con trỏ trực tiếp vào 20 lệnh này. Ở mức 30, bình quân cho một yêu cầu:

- Chờ lấy kết nối 0,11 ms. Tổng phần lấy kết nối, kể cả kiểm tra, là 1,32 ms. Tổng thời gian các lệnh SQL 58,24 ms, trong đó lệnh tạo bộ bản ghi mới 16,95 ms. Thời gian từ đầu tới khi ứng dụng bắt đầu phản hồi 142,40 ms. Đây đều là trung bình trên cùng 60 yêu cầu, các số đo có phần lồng nhau.
- Các mẫu DB có 141 quan sát đang chờ client giữa các lệnh trong giao dịch, 102 quan sát đang chạy không ghi nhận chờ, hai lần chờ WALWrite và hai lần chờ BufferContent. Một kết nối có thể xuất hiện ở nhiều lần lấy mẫu. Mỗi tiến trình API dùng bình quân 0,76–0,97 lõi trong khoảng đo. Các dấu hiệu cùng nghiêng về chi phí nhiều lần qua lại và xử lý đồng thời. Không có cơ sở coi chỉ cần tăng pool là đủ hoặc quy hết cho suy luận. Client có gắn bộ đo đạt p95 316,46 ms. Chỉ dùng lượt không gắn bộ đo để xét mục tiêu.
- Ở lượt đo riêng sau sửa, p95 mức 30 thấp hơn lượt riêng trước sửa 93,39 ms (khoảng 30,9%). Vẫn vượt ngưỡng 58,57 ms. Không suy diễn thành tốc độ tăng cố định vì không cô lập được tải của máy.

### Đo 10–30 người dùng riêng biệt

Mỗi người có danh tính thử và kết nối riêng. Tất cả bắt đầu cùng lúc tại mỗi mức. Mỗi người gửi 20 POST liên tiếp, tính cả lượt đầu và thời gian đọc JSON. Đối chiếu 200, 400, 600 kết quả theo thứ tự. Không gửi lại khi lỗi. Trong bảng, mỗi ô là p95 client / p95 trace phía máy chủ tính bằng ms. Hai phân vị được tính độc lập. Trace kết thúc sau khi bắt đầu gửi phản hồi nên p95 trace có thể lớn hơn p95 client.

| PostgreSQL 18 | 10 người | 20 người | 30 người |
|---|---:|---:|---:|
| HTTP, 6 API × 8 kết nối | 83,22 / 78 | 136,03 / 140 | 199,90 / 203 |
| HTTP, thử 10 API × 4 kết nối | 89,99 / 78 | 206,40 / 203 | 374,86 / 360 |
| HTTP, lặp lại 6 × 8 | 92,58 / 94 | 172,80 / 172 | 252,45 / 250 |
| HTTP, 6 × 8, bắt buộc dùng kế hoạch truy vấn chung | 80,58 / 78 | 117,49 / 110 | 210,75 / 218 |
| HTTPS qua gateway, 6 × 8, ghi bền vững | 109,40 / 94 | 162,61 / 156 | 223,60 / 219 |

Bốn lượt HTTP dùng PostgreSQL tạm với `-F`. Lượt HTTPS dùng [gateway thật](runtime/edge.mjs), chứng chỉ thử chỉ dùng cho đợt đo và PostgreSQL 18 với `fsync=on`, `synchronous_commit=on`. Danh tính do bộ tích hợp cấp trước giờ đo và qua xác thực của API. Bài này không tính thời gian đăng nhập tương tác. Tải HTTPS có p50 lần lượt 53,42 / 86,02 / 123,14 ms và p99 lần lượt 121,63 / 194,07 / 339,13 ms. Ngay cả khi p50 dưới mục tiêu ở cả ba mức, p95 còn vượt 12,61 ms ở 20 người và 73,60 ms ở 30 người.

Năm lượt đầy đủ đều qua kiểm 1.200 phản hồi, điểm, nhãn, phiên bản, tuyến, ID phân biệt và số trace kết thúc. Bốn lượt sau đối chiếu thêm từng ID với biên nhận đầu vào cùng attempt. Không phát hiện thiếu trong 4.800 lần đối chiếu này. Lượt đầu chỉ kiểm số lượng trace theo tập ID. Kế hoạch truy vấn chung giảm thời gian ở 20 người trong một lần so sánh, nhưng chưa giải quyết được mức 30. Thử 10 API đồng thời giảm pool xuống bốn để giữ tổng kết nối trong giới hạn. Không tách riêng được tác động của từng thay đổi. Giữ mặc định sáu API, tám kết nối, kế hoạch tự động.

**Lượt không đạt do thiếu trace** · Khi máy đang chịu tải khác, lượt HTTP trước năm lượt trên đã hoàn tất mức 10 với p95 437,52 ms. Ở mức 20, cả 400 phản hồi đều đúng nhưng cơ sở dữ liệu chỉ có 397 trace kết thúc sau thời gian đợi. Có ba bản ghi `TRACE_WRITE_FAILED`. [Bằng chứng](p0-job-live.json) lưu riêng tại `incomplete_steady`. Không tính mức 20 đó là qua, không chạy tiếp mức 30 sau lỗi. Hai lượt trước đó cũng dừng vì tiến trình phục vụ chưa sẵn sàng trong thời hạn.

Ghi nhận đầu vào và lô trace cuối dùng giao dịch riêng với giới hạn khóa 100 ms, giới hạn câu lệnh lần lượt 300 và 500 ms. Ứng dụng chỉ ghi loại lỗi tổng quát nên chưa xác định được lỗi khóa, thời gian chờ hay kết nối cho ba trace đã mất. [Tiến trình đo](steady_service.py) mới chỉ ghi tên nhóm bảng, SQLSTATE hợp lệ và cờ mất kết nối khi driver báo lỗi. Không ghi câu truy vấn, tham số, nội dung, tài khoản hoặc URL. Sau khi bổ sung bộ đo chưa tái hiện mất trace. Vẫn cần xác nhận nguyên nhân khi quá tải và kiểm thử cơ chế ghi bù. Không thử lại thao tác nghiệp vụ hay cuộc gọi nhà cung cấp.

### Cụm PostgreSQL 15 đang chạy

Dùng cụm riêng `v1-job`, HTTPS trên loopback cổng 19443. Mỗi đợt đăng nhập qua OIDC bằng một tài khoản, chạy sáu API và PostgreSQL 15 trên máy. Đây là số yêu cầu song song cùng tài khoản. Khác với bảng danh tính riêng, các giao dịch cùng cập nhật một hàng hạn mức. Mỗi lượt có 12 lần kiểm tham chiếu và 180 lần đo cho mỗi mô hình. Cả ba đều có đủ 192 trace B1 với 11 giai đoạn đã đối chiếu theo thứ tự, không gửi yêu cầu ra dịch vụ LLM.

| Lượt | B1 ×1 | B1 ×10 | B1 ×30 | Máy chủ B1 ×30 | B3 ×30 |
|---|---:|---:|---:|---:|---:|
| Máy đang chịu tải khác | 75,12 | 467,69 | 955,54 | 860 | 1.058,93 |
| Lặp 1 | 34,33 | 126,58 | 410,39 | 375 | 331,89 |
| Lặp 2 | 34,17 | 91,03 | 303,26 | 296 | 443,34 |

Thời gian đã tăng ở phía máy chủ trước khi cộng trễ phía client. Trong sáu yêu cầu chậm nhất tại mức 30 của lần lặp 1, bình quân từ nhận yêu cầu đến kiểm quyền xong là 155,33 ms và từ chọn tuyến tới mốc ghi kết quả là 102,58 ms. Lần lặp 2 có hai khoảng tương ứng 45,21 và 180,03 ms. Bản thân suy luận ở lần lặp 2 bình quân 24,13 ms trên sáu yêu cầu đó. Các khoảng bao gồm thời gian xếp lịch và chờ tài nguyên, không đồng nhất chúng với thời gian CPU hoặc một lệnh SQL. PG15 và PG18 khác dữ liệu, phiên bản, đường xác thực và loại tải. Không dùng hiệu giữa hai bảng để tính chi phí riêng của TLS hoặc khóa hạn mức.

[Bộ chấm](runtime/job_proof.py) ghi `b1_latency.passed=false`. Có 13/21 điểm đo p95 của cấu hình thông thường từ 150 ms trở lên, gồm cả các lần lặp ở ba môi trường. Đây là số tổ hợp đợt đo và mức tải, không phải tỷ lệ yêu cầu quá chậm. Đối chứng tăng số tiến trình, ép kế hoạch, gắn bộ đo và bản trước được ghi riêng. Không có lượt chính thức nào dưới 150 ms ở 30 người. Cờ `--require-slo` cũng trả lỗi khi có bộ thử thiếu trace dù tốc độ các bộ còn lại đạt.

## 3. Kiểm thử toàn hệ thống

| Phần đã chạy | Kết quả trên bản lắp |
|---|---|
| [API, DB, AgentOps, monitoring, quyền, đánh giá mô hình](p0-job-evidence.json) | PG16 và PG18 đều qua 927 bài, 60/60 thao tác và 26 kịch bản bàn giao. Mỗi DB chặn lần đọc đầu ngay sau thu hồi ở 20/20 lượt, không có lượt gửi ngoài. Có cảnh báo thư viện về việc dùng httpx trong Starlette TestClient. |
| Web người dùng, quản trị, giải thích | PG16 qua hai bài trình duyệt gồm 31 lần quét axe phía người dùng, 20 phía quản trị. PG18 qua một bài XAI và 6 lần quét. Kiểm kiểu, hợp đồng OpenAPI, 34 bài API phía web, build và kiểm bản demo đều qua. |
| [Kiểm luồng HTTPS](runtime/probe.mjs) | 7 vai trò thử, 22 lượt từ chối đúng. Đã xem và truy vết việc đọc trace qua vé ngắn hạn, thu hồi vé, kiểm 11 giai đoạn và 4 bảng không có dấu văn bản thử. Các lựa chọn của 12 mã, sửa, rút, câu ngắn, hủy và đổi bên nhận đều qua. Khi worker lỗi có đường nhập thủ công. Không thấy rò rỉ theo các phép kiểm mạng đã cài. |
| [Nguồn](runtime/rag_check.py) và [chạy lại RAG](runtime/rag_replay.py) | Xác thực 29 tệp, 27 tệp có liên kết, 12 mã, 24/24 bước giữ mức DIRECT_DRAFT, loại đủ 13 biến thể không hợp lệ. Đây là kết quả kiểm lại năm bước đã điều chỉnh ở mốc trước. Chưa có duyệt độc lập cho nguồn. Với mã xác nhận đúng tìm được 1.920/1.920 đoạn kỳ vọng trong top 5. Với mã do Agent cũ tự suy ra tìm được 1.452/1.920. Trên 480 hội thoại cũ có 178 lượt đạt đồng thời ngữ cảnh, hành động và điều kiện nguồn trực tiếp. |
| Khôi phục, cảnh báo và hàng đợi | Sau ba đợt tải PG15, đối chiếu 23/23 khớp, gồm 588 snapshot và 14.821 sự kiện trace. Sao lưu 1,706 giây, khôi phục và kiểm 5,758 giây. Chặn sai lệch. Phép thử sự cố cách ly gộp hai báo cáo thành một P0. Cụm phục vụ không có sự cố chưa xử lý tại lúc chụp, heartbeat còn hạn, không có sự kiện ngữ cảnh chờ gửi, không có đặt chỗ LLM hay gửi cảnh báo ngoài. |
| Lắp và kiểm tiêu chí | Hai bài xác minh quá trình lắp lại, ba bài kiểm ngưỡng và chất lượng mẫu, Ruff và kiểm cú pháp Node đều qua. Kiểm ngưỡng trên số liệu thật trả lỗi đúng như dự kiến. |

## 4. Phần còn chặn và thứ tự xử lý

1. **B1** chưa đạt ở 30 người và còn dao động ở 20 người. Đo tiếp trên máy dành riêng, cố định phiên bản DB, gateway và bộ nguồn, tách từng biến số. Ghi thời gian DB thực thi, đợi khóa, thời gian chờ lấy lượt ở worker và chi phí commit. Ưu tiên giảm số lần trao đổi trong giai đoạn biên nhận và ghi đánh giá. Giữ giao dịch biên nhận riêng, hàng rào thu hồi, kiểm toàn vẹn, đọc lại kết quả và ghi bền vững. Không lấy kết quả suy luận cũ trả cho người mới.
2. **Trace khi quá tải** cần tái hiện mất ba lần ghi có mã lỗi và thử phục hồi theo ID sự kiện, chứng minh không thiếu, không trùng, không thay đổi mẫu số. Không xem các lần chạy đủ sau đó là bằng chứng lỗi đã hết.
3. **Agent** còn 16 lượt INVEST và 17 lượt RECOVERY chưa đề xuất được sau sửa hoặc rút. JOB chưa biểu diễn được cọc đã trả đủ. Cần duyệt mã, lựa chọn, hướng dẫn và nguồn trước khi mở rộng. Đánh giá riêng cả quá trình hội thoại mới chưa được dùng khi phát triển, gồm ca người dùng chỉ trả lời một phần, nhầm người nhận, thay đổi ý và nhiều sự việc.
4. **RAG và vận hành** cần người duyệt 24 bước, xác nhận độ phù hợp của trích dẫn với từng hành động. B1 có 10 mục giải thích chưa có liên kết ở nhóm đặc trưng băm và một lượt giảm mức giải thích. B3 có 6 mục thiếu mẫu số. Chưa đo lại Gemini hoặc embedding trong đợt này. Bản thử chỉ dùng dữ liệu tổng hợp và mô hình nghiên cứu. CI từ xa và bản sau tích hợp chưa chạy.

[Chạy lại](runtime/README.md) · [Đặc tả V1](spec.md) · [Mã chọn câu hỏi](overlay/src/phisinglenai/agents/guided.py) · [Bằng chứng hội thoại, trace và độ trễ](p0-job-live.json)
