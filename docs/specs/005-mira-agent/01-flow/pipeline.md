# Điều phối một lượt từ dữ kiện đến câu trả lời

[Điều kiện mở phiên](spec.md) · [Bằng chứng thiết kế](research.md) · [Giao thức phiên](../contracts.md) · [Ca nghiệm thu](../07-evaluation/spec.md)

**Việc cần giao.** Một người viết bộ điều phối, các phần khác dùng chung biên nhận quyết định. Mỗi lần xử lý tạo đúng một kết quả có thể kiểm lại. Đây là thiết kế đề xuất trên nền M7–M9. Không cần chuyển framework để thử nghiệm.

## Hai đường xử lý

~~~mermaid
flowchart TD
 A[Kiểm chủ và quyền] --> B[Nhận lệnh và kiểm phiên bản]
 B --> C[Chiếu sự việc đã xác nhận]
 C --> D{Cần hành động ngay?}
 D -->|Có| E[Hiện bước bảo vệ tại máy]
 D -->|Không| F{Được phép hỏi?}
 F -->|Có| G[Tìm gợi ý và mô phỏng lựa chọn]
 G --> H{Có câu hữu ích?}
 H -->|Có| I[Phát đúng một câu hoặc trả câu đang chờ]
 I -->|Người dùng gửi lệnh mới| A
 F -->|Không| J[Chốt hành động]
 H -->|Không| J
 E --> J
 J --> K[Tra căn cứ và dựng lời đáp tại chỗ]
 K --> L{Đủ điều kiện diễn giải?}
 L -->|Có| M[Giữ lượt gửi duy nhất]
 M --> N[Kiểm lại trước khi hiển thị]
 L -->|Không| N
~~~

Sơ đồ mô tả nhiều yêu cầu HTTP. Mũi tên từ I về A cần lệnh của người dùng. Với hình thức duyệt trước khi lưu, đề xuất tạm hiện ở thiết bị. Câu “vừa đọc mã rồi” có thể kích hoạt nhắc phòng ngừa có điều kiện ngay, chỉ sau xác nhận mới thay thế trạng thái có hiệu lực. Không giữ giao dịch cơ sở dữ liệu khi chờ trả lời, duyệt nguồn hay mạng ngoài.

## Hợp đồng giữa các bước

| Bước, nơi nối | Nhận → trả | Điều kiện dừng và cách thử riêng |
|---|---|---|
| 1. [Route](../../../../src/phisinglenai/api/routes/verification.py) | Danh tính máy chủ, assessment, session, lệnh đã định kiểu → phạm vi và quyền hiện hành | Sai chủ hoặc xóa trả 404 kể cả phát lại. Kiểm tra phiên hết hạn trước cache. Không lấy owner từ payload |
| 2. [Sổ phiên](../../../../src/phisinglenai/verification/service.py) | Mã lệnh, khóa lặp, dấu kiểm lệnh đã chuẩn hóa, phiên bản mong đợi → biên nhận cũ đã lọc hoặc lượt ghi mới | Đúng khóa và nội dung thì đọc lại. Lệch nội dung hoặc tranh chấp phiên bản trả 409. Không tự gửi lại câu trả lời từ giao diện cũ |
| 3. [Phép chiếu](../02-evidence/spec.md) | Mã do chủ xác nhận, người, việc, thời điểm, revision → sự kiện còn hiệu lực, phần bị cách ly | Loại phủ định trích dẫn, việc khác, nháp và dữ kiện đã rút. Tính lại khi sửa. Mọi kết quả phụ thuộc mang cùng revision |
| 4. [Luật](../03-rules/spec.md) | P1 gốc, phạm vi, E-ID đúng lượt và sự kiện → ưu tiên bảo vệ, hành động, lý do dừng | L01–L09 báo ngay, không đợi KB. Hết lượt hỏi vẫn bảo vệ. Không làm tròn P1 để chọn trần |
| 5. [Bộ chọn](../04-questions/selector.md) | Ý còn thiếu, giới hạn, lịch sử đã phát và HINT có quyền → một câu kèm lựa chọn hoặc lý do không hỏi | Không cấp quyền mới vì KB gợi ý. Hết hạn tra gợi ý thì dùng câu cơ sở hợp lệ độc lập. Không đủ bản câu hợp lệ thì dừng |
| 6. [Tra căn cứ](../05-knowledge/03-retrieval/spec.md) | Hành động đã chốt, mã và phạm vi đã lọc → mệnh đề kèm vị trí nguồn hoặc lý do không có | Tra cuối độc lập với HINT. Thẻ không được đảo hành động. Xung đột thì gỡ phần tranh chấp |
| 7. [Lời đáp](../06-experience/spec.md) | Bước bảo vệ, điều đã biết, nhận định có nguồn, giới hạn → câu trả lời cục bộ trước | Chỉ xét một lần gửi ngoài đúng trường hợp MISS của 005. Đã gửi mà timeout vẫn tính một lần. Hỏng định dạng thì giữ bản cục bộ |
| 8. [Đọc lại và đo](../08-monitoring/spec.md) | Phiên bản, quyền, lần sửa, thế hệ thu hồi và biên nhận → bản đang được phép hiển thị | Nếu chủ bị xóa hoặc mất quyền thì chặn. Nếu chỉ nguồn mất quyền thì bỏ nhận định, dựng lại phần độc lập. Không đọc nội dung cũ trước khi kiểm quyền |

**Ranh giới đồng thời.** Trong giao dịch ngắn khóa dòng phiên, ghi sự kiện, tăng phiên bản và ghi biên nhận duy nhất. Khi phải đọc KB chậm, tính từ bản chụp trạng thái đã chốt rồi kiểm lại phiên bản dưới khóa trước khi ghi câu hoặc trả lời. Chỉ một lệnh ghi được mã câu cùng khóa ý. Lệnh thua đọc lại, không tiêu lượt. Nếu người dùng đã rút quyền khi phản hồi tới thì bỏ toàn bộ phần phụ thuộc. Timeout sau khi giữ lượt gửi không hoàn ngân sách. Chống lặp theo lượt đánh giá, kể cả đổi phiên, trình duyệt hoặc nhà cung cấp.

## Ba bản phát lại tối thiểu

| Lượt | Việc đã xác nhận | Phải quan sát được | Kết quả sai cần bắt |
|---|---|---|---|
| JOB, P1 0,52 | Cọc đã trả một phần. Bên tuyển vừa đổi người nhận cùng khoản | Q43.PART_PAID và Q44.CHANGED đủ L03. Dừng nộp thêm, liên hệ ngân hàng và giữ chứng từ. Sửa thành Q43.UNPAID gỡ hướng dẫn về phần đã chuyển, giữ việc đổi nơi nhận | Hỏi lại Q13, mất Q44 hoặc nói đã trả đủ |
| INVEST, P1 0,69 | Họ khấu trừ trên tiền rút, chưa đòi chuyển riêng. Sau đó họ đổi yêu cầu | Q36.DEDUCT chưa đủ L07. Thay bằng Q36.TRANSFER cùng việc kích hoạt L07 khi chưa trả. Câu cũ mất hiệu lực trước khi hiện cảnh báo | Dùng từ “phí” để kết luận ngay từ đầu, hoặc dẫn thẻ của khoản khác |
| RECOVERY, P1 0,88 | Đã mất tiền ở A. Người mới ở B mời lấy lại và đòi phí, chưa trả phí | Không phát câu chủ động. Có thể cho lời nhắc phòng ngừa theo dữ kiện tự nguyện được phép. Không tạo phiên VERIFY vượt Gate 2, không coi phí B đã gửi | Lấy tiền mất ở A để phát lời khuyên đã nộp phí ở B hoặc tự gọi model |

## Cách giao và nghiệm thu

- Đầu tiên dùng bộ tra giả có các trạng thái quy định. Giao đầu ra của bước 3–5 cho nhóm câu hỏi bằng mã, không truyền transcript. Sau đó nối bước 6 với kho đã duyệt.
- Chạy cùng kịch bản khi online, KB tắt, xóa giữa hai bước, hai thẻ trình duyệt gửi cùng lúc và khi nhà cung cấp không trả lời. Đếm lượt phát, lần gửi mạng và số hàng thực ghi thay vì suy từ lời đáp.
- Gắn một đồng hồ đơn điệu từ lúc đủ dữ kiện đến lúc cảnh báo hiện. Kiểm SC02 trên tối thiểu 100 lượt khẩn. Báo tách thời gian dựng cảnh báo, truy hồi và diễn giải. Mốc B1 150 ms đo tuyến phân tích URL, không dùng thay thời gian của phiên hội thoại.
- Không mở thử khi phát trùng, cấp nguồn sai quyền, ghi chéo lượt, lộ P2 hoặc phải chờ truy hồi mới thấy cảnh báo. Cờ tắt quay về phiên cũ cho lượt mới và giữ lại đường sửa, rút, xóa cho lượt đang ghim.
