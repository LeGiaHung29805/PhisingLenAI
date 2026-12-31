# V1 · Đối chiếu trạng thái và từ ngữ tiếng Việt

[Đặc tả](spec.md) · [Tải bảng CSV](trang-thai.csv) · [Từ điển giao diện](../frontend/src/services/statusVi.ts) · [Kiểm thử](../frontend/tests/status-vi.test.mjs) · [Kết quả kiểm tra](kiem-thu-tieng-viet.md)

**103 cách hiển thị trạng thái và kết quả** trên 72 mã khác nhau. Ví dụ, “Đã giảm ảnh hưởng, chờ kiểm tra” cho biết sự cố còn mở. “Đã xử lý và đóng” chỉ xuất hiện khi đã đóng sự cố.

| Nhóm | Phạm vi | Dòng thay đổi | Mã khác nhau |
|---|---:|---:|---:|
| Trạng thái và kết quả | 25 | 103 | 72 |
| Lý do và quy tắc cảnh báo | 7 | 104 | 99 |
| Thuật ngữ, tác vụ và vai trò | 13 | 193 | 192 |
| Tổng sau khi loại mã trùng giữa các nhóm | 45 | 400 | 348 |

Mỗi dòng tính một cặp **phạm vi và mã** có nhãn mới. Cùng một nhãn ở bảng, bộ lọc và hộp xác nhận trong cùng phạm vi được tính một lần. Cùng mã nhưng có nghĩa khác nhau được ghi ở từng phạm vi. Không cộng các cột mã khác nhau để ra tổng.

- 351 dòng đối chiếu với mã gốc ở các vị trí từng dùng mã hoặc để tra cứu khi mã xuất hiện. 49 dòng đối chiếu với chữ cũ. Một số màn hình khác đã có tiếng Việt cho cùng mã.
- Đây là số nhãn từ điển hỗ trợ. Mã dự phòng hoặc ít gặp có thể chưa xuất hiện trong lần thử. Những nhãn giữ nguyên như “Thành công” ở tổng quan truy vết hay “Sẵn sàng phân tích” ở chân trang được loại khỏi thống kê.
- Trong CSV, lọc cột **Loại** theo “Trạng thái và kết quả” để chỉ xem các trạng thái. Tìm theo cột **Mã gốc** để xem những cách diễn đạt khác nhau cho cùng giá trị.

## Các trường hợp nên đọc trước

| Mã | Ý nghĩa tùy vị trí |
|---|---|
| ACKNOWLEDGED | Sự cố đã có người tiếp nhận. Với mô hình, đã nhận phản hồi hợp lệ. |
| MATCH | Có nội dung phù hợp khi tra cứu. Với lịch thu thập, bản tải về khớp nội dung đã duyệt. |
| INSUFFICIENT | Giám sát chưa đủ mẫu để kết luận. Trợ lý chưa đủ thông tin để tư vấn riêng. |
| P1 | Ở kết quả đánh giá đây là điểm ban đầu. Ở sự cố đây là mức ưu tiên cao. |
| MITIGATED và RESOLVED | Đã giảm ảnh hưởng vẫn phải kiểm tra lại. Chỉ RESOLVED có nghĩa là sự cố đã đóng. |
| APPROVED, PUBLISHED và REVOKED | Đã duyệt, đã phát hành và đã thu hồi là ba giai đoạn khác nhau. Dấu hiệu “Đang dùng” dựa trên phiên bản thực tế đang được sử dụng. |
| BELOW_THRESHOLD và ABSTAIN | Trường hợp đầu chưa đến ngưỡng cảnh báo. Trường hợp sau thiếu thông tin để đánh giá. Cả hai đều không bảo đảm trang web an toàn. |

## Từ ngữ khác trên giao diện

Các câu và tiêu đề cố định dưới đây được liệt kê riêng, ngoài số dòng của từ điển.

| Trước | Sau |
|---|---|
| Điểm P1 | Điểm rủi ro |
| Điểm P1 gốc | Điểm đánh giá ban đầu (P1) |
| Phân tích hạn chế. | Chỉ phân tích được một phần. |
| Mã trạng thái đầu vào | Tình trạng đầu vào, kèm mô tả và mã trong thông tin kỹ thuật |
| Trước P1 | Trước khi có điểm ban đầu |
| Chưa ghim tuyến | Chưa chọn kiểu phân tích |
| NONE@0 | Chưa có phiên bản đang dùng |
| Ghi nhận khắc phục | Ghi nhận đã giảm ảnh hưởng |
| Cô lập chức năng | Bật hoặc tạm ngừng chức năng |
| Chốt quyền gửi | Lệnh gửi đã ghi nhận |
| Chưa chốt gửi | Chưa ghi nhận lệnh gửi |
| Phiên bản prompt | Phiên bản chỉ dẫn |
| Mã nguyên nhân | Nguyên nhân |
| Span, Cha | Mã bước, Bước cha |

## Cách đọc báo cáo kiểm thử và hàng đợi

Đây là chú giải cho [báo cáo P0](p0-queue-report.md) và [lệnh vận hành](runtime/README.md). Các giá trị kỹ thuật vẫn giữ nguyên trong log và tệp kết quả. Không tính các dòng này vào thay đổi giao diện.

| Mã hoặc chỉ số | Cách hiểu |
|---|---|
| HOLD | Tạm hoãn phát hành vì còn điều kiện chưa đạt hoặc chưa xác minh |
| PASS / FAIL | Đạt / Không đạt bài kiểm tra |
| BLOCKED | Đang bị chặn, cần kiểm tra nguyên nhân |
| p95 | 95% lượt đo có thời gian xử lý không vượt quá giá trị này |
| pending | Số bản ghi đang chờ lưu |
| blocked | Số bản ghi bị cách ly, cần kiểm tra |
| retries | Số lần thử lại được ghi nhận |
| oldest_seconds | Thời gian chờ của bản ghi lâu nhất, tính bằng giây |
| TRACE_JOURNAL_STORED | Đã lưu vào nhật ký dự phòng |
| TRACE_JOURNAL_RETRY | Cần thử ghi lại |
| TRACE_JOURNAL_RECOVERED | Đã ghi bù thành công |
| TRACE_JOURNAL_BLOCKED | Bản ghi bị cách ly để kiểm tra |
| TRACE_JOURNAL_EXPIRED | Bản ghi đã quá thời hạn lưu |
| TRACE_JOURNAL_UNAVAILABLE | Chưa thể dùng nhật ký dự phòng |

## 1. Trạng thái và kết quả (103 dòng)

### Xử lý sự cố (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OPEN` | Mới mở | Chờ tiếp nhận |
| `ACKNOWLEDGED` | Đang điều tra | Đã tiếp nhận, đang xử lý |
| `MITIGATED` | Đã khắc phục | Đã giảm ảnh hưởng, chờ kiểm tra |
| `RESOLVED` | Đã đóng | Đã xử lý và đóng |

### Mức ưu tiên của sự cố (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `P0` | P0 | P0 · Khẩn cấp |
| `P1` | P1 | P1 · Ưu tiên cao |
| `P2` | P2 | P2 · Cần theo dõi |

### Theo dõi ngưỡng cảnh báo (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `NORMAL` | Trong ngưỡng | Trong ngưỡng bình thường |
| `FIRING` | Cảnh báo | Đang cảnh báo |
| `INSUFFICIENT` | Thiếu mẫu | Chưa đủ mẫu để kết luận |

### Độ đầy đủ và cập nhật của dữ liệu (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `STALE` | STALE · Chậm dữ liệu | Dữ liệu chưa cập nhật |
| `PARTIAL` | PARTIAL · Thiếu dữ liệu | Dữ liệu chưa đầy đủ |
| `LOW_VOLUME` | Ít mẫu | Số mẫu còn ít |

### Kết quả xử lý yêu cầu (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ERROR` | Lỗi | Xử lý gặp lỗi |
| `PARTIAL` | Thiếu dữ liệu | Thiếu một phần dữ liệu |
| `DEGRADED` | Hạ cấp | Chỉ xử lý được một phần |

### Diễn biến từng bước xử lý (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `STARTED` | STARTED | Đã bắt đầu |
| `OK` | OK | Hoàn tất |
| `DENIED` | DENIED | Bị từ chối |
| `ERROR` | ERROR | Gặp lỗi |

### Kiểm tra yêu cầu trùng (7)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `PENDING` | PENDING | Đang chờ xử lý |
| `CLAIMED` | CLAIMED | Đã nhận xử lý |
| `COMPLETE` | COMPLETE | Đã xử lý xong |
| `CONFLICT` | CONFLICT | Yêu cầu khác nội dung nhưng trùng mã |
| `REPLAY` | REPLAY | Trả lại kết quả đã có |
| `DELETED` | DELETED | Kết quả đã bị xóa |
| `FAILED` | FAILED | Xử lý thất bại |

### Tra cứu kho tri thức (6)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OFF` | OFF | Không thực hiện tra cứu |
| `MATCH` | MATCH | Tìm thấy nội dung phù hợp |
| `MISS` | MISS | Không tìm thấy nội dung phù hợp |
| `HINT` | HINT | Chỉ có gợi ý tham khảo |
| `REVOKED` | REVOKED | Nguồn đã bị thu hồi |
| `ERROR` | ERROR | Không tra cứu được |

### Kiểm tra trích dẫn (2)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OK` | OK | Trích dẫn còn hiệu lực |
| `STALE` | STALE | Trích dẫn không còn phù hợp |

### Xác nhận từ nhà cung cấp mô hình (5)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ACKNOWLEDGED` | ACKNOWLEDGED | Đã nhận phản hồi hợp lệ |
| `LATE_DISCARDED` | LATE_DISCARDED | Đã bỏ qua phản hồi đến muộn |
| `NOT_COMMITTED` | NOT_COMMITTED | Chưa ghi nhận lệnh gửi |
| `RESPONSE_REJECTED` | RESPONSE_REJECTED | Phản hồi không đạt yêu cầu |
| `UNKNOWN` | UNKNOWN | Chưa xác định được kết quả |

### Gọi mô hình diễn giải (7)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `RESERVED` | RESERVED | Đã giữ lượt gọi |
| `SENT` | SENT | Đã ghi nhận lệnh gửi |
| `SUCCESS` | SUCCESS | Đã nhận kết quả |
| `TIMEOUT` | TIMEOUT | Hết thời gian chờ |
| `ERROR` | ERROR | Gọi mô hình gặp lỗi |
| `CANCELLED` | CANCELLED | Đã hủy lượt gọi |
| `STALE` | STALE | Kết quả không còn phù hợp |

### Kết quả trong nhật ký truy cập (7)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ALLOW` | ALLOW | Được phép truy cập |
| `DENY` | DENY | Từ chối truy cập |
| `OK` | OK | Thành công |
| `MISSING` | MISSING | Không tìm thấy dữ liệu |
| `ERROR` | ERROR | Thao tác gặp lỗi |
| `REPLAY` | REPLAY | Trả lại kết quả đã có |
| `COMMITTED` | COMMITTED | Đã lưu thay đổi |

### Tài khoản (2)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ACTIVE` | Hoạt động | Đang hoạt động |
| `DISABLED` | Đã vô hiệu | Đã vô hiệu hóa |

### Nguồn dữ liệu (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `PENDING` | PENDING | Chờ duyệt |
| `APPROVED` | APPROVED | Nguồn đã được duyệt |
| `REJECTED` | REJECTED | Nguồn bị từ chối |
| `REVOKED` | REVOKED | Nguồn đã bị thu hồi |

### Phiên bản kho tri thức (5)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `DRAFT` | DRAFT | Bản nháp |
| `APPROVED` | APPROVED | Đã duyệt, chờ phát hành |
| `REJECTED` | REJECTED | Bản thảo bị từ chối |
| `PUBLISHED` | PUBLISHED | Đã phát hành |
| `REVOKED` | REVOKED | Đã thu hồi phiên bản |

### Mẫu ngữ cảnh (5)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `PENDING` | PENDING | Chờ thẩm định |
| `APPROVED` | APPROVED | Đã duyệt, chờ công bố |
| `REJECTED` | REJECTED | Mẫu bị từ chối |
| `PUBLISHED` | PUBLISHED | Đã công bố |
| `REVOKED` | REVOKED | Đã thu hồi mẫu |

### Lịch thu thập dữ liệu (5)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `QUEUED` | QUEUED | Đang chờ đến lượt |
| `RUNNING` | RUNNING | Đang thu thập |
| `COMPLETE` | COMPLETE | Đã hoàn tất |
| `FAILED` | FAILED | Thu thập thất bại |
| `STOPPED` | STOPPED | Đã dừng lịch |

### Mức độ hỗ trợ của nguồn tham khảo (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `DIRECT_DRAFT` | Trực tiếp · bản nháp | Có nguồn trực tiếp, chờ duyệt |
| `SYNTHESIS` | Suy luận tổng hợp | Tổng hợp từ nhiều thông tin |
| `CONDITIONAL` | Có điều kiện | Chỉ áp dụng khi đủ điều kiện |
| `REVIEW_ONLY` | Bản nghiên cứu chỉ dành cho thẩm định. | Chỉ dùng để thẩm định, chưa áp dụng cho người dùng |

### Gói mô hình (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `DRAFT` | DRAFT | Bản nháp |
| `APPROVED` | APPROVED | Đã duyệt |
| `REVOKED` | REVOKED | Đã thu hồi mô hình |

### Kết quả kiểm tra nguồn định kỳ (11)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `RUNNING` | RUNNING | Đang kiểm tra nguồn |
| `STOPPED` | STOPPED | Đã dừng kiểm tra |
| `MATCH` | MATCH | Nội dung khớp với bản đã duyệt |
| `CHANGED` | CHANGED | Nội dung khác bản đã duyệt |
| `DUPLICATE` | DUPLICATE | Trùng với bản đã thu thập |
| `TRANSIENT` | TRANSIENT | Lỗi tạm thời |
| `SOURCE_DISABLED` | SOURCE_DISABLED | Nguồn không còn được phép sử dụng |
| `POLICY` | POLICY | Không đáp ứng quy định thu thập |
| `BAD_CONTENT` | BAD_CONTENT | Nội dung không hợp lệ |
| `LEASE_EXPIRED` | LEASE_EXPIRED | Đã hết thời hạn xử lý |
| `LEGACY` | LEGACY | Lịch cũ đã ngừng hoạt động |

### Dấu hiệu rủi ro của từng nhãn (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `SUSPECTED` | Nghi vấn | Có dấu hiệu đáng ngờ |
| `BELOW_THRESHOLD` | Dưới ngưỡng | Chưa đến ngưỡng cảnh báo |
| `ABSTAIN` | Chưa đủ căn cứ | Chưa đủ thông tin để đánh giá |

### Quyền sử dụng chức năng (2)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `enabled` | Cho phép | Đang cho phép |
| `disabled` | Đã cô lập | Đã tạm ngừng |

### Xét duyệt góp ý trong nhật ký (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `PENDING` | PENDING | Chờ thẩm định |
| `REVIEWED` | REVIEWED | Đã xem xét |
| `REJECTED` | REJECTED | Đã từ chối |

### Dữ liệu nhật ký đã ẩn (1)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `REDACTED` | REDACTED | Đã ẩn thông tin |

### Kết nối dịch vụ đánh giá (1)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `offline` | Chưa kết nối API | Chưa kết nối được với dịch vụ phân tích |

## 2. Lý do và quy tắc cảnh báo (104 dòng)

### Lý do sử dụng hướng dẫn dự phòng (14)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `NO_PACKAGE` | NO_PACKAGE | Chưa có bộ hướng dẫn phù hợp |
| `INSUFFICIENT` | INSUFFICIENT | Chưa đủ thông tin để tư vấn riêng |
| `LOCAL_ONLY` | LOCAL_ONLY | Chỉ sử dụng hướng dẫn có sẵn |
| `PENDING` | PENDING | Đang chờ kết quả |
| `NO_TEMPLATE` | NO_TEMPLATE | Chưa có mẫu trả lời phù hợp |
| `STOPPED` | STOPPED | Đã dừng xác minh |
| `STALE` | STALE | Thông tin đã thay đổi, kết quả cũ không còn phù hợp |
| `TIMEOUT` | TIMEOUT | Đã hết thời gian chờ diễn giải |
| `ERROR` | ERROR | Gặp lỗi khi tạo hướng dẫn |
| `CANCELLED` | CANCELLED | Đã hủy yêu cầu diễn giải |
| `LOOKUP_ERROR` | LOOKUP_ERROR | Chưa thể tra cứu hướng dẫn |
| `EXPIRED` | EXPIRED | Phiên đã hết hạn |
| `SOURCE_UNAVAILABLE` | SOURCE_UNAVAILABLE | Nguồn hướng dẫn hiện không khả dụng |
| `UNAVAILABLE` | UNAVAILABLE | Dịch vụ hướng dẫn tạm thời không khả dụng |

### Đối chiếu bằng chứng (5)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OK` | OK | Đã kiểm tra bằng chứng |
| `NO_VERIFIED_EVIDENCE` | NO_VERIFIED_EVIDENCE | Chưa có bằng chứng được xác minh |
| `ADDITIVITY_FAILED` | ADDITIVITY_FAILED | Các phần đóng góp không khớp với tổng điểm |
| `XAI_TIMEOUT` | XAI_TIMEOUT | Hết thời gian chờ giải thích điểm |
| `XAI_UNAVAILABLE` | XAI_UNAVAILABLE | Chưa thể giải thích điểm đánh giá |

### Nguyên nhân và kết quả trong truy vết (21)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OK` | OK | Không ghi nhận lỗi |
| `INVALID_REQUEST` | INVALID_REQUEST | Yêu cầu không hợp lệ |
| `UNAUTHORIZED` | UNAUTHORIZED | Cần đăng nhập để tiếp tục |
| `FORBIDDEN` | FORBIDDEN | Không đủ quyền thực hiện |
| `ACCESS_DENIED` | ACCESS_DENIED | Không được phép truy cập |
| `NOT_FOUND` | NOT_FOUND | Không tìm thấy dữ liệu |
| `METHOD_NOT_ALLOWED` | METHOD_NOT_ALLOWED | Cách gửi yêu cầu không được hỗ trợ |
| `CONFLICT` | CONFLICT | Yêu cầu xung đột với dữ liệu hiện có |
| `DELETED` | DELETED | Dữ liệu đã bị xóa |
| `TOO_LARGE` | TOO_LARGE | Dữ liệu gửi lên quá lớn |
| `RATE_LIMITED` | RATE_LIMITED | Gửi quá nhiều yêu cầu |
| `UNAVAILABLE` | UNAVAILABLE | Dịch vụ tạm thời không khả dụng |
| `REQUEST_IN_PROGRESS` | REQUEST_IN_PROGRESS | Yêu cầu đang được xử lý |
| `NOT_READY` | NOT_READY | Hệ thống chưa sẵn sàng |
| `INTERNAL_ERROR` | INTERNAL_ERROR | Lỗi bên trong hệ thống |
| `REVISION_CONFLICT` | REVISION_CONFLICT | Dữ liệu đã thay đổi từ lần xem trước |
| `SESSION_CLOSED` | SESSION_CLOSED | Phiên xác minh đã kết thúc |
| `UNTRACKED` | UNTRACKED | Chưa ghi nhận thông tin này |
| `STALE` | STALE | Thông tin không còn phù hợp |
| `V2` | V2 | Bộ chọn câu hỏi phiên bản 2 |
| `V3` | V3 | Bộ chọn câu hỏi phiên bản 3 |

### Quy tắc kích hoạt cảnh báo (21)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `HTTP_5XX` | Lỗi máy chủ trên 1% | Tỉ lệ lỗi máy chủ vượt 1% |
| `P95_B1` | B1 quá 150 ms | B1 vượt ngưỡng 150 ms ở p95 |
| `P95_B3` | B3 quá 500 ms | B3 vượt ngưỡng 500 ms ở p95 |
| `P95_B4` | B4 quá 800 ms | B4 vượt ngưỡng 800 ms ở p95 |
| `DEGRADED_INCREASE` | Tăng hạ cấp so với tuần trước | Tỉ lệ xử lý không đầy đủ tăng so với tuần trước |
| `LLM_TIMEOUT` | Hết giờ diễn giải trên 5% | Hơn 5% lượt diễn giải quá thời gian chờ |
| `LOOKUP_ERROR` | Lỗi tra cứu trên 2% | Tỉ lệ lỗi tra cứu vượt 2% |
| `TRACE_GAPS` | Thiếu mốc truy vết | Thiếu bước trong nhật ký xử lý |
| `COLLECTOR_STALE` | Chậm thu thập | Bộ thu thập dữ liệu chậm cập nhật |
| `OUTBOX_AGE` | Hàng đợi quá 5 phút | Có mục chờ gửi quá 5 phút |
| `PURGE_EXHAUSTED` | Không xóa được dữ liệu | Đã thử lại nhưng vẫn không xóa được dữ liệu |
| `COST_UNKNOWN` | Thiếu giá trên 5% | Thiếu thông tin giá ở hơn 5% lượt gọi |
| `DAILY_BUDGET` | Đạt 80% hạn mức ngày | Đã dùng từ 80% ngân sách ngày |
| `PRIVACY_BREACH` | Lộ dữ liệu | Phát hiện lộ dữ liệu |
| `ACCESS_BREACH` | Truy cập sai quyền | Truy cập không đúng quyền |
| `P1_CHANGED` | Điểm P1 bị thay đổi | Điểm đánh giá ban đầu bị thay đổi |
| `DUPLICATE_DISPATCH` | Gửi lặp | Gửi trùng yêu cầu diễn giải |
| `EVIDENCE_MISMATCH` | Sai bằng chứng | Bằng chứng không khớp |
| `REVOKED_SOURCE_USED` | Dùng nguồn đã thu hồi | Đã dùng nguồn bị thu hồi |
| `MISSING_AUDIT` | Thiếu nhật ký quản trị | Thiếu bản ghi trong nhật ký quản trị |
| `INVALID_TELEMETRY` | Dữ liệu giám sát không hợp lệ | Nhận dữ liệu giám sát không hợp lệ |

### Lý do ghi nhật ký quản trị (9)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `OPERATIONS` | OPERATIONS | Vận hành hệ thống |
| `AGGREGATE` | AGGREGATE | Tổng hợp dữ liệu |
| `ACCESS` | ACCESS | Kiểm tra quyền |
| `IDENTITY_DESK` | IDENTITY_DESK | Quản lý danh tính |
| `SUPPORT_DIAGNOSTIC` | SUPPORT_DIAGNOSTIC | Kiểm tra để hỗ trợ |
| `RESOLUTION_CHECK` | RESOLUTION_CHECK | Kiểm tra kết quả xử lý |
| `SCHEDULED` | SCHEDULED | Theo lịch đã đặt |
| `THRESHOLD` | THRESHOLD | Đạt ngưỡng |
| `RECURRENCE` | RECURRENCE | Sự cố xuất hiện lại |

### Lý do trong nhật ký thay đổi (25)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `TEAM_CHANGE` | TEAM_CHANGE | Thay đổi nhiệm vụ |
| `REVIEWED` | REVIEWED | Đã kiểm tra |
| `ACCESS_REVOKED` | ACCESS_REVOKED | Thu hồi quyền |
| `SECURITY_REVIEW` | SECURITY_REVIEW | Rà soát bảo mật |
| `ACCOUNT_RECOVERY` | ACCOUNT_RECOVERY | Khôi phục tài khoản |
| `DUPLICATE` | DUPLICATE | Trùng phản hồi |
| `OUT_OF_SCOPE` | OUT_OF_SCOPE | Ngoài phạm vi |
| `INSUFFICIENT_EVIDENCE` | INSUFFICIENT_EVIDENCE | Thiếu bằng chứng |
| `INVESTIGATING` | INVESTIGATING | Bắt đầu điều tra |
| `ISOLATED` | ISOLATED | Đã cô lập |
| `ROLLED_BACK` | ROLLED_BACK | Đã khôi phục phiên bản trước |
| `REPAIRED` | REPAIRED | Đã khắc phục |
| `VERIFIED` | VERIFIED | Đã kiểm chứng |
| `INCIDENT` | INCIDENT | Xử lý sự cố |
| `BUDGET` | BUDGET | Giới hạn ngân sách |
| `SMOKE_VERIFIED` | SMOKE_VERIFIED | Đã kiểm tra sau khi tạm ngừng chức năng |
| `QUALITY_AUDIT` | QUALITY_AUDIT | Kiểm toán chất lượng |
| `QUALITY` | QUALITY | Kiểm soát chất lượng |
| `RECOVERY` | RECOVERY | Phục hồi |
| `LICENSE` | LICENSE | Quyền sử dụng |
| `OUTDATED` | OUTDATED | Đã lỗi thời |
| `SOURCE_REVOKED` | SOURCE_REVOKED | Nguồn bị thu hồi |
| `CORRECTION` | CORRECTION | Đính chính |
| `SUBMITTED` | SUBMITTED | Gửi thẩm định |
| `EXPIRED` | EXPIRED | Hết hạn |

### Tình trạng đầu vào trong chi tiết đánh giá (9)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `URL_ONLY` | URL_ONLY | Bạn chỉ gửi địa chỉ. Hệ thống chưa đọc nội dung trang. |
| `HTML_OK` | HTML_OK | Mô hình sử dụng địa chỉ và bản chụp HTML. |
| `HTML_INSUFFICIENT` | HTML_INSUFFICIENT | Đoạn HTML chưa đủ cấu trúc để đánh giá cả trang. Hãy bổ sung bản chụp đầy đủ. |
| `HTML_TOO_LARGE` | HTML_TOO_LARGE | Mã HTML vượt 2 MiB. |
| `HTML_EMPTY` | HTML_EMPTY | Mã HTML trống. |
| `HTML_INVALID` | HTML_INVALID | Không thể đọc mã HTML. |
| `B3_TIMEOUT` | B3_TIMEOUT | Phân tích HTML quá thời gian chờ. |
| `B3_UNAVAILABLE` | B3_UNAVAILABLE | Chưa có mô hình phân tích HTML phù hợp. |
| `B3_FAILED` | B3_FAILED | Mô hình phân tích HTML chưa trả được kết quả. |

## 3. Thuật ngữ, tác vụ và vai trò (193 dòng)

### Hướng xử lý sau đánh giá (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `SKIP` | SKIP | Bỏ qua bước xác minh |
| `VERIFY` | VERIFY | Mời người dùng xác minh |
| `EXPLAIN_ONLY` | EXPLAIN_ONLY | Chỉ giải thích kết quả |

### Kiểu phân tích (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `B1` | B1 | B1 · Chỉ xét địa chỉ |
| `B3` | B3 | B3 · Xét địa chỉ và nội dung trang |
| `B4` | B4 | B4 · Chạy thử song song |

### Hình thức trả lời của trợ lý (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `TEMPLATE` | TEMPLATE | Dùng mẫu đã duyệt |
| `GENERAL` | GENERAL | Đưa ra hướng dẫn chung |
| `EXPLAIN` | EXPLAIN | Giải thích theo thông tin đã cung cấp |

### Vai trò và quyền hạn (7)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `USER` | USER | Người dùng |
| `SUPPORT` | SUPPORT | Nhân viên hỗ trợ |
| `KB_EDITOR` | KB_EDITOR | Biên tập viên kho tri thức |
| `KB_REVIEWER` | KB_REVIEWER | Người thẩm định kho tri thức |
| `RELEASER` | RELEASER | Người phát hành |
| `ML_ENGINEER` | ML_ENGINEER | Kỹ sư mô hình |
| `AUDITOR` | AUDITOR | Kiểm toán viên |

### Môi trường vận hành (6)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `test` | test | Kiểm thử |
| `demo` | demo | Trình diễn |
| `replay` | replay | Chạy lại dữ liệu mẫu |
| `staging` | staging | Thử nghiệm trước phát hành |
| `production` | production | Vận hành chính thức |
| `local` | local | Máy cục bộ |

### Nội dung góp ý (2)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ASSESSMENT` | ASSESSMENT | Kết quả đánh giá |
| `ADVICE` | ADVICE | Lời tư vấn |

### Dữ kiện đối chiếu của người dùng (12)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `UNPAID` | UNPAID | Chưa nộp tiền cọc |
| `PART_PAID` | PART_PAID | Đã nộp một phần tiền cọc |
| `SAME` | SAME | Bên nhận cọc vẫn như cũ |
| `CHANGED` | CHANGED | Bên nhận cọc đã thay đổi |
| `DISPLAY` | DISPLAY | Chỉ thấy tiền hiển thị trên sàn |
| `CREDITED` | CREDITED | Đã kiểm tra tiền về ngân hàng |
| `FEE_EXTRA` | FEE_EXTRA | Bị yêu cầu trả phí riêng |
| `FEE_DEDUCT` | FEE_DEDUCT | Phí trừ vào khoản rút |
| `FEE_UNPAID` | FEE_UNPAID | Chưa trả phí dịch vụ |
| `FEE_SENT` | FEE_SENT | Đã trả phí dịch vụ |
| `ACCESS_DENIED` | ACCESS_DENIED | Chưa cho phép điều khiển thiết bị |
| `ACCESS_GIVEN` | ACCESS_GIVEN | Đã cho phép điều khiển thiết bị |

### Chức năng được quản lý (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `EXPLAIN` | EXPLAIN | Diễn giải qua nhà cung cấp |
| `RAG` | RAG | Tra cứu tri thức |
| `MODEL_B1` | MODEL_B1 | Mô hình chỉ xét địa chỉ (B1) |
| `MODEL_B3` | MODEL_B3 | Mô hình xét địa chỉ và nội dung trang (B3) |

### Thao tác trong nhật ký quản trị (52)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `ADMIN_ACCESS` | ADMIN_ACCESS | Kiểm tra quyền quản trị |
| `ADMIN_ROLES` | ADMIN_ROLES | Thay đổi quyền tài khoản |
| `ADMIN_STATE` | ADMIN_STATE | Thay đổi trạng thái tài khoản |
| `USER_LIST` | USER_LIST | Xem danh sách tài khoản |
| `ROLE_PROPOSAL` | ROLE_PROPOSAL | Đề xuất thay đổi quyền |
| `FEEDBACK_LIST` | FEEDBACK_LIST | Xem danh sách góp ý |
| `FEEDBACK_REVIEW` | FEEDBACK_REVIEW | Xét duyệt góp ý |
| `TRACE_READ` | TRACE_READ | Xem nhật ký xử lý |
| `TRACE_SEARCH` | TRACE_SEARCH | Tìm nhật ký xử lý |
| `TRACE_COMPARE` | TRACE_COMPARE | So sánh hai nhật ký xử lý |
| `MONITORING_READ` | MONITORING_READ | Xem tổng quan vận hành |
| `AGENTOPS_READ` | AGENTOPS_READ | Xem hoạt động của trợ lý |
| `LLMOPS_READ` | LLMOPS_READ | Xem hoạt động của mô hình ngôn ngữ |
| `CONTROLS_READ` | CONTROLS_READ | Xem các chức năng đang bật |
| `INCIDENT_LIST` | INCIDENT_LIST | Xem danh sách sự cố |
| `INCIDENT_TRANSITION` | INCIDENT_TRANSITION | Cập nhật tình trạng sự cố |
| `OPS_ISOLATE` | OPS_ISOLATE | Tạm ngừng một chức năng |
| `OPS_RESTORE` | OPS_RESTORE | Khôi phục chức năng |
| `AUDIT_LIST` | AUDIT_LIST | Xem nhật ký truy cập |
| `EXPORT_PREPARE` | EXPORT_PREPARE | Tạo báo cáo |
| `EXPORT_STATUS` | EXPORT_STATUS | Kiểm tra tình trạng báo cáo |
| `EXPORT_DOWNLOAD` | EXPORT_DOWNLOAD | Tải báo cáo |
| `QUALITY_READ` | QUALITY_READ | Xem chất lượng mô hình |
| `RUN_LIST` | RUN_LIST | Xem các lần chạy mô hình |
| `MODELS_READ` | MODELS_READ | Xem danh sách mô hình |
| `MODEL_PROMOTE` | MODEL_PROMOTE | Đưa mô hình vào sử dụng |
| `MODEL_ROLLBACK` | MODEL_ROLLBACK | Khôi phục mô hình trước |
| `KB_DRAFT` | KB_DRAFT | Tạo bản thảo tri thức |
| `KB_REVIEW` | KB_REVIEW | Thẩm định bản thảo |
| `KB_PUBLISH` | KB_PUBLISH | Phát hành tri thức |
| `KB_REVOKE` | KB_REVOKE | Thu hồi tri thức |
| `KB_ROLLBACK` | KB_ROLLBACK | Khôi phục phiên bản tri thức trước |
| `KNOWLEDGE_GAPS` | KNOWLEDGE_GAPS | Xem nội dung còn thiếu |
| `RELEASE_READ` | RELEASE_READ | Xem chi tiết phiên bản |
| `RELEASE_LIST` | RELEASE_LIST | Xem danh sách phiên bản |
| `SOURCE_LIST` | SOURCE_LIST | Xem danh sách nguồn |
| `SOURCE_REGISTER` | SOURCE_REGISTER | Đăng ký nguồn dữ liệu |
| `SOURCE_CHANGE` | SOURCE_CHANGE | Cập nhật trạng thái nguồn |
| `CARD_LIST` | CARD_LIST | Xem các mẫu ngữ cảnh |
| `CARD_GENERATE` | CARD_GENERATE | Tạo mẫu ngữ cảnh |
| `CARD_APPROVE` | CARD_APPROVE | Duyệt mẫu ngữ cảnh |
| `CARD_REJECT` | CARD_REJECT | Từ chối mẫu ngữ cảnh |
| `CARD_PUBLISH` | CARD_PUBLISH | Công bố mẫu ngữ cảnh |
| `CARD_REVOKE` | CARD_REVOKE | Thu hồi mẫu ngữ cảnh |
| `JOB_CREATE` | JOB_CREATE | Lên lịch thu thập |
| `JOB_LIST` | JOB_LIST | Xem lịch thu thập |
| `JOB_STOP` | JOB_STOP | Dừng lịch thu thập |
| `COLLECTION_CLAIM` | COLLECTION_CLAIM | Nhận việc thu thập dữ liệu |
| `COLLECTION_RESULT` | COLLECTION_RESULT | Ghi kết quả thu thập dữ liệu |
| `TICKET_ISSUED` | TICKET_ISSUED | Cấp phiếu truy cập |
| `SMOKE_RAG` | SMOKE_RAG | Kiểm tra nhanh chức năng tra cứu |
| `SMOKE_EXPLAIN` | SMOKE_EXPLAIN | Kiểm tra nhanh chức năng diễn giải |

### Tác vụ được theo dõi (63)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `health` | health | Kiểm tra dịch vụ |
| `ready` | ready | Kiểm tra khả năng nhận yêu cầu |
| `analyze` | analyze | Đánh giá một địa chỉ |
| `analyze_batch` | analyze_batch | Đánh giá nhiều địa chỉ |
| `analyze_item` | analyze_item | Đánh giá từng mục trong lô |
| `verify_start` | verify_start | Bắt đầu xác minh |
| `verify_answer` | verify_answer | Trả lời câu hỏi xác minh |
| `verify_delete` | verify_delete | Xóa phiên xác minh |
| `read_assessment` | read_assessment | Xem kết quả đánh giá |
| `read_trace` | read_trace | Xem nhật ký xử lý |
| `context_read` | context_read | Xem ngữ cảnh |
| `context_propose` | context_propose | Đề xuất thông tin bổ sung |
| `context_confirm` | context_confirm | Xác nhận thông tin bổ sung |
| `context_delete` | context_delete | Xóa ngữ cảnh |
| `history` | history | Xem lịch sử |
| `delete_assessment` | delete_assessment | Xóa một đánh giá |
| `delete_history` | delete_history | Xóa lịch sử |
| `deletion_progress` | deletion_progress | Xem tiến độ xóa |
| `feedback` | feedback | Gửi góp ý |
| `read_preferences` | read_preferences | Xem tùy chọn |
| `patch_preferences` | patch_preferences | Cập nhật tùy chọn |
| `current_knowledge` | current_knowledge | Xem phiên bản tri thức đang dùng |
| `register_source` | register_source | Đăng ký nguồn dữ liệu |
| `read_sources` | read_sources | Xem danh sách nguồn |
| `read_cards` | read_cards | Xem mẫu ngữ cảnh |
| `decide_card` | decide_card | Xét duyệt mẫu ngữ cảnh |
| `read_jobs` | read_jobs | Xem lịch thu thập |
| `queue_job` | queue_job | Lên lịch thu thập |
| `stop_job` | stop_job | Dừng lịch thu thập |
| `change_source` | change_source | Thay đổi trạng thái nguồn |
| `draft_knowledge` | draft_knowledge | Tạo bản thảo tri thức |
| `read_knowledge` | read_knowledge | Xem kho tri thức |
| `review_knowledge` | review_knowledge | Thẩm định tri thức |
| `publish_knowledge` | publish_knowledge | Phát hành tri thức |
| `revoke_knowledge` | revoke_knowledge | Thu hồi tri thức |
| `read_models` | read_models | Xem danh sách mô hình |
| `promote_model` | promote_model | Đưa mô hình vào sử dụng |
| `rollback_model` | rollback_model | Khôi phục mô hình trước |
| `rollback` | rollback | Khôi phục phiên bản trước |
| `unknown` | unknown | Chưa rõ tác vụ |
| `admin_gaps` | admin_gaps | Xem nội dung còn thiếu |
| `admin_access` | admin_access | Kiểm tra quyền quản trị |
| `admin_users` | admin_users | Tìm tài khoản |
| `admin_state` | admin_state | Cập nhật trạng thái tài khoản |
| `admin_roles` | admin_roles | Thay đổi quyền tài khoản |
| `admin_propose` | admin_propose | Đề xuất thay đổi quyền |
| `admin_feedback` | admin_feedback | Xem danh sách góp ý |
| `admin_review` | admin_review | Xét duyệt góp ý |
| `admin_summary` | admin_summary | Xem tổng quan vận hành |
| `admin_search` | admin_search | Tìm nhật ký xử lý |
| `admin_compare` | admin_compare | So sánh nhật ký xử lý |
| `admin_agentops` | admin_agentops | Xem hoạt động của trợ lý |
| `admin_llmops` | admin_llmops | Xem hoạt động của mô hình ngôn ngữ |
| `admin_incidents` | admin_incidents | Xem danh sách sự cố |
| `admin_transition` | admin_transition | Cập nhật tình trạng sự cố |
| `admin_controls` | admin_controls | Xem các chức năng đang bật |
| `admin_isolate` | admin_isolate | Thay đổi trạng thái chức năng |
| `admin_audit` | admin_audit | Xem nhật ký truy cập |
| `admin_runs` | admin_runs | Xem lịch sử chạy mô hình |
| `admin_quality` | admin_quality | Xem chất lượng mô hình |
| `admin_export` | admin_export | Tạo báo cáo |
| `admin_export_status` | admin_export_status | Kiểm tra tình trạng báo cáo |
| `admin_download` | admin_download | Tải báo cáo |

### Bước xử lý trong biểu đồ giám sát (31)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `request_received` | request_received | Nhận yêu cầu |
| `access_checked` | access_checked | Kiểm tra quyền |
| `idempotency_checked` | idempotency_checked | Kiểm tra yêu cầu trùng |
| `snapshot_checked` | snapshot_checked | Kiểm tra bản chụp |
| `bundle_selected` | bundle_selected | Chọn mô hình |
| `inference_finished` | inference_finished | Hoàn tất dự đoán |
| `evidence_checked` | evidence_checked | Đối chiếu bằng chứng |
| `route_decided` | route_decided | Chọn hướng xử lý |
| `assessment_committed` | assessment_committed | Lưu điểm đánh giá ban đầu |
| `request_finished` | request_finished | Hoàn tất yêu cầu |
| `session_opened` | session_opened | Mở phiên |
| `session_closed` | session_closed | Đóng phiên |
| `question_selected` | question_selected | Chọn câu hỏi |
| `fact_confirmed` | fact_confirmed | Xác nhận |
| `fact_replaced` | fact_replaced | Sửa thông tin |
| `revision_checked` | revision_checked | Kiểm tra phiên bản dữ liệu |
| `context_replaced` | context_replaced | Thay ngữ cảnh |
| `context_withdrawn` | context_withdrawn | Rút dữ kiện |
| `context_proposed` | context_proposed | Đề xuất ngữ cảnh |
| `context_saved` | context_saved | Lưu ngữ cảnh |
| `context_resumed` | context_resumed | Tiếp tục phiên |
| `context_deleted` | context_deleted | Xóa ngữ cảnh |
| `citation_checked` | citation_checked | Kiểm tra trích dẫn |
| `advice_invalidated` | advice_invalidated | Loại tư vấn cũ |
| `kb_lookup` | kb_lookup | Tra cứu tri thức |
| `llm_reserved` | llm_reserved | Giữ lượt gọi mô hình |
| `dispatch_committed` | dispatch_committed | Ghi nhận lệnh gửi |
| `llm_sent` | llm_sent | Nhận xác nhận từ nhà cung cấp |
| `llm_finished` | llm_finished | Kết thúc diễn giải |
| `advice_emitted` | advice_emitted | Trả lời |
| `fallback` | fallback | Dùng hướng dẫn dự phòng |

### Mục đích truy cập trong nhật ký (4)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `INCIDENT` | INCIDENT | Điều tra sự cố |
| `SUPPORT_CASE` | SUPPORT_CASE | Hỗ trợ theo phiếu |
| `AUDIT` | AUDIT | Kiểm toán |
| `QUALITY_REVIEW` | QUALITY_REVIEW | Rà soát chất lượng |

### Menu vận hành và thẻ chức năng (3)

| Mã | Trước | Hiển thị mới |
|---|---|---|
| `agent` | AgentOps | Hoạt động trợ lý |
| `rag` | Agent & RAG | Trợ lý và kho tri thức |
| `llm` | LLMOps | Hoạt động của mô hình |
