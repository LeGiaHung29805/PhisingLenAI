# Đặc tả 004 · Kiểm tra liên kết từ giao diện đến kết quả đã lưu

**Nhánh** `docs/frontend-backend-integration` · **Ngày** 29/12/2026 · **Trạng thái** Dự thảo để lập kế hoạch

**Mục tiêu** Người dùng mở đúng bản đã kết nối, kiểm tra một liên kết, hiểu kết quả, xác minh và quay lại đúng lượt của mình. Người vận hành xác định được lỗi mà vẫn bảo vệ nội dung riêng tư. [Bản đồ kết nối và nghiệm thu](integration.md) phân biệt phần đã có với phần cần tích hợp.

## User Scenarios & Testing

### User Story 1 — Mở đúng bản và kiểm tra liên kết (Priority P1)

Người nhận tin nhắn cần biết mình đang dùng bản minh họa hay dịch vụ đã kết nối trước khi dán liên kết. Đây là điều kiện để tin vào nguồn của kết quả.

**Kiểm thử độc lập** Dùng tài khoản thử và hai địa chỉ tổng hợp, lần lượt trong tình trạng sẵn sàng, thiếu đăng nhập và mất dịch vụ.

1. **Khi** mở bản minh họa, **thì** thấy nhãn minh họa trước lúc nhập và trên kết quả. Không chuyển lịch sử mẫu sang tài khoản đã đăng nhập.
2. **Khi** chưa cấu hình đăng nhập, **thì** có hướng dẫn liên hệ quản trị. Nếu dịch vụ phân tích chưa sẵn sàng, hiển thị lý do có thể công bố và cách thử lại. Không hiển thị điểm mẫu.
3. **Khi** đã đăng nhập và gửi một địa chỉ hoặc danh sách, **thì** từng dòng giữ nguyên thứ tự, cho biết kết quả hoặc lỗi riêng. Người dùng thấy mã lượt, phạm vi đã đọc, mức rủi ro và căn cứ khả dụng. Thiếu căn cứ được ghi rõ.
4. **Khi** phản hồi bị mất sau khi lưu và người dùng yêu cầu thử lại cùng nội dung, **thì** mở lại đúng lượt đã lưu. Mở lại sau khi tải lại trang giữ nguyên điểm ban đầu.

### User Story 2 — Xác minh và tiếp tục an toàn (Priority P1)

Người đã chuyển một phần tiền cọc cần sửa thông tin mình cung cấp. Việc sửa giúp nhận lời khuyên đúng hoàn cảnh và không làm sai lệch kết quả ban đầu.

**Kiểm thử độc lập** Dùng một lượt có sẵn cho phép xác minh, hai thẻ trình duyệt và hai tài khoản.

1. **Khi** xem trước, hủy, sửa hoặc rút dữ kiện, **thì** chỉ ghi thay đổi đã xác nhận. Hiển thị giá trị cũ, giá trị mới và nhãn tự khai. Giữ nguyên điểm ban đầu và nguồn của điểm.
2. **Khi** mở lại từ lịch sử, **thì** tiếp tục đúng câu đang chờ. Nếu thẻ khác đã thay đổi phiên, yêu cầu đọc lại và xác nhận lại. Không tự ghi đè.
3. **Khi** tài khoản khác mở mã lượt hoặc khi đăng xuất, **thì** không lộ dữ liệu lượt trước. Xóa phần xác minh giữ báo cáo gốc. Xóa cả lượt phải xác nhận riêng và theo dõi được trạng thái hoàn tất.
4. **Khi** nguồn hướng dẫn bị thu hồi, **thì** lần đọc kế tiếp không hiển thị nguồn đó. Nếu không còn căn cứ phù hợp, đưa hướng dẫn chung và nêu giới hạn.

### User Story 3 — Hỗ trợ đúng người, đúng quyền (Priority P2)

Nhân viên hỗ trợ cần tìm nguyên nhân một lượt lỗi bằng mã truy vết. Người gửi góp ý cần biết góp ý đã vào hàng chờ.

**Kiểm thử độc lập** Dùng một góp ý tổng hợp, một mã lỗi và các vai trò có, thiếu hoặc vừa bị thu hồi quyền.

1. **Khi** gửi góp ý cho một căn cứ, **thì** xác nhận đã tiếp nhận vào hàng chờ và giữ đúng mã căn cứ. Chưa hiển thị là đã xử lý.
2. **Khi** mở khu vực vận hành, **thì** chỉ thấy chức năng được phép. Xem chi tiết truy vết cần phiếu còn hiệu lực và đúng phạm vi. Từ chối cả đường dẫn trực tiếp sau thu hồi.
3. **Khi** đọc truy vết hợp lệ, **thì** thấy bước lỗi và thời điểm, không thấy câu riêng tư, bí mật đăng nhập hoặc toàn văn trang đã gửi.

### Edge Cases

- Danh sách rỗng hoặc vượt 100 mục bị chặn trước khi gửi. Một kết quả lỗi không xóa các kết quả thành công.
- Hết phiên giữa hai thao tác yêu cầu đăng nhập lại. Không gửi lại bản nháp dưới tài khoản mới.
- Chưa có lịch sử, tải thất bại và rủi ro thấp có ba thông báo phân biệt. Khi dịch vụ chỉ đọc được dữ liệu cũ, vẫn cho phép mở lại theo quyền.
- Thiếu quyền gửi ra bên ngoài hoặc hết ngân sách thì dùng lời khuyên dự phòng, không tự thử gửi tiếp.

## Requirements

### Functional Requirements

| Mã | Yêu cầu bắt buộc | Tình huống |
|---|---|---|
| FR-01 | Cho biết chế độ, trạng thái đăng nhập và khả năng phân tích trước khi nhập. Tách dữ liệu mẫu khỏi lịch sử thật. | 1.1–1.2 |
| FR-02 | Nhận 1–100 địa chỉ. Một địa chỉ có thể kèm mã trang hoặc mã bản chụp. Không tự mở trang đích. | 1.3 |
| FR-03 | Mỗi lượt thành công có đúng một điểm ban đầu, truy được nguồn và bản chụp. Không suy diễn an toàn từ kết quả thiếu. | 1.3–1.4 |
| FR-04 | Giữ đúng chủ sở hữu, phát hiện thay đổi đồng thời và tiếp tục phiên từ trạng thái đã lưu. | 2.1–2.3 |
| FR-05 | Tách xác nhận dữ kiện, đóng góp cho kho chung và đồng ý diễn giải bên ngoài. Câu nháp ở trên thiết bị. | 2.1, 2.4 |
| FR-06 | Phân biệt xóa xác minh và xóa lượt, cho phép hủy trước khi xóa. | 2.3 |
| FR-07 | Hiển thị lời khuyên theo nguồn còn hiệu lực, giữ đường dự phòng khi bị thu hồi. | 2.4 |
| FR-08 | Gắn góp ý đúng đối tượng và kiểm quyền mỗi lần xem thông tin vận hành. | 3.1–3.3 |

### Key Entities

- **Lượt kiểm tra** thuộc một tài khoản, có mã, bản chụp, phiên bản đánh giá, điểm ban đầu và căn cứ.
- **Phiên xác minh** thuộc một lượt, có phiên bản, câu đang chờ, dữ kiện đã xác nhận và lời khuyên có nguồn.
- **Góp ý** tham chiếu lượt và đối tượng cụ thể. **Phiếu truy vết** quy định người được xem, phạm vi và thời hạn.

## Success Criteria

### Measurable Outcomes

- SC-01 Trong bốn trạng thái minh họa, thiếu đăng nhập, thiếu phân tích và sẵn sàng, người thử nhận biết đúng 4/4 trước khi nhập. Không có điểm giả.
- SC-02 Với 1, 2 và 100 mục, 100% dòng khớp thứ tự và trạng thái. Hai lần thử lại sau mất phản hồi tạo thêm 0 lượt trùng.
- SC-03 Qua các bước xác nhận, hủy, sửa, rút, mở lại và xóa xác minh, điểm ban đầu không đổi trong 6/6 lần đối chiếu.
- SC-04 Trong các ca khác chủ, thiếu quyền, hết hạn phiếu và thu hồi quyền, có 0 lần lộ thông tin. Có 0 lần gửi câu nháp ra ngoài.
- SC-05 Cả ba hành trình hoàn tất bằng bàn phím trên máy tính và bằng thao tác chạm trên màn hình hẹp, không mất nút xác nhận hay nội dung lỗi.

## Assumptions

Dùng dữ liệu tổng hợp trong môi trường thử. Bản v14 là mốc đối chiếu trải nghiệm. Các chức năng quản trị và câu hỏi tiếp nối chỉ nghiệm thu khi đã tích hợp đúng phiên bản. Không huấn luyện, mở tập kiểm thử cuối, đưa mô hình nghiên cứu vào sử dụng thực tế hoặc bật dịch vụ trả phí trong phạm vi này.
