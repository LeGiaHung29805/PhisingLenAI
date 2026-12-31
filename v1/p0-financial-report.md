# V1 · Sửa và rút thông tin INVEST, RECOVERY, độ tin cậy trace và độ trễ B1

[Đặc tả V1](spec.md) · [Chạy lại trên Windows](runtime/README.md) · [Bộ tích hợp](p0-financial-evidence.json) · [Đối chiếu Agent, tải và hạ tầng](p0-financial-live.json) · [Bản trước](p0-job-report.md)

Nhánh nguồn `feature/integration-v1` tiếp nối `e60e5109eb3e`. Đích dự kiến `develop@57fe68b5dd93` còn ở phiên bản `v1/` của `d1e16abf1540`. Mọi thay đổi lần này ở thư mục `v1/` trên nhánh nguồn. Chưa merge, chưa phát hành. Không huấn luyện ML, không mở test cuối, không tạo VN-SCOPE-8.3, không gọi Gemini hoặc dịch vụ embedding. Đánh giá cục bộ với tài khoản và tình huống tổng hợp. Mã lắp thử gồm 593 tệp, SHA-256 `9d6bee0f2b54d42f2f678c7849ac81f5a44b3e8dab811961390315d3c74792c7`.

**Kết quả chính** · Đã xử lý 33/33 lượt sửa hoặc rút từng bỏ sót. 4.800/4.800 lượt tải kéo dài có đủ trace. B1 đạt ở 20 người. Ở 30 người độc lập qua HTTPS, p95 ba lần đo vẫn vượt 150 ms. Chưa đủ điều kiện phát hành.

| Phép đo quan trọng | Bản JOB đã báo cáo | Bản mới |
|---|---:|---:|
| Sửa hoặc rút sau hai xác nhận | 447/480 | 480/480 |
| B1, HTTPS bền vững, 20 người | 162,61 ms | 107,91 / 100,66 / 131,76 ms |
| B1, HTTPS bền vững, 30 người | 223,60 ms | 163,24 / 178,60 / 187,26 ms |
| B1, HTTP trực tiếp, 30 người, cùng cấu hình 6 × 8 | 199,90 / 252,45 ms | 123,74 ms |

## 1. Vì sao 33 ca bị bỏ sót

Bản trước không đưa ra đề xuất cho 16 lần sửa INVEST, 4 lần sửa RECOVERY và 13 lần rút RECOVERY. [Bộ đọc tiếng Việt](overlay/src/phisinglenai/agents/local_input.py) từng dùng một số từ để xác định nhóm quá sớm. Ví dụ “rút lại chi tiết” có thể đẩy câu sang INVEST dù người dùng đang thu hồi ý về quyền truy cập trong RECOVERY. Một số câu mô tả kết quả cần ghép nhiều dấu hiệu và phân biệt người nói với lời của bên kia.

- Xác định phạm vi lệnh sửa hoặc rút trước khi đối chiếu chủ đề. Tách vế giữ nguyên cả khi nó đứng trước lệnh. Giữ đúng đối tượng, trường được sửa và giá trị cũ. Nếu câu vừa rút vừa giữ cùng trường, chỉ là lời người khác, giả định hoặc phủ định thao tác, không tự ghi. Giữ đường chọn thủ công.
- Với INVEST, phân biệt “khoản rút” với “rút lại”, tiền về ngân hàng với số hiển thị trên sàn, trả riêng với trừ vào số tiền rút. Một bản thử chặn cả “khoản rút” sau khi bỏ dấu và làm hỏng 7 ca. Đã sửa và chạy lại cả ba nhóm.
- Với RECOVERY, tách việc đã từ chối quyền truy cập khỏi việc mới được yêu cầu. Đọc riêng trạng thái phí, bên nhận và hành động người nói. Khi có tín hiệu đã chuyển hoặc đang chờ ghi có, không suy từ lời bên kia “chưa nhận” thành chưa nộp.
- Quyết định cuối vẫn cần xác nhận. Không gửi câu thô lên API. Đề xuất phải thay đúng giá trị ở đúng revision. Nhắc lại cùng giá trị không tạo thao tác mới. Rút ý loại hướng dẫn và trích dẫn tương ứng. [Kiểm thử tương phản](overlay/tests/unit/test_v1_guided.py) có các câu gần giống cần cập nhật, giữ nguyên hoặc chờ chọn, kèm kiểm thứ tự và thông tin đã có.

### Phát lại 240 cặp đã lưu

[Phép so sánh](runtime/job_replay.py) kiểm hash bộ 8.2 và mã bộ đọc của `e60e5109eb3e`. Hai bên nhận cùng chủ đề và **hai dữ kiện ban đầu đã xác nhận đúng**, sau đó đọc cùng một câu. Chấm trạng thái sau khi chấp thuận. Mỗi cặp chỉ khác nhau ở câu sửa hoặc rút. Đây là hồi quy trên các ca đã biết. Chưa đo tổng quát hóa trên tập mới.

| Nhóm | Trước | Sau | Lượt tăng |
|---|---:|---:|---:|
| JOB | 160/160 | 160/160 | 0 |
| INVEST | 144/160 | 160/160 | 16 |
| RECOVERY | 143/160 | 160/160 | 17 |
| Tổng | 447/480 | 480/480 | 33 |
| Chỉ sửa | 220/240 | 240/240 | 20 |
| Chỉ rút | 227/240 | 240/240 | 13 |

Tỷ lệ đúng tăng từ 93,125% lên 100%, tức 6,875 điểm phần trăm. Sau chấp thuận, 480/480 lượt không còn lựa chọn hỏi lại trong kế hoạch. [60 ca JOB](runtime/job_eval.py) và [48 ca ngắn](runtime/guided_eval.py) đều qua.

### Kiểm lại với hệ thống đang chạy

[Chọn ca bằng bản cũ](runtime/financial_cases.py) rồi [chạy qua Chromium và HTTPS](runtime/financial_replay.mjs) với 33 phiên riêng. Bộ thử tạo hai xác nhận qua API, chuyển câu vào worker thật trên trình duyệt, tự duyệt kết quả xem trước trong môi trường thử và gửi lại cùng mã xác nhận một lần để kiểm chống ghi lặp. Đọc lại phiên và kết thúc để chấm câu trả lời.

- 33/33 đúng thay đổi, đúng revision, không ghi trùng, không hỏi lại, giữ nguyên P1. Đúng hướng dẫn từng mã còn hiệu lực và không còn hướng dẫn của mã cũ. 53 lượt trích dẫn khớp tập mã mục KB theo phiên bản, gồm hai mục cho mỗi ca sửa và một mục cho mỗi ca rút. Đây là lượt dẫn, không phải 53 nguồn độc lập.
- [Kiểm trên giao diện](runtime/probe.mjs) thao tác nút thật cho một chuỗi INVEST và một chuỗi RECOVERY. Mỗi chuỗi xác nhận hai dữ kiện, sửa một, nhắc lại rồi rút. Kiểm riêng cả đồng ý và hủy ý thứ hai của JOB. Phép thử 33 phiên ở trên tự động hóa giao thức ghi nên không đại diện cho 33 lần nhấn nút bằng tay.

## 2. Lỗi mất trace

[Báo cáo trước](p0-job-report.md) ghi nhận 400 phản hồi đúng ở 20 người nhưng chỉ 397 trace kết thúc trong cửa sổ kiểm tra. Lần đó không lưu SQLSTATE. Không có đủ chứng cứ để gán từng lượt thiếu cho một khóa DB, timeout hay sự cố tiến trình cụ thể. Không tạo ngược ba trace cũ.

Đã tìm thấy và tái hiện cơ chế mất dữ liệu. Biên nhận `ops_ingress` và mốc `request_received` được ghi trước, độc lập với lô cuối. `finish` đánh dấu đã kết thúc trước khi lưu. Khi DB từ chối ghi, `_save` cũ bắt ngoại lệ, tăng bộ đếm rồi bỏ lô. Gọi lại `finish` cũng không gửi được lô đó. Do phản hồi có thể đã tới client, mã HTTP 200 vẫn có thể đi cùng trace dở dang.

[Chính sách mới](trace_delivery.py) gửi lại đúng lô trên giao dịch mới tối đa một lần cho lỗi tạm thời đã nhận diện. Dùng nguyên định danh và thứ tự, kể cả khi commit thành công nhưng bị mất phản hồi. Mốc đầu ghi lỗi vẫn nằm trong lô cuối. Tách lỗi ingress và lỗi trace, ghi mã trạng thái, số lần và kết quả, không ghi SQL hay nội dung lỗi. Không chạy lại đánh giá, gửi lại POST, cập nhật P1 hoặc gọi lại nhà cung cấp.

### Diễn tập trên PostgreSQL tạm

[Kiểm thử](overlay/tests/integration/test_v1_trace.py) chủ động gây lỗi. Mỗi trace rút gọn có một biên nhận và ba mốc mong đợi. Bốn bài về lỗi ghi lô cuối thất bại trên bản cũ. Cả bảy bài mới qua trên PostgreSQL 16 và 18. [Bằng chứng](p0-financial-live.json) giữ kết quả đối chiếu theo mã trạng thái.

| Tình huống | Trước | Sau |
|---|---|---|
| Khóa bảng thoáng qua, `55P03` | Chỉ còn mốc đầu | Đủ ba mốc, ghi nhận phục hồi |
| Lần ghi đầu vượt thời hạn câu lệnh, `57014` | Chỉ còn mốc đầu | Đủ ba mốc, ghi nhận phục hồi |
| Khóa kéo dài | Mất lô cuối | Thử hai lần, đếm một lỗi mất, còn mốc đầu |
| Vi phạm ràng buộc `23514` | Mất lô cuối | Dừng sau một lần, đếm một lỗi mất, còn mốc đầu |
| Mất xác nhận sau commit ingress, mốc đầu hoặc lô cuối | Chưa đo | Đủ đúng ba mốc và một biên nhận ở cả ba vị trí |

`57014` còn có thể do hủy câu lệnh. Trong bài thử trên, trigger tạo độ trễ có kiểm soát. Không suy mã đó luôn tương đương timeout. Với lỗi kéo dài, lỗi vĩnh viễn hay mất tiến trình, ghi bù có giới hạn vẫn có thể thiếu dữ liệu. Hai ca cố ý mất là kiểm hành vi cảnh báo. Cần hàng đợi bền vững và đối soát lại sau khởi động nếu yêu cầu chịu được sự cố đó.

## 3. Độ trễ B1

### Các thay đổi chạy thật trong bản lắp

1. [Giới hạn theo tiến trình](replay_io.py) cho phép hai yêu cầu phân tích được xử lý cùng lúc trên mỗi API replay. Sáu API phục vụ toàn bộ mức tải. Thời gian chờ tính trong trace và phía client. Bộ đọc biên nhận nhả lượt trước khi chờ thân yêu cầu. Yêu cầu đã đọc xong tiếp tục xếp hàng cho tới khi có lượt xử lý. Nhả lượt trong `finally` cả khi hủy. Đường health và admin không đi qua hàng đợi này. [Kiểm hủy, tải chậm và health](overlay/tests/unit/test_v1_admission.py).
2. [Gateway](runtime/edge.mjs) chọn API ít yêu cầu đang xử lý nhất và luân phiên khi bằng nhau. Kết nối nội bộ rỗi đóng sau 750 ms, sớm hơn giới hạn giữ kết nối phía Uvicorn. Không gửi lại yêu cầu khi không rõ kết quả.
3. [Giao dịch](replay_io.py) tính hạn mức USER bằng một lệnh có điều kiện. Hết hạn mức thì dừng tăng, trả 429. Tạo khóa chống trùng mới sau kiểm quyền trong cùng câu lệnh. Khi trùng, đi lại đường khóa và kiểm quyền trên giao dịch mới. Chỉ bật autocommit ở các thao tác một lệnh trong replay. Vẫn kiểm generation và hạn khóa trước khi hoàn tất ghi.
4. [Gom thao tác ghi](overlay/src/phisinglenai/persistence/wire.py) dùng pipeline của psycopg ở nhóm không phụ thuộc kết quả trung gian. Giữ riêng biên nhận, lô trace và giao dịch nghiệp vụ. Đồng bộ trước khi dùng kết quả. Giữ nguyên đường savepoint có quyết định tư vấn. Khi driver không hỗ trợ, dùng giao dịch thông thường.
5. [Suy luận](replay_features.py) kiểm phiên bản và dấu thay đổi tệp ngoài vùng khóa trên đường đọc nhanh, kiểm lại đối tượng trước khi dùng. Trong một yêu cầu, điểm và XAI tái sử dụng số đếm n-gram, vẫn tính lại phép biến đổi và đóng góp. Không chia sẻ kết quả theo URL hoặc người dùng. [Kiểm số học](overlay/tests/unit/test_v1_features.py) đối chiếu với phép biến đổi cũ. Không đổi trọng số hoặc ngưỡng mô hình.

### Khoanh vùng trước khi đưa giới hạn vào ứng dụng

[Bảng đo chẩn đoán](p0-financial-study.json) thuộc bản thử `d555ecbc21d2` đã có các tối ưu ghi, suy luận và gateway. Đo HTTPS trên PG18 với `fsync=on` và `synchronous_commit=on`. Mỗi ô là p95 client, tính bằng ms. Ở hai lượt cuối chỉ đặt hàng đợi bên ngoài ứng dụng để thử giả thuyết. Không dùng hai lượt này thay phép nghiệm thu.

| Cấu hình thử | 10 người | 20 người | 30 người |
|---|---:|---:|---:|
| HTTP chưa giới hạn, DB tạm `-F` | 119,48 | 184,39 | 343,14 |
| HTTPS chưa giới hạn | 168,06 | 199,74 | 325,60 |
| HTTPS giới hạn 1 tác vụ mỗi API | 74,09 | 136,84 | 188,90 |
| HTTPS giới hạn 2 tác vụ mỗi API | 91,58 | 99,38 | 132,51 |

- Khi chưa giới hạn, p95 HTTPS mức 30 đạt 325,60 ms, p50 là 126,99 ms. Trong 5% phản hồi chậm nhất, thời gian trung bình trước mốc kiểm quyền là 95,80 ms, khoảng suy luận 61,39 ms, bằng chứng 71,32 ms, trước mốc ghi 93,44 ms. Đây là thời gian trôi qua giữa hai mốc, gồm cả xếp lịch, xử lý ứng dụng và chờ DB. Không cộng các phân vị để giải thích p95.
- Cùng mức 30, khi chỉ cho một tác vụ vào mỗi tiến trình, p95 phía máy chủ chỉ còn 32 ms do đồng hồ trace khởi động sau khi qua hàng đợi thử. Phía người dùng vẫn mất 188,90 ms. Với hai tác vụ, thời gian chạy 600 yêu cầu giảm từ 3,246 xuống 2,231 giây. Kết quả ủng hộ giới hạn tranh chấp giữa luồng với nhau, đồng thời cho thấy xếp hàng quá chặt cũng gây chờ. Bản lắp chính thức của đợt thử chuyển hàng đợi vào sau mốc bắt đầu trace.
- CPU toàn máy ngay trước mức 30 của ba lượt HTTPS lần lượt bận 65,4%, 23,1%, 21,8%. Trong lúc đo lần lượt 99,4%, 89,4%, 92,7%. Tải nền khác nhau nên không quy toàn bộ chênh lệch cho một thay đổi. Một bài thử trước đó theo dõi thu gom bộ nhớ không thấy lần thu gom thế hệ 2, khoảng dừng tối đa 6,57 ms. Một phương án thử đổi thời gian chuyển luồng xuống 1 ms gặp HTTP 502 ở tải 30. Đã loại cấu hình đó, không dùng lượt dở để chấm đạt. Chưa đủ dữ liệu kết luận nguyên nhân riêng của 502.

### Tải ngắn theo M12

[Đối chiếu lần trước](p0-job-evidence.json) với [bản 593 tệp](p0-financial-evidence.json). Mỗi ô là p95 phía client theo ms. Loopback HTTP, PostgreSQL tạm `-F`, sáu API, mỗi API có tám kết nối, 30 danh tính trong 60 yêu cầu từng mức. Lượt SUPPORT dùng 10 danh tính và 30 yêu cầu. Mỗi mô hình có thêm 12 lượt tham chiếu.

| Bản | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 | SUPPORT ×10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PG16 trước | 50,21 | 184,16 | 172,58 | 118,03 | 135,54 | 156,23 | 1.422,57 |
| PG16 sau | 44,30 | 114,53 | 158,36 | 80,28 | 106,84 | 254,45 | 1.726,38 |
| PG18 trước | 28,20 | 88,83 | 224,72 | 34,75 | 78,78 | 225,46 | 718,15 |
| PG18 sau | 38,95 | 107,16 | 149,12 | 82,48 | 120,71 | 247,71 | 1.880,67 |

- Tải B1 ×30 giảm 75,60 ms trên PG18, tương ứng 33,64%. Biên đạt còn 0,88 ms. PG16 giảm 14,22 ms, tương ứng 8,24%, vẫn vượt 8,36 ms. B1 ×10 trên PG18 tăng 18,33 ms. B3 ×30 tăng ở cả hai bản DB, vẫn dưới 500 ms trong hai bộ này. SUPPORT cũng chậm hơn, nhất là PG18. Hai bộ tích hợp chạy chồng thời gian trên cùng máy. Không kết luận thay đổi mã gây toàn bộ dao động.
- Cả 60 yêu cầu của từng mức B1, B3 đều nhận 200, khớp điểm trong sai số 0,000001, tuyến, nhãn và phiên bản. Độ đúng và tốc độ được chấm tách riêng.

### Tải kéo dài với các tài khoản độc lập

[Bộ đo](steady.py) dùng 10, 20 và 30 danh tính riêng. Mỗi người giữ kết nối riêng, gửi 20 POST liên tiếp, tối đa một POST đang chờ, không nghỉ giữa hai yêu cầu. Mỗi mức lần lượt 200, 400 và 600 mẫu. Đếm cả kết nối đầu và đọc JSON. Chỉ so các lượt tải kéo dài với nhau. HTTPS dùng gateway thật, chứng chỉ thử và PG18 bật `fsync` cùng `synchronous_commit`. HTTP chỉ đi thẳng tới API với DB tạm. Thời gian đăng nhập tương tác nằm ngoài phép đo.

Thứ tự `pg18_steady` khớp bốn dòng mới trong bảng. Mỗi ô là p95 client / p95 trace máy chủ tính bằng ms. Hai phân vị tính độc lập. Không loại các lượt chậm hoặc lấy lượt tốt nhất thay toàn bộ.

| Bản và cổng | 10 người | 20 người | 30 người |
|---|---:|---:|---:|
| HTTPS bản JOB, báo cáo lần trước | 109,40 / 94 | 162,61 / 156 | 223,60 / 219 |
| HTTPS bản JOB, đo lại trước sửa | 103,00 / 94 | 296,93 / 297 | 483,56 / 469 |
| Mới 1, HTTPS | 99,07 / 94 | 107,91 / 109 | 163,24 / 157 |
| Mới 2, HTTP | 71,57 / 63 | 97,57 / 94 | 123,74 / 125 |
| Mới 3, HTTPS | 91,91 / 78 | 100,66 / 94 | 178,60 / 172 |
| Mới 4, HTTPS | 125,39 / 109 | 131,76 / 125 | 187,26 / 187 |

- 20 người đạt ở cả bốn lượt. 30 người đạt với HTTP và chưa đạt ở cả ba lượt HTTPS ghi bền vững. Trung vị của ba p95 HTTPS ở 20 người là 107,91 ms và ở 30 người là 178,60 ms. So với báo cáo lần trước, lần lượt giảm 54,70 ms và 45,00 ms. Đây là trung vị của các lần chạy, không phải p95 gộp. Lượt đo lại trước sửa chậm bất thường nên giữ cả mốc báo cáo trước. Các phép đo khác nhau về tải nền.
- 4.800/4.800 phản hồi đúng, ID không trùng trong từng mức. 4.800/4.800 biên nhận ghép được với trace kết thúc, mỗi trace có đủ 11 mốc đúng thứ tự. Không có bản ghi lỗi DB trong các tiến trình đo. Kết quả này không chứng minh chịu được sự cố tiến trình.
- Ở mức 30, CPU toàn máy trước ba lượt HTTPS lần lượt bận 36,6%, 32,1%, 66,8%, khi đo là 97,5%, 96,4%, 98,9%. Trước lượt HTTP là 12,0%, trong lượt HTTP là 90,4%. Không thể dùng chênh lệch giữa hai loại tải để kết luận chi phí mã hóa TLS. Cả gateway, ghi bền vững và tải nền đều thay đổi.
- Trong 5% yêu cầu chậm nhất của từng lượt HTTPS ×30, thời gian trung bình từ nhận yêu cầu tới kiểm quyền là 125,73 / 135,63 / 130,27 ms, gồm cả hai lần chờ vào xử lý. Các khoảng suy luận tương ứng 7,75 / 15,74 / 8,78 ms. Tối ưu riêng mô hình sẽ không xử lý hết thời gian chờ.

### Tách thời gian chờ khỏi thời gian kiểm quyền

[Phép đo riêng](queue_probe.py) trên bản tích hợp, PG18 HTTPS, không tính vào các mức xét đạt. Đo bằng đồng hồ đơn điệu trước và sau hai lần xin lượt của chính semaphore đang chạy. Mỗi yêu cầu có hai khoảng chờ, không thu câu hỏi, token hoặc ID. Đối chiếu đủ 2.400 lần xin lượt cho 1.200 yêu cầu sau khi loại 12 yêu cầu tham chiếu. Lấy trung bình từng khoảng trong cùng mức. Tệp [chẩn đoán](p0-financial-study.json) lưu tại `integrated_queue_probe`.

| Số người | Chờ ghi biên nhận | Chờ xử lý | Tổng chờ | Từ nhận tới kiểm quyền | Phần còn lại |
|---:|---:|---:|---:|---:|---:|
| 10 | 1,205 | 0,070 | 1,275 | 12,750 | 11,475 |
| 20 | 20,569 | 18,513 | 39,082 | 50,110 | 11,028 |
| 30 | 45,160 | 43,797 | 88,957 | 100,500 | 11,543 |

Đơn vị ms. Ở 30 người, hai khoảng chờ chiếm 88,51% thời gian trung bình trước mốc kiểm quyền. Phần còn lại gồm thời gian thực hiện ghi, nhận thân yêu cầu, kiểm quyền và các thao tác xen kẽ. Từ 20 đến 30 người, tổng chờ tăng 49,875 ms còn phần khác tăng 0,515 ms. Không dùng tỷ lệ 88,51% làm tỷ trọng của p95 toàn yêu cầu. Phép đo có gắn bộ đo cho p95 client 105,00 / 124,75 / 178,07 ms. CPU bận 98,5% ở mức cao nhất. Cần tăng lượng công việc xử lý xong mỗi giây, giữ kiểm soát tải và đối soát ghi. Bỏ giới hạn từng khiến phần xử lý sau kiểm quyền kéo dài do tranh chấp.

### HTTPS trên cụm PostgreSQL 15 đang chạy

Đăng nhập OIDC, sáu API, cổng HTTPS thật trên loopback. Cả hai lượt đều bật `fsync` và `synchronous_commit`. Mỗi mức 60 yêu cầu trên **cùng một tài khoản thử**, không tương đương 30 người có danh tính khác nhau. Không làm nóng riêng socket trước khi tính giờ. Mỗi lượt đối soát đủ 192 trace B1 gồm cả 12 tham chiếu. Không có lượt gửi thêm tới nhà cung cấp.

| Lượt | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 27,72 | 97,64 | 135,91 | 48,70 | 119,01 | 322,41 |
| 2 | 24,82 | 60,18 | 146,51 | 75,36 | 176,45 | 370,71 |

[Điều kiện độ trễ](runtime/job_proof.py) xét 20 mức gồm bốn mức tải ngắn PG16 và PG18, mười hai mức tải kéo dài PG18, bốn mức cùng tài khoản PG15. Mức một kết nối là số tham khảo. 16/20 mức đạt. `--require-slo` trả mã 2 vì bốn mức ×30 đã nêu. Kết quả chẩn đoán được lưu riêng.

## 4. Kiểm thử tích hợp và vận hành

| Phạm vi | Kết quả |
|---|---|
| `verify.py api` trên từng PG16 và PG18 | 966 kiểm thử đạt mỗi phiên bản. 60/60 thao tác HTTP có đường thành công, 26 kịch bản, không hoãn. Có cảnh báo Starlette về TestClient dùng httpx. |
| Replay B1 và B3 bằng gói nghiên cứu | Mỗi DB có 24 đánh giá, 24 trace, 170/170 biên nhận hoàn tất, không có liên kết sai. Kiểm 48 lần đọc lại. Không đặt chỗ hay gửi LLM. |
| Phân trang và thu hồi | Truy vấn cửa sổ kiểm 2.000 phần tử phân biệt, báo giới hạn, kiểm tra chính xác ngoài giới hạn và dữ liệu tới muộn. 20/20 lần đọc đầu sau thu hồi bị chặn ở mỗi DB, không gửi ra ngoài. |
| Giao diện | Hai kiểm thử người dùng và admin trên PG16 cùng một kiểm thử XAI trên PG18 đều qua. Kiểm axe trên 31, 20 và 6 màn hình tương ứng. `typecheck`, OpenAPI, 34 kiểm thử API giao diện, bản dựng React và kiểm demo đều qua. |
| OIDC và quyền | Bảy tài khoản thử, 22 yêu cầu trái quyền bị chặn, 12 tình huống có hướng dẫn. Xem trace với phiếu có thời hạn, đủ 11 mốc đã che nội dung riêng tư, có audit và thu hồi phiếu sau thử. Không thấy dấu câu thô trong bốn bảng đã kiểm. |
| Khôi phục PG15 | 23/23 mục khớp. Kiểm 1.392 snapshot, hai gói mô hình, 43.803 sự kiện trace, 136 sự kiện audit, 386 sự kiện ngữ cảnh và 144 bản tư vấn. Bản cố ý thay đổi bị chặn. Diễn tập P0 chỉ trên bản sao. |
| Giám sát | Bộ thu thập có heartbeat mới, 0 sự kiện không hợp lệ, không bị cắt dữ liệu, hàng đợi không còn mục chờ hay bị chặn. Tín hiệu `COLLECTOR_STALE` đã `NORMAL` nhưng sự cố P2 cùng tên còn `OPEN`. Không tự đóng sự cố. |
| Tái lập và đối soát | `test_assembly.py` qua hai kiểm thử và hai lần lắp cho cùng hash. `test_job_proof.py` qua bốn kiểm thử. Kiểm hash API, trình duyệt, XAI, biên nhận và phiên bản cụm PG15 trước khi tổng hợp. |

### Ngữ cảnh và RAG còn thiếu

- [Đối chiếu kho nguồn](runtime/rag_check.py) kiểm 29 tệp lưu trữ, 27 tệp liên kết, 12 mục và 24 bước. 13 biến thể thiếu, sai, trùng hoặc lệch nội dung đều bị loại. Cả 24 bước là `DIRECT_DRAFT`, vẫn cần duyệt chuyên môn. Đây là kiểm nội dung đã lưu, không xác minh lại website bên ngoài trong lượt này.
- [Phát lại hội thoại từ đầu](runtime/rag_replay.py) dùng dự đoán lưu của Agent 8.2. Đúng cả ngữ cảnh và hành động 351/480, có 101 lượt hỏi làm rõ, 178/480 đúng cả hai và đạt căn cứ trực tiếp. Khớp đoạn nguồn 1.452/1.920 nếu dùng mã dự đoán, 1.920/1.920 nếu cấp đúng mã đã xác nhận. Không dùng 480/480 của phép thử sửa dữ kiện thay cho phép đo này.
- Cần bộ hội thoại độc lập bắt đầu từ trạng thái trống để chấm V1 từ đầu đến cuối, gồm phát hiện chủ đề, dữ kiện đầu, sửa, rút, cách hỏi tiếp, hành động và nguồn. Không cập nhật nhãn, mô hình hoặc kho dữ liệu của 8.3.

## 5. Phần còn lại và cách quay lui

1. **Chưa đạt ngưỡng B1 ở 30 người qua HTTPS.** Đo tiếp trên máy đích với bộ phát tải tách máy. So sánh cùng một cấu hình DB bền vững và cùng tài khoản thử. Tách thời gian CPU theo API với thời gian chờ ghi WAL. Cần kiểm thêm B3 và SUPPORT chậm hơn ở bài tải ngắn. Không hạ độ bền DB, bỏ trace hoặc loại phản hồi chậm để đạt ngưỡng.
2. **Trace khi sự cố kéo dài.** Cần cơ chế lưu chờ bền vững trước khi hứa khôi phục sau khi tiến trình chết. Đối soát sự cố P2 theo quy trình admin. Chưa có SQLSTATE của ba trace lịch sử.
3. **Chất lượng Agent.** Duyệt chuyên môn các bước nguồn nháp và kiểm toàn hội thoại mới từ trạng thái trống. Chưa có số liệu mới cho Gemini, embedding hay VN-SCOPE-8.3.
4. **Phạm vi Git.** Chỉ kiểm bản lắp ở nhánh nguồn. Không có kết quả CI từ xa hay triển khai máy đích trong đợt này. Nếu cần quay về bản trước, dừng đúng cụm thử riêng, dùng worktree tách ở `e60e5109eb3e`, lắp lại từ nguồn ghim rồi kiểm bằng hồ sơ thử riêng. Không xóa dữ liệu làm bằng chứng và không thay đổi nhánh đích.
