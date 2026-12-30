# V1 · Hàng đợi B1 qua HTTPS và khôi phục trace

[Đặc tả](spec.md) · [Cách chạy](runtime/README.md) · [API và trình duyệt](p0-queue-evidence.json) · [Số đo và diễn tập](p0-queue-live.json) · [Các bản thử](p0-queue-study.json) · [Bản trước](p0-financial-report.md)

Nhánh nguồn `feature/integration-v1` tiếp nối `83ab641b7945`. Đích dự kiến `develop@57fe68b5dd93`. Các thành phần ở cùng nhánh vì thay đổi thời điểm trả phản hồi tác động trực tiếp lên cả trace lẫn độ trễ. Gói kiểm thử cuối có 595 tệp với SHA-256 `ef881734c467743df6dfe7253ffd095b35b7fa683c9e0c2ab22ccfaa3f26aeae`. Chưa đẩy nhánh, chưa merge hoặc phát hành. Lượt này dùng tài khoản tổng hợp trên Windows cục bộ, API thật với PostgreSQL, HTTPS, OIDC thử và bộ replay đã ghim. Không gọi Gemini hoặc embedding, không mở test cuối ML và không thay VN-SCOPE-8.2.

**Mục tiêu 30 người dùng độc lập đã đạt trong ba lượt HTTPS trên máy thử.** p95 lần lượt là 149,38 / 138,19 / 144,81 ms. Trung vị giảm 18,9% so với bản trước. 4.800/4.800 đánh giá kéo dài có đủ mốc. Cả ba bài phục hồi đạt trên PG16 và PG18. V1 vẫn chưa đủ điều kiện phát hành. Hai mức tải dùng chung một tài khoản còn vượt ngưỡng. Xem [số đo bản cuối](#ket-qua-cuoi) và [việc còn lại](#con-thieu).

## 1. Điều đã đo trước khi sửa

### Vì sao B1 phải chờ

Bản trước đo ba lần qua HTTPS ở 30 tài khoản độc lập với p95 lần lượt 163,24 / 178,60 / 187,26 ms. Để xác định chỗ chờ, [bộ đo](queue_probe.py) bọc thao tác lấy và trả lượt thực của API, dùng đồng hồ đơn điệu từng tiến trình và kiểm đủ số cặp. Dùng ứng dụng cũ trước khi đổi mã chạy. Hai phép đo cùng công cụ nằm ở `before_protocol.diagnostics_only` trong [dữ liệu chẩn đoán](p0-queue-study.json). Mỗi cột dưới đây là trung bình của 600 yêu cầu mức 30. Cột sau thuộc bản tách hàng đợi `512550591d7a`, trước khi tối ưu kiểm phiên bản.

| Khoảng đo | Trước, ms | Sau, ms |
|---|---:|---:|
| Chờ ghi biên nhận | 37,055 | 1,435 |
| Chờ xử lý nghiệp vụ | 36,700 | 48,120 |
| Tổng hai lần chờ | 73,755 | 49,555 |
| Từ lúc nhận tới khi kiểm quyền | 83,76 | 64,03 |
| Giữ lượt ghi biên nhận | 7,020 | 7,971 |
| Giữ lượt xử lý | 40,869 | 47,557 |
| Ghi mốc cuối | 5,983 | 8,604 |

Sáu API, mỗi API có hai lượt. Trước sửa, một yêu cầu đi qua cùng hàng đợi hai lần. Việc ghi đầu chờ sau các tác vụ phân tích và việc ghi cuối giữ lượt xử lý kể cả sau khi đã trả body. Tổng giữ lượt bình quân là 47,889 ms. Trong 2,464 giây, 600 yêu cầu dùng khoảng 97,2% thời gian sẵn có của 12 lượt. Hai lần chờ chiếm 88,06% khoảng trước mốc kiểm quyền. Mốc ghi cuối đã nằm trong thời gian giữ lượt cũ. Không cộng nó lần nữa.

Sau sửa, chờ biên nhận giảm 35,620 ms nhưng chờ xử lý tăng 11,420 ms. Tổng chờ giảm 24,200 ms, tương đương 32,8%. Tỷ lệ chờ trong khoảng trước mốc kiểm quyền còn 77,39%. Đây là thời gian tường trung bình. Khi đo có gắn bộ đếm, p95 client 148,11 → 184,04 ms, CPU máy trước cửa sổ đo 27,1% → 40,0%. Chính lượt này cho thấy giảm thời gian chờ trung bình chưa đủ để bảo đảm p95. Bản mới cũng phải chờ ghi mốc cuối trước khi trả lời. Phép chấm chính thức dùng các lượt không gắn bộ đo.

### Vì sao có thể nhận HTTP 200 rồi thiếu trace

[Diễn tập](restart_check.py) trên PG18 dùng tiến trình riêng với bản trước. Cả hai bài đòi khôi phục đều **thất bại trước sửa**.

1. Buộc worker dừng ngay khi chuyển body cho ASGI. Trước đây mốc cuối chỉ được lưu trong `finally` sau khi chuyển body. Khởi động lại hai lần vẫn chỉ còn `request_received`.
2. Giữ khóa cả hai bảng lâu hơn thời gian thử lại và dừng worker. Việc gửi lại trong RAM đã cạn lượt, dữ liệu không còn ở đâu để gửi sau khởi động. Cả hai lần mở lại vẫn không có mốc.

Đây là hai cơ chế mất dữ liệu có thể tái hiện. Lượt lịch sử từng có 397/400 trace không lưu thông tin lỗi cần thiết để quy chính xác ba trường hợp cho từng cơ chế. Không tạo ngược dữ liệu lịch sử.

## 2. Thay đổi gắn với nguyên nhân

- [Phân lượt ở API](replay_io.py) dùng một lượt ghi đầu riêng và hai lượt xử lý trên mỗi worker. Không chiếm lượt khi chờ body. Trả lượt nghiệp vụ trước bước ghi cuối. Đường hủy vẫn nhả lượt. Không thay hạn mức, không thêm độ trễ phía máy phát tải.
- [Giao tiếp PostgreSQL](overlay/src/phisinglenai/persistence/wire.py) gửi hai giao dịch theo pipeline, giữ riêng commit của biên nhận và sự kiện đầu. Khi mất xác nhận, thử lại từng phần với đúng khóa. Lô cuối có quyết định vẫn dùng savepoint. Với B1 POST vừa ghi thành công, truy vấn đọc lại kiểm quyền, khóa chia sẻ và kiểm sự tồn tại phiên trong cùng câu lệnh. Giữ luồng đọc cũ cho GET và yêu cầu lặp.
- [Ghi trace](trace_delivery.py) hoàn tất ghi vào PostgreSQL hoặc [nhật ký SQLite](overlay/src/phisinglenai/observability/durable.py) trước khi gửi header. Nếu cả hai không ghi được thì trả 503. Khi việc nghiệp vụ đã commit, dùng khóa chống trùng để kiểm lại, không gửi lại POST tự động. Không tách mốc `assessment_committed` khỏi giao dịch P1.
- SQLite chỉ nhận siêu dữ liệu đã kiểm tra khi ghi chính thất bại, với `synchronous=FULL`. Dùng khóa thuê có hạn và kiểm lại dữ liệu đọc ra. Khi DB xác nhận, chỉ tiến trình có khóa hiện tại được xóa mục chờ. Không ghi lời người dùng, HTML, URL, token, nội dung lỗi DB hoặc đầu ra mô hình. Mục lỗi vĩnh viễn được cách ly. Giới hạn 8.192 mục, tối đa 128 KiB mỗi mục và thời hạn 30 ngày. [Quy trình](runtime/README.md) mô tả `journal`, `status` và xử lý tồn đọng.
- Chỉ bật tự động trong cụm V1 replay do launcher quản lý. Chết trước mốc cuối vẫn có thể tạo PARTIAL. Mốc cuối thể hiện ứng dụng đã chọn phản hồi, không chứng minh thiết bị đã nhận đủ dữ liệu. Không bảo vệ được mất đĩa cục bộ kèm lỗi DB. Bản sao lưu PostgreSQL không chứa phần tồn trong SQLite.

## 3. Kiểm tra độ bền

| Tình huống | Trước trên PG18 | Sau trên PG16 và PG18 |
|---|---|---|
| Dừng tiến trình lúc gửi body | 1/3 mốc | 3/3 mốc, không có mục chờ ngay khi dừng |
| Khóa cả hai bảng rồi thoát | 0/3 mốc | 3 mục chờ trước khi mở lại, 0 sau lần mở thứ nhất, 0 sau lần thứ hai. Có đúng 1 biên nhận và 3/3 mốc |

Cả hai phép thử khởi động lại dùng luồng phục hồi tự động ở mỗi lần mở lại của bản cuối. Phép thử bổ sung cho phép đúng một mục trong nhật ký. Khi chủ khóa chết, worker khác không được ghi sớm, mục mới bị từ chối nếu đầy và mục cũ chỉ được ghi một lần sau khi mô phỏng hết hạn khóa. Hai tình huống trong bảng dùng trace rút gọn gồm `request_received`, `access_checked` và `request_finished`. Bài tải đánh giá thật đòi đủ 11 mốc. [Bộ kiểm bổ sung](overlay/tests/integration/test_v1_journal.py) kiểm hai luồng tiêu thụ cạnh tranh, mất xác nhận, mục bị sửa, quá hạn, lỗi cả hai nơi ghi, lọc dữ liệu quyết định và thu hồi quyền. [Bảy bài thử cũ](overlay/tests/integration/test_v1_trace.py) vẫn kiểm cách xử lý khi không có nhật ký. Trong đó lỗi lâu hoặc vĩnh viễn có thể để lại trace thiếu theo đúng hành vi cũ. Không tính những trường hợp này là phục hồi bằng SQLite.

## 4. Thử nghiệm trước khi chốt cách kiểm phiên bản

Các số ở mục 4 thuộc bản tách hàng đợi `512550591d7a`. [Bản ghi trước tối ưu giao thức](p0-queue-study.json) giữ các phép đo kéo dài và bốn lượt dùng chung tài khoản trong `before_protocol`. Bản cuối được chấm riêng ở mục 5.

[Bộ tải](steady.py) dùng sáu API và tám kết nối DB mỗi API. Mỗi người một danh tính độc lập, một kết nối riêng, 20 POST liên tiếp, một yêu cầu đang chờ. Xuất phát cùng lúc, không nghỉ giữa các POST, không gửi lại, không bỏ yêu cầu đầu. Lần lượt có 200, 400 và 600 mẫu ở ba mức. HTTPS qua gateway với `fsync=on` và `synchronous_commit=on`. HTTP trực tiếp và bài ngắn M12 dùng DB tạm với `-F`. Không dùng HTTP để xác nhận mục tiêu HTTPS. Đơn vị thời gian là ms.

| Đường đo PG18 | p95 ×10 | p95 ×20 | p95 ×30 | p50 / p99 ×30 | CPU trước / trong ×30 |
|---|---:|---:|---:|---:|---:|
| HTTP trực tiếp | 59,01 | 103,10 | 123,91 | 102,74 / 138,52 | 19,9% / 96,7% |
| HTTPS lần 1 | 97,10 | 147,79 | 212,19 | 139,00 / 248,83 | 70,6% / 98,5% |
| HTTPS lần 2 | 106,35 | 147,52 | 220,24 | 152,49 / 281,51 | 54,7% / 99,4% |
| HTTPS lần 3 | 91,75 | 128,58 | 214,00 | 129,91 / 265,27 | 90,6% / 99,8% |
| HTTPS lần 4 | 109,76 | 133,85 | **143,76** | 109,15 / 162,76 | 32,6% / 95,1% |

Chỉ 1/4 lượt HTTPS mức 30 đạt `< 150 ms`. Trung vị p95 bốn lượt là 213,10 ms so với 178,60 ms ở ba lượt của bản trước, tăng 34,50 ms trên hai loạt đã đo. CPU nền giữa các lần chạy khác nhau và thời điểm chờ ghi trace đã đổi. Không quy toàn bộ chênh lệch cho riêng hàng đợi. Cả 6.000/6.000 yêu cầu của năm lần chạy đều khớp điểm, nhãn, tuyến, phiên bản, biên nhận, mốc cuối và thứ tự 11 mốc. Riêng HTTPS 30 người có đủ 2.400/2.400.

### Bài ngắn và các kết nối dùng chung tài khoản

| Bài | B1 ×10 | B1 ×30 | B3 ×30 |
|---|---:|---:|---:|
| M12 PG16 | 135,39 | 131,28 | 289,13 |
| M12 PG18 | 126,80 | 140,52 | 304,09 |
| HTTPS PG15 lần 1 | 174,00 | 224,73 | 458,40 |
| HTTPS PG15 lần 2 | 71,97 | 222,27 | 293,69 |
| HTTPS PG15 lần 3 | 168,55 | 535,22 | 453,97 |
| HTTPS PG15 lần 4 | 83,59 | 161,37 | 375,46 |

Bài ngắn M12 có 60 yêu cầu mỗi mức, 30 danh tính, B1 ×30 trước đây là 158,36 trên PG16 và 149,12 trên PG18. Hai bộ tích hợp chạy đồng thời. SUPPORT ×10 hiện là 2.814,09 và 2.392,91 ms. Độ trễ này cần theo dõi riêng.

PG15 dùng máy chủ đang chạy, TLS thật trên loopback, cùng tài khoản cho 30 kết nối và 60 yêu cầu mỗi mức. Mỗi lượt có thêm 12 yêu cầu tham chiếu mỗi mode, tổng cộng 384 POST cho B1 và B3. Lượt 3 có p95 phía máy chủ 453 ms ở B1 ×30. Trong sáu phản hồi chậm nhất của lượt đó, khoảng từ mốc ghi đánh giá đến mốc hoàn tất khóa chống trùng trung bình 236,55 ms. Khoảng này bao gồm chờ DB và điều phối luồng. Không coi đó là riêng thời gian ghi WAL hoặc bằng chứng cho một khóa cụ thể.

Trên bản tách hàng đợi, 18/27 mức B1 đạt, 9 mức vượt hoặc bằng giới hạn nên mã thoát là 2. Không xét đạt theo lần nhanh nhất hoặc lấy trung bình để bỏ qua lần chậm.

### Kiểm tra giả thuyết sau khi tách hàng đợi

[Hồ sơ thử nghiệm](p0-queue-study.json) gồm ba bản trung gian và phép thử riêng trên tiến trình dùng một lần. Các lượt này có đo bên trong worker, chỉ để giải thích nguyên nhân, không dùng chấm đạt.

| Bản thử tích lũy | CPU trước / trong mức 30 | Chờ hai hàng, ms | p95 HTTPS ×30, ms |
|---|---:|---:|---:|
| Tách hàng ghi đầu | 84,1% / 98,9% | 61,808 | 223,93 |
| Gửi biên nhận và mốc đầu qua pipeline | 72,2% / 99,3% | 71,298 | 255,86 |
| Đọc lại có kiểm quyền trong một câu lệnh | 100% / 100% | 80,348 | 367,27 |

Thời gian ghi đầu trung bình giảm từ 16,065 xuống 9,203 ms giữa hai lượt đầu. Mức tải nền quá khác nhau để dùng các số này ước lượng mức cải thiện p95 do mã. Bản tách hàng hoàn chỉnh có một khoảng ít nhất 200 ms khi cả 12 lượt nghiệp vụ của sáu API cùng bị chiếm, hai thao tác ghi đầu và bốn thao tác ghi cuối cũng chưa xong. Chưa có bằng chứng quy khoảng dừng chung đó cho một tiến trình hệ điều hành cụ thể.

[Bộ đo chi phí](queue_probe.py) lấy mẫu chờ PostgreSQL trong cụm tạm. Ở 30 người, 189 lần lấy mẫu quan sát 430 phiên ở trạng thái chờ lệnh trong giao dịch và 172 quan sát khi đang ghi hoặc chờ ghi WAL ở trạng thái active. Một lần lấy mẫu có thể ghi nhận nhiều phiên. Các con số đếm quan sát, không phải số giao dịch độc lập hoặc tỷ lệ thời gian. Tổng CPU sáu API ước lượng 5,63 lõi trong cửa sổ đo. Đồng hồ CPU từng luồng có độ phân giải giới hạn, phần suy luận và giải thích chạy ở luồng khác. Không cộng các khoảng lồng nhau.

Để kiểm tra chi phí giao tiếp giữa ứng dụng và DB, so sánh lệnh riêng với pipeline trong tiến trình thử. Hai bên cùng chạy ba SELECT trên một giao dịch. Trước khi mở mỗi mức thử có tối đa 10 lần lấy mẫu CPU cách nhau một giây, dừng đợi khi CPU không quá 25%. Không nghỉ giữa các POST. Ở mức 30, CPU nền hai bên là 20,1% và 50,5%. Thời gian trung bình riêng của bước khóa và kiểm lại phiên bản lần lượt 4,148 và 2,467 ms, giảm 40,5%. Mức 10 giảm 3,316 → 2,434 ms và mức 20 giảm 4,161 → 2,842 ms. p95 toàn bộ mức 30 là 176,01 và 159,51 ms, đều còn cao. Biên bản `protocol_comparison` lưu riêng hai phép thử.

Vì chi phí bước này giảm ở cả ba mức, bản cuối [gửi ba SELECT theo thứ tự](overlay/src/phisinglenai/persistence/wire.py) trong giao dịch nghiệp vụ, chờ đầy đủ kết quả rồi mới kiểm hai phiên bản và hạn snapshot. Đường cũ được dùng khi không có hỗ trợ. Không áp dụng cho truy vấn tùy ý. Không ghép COMMIT hoặc các thao tác phải quyết định theo kết quả trung gian.

<a id="ket-qua-cuoi"></a>

## 5. Bản cuối sau tối ưu kiểm phiên bản

[Kết quả kiểm thử](p0-queue-evidence.json) và [số đo máy khách](p0-queue-live.json) đều đối chiếu mã bản dựng. Vẫn dùng sáu API, tám kết nối DB mỗi API, mỗi người 20 POST. Bài chẩn đoán không tham gia chấm. Mỗi ô thời gian tính bằng ms.

| PG18 | p95 ×10 | p95 ×20 | p95 ×30 | p50 / p99 ×30 | CPU trước / trong ×30 |
|---|---:|---:|---:|---:|---:|
| HTTP | 58,35 | 93,64 | 128,11 | 102,22 / 147,54 | 31,20% / 98,20% |
| HTTPS lần 1 | 88,22 | 110,30 | 149,38 | 111,28 / 179,73 | 34,30% / 97,80% |
| HTTPS lần 2 | 83,92 | 108,66 | 138,19 | 106,45 / 159,52 | 29,80% / 93,00% |
| HTTPS lần 3 | 91,73 | 117,60 | 144,81 | 108,44 / 161,01 | 19,10% / 96,10% |

HTTPS mức 30 có **3/3 lần dưới 150 ms**. Trung vị các p95 là 144,81 ms, giảm 33,79 ms so với 178,60 ms của bản trước. Đây là so sánh mô tả trên máy dùng chung. 4.800/4.800 phản hồi khớp kết quả, đủ biên nhận và 11 mốc trace. Riêng HTTPS mức 30 có 1.800 yêu cầu.

| Bài ngắn | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 | SUPPORT ×10 |
|---|---:|---:|---:|---:|---:|---:|---:|
| M12 PG16 | 41,41 | 97,92 | 144,03 | 53,71 | 104,89 | 246,91 | 1.202,43 |
| M12 PG18 | 40,24 | 97,23 | 135,72 | 72,55 | 146,75 | 168,52 | 1.707,07 |
| HTTPS PG15 lần 1 | 29,87 | 93,10 | 210,92 | 42,44 | 99,93 | 285,23 | — |
| HTTPS PG15 lần 2 | 25,66 | 81,63 | 188,76 | 52,55 | 112,47 | 286,62 | — |

**18/20 mức B1 đạt** theo [điều kiện nghiêm ngặt](runtime/job_proof.py). Mức một người, B3 và SUPPORT là số tham khảo ngoài phép chấm B1. PG15 dùng cùng một tài khoản. Mỗi lần đối soát 192 trace B1, gồm 12 lượt tham chiếu.

Trong lượt đo có gắn bộ đếm, 30 người chờ trung bình 1,91 ms trước ghi đầu và 47,07 ms trước xử lý. Tổng 48,98 ms, giảm 33,60% so với 73,76 ms ban đầu. Bước kiểm phiên bản cuối mất trung bình 2,61 ms mỗi yêu cầu, có 600 lần gọi trên 600 yêu cầu. CPU trung bình của sáu API tương đương 5,51 lõi. Lượt này còn lấy mẫu DB và đo chi phí từng hàm, khác mức can thiệp so với phép đo đầu.

### Vì sao còn hai mức chưa đạt

[Điều kiện phát hành](runtime/queue_proof.py) trả mã 2. Cả hai mức trượt đều là B1 ×30 trên PG15, bài 60 yêu cầu với một tài khoản. Hai lượt này không thể thay bằng bài có kết nối mở sẵn.

| Cùng tài khoản trên PG15 | p95 client ×30 | p95 server ×30 | Số kết nối mới trong 60 POST |
|---|---:|---:|---:|
| Bình thường, lần 1 | 210,92 | 187 | 20 |
| Bình thường, lần 2 | 188,76 | 156 | 20 |
| Mở trước qua health, lần 1 | 137,81 | 141 | 0 |
| Mở trước qua health, lần 2 | 144,09 | 125 | 0 |

Thời gian p95 để kết nối mới sẵn sàng là 30,30 và 47,81 ms. Nhưng ngay cả khi nhìn từ server, hai lần bình thường đã quá 150 ms. Trong sáu phản hồi server chậm nhất, trung bình tới mốc kiểm quyền là 108,75 và 108,55 ms. Mở kết nối trước làm thay đổi cả thời điểm yêu cầu đến máy chủ. Không lấy hiệu hai phân vị làm chi phí riêng của TLS. Số đo server có độ phân giải đồng hồ khác client và chưa tính thời gian lưu mốc cuối.

[Lấy mẫu PostgreSQL](runtime/live_waits.py) ở lượt chẩn đoán thứ ba trên PG15 thấy 334 quan sát trong 47 lần có hoạt động, p95 client 196,62 ms. Không bắt gặp chờ khóa hàng trên bảng hạn mức trong các lần lấy mẫu. Không thể từ đó loại trừ khóa ngắn. Bằng chứng hiện tại cho thấy có chi phí mở đồng thời nhiều kết nối và thời gian chờ phía API. Chưa có cơ sở thay hạn mức hoặc bỏ kiểm quyền. Hai lượt mở trước, một lượt lấy mẫu DB và các lượt chẩn đoán PG18 đều tách khỏi 20 mức chấm.

## 6. Kiểm thử hồi quy toàn hệ thống

Hai lượt API chạy chồng ban đầu cùng có 972 bài đạt và một lỗi chờ worker quá 40 giây ở bài M12 trước khi có mẫu tải. Một tiến trình con thoát với mã 1. Nhật ký không xác định chính xác lý do tiến trình dừng. [Kết quả các lần đầu](p0-queue-study.json) vẫn được giữ. Chạy lại nguyên hai bộ với thời điểm khởi động lệch nhau, giữ nguyên ngưỡng và mã ứng dụng.

| Phạm vi | Kết quả trên bản cuối |
|---|---|
| PG16 | 973 kiểm thử đạt, 60 thao tác HTTP, 26 kịch bản. Chặn 20/20 lần đọc sau thu hồi. Phân loại đúng 20, từ chối 20, ghi 40 audit. Duyệt 2.000 trace qua 20 trang, báo cắt ở giới hạn và vẫn tìm đúng mốc ngoài cửa sổ. |
| PG18 | 973 kiểm thử đạt, 60 thao tác HTTP, 26 kịch bản. Chặn 20/20 lần đọc sau thu hồi. Phân loại đúng 20, từ chối 20, ghi 40 audit. Duyệt 2.000 trace qua 20 trang, báo cắt ở giới hạn và vẫn tìm đúng mốc ngoài cửa sổ. |
| Trace | 14 bài tập trung đạt trên PG18, đã nằm trong bộ đầy đủ. Ba bài khởi động lại, khóa DB và hết chỗ đạt trên từng PG16 và PG18. |
| Web và XAI | Hai kiểm thử trình duyệt USER và admin trên PG16, một kiểm thử hiển thị XAI trên PG18. Frontend qua kiểm kiểu, hợp đồng OpenAPI, 34/34 kiểm thử API, build và kiểm gói. |
| HTTPS cục bộ | Bảy tài khoản, 22 lần từ chối đúng, không rò ra mạng ngoài. Kiểm truy cập trace có audit, thu hồi ticket, 11 mốc trên giao diện và dữ liệu đã che. |
| Agent | 48/48 ca hướng dẫn, 60/60 ca JOB. Với hai dữ kiện đã xác nhận, đúng 480/480 lượt sửa hoặc rút trong kho cũ. Riêng 33 phiên INVEST và RECOVERY qua worker và API đều giữ P1, không hỏi lại, không ghi trùng. 53 lượt dẫn đúng mã mục. |
| RAG | Đối soát 29 tệp lưu, 27 tệp liên kết, 12 mục, 24 bước nháp. Loại 13 biến thể sai. Không có đánh giá mới từ chuyên gia. |
| Phục hồi PG15 | 23/23 mục khớp, 2.952 snapshot, 89.632 sự kiện trace, 200 audit, 682 sự kiện ngữ cảnh và 250 bản tư vấn. Chặn phiên bản cố tình tạo sai lệch. |
| Tái lập | Hai lần lắp có cùng SHA-256. Hai bài kiểm bộ lắp, bảy bài chấm ngoại tuyến, Ruff, kiểm cú pháp Node và kiểm diff đều đạt. Pytest có cảnh báo Starlette về TestClient dùng httpx. |

<a id="con-thieu"></a>

## 7. Việc còn lại và cách quay lui

1. **B1 ở tải dồn dùng một tài khoản.** Giữ hai mức PG15 ×30 trong điều kiện phát hành. Đo tiếp bằng cùng phiên bản DB và bộ phát tải tách máy, đối chiếu một tài khoản với 30 tài khoản ở đúng 60 yêu cầu, giữ nguyên tỷ lệ kết nối mới. Ghi thời điểm vào gateway, trước và sau khi lấy lượt ở API và thời gian chờ ghi WAL. Lần đạt sát ngưỡng nhất trên PG18 chỉ dư 0,62 ms. Ba lượt 20 POST mỗi người chưa chứng minh đáp ứng liên tục trong nhiều giờ.
2. **Vận hành.** Bộ thu thập có heartbeat mới, 0 sự kiện không hợp lệ và không bị cắt dữ liệu. Hàng đợi nghiệp vụ và nhật ký trace còn 0 mục chờ, 0 mục bị chặn. Tín hiệu `COLLECTOR_STALE` là `NORMAL` nhưng sự cố P2 vẫn `OPEN`. Chưa đóng thay quản trị viên. Chưa có phép thử mất cả ổ đĩa hoặc phục hồi chéo máy.
3. **Agent và RAG.** Bộ lưu 8.2 bắt đầu từ hội thoại trống vẫn có 351/480 lượt đúng cả ngữ cảnh và hành động, 101 hỏi rõ và 178/480 đạt thêm điều kiện nguồn trực tiếp. Khớp 1.452/1.920 bước theo mã dự đoán, 1.920/1.920 với mã đã xác nhận. Còn 24 bước `DIRECT_DRAFT` cần duyệt. 480/480 ở bảng trên là hồi quy sửa dữ kiện đã xác nhận, không thay cho đánh giá từ đầu hoặc bộ độc lập mới. Chưa làm VN-SCOPE-8.3.
4. **Git và khôi phục.** Chỉ kiểm cụm replay trên nhánh nguồn. Chưa chạy CI từ xa, chưa triển khai production. Để quay lui, dừng nhận yêu cầu mới, đợi giao hết mục chờ, xác minh `journal` và bảo toàn tệp ngoài DB nếu có mục cách ly. Dừng đúng cụm riêng, lắp lại `83ab641b7945` trong worktree riêng và kiểm trên bản sao. Bản cũ không đọc được nhật ký mới. Không xóa dữ liệu tồn hoặc tự phát lại yêu cầu người dùng.
