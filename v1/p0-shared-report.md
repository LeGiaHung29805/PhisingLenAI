# V1 · B1 qua HTTPS khi 30 người dùng chung tài khoản

[Đặc tả](spec.md#p0-v1--30-người-dùng-chung-một-tài-khoản-qua-https) · [Cách chạy](runtime/README.md#b1-qua-https-với-một-tài-khoản) · [Số đo đối chứng](p0-shared-study.json) · [API và giao diện](p0-shared-evidence.json) · [Tải và phục hồi](p0-shared-live.json) · [Đợt trước](p0-queue-report.md)

Nhánh nguồn `feature/integration-v1` tiếp nối `8aa92d3ed218`. Đích dự kiến `develop` ở `57fe68b5dd93` lúc bắt đầu. Trong lúc kiểm thử, `develop` đã tiến tới `99e577b22ce1`, chứa bản cũ `8aa92d3ed218`. Thay đổi B1 trong báo cáo này chưa được đưa vào `develop`. Bản thử khóa ở SHA-256 `9db9a8defaddac68d25246e554c982131d0620c84f031c7d7487015374ca5689`, gồm 597 tệp. Thử trên Windows cục bộ, PostgreSQL thật, HTTPS trên loopback, dữ liệu replay và tài khoản thử. Không gọi Gemini hoặc dịch vụ embedding. Giữ nguyên VN-SCOPE-8.2 và tập kiểm thử cuối ML.

**Chưa đạt mục tiêu 150 ms.** Bốn lần B1 HTTPS dùng chung một tài khoản tại mức 30 đều vượt ngưỡng. p95 thấp nhất 230,24 ms, trung vị 491,55 ms. Không có cơ sở nới hạn mức hay bỏ bước xác thực. Phần có thể cải thiện bằng cách gộp lệnh ghi nhỏ hơn nhiều so với phần chờ khi các tiến trình cạnh tranh tài nguyên. Chưa đủ điều kiện phát hành.

| Cần đọc | Nội dung |
|---|---|
| [Số đo theo tài khoản](p0-shared-study.json) | So một tài khoản với 30 tài khoản. So lệnh riêng, chỉ gộp ghi và gộp cả đọc. |
| [Kiểm thử chức năng](p0-shared-evidence.json) | Ma trận API, web, bộ replay và lỗi trace trên hai phiên bản PostgreSQL. |
| [Nghiệm thu V1](p0-shared-live.json) | Xem `b1_latency` để biết từng mức chưa đạt. `https` là các bài tải thật trên cụm thử PG15. `single_account_diagnostics` chỉ là chẩn đoán. |


## 1. Vì sao cùng một tài khoản vẫn chậm

Hai lần đo đã lưu ở [đợt trước](p0-queue-report.md) cho p95 B1 tại 30 người là 210,92 và 188,76 ms. Ba lần đo lại trước thay đổi trên bản đã Việt hóa đều vượt 150 ms. Lần đầu trùng một bài tải khác. Tải nền cũng thay đổi ở những lần sau.

| Đợt trước sửa trên PG15 | B1 ×10 | B1 ×30 | p95 tới khi TLS sẵn sàng, 20 lượt mở mới | B3 ×30 |
|---|---:|---:|---:|---:|
| Trùng tải | 382,38 | 558,35 | 238,23 | 522,42 |
| Đo lại 1 | 130,52 | 425,37 | 219,18 | 609,06 |
| Đo lại 2 | 327,96 | 768,57 | 85,18 | 497,21 |

Đơn vị ms. Các cột thuộc các phân phối khác nhau. Chỉ riêng thời gian chờ kết nối ở hai đợt đầu đã vượt mức 150 ms trong nhóm mở mới. Ở đợt thứ ba, thời gian sau khi gửi xong yêu cầu lại tăng mạnh. Độ trễ có nhiều nguyên nhân.

Một lần đo trước sửa dừng khi cụm thử không còn hoạt động. Một lần khác dừng ở lượt B3 do ứng dụng trả về B1 với lý do `B3_TIMEOUT`, đã xác nhận trong dữ liệu snapshot. Không có đủ một đợt để chấm trong hai trường hợp đó.

### Thử giả thuyết khóa theo tài khoản trước khi sửa

[Thí nghiệm](account_study.py) giữ một cụm sáu API với 12 lượt xử lý, cùng gateway, chứng chỉ, cơ sở dữ liệu và bộ URL tham chiếu. Mỗi đợt dùng một tiến trình client mới, 12 lượt tham chiếu và 60 yêu cầu ở từng mức 1, 10, 30. So 60 lượt cuối, gồm 20 lần mở mới và 40 lượt dùng lại kết nối. Đổi số tài khoản theo thứ tự 1, 30, 30, 1, 1, 30. Có 1.152 đánh giá mỗi phiên thử, trong đó 360 lượt dùng để phân tích mức 30. Tất cả có khóa yêu cầu riêng. Dùng tài khoản chung không đồng nghĩa gửi lặp cùng một giao dịch.

| Trước sửa | Một tài khoản | 30 tài khoản |
|---|---:|---:|
| Ba p95 client | 553,94 / 257,55 / 304,93 | 384,49 / 371,74 / 374,55 |
| Trung vị p95 client | 304,93 | 374,55 |
| CPU trước / trong đợt, % | 46,6 / 70,2 | 61,5 / 71,4 |
| Chờ nhận lượt xử lý | 47,27 | 46,23 |
| Giữ lượt xử lý | 85,69 | 98,43 |
| Kiểm hạn mức trong bước kiểm quyền | 5,11 | 5,88 |
| Ghi P1 từ sau quyết định đến hoàn tất | 23,38 | 28,25 |
| Đọc lại và chuẩn bị phản hồi | 10,49 | 11,06 |
| Phần thời gian ngoài API | 49,13 | 69,08 |

Các hàng công đoạn là trung vị của ba giá trị trung bình tính theo đợt, đơn vị ms. Không cộng chúng với nhau. [Bộ đo API](account_meter.py) ghi thời gian tường, kể cả khi tiến trình chưa được cấp CPU. Thời gian ngoài API gồm đường truyền cục bộ, chờ CPU, thiết lập kết nối, chuyển tiếp và xử lý tại client. CPU lấy trên toàn máy. Bộ đếm WAL áp dụng cho cả cụm trong một đợt gồm 192 yêu cầu.

**Tách tài khoản vẫn chậm.** Hạn mức theo tài khoản có chi phí nhưng dữ liệu không ủng hộ giả thuyết rằng khóa hạn mức là khâu chính. Không thể kết luận dùng chung nhanh hơn vì tải nền khác nhau. Trong ba đợt chung tài khoản, thời gian trung bình của yêu cầu mở mới cao hơn yêu cầu dùng lại lần lượt 131,21 / 43,50 / 34,33 ms. Đây là chênh lệch từ đầu đến cuối, gồm cả vị trí của yêu cầu trong hàng đợi.

**Chỗ chờ có thể sửa trong API.** Khi 30 yêu cầu cùng đến, 12 lượt xử lý không thể nhận cả 30 cùng lúc. Trong lúc giữ lượt, luồng cũ đợi nhiều lần giữa các lệnh độc lập trên cùng kết nối. Cụ thể, đặt thời hạn, ghi P1 và đọc lại phiên bản chờ ba lần riêng. Giao dịch kiểm quyền ghi và giao dịch dựng phản hồi còn đợi lệnh mở giao dịch trước truy vấn đầu. Mỗi lần chờ có thể kéo theo một lần tiến trình phải đợi được chạy lại. Trong sáu yêu cầu lâu nhất của đợt chung đầu, riêng khoảng ghi P1 trung bình 260,98 ms. Hai đợt còn lại chỉ 24,00 và 27,49 ms. Không gán toàn bộ khoảng này cho khóa hoặc ghi đĩa.

## 2. Thay đổi và giới hạn

- [Bước ghép](burst_io.py) chỉ hoãn đặt thời hạn đến đầu nhóm ghi B1 mới trong replay khi không có đối tượng hay tham chiếu phải khóa. Giữ nguyên thời hạn tổng. Không thêm lượt xử lý, bỏ kiểm quyền hay thay hạn mức.
- [Giao thức PostgreSQL](overlay/src/phisinglenai/persistence/wire.py) gửi các lệnh ghi và ba truy vấn kiểm phiên bản theo thứ tự trong một nhóm. PostgreSQL vẫn chờ khóa trước khi lấy ảnh chụp mới ở câu cuối. Ứng dụng kiểm tra kết quả sau đồng bộ. Lệnh hoàn tất giao dịch luôn nằm ngoài nhóm.
- Trên kết nối replay đủ điều kiện, gửi lệnh mở giao dịch cùng truy vấn đầu khi kiểm quyền ghi hoặc đọc lại P1. Chỉ lưu mẫu SQL đã biên dịch. Không dùng lại giá trị quyền, khóa, điểm, kết quả hoặc dữ liệu giữa các tài khoản. Giữ đường gọi cũ khi trình điều khiển không hỗ trợ hoặc đang trong giao dịch lồng.
- [Kiểm thử giao dịch](overlay/tests/integration/test_v1_journal.py) xác nhận khi hết hạn hoặc đổi phiên bản KB hay mô hình, giao dịch bị hủy. Kiểm thử riêng đổi chủ sở hữu trên cùng kết nối, thiếu hàng, thừa hàng và trường hợp tắt tối ưu. Bài kiểm thử trình duyệt và API dùng cùng ứng dụng đã ghép.
- [Bộ chấm](runtime/queue_proof.py) yêu cầu hai đợt PG15 trở lên, đúng một tài khoản và đúng tỷ lệ mở mới. Chế độ `--shared` ghi tệp riêng, giữ nguyên bằng chứng cũ. Các phép đo có gắn bộ đếm không được dùng thay số đo nghiệm thu.

### Đối chứng sau khi thay cách gửi lệnh

Hai lần chẩn đoán đầu xử lý đủ 1.152 lượt mỗi lần nhưng xuất hiện một nhóm mở 21 thay vì 20 kết nối mới. Hai lần này không dùng cho phép so khớp cố định. Đã đổi thứ tự ghi thống kê trong công cụ để giữ số liệu ngay cả khi điều kiện về số kết nối không đạt. Phiên hoàn chỉnh sau đó dùng đúng 20 lần mở mới ở cả sáu đợt.

| Chỉ số | Một tài khoản trước → sau | 30 tài khoản trước → sau |
|---|---:|---:|
| Ba p95 sau sửa | 569,73 / 381,79 / 909,75 | 358,17 / 340,57 / 585,52 |
| Trung vị p95 client | 304,93 → 569,73 | 374,55 → 358,17 |
| CPU trong đợt, % | 70,2 → 78,1 | 71,4 → 76,1 |
| Chờ nhận lượt | 47,27 → 83,14 | 46,23 → 59,62 |
| Giữ lượt xử lý | 85,69 → 124,74 | 98,43 → 88,35 |
| Kiểm hạn mức | 5,11 → 5,29 | 5,88 → 5,33 |
| Ghi P1 | 23,38 → 34,03 | 28,25 → 23,59 |
| Đọc lại và chuẩn bị phản hồi | 10,49 → 13,10 | 11,06 → 10,72 |
| Ngoài API | 49,13 → 82,06 | 69,08 → 91,55 |

Độ trễ của một tài khoản tăng 264,80 ms ở trung vị p95 trong khi cấu hình 30 tài khoản giảm 16,38 ms. CPU đo ngay trước đợt cuối lên tới 100%. Độ trễ tăng ở cả phần ngoài API và phần suy luận giữ nguyên mã. Hai loạt này chưa đủ để kết luận thay đổi cách gửi lệnh làm tăng hay giảm p95.

### Kiểm tra riêng ảnh hưởng của cách gửi lệnh

Giữ nguyên một tài khoản, sáu API, cùng cơ sở dữ liệu PG15 và gateway. Mỗi chế độ được đo bốn đợt xen kẽ, tổng 2.304 POST. 12 đợt có đúng 20 lần mở mới ở mức 30. Bộ đo dùng một biến chia sẻ của tiến trình thử để chọn chế độ giữa hai đợt. Không có yêu cầu đang xử lý khi đổi chế độ. Không bật được qua HTTP. Xem `protocol_controls` trong [bảng số liệu](p0-shared-study.json).

| Chế độ | p95 bốn đợt tại mức 30 | Trung vị p95 | Ghi P1 | Đọc lại | Giữ lượt | CPU trong đợt |
|---|---|---:|---:|---:|---:|---:|
| Các lệnh tách như trước | 960,86 / 616,03 / 426,00 / 423,38 | 521,02 | 38,73 | 14,73 | 132,39 | 87,45% |
| Chỉ gộp nhóm ghi và kiểm | 540,42 / 471,63 / 508,14 / 492,95 | 500,55 | 31,48 | 14,24 | 125,10 | 85,45% |
| Gộp cả lần đọc đầu | 531,10 / 493,37 / 734,30 / 454,37 | 512,24 | 32,66 | 15,36 | 134,26 | 88,55% |

Ghi P1 giảm khoảng 18,7% ở phương án chỉ gộp nhóm ghi và 15,7% ở phương án gộp cả lần đọc đầu. Trung vị p95 toàn luồng giảm tương ứng 3,9% và 1,7%. Cả hai chỉ nhanh hơn cách cũ ở 2/4 cụm ba đợt. Phần đọc thêm chưa chứng minh được lợi ích độc lập. Không suy rộng các tỉ lệ này thành mức cải thiện khi phát hành. Nhánh thử dùng phương án gộp cả lần đọc đầu trên kết nối replay đủ điều kiện. Không đề nghị bật rộng hơn. Cần kiểm tra lại phương án chỉ gộp nhóm ghi trên máy đủ tài nguyên trước khi quyết định giữ phần đọc.

Hai lần chẩn đoán chưa đạt điều kiện đã được loại riêng. Lần đầu gặp đúng giới hạn 1.200 lượt/phút. Công cụ nay chờ ngoài đợt khi không còn đủ 192 lượt. Ở lần tiếp theo, bộ đếm phát hiện chế độ cũ vẫn dùng một truy vấn mới, chỉ thấy 9 lệnh qua SQLAlchemy thay vì 10. Đã sửa chỗ thay hàm trong tiến trình thử. Lần đủ điều kiện kiểm đúng số lệnh 10 / 10 / 8 theo ba chế độ và chờ 10,72 giây ngoài đợt. Hai truy vấn chuyển sang trình điều khiển trực tiếp vẫn chạy, vì vậy 8 là số câu lệnh được SQLAlchemy quan sát.

## 3. Tải thực tế trên cụm PG15

Bốn đợt dùng đúng `stack.py capacity` với sáu API, một tài khoản, 12 lượt đối chiếu mỗi chế độ, 60 yêu cầu mỗi mức đồng thời. Không làm nóng trước socket, không thêm lần gửi lại, không dùng kết quả của thí nghiệm thay cho đo trực tiếp.

| Đợt | B1 ×1 | B1 ×10 | B1 ×30 | B1 ×30 p50 / p99 | B3 ×1 | B3 ×10 | B3 ×30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 78,40 | 284,12 | 731,65 | 331,68 / 939,14 | 118,46 | 258,99 | 779,09 |
| 2 | 69,12 | 196,03 | 498,14 | 307,38 / 599,67 | 121,97 | 280,65 | 973,51 |
| 3 | 103,88 | 221,86 | 484,96 | 261,55 / 693,50 | 138,54 | 153,83 | 440,37 |
| 4 | 35,90 | 77,24 | 230,24 | 169,46 / 257,30 | 67,85 | 133,33 | 419,49 |

Các ô ngoài cột p50 / p99 đều là p95, đơn vị ms. Chỉ 1/4 đợt đạt mục tiêu B1 ở 10 người, 0/4 ở 30 người. Trung vị p95 mức 30 là 491,55 ms. Mức tốt nhất 230,24 ms vẫn vượt 80,24 ms. B3 ở 30 người có 2/4 đợt vượt 500 ms. Bốn đợt có đủ 768/768 mốc kết thúc B1, không phát sinh lần gửi đến nhà cung cấp LLM.

| B1 ×30 | Số lượt mở mới / dùng lại | p95 đến khi TLS sẵn sàng | p95 sau khi gửi, mở mới | p95 sau khi gửi, dùng lại |
|---|---:|---:|---:|---:|
| 1 | 20 / 40 | 123,38 | 773,63 | 712,50 |
| 2 | 20 / 40 | 111,98 | 481,96 | 412,71 |
| 3 | 20 / 40 | 64,31 | 506,51 | 402,81 |
| 4 | 20 / 40 | 36,24 | 205,27 | 216,88 |

Ngay cả nhóm dùng lại kết nối vẫn chậm sau khi gửi xong. Chỉ tối ưu TLS không đủ để giải quyết độ trễ. Bốn đợt này chạy trên máy đang dùng cho nhiều việc. Không có số đo CPU đồng bộ từng lượt của `capacity`. Không thể quy mọi thay đổi p95 cho bản sửa.

Hai đợt so sánh bổ sung mở trước toàn bộ kết nối qua GET health, p95 B1 ở 30 người là 282,92 và 368,34 ms. Hai đợt đều không đạt và không nằm trong bốn đợt chính thức. Bài lấy mẫu DB riêng cho cùng tài khoản ghi nhận 6 lần chờ khóa giao dịch ở hạn mức trong 354 quan sát phiên tại mức 30. Có cạnh tranh trên cùng dòng nhưng chưa thấy bằng chứng đây là phần chiếm nhiều thời gian nhất.

### Bám theo trace của chính bốn đợt dùng chung tài khoản

Bộ chấm ghép từng đợt với dữ liệu trong DB và xác minh thứ tự 11 mốc. Từng cửa sổ 30 người có 60 trace. Ngoài p95 ở máy chủ, các cột cuối là trung bình sáu trace lâu nhất mỗi đợt, tính bằng ms.

| Đợt | p95 client | p95 máy chủ | Trung bình mỗi ca chậm | Đến lúc kiểm quyền | Quyết định → mốc ghi P1 | Mốc ghi P1 → hoàn tất khóa yêu cầu | Sau khi ghi |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 731,65 | 640 | 685,00 | 98,16 | 21,88 | 437,51 | 34,75 |
| 2 | 498,14 | 406 | 408,67 | 253,57 | 20,67 | 23,62 | 16,60 |
| 3 | 484,96 | 406 | 437,50 | 136,52 | 39,12 | 184,49 | 33,68 |
| 4 | 230,24 | 203 | 203,17 | 138,67 | 5,47 | 14,72 | 11,01 |

- Cả bốn đợt đều vượt ngưỡng từ phía máy chủ. Sáu ca chậm ở đợt tốt nhất mất khoảng 68,3% thời gian trước mốc kiểm quyền. Khoảng này gồm cả biên nhận và chờ vào xử lý. Không thể gán toàn bộ 138,67 ms cho truy vấn kiểm hạn mức.
- Ở đợt 1 và 3, thời gian hoàn tất giao dịch chiếm phần lớn nhất. Mốc `assessment_committed` được tạo trong nhóm ghi trước khi nhóm chờ kết quả. Khoảng tiếp sau gồm cả kết quả lệnh ghi, kiểm phiên bản, cập nhật khóa yêu cầu và hoàn tất giao dịch. Không thể gọi toàn bộ khoảng đó là thời gian `COMMIT` hay chờ đĩa.
- Khi một lượt xử lý bị giữ lâu thì các yêu cầu kế tiếp cùng hàng phải chờ. Thời gian trước kiểm quyền có thể tăng cả ở yêu cầu có giao dịch riêng rất nhanh. Không lấy hiệu hai p95 làm thời gian mạng.

### Tách riêng thời gian xác nhận giao dịch

Đo thêm sáu đợt cùng cấu hình PG15, 1.152 POST. Các mốc mới bao quanh nhóm ghi, câu lệnh hoàn tất khóa yêu cầu và lời gọi xác nhận của trình điều khiển. Kiểm đúng thứ tự, số lần kết nối và tổng sáu khoảng thành phần của giao dịch. Số dưới đây là thời gian tường trung bình của sáu yêu cầu chậm nhất ở từng đợt có một tài khoản. Đây là phép đo mới. Không dùng số này để chia ngược 437,51 ms của đợt trước.

| p95 đầu cuối của đợt | Toàn khoảng ghi P1 | Trước nhóm ghi | Gửi lệnh ghi | Kiểm phiên bản và chờ nhóm trả kết quả | Cập nhật khóa | Lời gọi `COMMIT` | Còn lại |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 577,16 | 253,845 | 25,039 | 4,395 | 218,775 | 3,122 | 1,455 | 1,059 |
| 334,81 | 37,177 | 15,855 | 3,748 | 5,983 | 3,673 | 6,119 | 1,799 |
| 527,52 | 47,592 | 10,333 | 6,225 | 22,727 | 4,094 | 3,443 | 0,769 |

Trong đợt chậm nhất, phần kiểm phiên bản và chờ nhóm trả kết quả chiếm 86,2% thời gian ghi P1 của sáu ca lâu nhất. Với 30 tài khoản riêng cũng có một đợt chờ 228,489 ms ở đúng phần này, còn xác nhận giao dịch là 2,449 ms. Tính trên toàn bộ 60 lượt từng đợt rồi lấy trung vị, lời gọi xác nhận chỉ chiếm 2,81 ms khi dùng chung và 3,56 ms khi tách tài khoản.

Mốc chờ nhóm gồm gửi ba lệnh kiểm, nhận cả kết quả ghi trước đó, chờ phía DB và nhận lại CPU để xử lý kết quả. Phép đo xác định được đoạn gây trễ khi giao dịch kéo dài, chưa xác định được lệnh cụ thể tại PostgreSQL trong từng ca đó. Không nới kiểm tra phiên bản hoặc tắt xác nhận ghi bền vững. Dữ liệu đầy đủ ở `transaction_detail` trong [tệp đối chứng](p0-shared-study.json).

### Chỗ chờ ở tải kéo dài PG18

Bài chẩn đoán dùng 30 tài khoản độc lập, mỗi người 20 lượt trên kết nối của mình. Không có yêu cầu bị mất dấu. CPU máy trước đo là 52,9%, trong đo là 99,1%. Sáu API dùng xấp xỉ 3,31 lõi trong khoảng đo, khoảng 30,42 ms CPU cho một POST. Thời gian giữ lượt trung bình là 104,71 ms. Từng yêu cầu đợi 9,06 ms để vào hàng ghi biên nhận và 103,82 ms để vào phần xử lý. Tổng thời gian đợi 112,88 ms chiếm 76,65% trong 147,27 ms trước mốc kiểm quyền.

PostgreSQL có thời điểm chờ ghi WAL. Trong 360 lần lấy mẫu nhiều phiên DB, có 278 lượt quan sát `active / LWLock / WALWrite` và 139 lượt `active / IO / WalWrite`. Không thể đổi số quan sát ra ms hoặc quy thời gian này cho riêng một câu lệnh. Giữ `fsync` và `synchronous_commit` ở các lần HTTPS. Vấn đề có thể tái hiện ngay cả khi tách danh tính. Trong cấu hình này thời gian chờ lượt đã dùng phần lớn ngân sách trước khi chạy xong nghiệp vụ.

Phần nghiệm thu kéo dài dùng 20 lượt mỗi tài khoản. Mỗi lần có 200 + 400 + 600 lượt. Cả 3.600 lượt đúng kết quả, có biên nhận và đủ mốc trace theo thứ tự. Các số dưới đây không dùng bộ đếm công đoạn.

| Giao thức | B1 ×10 | B1 ×20 | B1 ×30 | CPU trước / trong ×30 |
|---|---:|---:|---:|---:|
| HTTP | 119,36 | 463,66 | 892,73 | 100,0% / 99,7% |
| HTTPS 1 | 189,44 | 411,23 | 399,03 | 77,7% / 98,9% |
| HTTPS 2 | 169,41 | 440,14 | 415,38 | 64,7% / 99,8% |

Mức HTTP ×30 bắt đầu đúng lúc CPU toàn máy đã ở 100%. Không dùng sự khác nhau giữa các đợt này để ước tính phần chi phí riêng của HTTPS.

## 4. Hồi quy Agent và vận hành trên PG15

| Kiểm tra | Kết quả |
|---|---|
| Đăng nhập, quyền và quản trị | 7 tài khoản thử, 22 tình huống từ chối đúng, không rò ra ngoài, không có lần gửi tới nhà cung cấp. Đọc trace đủ 11 mốc, đã che dữ liệu, ghi nhận kiểm toán và thu hồi vé sau khi đọc. |
| Hội thoại có hướng dẫn | 48/48 đúng trên JOB, INVEST và RECOVERY. 60/60 tình huống JOB đúng theo nhóm số tiền, người nhận, nhầm đối tượng, câu không khẳng định và nhiều ý. |
| Chỉnh hai dữ kiện đã xác nhận | 240 nhóm cũ, 480/480 lượt đúng, gồm 240 sửa và 240 rút. 480/480 không hỏi lại khi người dùng chấp nhận. |
| 33 ca trước đây không đưa ra đề xuất | 16 INVEST, 17 RECOVERY, gồm 20 sửa và 13 rút. 33/33 đúng khi chạy trên cụm, giữ nguyên P1, không lặp dữ kiện và không tạo bản ghi trùng khi gửi lại cùng khóa. Có 53 trích dẫn. |
| Hội thoại đầy đủ lưu từ 8.2 | 351/480 đúng đồng thời ngữ cảnh và hành động, 101 lượt cần hỏi rõ. 178/480 đạt đồng thời yêu cầu đúng và có nguồn trực tiếp. Trong 1.440 bước, tìm được 1.920/1.920 đoạn nguồn yêu cầu khi đã biết mã chính xác. Khi dùng suy đoán cục bộ chỉ còn 1.452/1.920. |
| Kiểm tra nguồn | 29 nguồn xác minh, 27 tệp liên kết, 12 mục và 24 bước còn ở `DIRECT_DRAFT`. Chặn 13 trường hợp kiểm tra âm. Chưa coi nháp là nguồn đã được phê duyệt để phát hành. |
| Khôi phục trên DB tạm | 23 kiểm tra khớp. Bản sao sau lần đo bổ sung có 4.755 snapshot, 141.809 sự kiện trace, 319 sự kiện kiểm toán, 887 sự kiện ngữ cảnh và 325 bản tư vấn. Chặn bản cố ý gây sai lệch. |

Bộ sửa hoặc rút dữ kiện cho biết Agent xử lý thế nào khi hai dữ kiện đã được xác nhận. Bộ hội thoại đầy đủ đo cả khả năng tự nhận ra ngữ cảnh từ đầu. Đây là các bài hồi quy với bộ cũ, không phải một đợt đánh giá độc lập mới.

## 5. Kiểm thử toàn hệ thống

| Hạng mục | Kết quả cuối trên bản đã khóa |
|---|---|
| API PG16 | 977/977 đạt. 60/60 thao tác HTTP, 26 kịch bản, không hoãn kịch bản. B1 p95 tải ngắn ×10 / ×30 là 120,19 / 207,39 ms. |
| API PG18 | 977/977 đạt. 60/60 thao tác HTTP, 26 kịch bản. B1 p95 tải ngắn ×10 / ×30 là 163,53 / 262,85 ms. Một lượt PG18 riêng với cùng bản dựng đạt 138,74 / 259,68 ms. Cả hai đều được chấm. |
| Quyền, Admin và Monitoring | Trên mỗi phiên bản DB, chặn 20/20 lần đọc đầu sau thu hồi. Phân loại đúng 20, từ chối 20, kiểm toán đủ 40 lượt. Danh sách trace có 2.000 kết quả trên 20 trang, báo rõ phần bị cắt, vẫn truy ra được mục ngoài giới hạn bằng mã. |
| Giao dịch và trace | 18 bài tập trung trên PG18, đã nằm trong bộ API. Ba bài khởi động lại, mất kết nối DB và đầy nhật ký đạt trên từng PG16 và PG18. Diễn tập khôi phục đủ ba mốc mong đợi ở yêu cầu thử. Giao lại một lần sau khi hết hạn giữ, không ghi trùng. |
| Web và XAI | 2 bài trình duyệt PG16 và 1 bài XAI PG18. Kiểm trợ năng tự động đạt trên 31 màn hình người dùng, 20 quản trị và 6 XAI. Kiểm kiểu, hợp đồng API, 41/41 bài frontend, dựng gói và kiểm gói đều đạt. Từ điển còn đủ 399 trạng thái thuộc 45 nhóm. |
| Tái lập | 2 bài kiểm bước ghép, 8 bài kiểm bộ chấm, Ruff, kiểm cú pháp Node và kiểm tra diff. Pytest có cảnh báo của Starlette về `TestClient` dùng `httpx`. |
| Độ trễ B1 | **4/23 mức chạy đạt, 19/23 chưa đạt** ở ngưỡng nghiêm ngặt dưới 150 ms. Có 6 mức tải ngắn, 9 mức tải kéo dài và 8 mức qua PG15 cùng tài khoản. Từng mức tính theo từng lần chạy. Bài gắn đồng hồ và làm nóng trước kết nối không được dùng để thay thế. |

**Các lượt phải chạy lại.** Hai lần PG16 và hai lần PG18 có 976 bài qua nhưng dừng trước yêu cầu đầu của bài tải vì một tiến trình con chưa sẵn sàng trong 40 giây. Một bài XAI gặp cùng triệu chứng. Một bài quản trị hết 8 giây chờ đăng nhập ở độ rộng 360 px. Đã chạy lại nguyên bộ với cùng số tiến trình và thời hạn, tách các nhóm khởi động. Riêng thư viện B1 và B3 mất 6,64–9,29 giây để nhập trong hai phép đo một tiến trình, trong khi máy chủ thử còn có hạn nội bộ 12 giây. Đây là dấu hiệu nhạy với tài nguyên khi khởi động. Nhật ký không chỉ ra chính xác vì sao từng tiến trình đã dừng. Không tính lỗi này vào p95 của POST.

**Đối chiếu bản cũ.** Phần `before` trong [thí nghiệm theo tài khoản](p0-shared-study.json) là bản trước sửa với SHA-256 bắt đầu bằng `2f642d34505c`. Trong [tệp nghiệm thu](p0-shared-live.json), `prior_digests`, `previous_steady`, `restart_before` và đối chứng lỗi trace dùng mốc lịch sử của [đợt sửa hàng đợi](p0-queue-report.md). Không dùng mốc lịch sử làm kết quả trên bản hiện tại.

## 6. Việc còn thiếu và cách quay lui

1. **Chưa phát hành V1.** Sự cố `P95_B1` vẫn mở ở P1. Tín hiệu `COLLECTOR_STALE` đã về `NORMAL`, heartbeat mới, không có sự kiện sai định dạng, nhưng sự cố P2 vẫn mở khi chấm. Không tự đóng sự cố. Hàng đợi ngữ cảnh và nhật ký trace không có mục chờ, bị chặn hay cần thử lại.
2. **Tách chi phí CPU và thời gian ghi thực.** Dành riêng tài nguyên cho máy chủ và chạy client từ máy khác. Giữ nguyên kịch bản 30 người, 20 kết nối mới, cùng phân bố URL, không tắt ghi bền vững. Ghép sự kiện chờ của đúng phiên PostgreSQL với mốc gửi và nhận của cùng giao dịch. Cần phân biệt thời gian thực thi câu ghi, chờ khóa khi kiểm phiên bản và chờ CPU sau khi DB đã trả kết quả. Hiện đã đo tách được lời gọi xác nhận cuối. Chưa có căn cứ tăng số lượt xử lý trên máy đang đạt 99% CPU.
3. **Chất lượng Agent và nguồn.** Còn 129/480 lượt chưa đồng thời đúng ngữ cảnh và hành động trong bộ hội thoại đầy đủ cũ, 24 bước nguồn chờ duyệt. Chưa đánh giá mới VN-SCOPE-8.3 hoặc thử Gemini. Đây là phần tồn của chất lượng Agent, tách riêng khỏi kết quả tải.
4. **Tích hợp.** Chưa kiểm CI từ xa hay chạy trên production. Để quay lui, ngừng nhận yêu cầu trên cụm riêng, xác minh `journal` trống, giữ lại nhật ký bền vững nếu có mục cần xử lý rồi dừng đúng cụm. Lắp lại `8aa92d3ed218` trong cây làm việc riêng, đối chiếu mã bản dựng, khởi động và kiểm tra lại. Không sửa dữ liệu người dùng hoặc phát lại POST.
