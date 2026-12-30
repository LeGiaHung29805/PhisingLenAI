# 07 · Monitoring, Admin, Trace Log và hiệu năng B1

[Chỉ mục](../spec.md) · [M11](../../../../src/phisinglenai/observability/README.md) · [Dashboard](../../../../frontend/src/features/admin/Dashboard.tsx) · [Chi tiết trace](../../../../frontend/src/features/admin/TraceView.tsx) · [Hàng đợi V1](../../../../v1/spec.md) · [Thử tải](../../../../v1/runtime/README.md)

**P0 · O01–O05.** Một lỗi ngữ cảnh cần truy được phiên bản, công đoạn và tác động mà không thu thập lời người dùng. Độ trễ phân tích URL và thời gian Agent trả lời là hai chỉ số riêng. Không dùng thời gian chạy bộ eval cục bộ để kết luận đạt SLA.

## O01 · Dashboard và quyền

| Màn hình | Trường bắt buộc | Thao tác và giới hạn |
|---|---|---|
| Tổng quan | Số lượt, lỗi, tỷ lệ từ chối an toàn, p50/p95/p99 từng tuyến, cửa sổ, cỡ mẫu, mốc cập nhật | Lọc theo môi trường, bản phát hành, tuyến, khoảng thời gian. Nếu collector cũ hoặc không đủ mẫu, hiện “Dữ liệu chưa đủ”. Không hiển thị 0 thay số thiếu |
| Chất lượng Agent | Điểm theo bộ đề, nhánh, lĩnh vực, kiểu viết, câu hỏi lặp, dữ kiện cũ, nguồn, khoảng tin cậy | Chỉ gắn nhãn “đúng” khi có đáp án. Trên người dùng thật chỉ đo tín hiệu như đổi lựa chọn, bỏ qua hoặc rút sau xác nhận. Không gán người dùng thật vào nhãn giọng |
| Nguồn | Mục hết hạn, đã thu hồi, bước thiếu nguồn, phiên bản, băm và mức duyệt | Mở [hồ sơ đối chiếu](../../../../frontend/src/features/admin/ReferenceCheck.tsx) bằng quyền phù hợp. Không xuất bản từ trang xem trace |
| Nhà cung cấp | Số đủ điều kiện, số gửi, nguyên nhân bỏ qua, lỗi theo loại, thời gian, token, chi phí | Chỉ hiển thị số tổng hợp, ẩn thông tin kết nối. Không có chi phí thì ghi “Chưa có số liệu” |
| Sự cố và nhật ký | Trace, attempt, thứ tự, mã nguyên nhân, cảnh báo còn mở, người phụ trách và lần cập nhật | Phân quyền đọc và xử lý ở API. Người xem không tự đóng sự cố, người duyệt KB không mặc nhiên đọc dữ liệu người dùng. Mọi thao tác thay đổi có lý do, revision và audit |

Dùng [bảng trạng thái tiếng Việt](../../../../v1/trang-thai.md) cho nhãn và giải thích, giữ mã kỹ thuật để lọc. Ví dụ “Đã nhận xử lý” cho trạng thái người phụ trách đã tiếp nhận và “Chờ xác nhận khắc phục” khi tín hiệu đã bình thường nhưng sự cố còn mở. Không coi tín hiệu trở lại bình thường là đã hoàn tất xử lý.

## O02 · Trace bền vững

- Giữ `trace_id` do máy chủ cấp, `attempt_id` riêng, `seq` tăng liên tục, liên kết root sau kiểm chủ. Trường cho phép gồm mã thao tác hữu hạn, mã kết quả, phiên bản, thời lượng, số bước, trạng thái nguồn và lý do dự phòng. Không ghi URL, câu tự do, câu trả lời, token, header, tham số SQL hoặc vector. Không dùng ID người dùng hay trace làm nhãn chuỗi thời gian.
- B1 mới thành công đối chiếu 11 mốc của đường replay. Nhận yêu cầu → kiểm quyền → kiểm khóa lặp → kiểm snapshot → chọn bundle → suy luận → kiểm bằng chứng → chọn tuyến → ghi assessment → xác nhận khóa lặp → kết thúc. Ca bị từ chối hoặc replay có đường riêng, không bịa sự kiện suy luận.
- Ghi biên nhận đầu vào trước xử lý theo [V1](../../../../v1/receipts.py), giải phóng giao dịch trước khi chờ, dùng [cơ chế giao trace](../../../../v1/trace_delivery.py) để đối soát sau khởi động lại. Dùng khóa bất biến theo lần thử và thứ tự, nhận lại khi hết hạn giữ, kiểm nội dung trước khi coi là trùng. Theo dõi tuổi mục lâu nhất, số chờ, số lần giao lại, lỗi ghi, chuỗi thiếu và trùng.
- Với Agent, đề xuất các mốc nhận ngữ cảnh, tạo bản xem trước, xác nhận hoặc hủy, chọn câu, kiểm nguồn, quyết định provider, dự phòng và hoàn tất. Bổ sung bằng migration, allowlist và kiểm tra che dữ liệu. Tách trace HTTP của từng lần gọi khỏi chuỗi nghiệp vụ. Hoàn thành một yêu cầu không có nghĩa mọi sự kiện đã lưu bền vững.
- Kiểm tra cắt kết nối, đầy vùng ghi, chết worker trước và sau COMMIT, mất ACK, phát lại, hai worker tranh cùng mục. Đếm trace đủ thứ tự trên toàn bộ biên nhận khi đã xử lý hết hàng đợi. Yêu cầu 100% ca thử có bằng chứng đúng loại, 0 ghi trùng và 0 rò dữ liệu.

## O03 · Giả thuyết B1 phải kiểm trước khi sửa

Số liệu kế thừa riêng từ `feature/integration-v1@0a9426bfe1ef`, tệp `v1/p0-shared-report.md`. Chưa nhập vào nhánh đặc tả. B1 HTTPS một tài khoản ×30 có p95 731,65 / 498,14 / 484,96 / 230,24 ms. Chỉ 4/23 mức B1 đạt. Cả 3.600 lượt tải kéo dài PG18 có đủ trace. Đây là kết quả lịch sử, chưa chạy lại ở đợt eval Agent.

1. Chưa có căn cứ quy một nguyên nhân cho khóa tài khoản. Lặp đối chứng 1 và 30 tài khoản với cùng số yêu cầu, URL, khóa riêng, cấu hình và phân bố kết nối. Đảo thứ tự các đợt. Đo chờ quyền, hạn mức, chờ vị trí và chờ thực thi DB.
2. Xác định từng khoản chờ bằng đồng hồ đơn điệu. Client ghi xếp hàng, TLS, gửi xong, nhận byte đầu, nhận đủ và đọc JSON. Gateway ghi hàng đợi, phân phối, nối upstream. API ghi biên nhận, chờ xử lý, chiếm vị trí, chọn bản, suy luận, giao dịch và ghi cuối. PostgreSQL ghi chờ kết nối, khóa, I/O, WAL, số câu lệnh. Ghi CPU, tải nền, cấu hình và thời gian khởi động.
3. Ghép các mốc bằng ID lần thử, xem riêng 5% chậm nhất. Không cộng p95 của các phân phối. Chạy riêng mở mới và dùng lại, công cụ đo bật và tắt, thay một tham số mỗi lần. Chỉ sửa khi có chênh lệch lặp lại và giải thích được đường tác động. Không bỏ xác thực, hạn mức, tính bất biến hoặc độ bền trace để làm đẹp p95.

## O04 · Ma trận đo sau thay đổi

| Kịch bản | Cách tính |
|---|---|
| PG15 HTTPS cùng tài khoản | Mốc 1 người, chấm 10 và 30, 60 POST mỗi mức, 4 đợt. Mức 30 gồm 20 kết nối mới và 40 dùng lại theo bộ đo lịch sử. Ghi riêng từng phân bố |
| PG18 nhiều tài khoản | 10, 20, 30 người, 20 yêu cầu mỗi người, ba đợt, tổng 3.600 yêu cầu. Kiểm đủ biên nhận, kết quả và trace |
| Hồi quy ngắn | Giữ đủ 6 mức của hai cấu hình PostgreSQL trong bộ lịch sử. Cộng 8 mức cùng tài khoản và 9 mức kéo dài để đối chiếu 23 mức |
| Lỗi và khôi phục | Giữ cả đợt không chạy trọn, phân lý do khởi động, lỗi dịch vụ và timeout. Không thay đợt trượt bằng kết quả làm nóng trước |

Mục tiêu p95 B1 **dưới 150 ms ở mỗi mức**, B3 dưới 500 ms tại client, tính từ trước kết nối đến khi đọc JSON. Ghi phiên bản máy, chứng chỉ, driver, 6 API, 2 vị trí xử lý và 1 vị trí biên nhận mỗi API, cấu hình pool 8, số lỗi và phân vị. Khác cấu hình phải công bố ở bảng riêng. Kiểm B1 và B3 trả đúng tuyến để tránh tính fallback nhanh là thành công.

## O05 · AgentOps

Dùng [cảnh báo](../../../../src/phisinglenai/observability/alerts.py) và [đối soát](../../../../src/phisinglenai/observability/reconcile.py). Với P95_B1 xem tải theo tuyến trước, khoanh vùng khoảng chờ, liên kết biên nhận và trace. Với COLLECTOR_STALE kiểm lần thu cuối và độ đầy đủ trước khi diễn giải các biểu đồ khác. Khi phát hiện nguồn bị thu hồi còn hiển thị, ghi sai chủ hoặc LLM vượt ngân sách, tắt phần chức năng liên quan, giữ chứng cứ đã lọc và xác minh lại bằng replay. Chỉ đóng sau khi đủ bằng chứng và người có quyền ghi lý do. Bài U04 yêu cầu người trực độc lập chẩn đoán đúng ít nhất 19/20 tình huống trong giới hạn 120 giây mỗi tình huống.

## O06 · Lỗi hợp đồng múi giờ giữa danh sách và chi tiết trace

**Đã tái hiện** trong [test_503_to_diagnosis_and_visibility](../../../../tests/integration/test_operations.py) ở PostgreSQL 15, cấu hình `Asia/Ho_Chi_Minh`. Trên cùng trace, danh sách trả `occurred_at` dạng `00:55:27.121856+07:00` và chi tiết trả `17:55:27.121856+00:00` của ngày trước. Hai giá trị cùng một thời điểm. 22 thuộc tính khác trong phép so sánh khớp. Phép đo vẫn tìm thấy cùng trace ở cả hai đường đọc.

- [Đường danh sách](../../../../src/phisinglenai/observability/projection.py) lấy `timestamptz` qua driver. `instant` giữ nguyên timezone của datetime. [Đường chi tiết](../../../../src/phisinglenai/api/routes/traces.py) đọc sự kiện được [chuẩn hóa UTC](../../../../src/phisinglenai/observability/service.py) trước khi chiếu sang bản tóm tắt. Múi giờ phiên DB vì vậy làm khác chuỗi ở API.
- Yêu cầu sửa tại lớp chiếu chung. Chuẩn hóa mọi thời điểm có múi giờ sang UTC trước khi đưa vào `attempt`, cùng cách biểu diễn, giữ độ chính xác microsecond. Giá trị thiếu timezone phải bị từ chối hoặc đánh cờ lỗi dữ liệu. Chỉ giao diện đổi sang giờ Việt Nam. Giữ kiểm tra toàn bộ đối tượng, không bỏ qua trường thời gian trong test.
- Chạy lại cùng bài với `timezone=UTC`, `Asia/Ho_Chi_Minh` và một vùng có chuyển giờ mùa hè. Bổ sung ca qua nửa đêm, mốc bắt đầu hoặc kết thúc cửa sổ, lọc, phân trang và sắp xếp. Danh sách, chi tiết và so sánh cùng trace phải trả bản tóm tắt giống hệt, không mất, trùng hoặc đổi thứ tự. Cấu hình UTC của [bộ chạy V1](../../../../v1/verify.py) chỉ là đối chứng, chưa thay thế bản sửa.
