# 05.5 · Từ bổ sung của người dùng đến đề xuất tri thức

[Kho riêng](../../02-evidence/session.md) · [Duyệt thẻ cộng đồng hiện hành](../../../../../src/phisinglenai/knowledge/context_cards.py) · [Quyền công bố](../04-release/spec.md)

**Đầu việc.** Bổ sung được dùng ngay cho chính phiên khi đã xác nhận và còn quyền. Đóng góp để cải thiện kho là quyết định khác. Không lấy sự đồng ý diễn giải ngoài thay cho quyền lưu hay đóng góp.

| Lưu dữ kiện | Đóng góp | Xử lý |
|---|---|---|
| Không | Không | Xử lý cục bộ trong phạm vi được phép. Không sinh hồ sơ đóng góp |
| Có | Không | Chỉ lưu mã đã xác nhận trong phạm vi chủ lượt. Có thể đọc lại đúng phiên. Không đổi thứ hạng cho người khác |
| Không | Có | Không tự bật lưu. Không thu thập dữ kiện cần lưu bền vững. Có thể nhận lý do thiếu lựa chọn không định danh khi có luồng phản hồi được cấp riêng |
| Có | Có | Ghi riêng quyết định, mục đích, phiên bản, hạn và quyền rút. Chỉ trích xuất bản chiếu tối thiểu đủ điều kiện cho luồng tổng hợp |

## Hai hàng đợi tách biệt

**Khoảng trống nội dung.** Nhận mã phiên bản, nhóm, câu hoặc thẻ, nguyên nhân và mức ảnh hưởng. Phân biệt thiếu đáp án, nhầm chủ thể, sai giai đoạn, thiếu nguồn, nguồn đổi, khó hiểu, lỗi dịch vụ. Một lỗi quyền hoặc khẩn phải báo ngay theo đường an toàn, không phụ thuộc đồng ý đóng góp nội dung. Không lấy lời nhập gốc làm mô tả lỗi. Biên tập viên viết lại ví dụ tổng hợp, tạo cặp loại trừ, đối chiếu nguồn và chạy eval trước khi đề xuất.

**Mẫu ngữ cảnh.** Chỉ lấy các mã đã được phép đóng góp. Khóa gom theo phiên bản ánh xạ, phạm vi nhãn E-ID và tập mã YES hiện hành hợp lệ. Không gom URL, HTML, tên tổ chức người dùng khai, số tiền, tên riêng, mã xác thực hoặc lời thoại. Các ý mới không có phép chiếu không tự trở thành YES. Một người không được tăng hỗ trợ bằng tải lại hoặc nhiều lần bấm. Đề xuất loại trùng theo chủ đóng góp giả danh trong từng nhóm trước khi đếm. Khóa giả danh và danh sách quyền rút được bảo vệ riêng, không vào chỉ mục.

1. Chỉ tạo ứng viên khi đủ tối thiểu 5 đóng góp hợp lệ, đúng phạm vi, có chữ ký được xác minh và quy trình duyệt độc lập. Ngưỡng này không tự cấp quyền, không thay căn cứ chính thức. Kiểm thêm nguy cơ tái nhận dạng với nhóm hiếm.
2. Duyệt phần nội dung và nguồn theo M8. Thống kê cộng đồng không chứng minh một trang độc hại. Dữ kiện trùng chỉ hỗ trợ chọn hướng dẫn đã được cấp phép.
3. Khi xếp hạng dùng giao chia hợp của hai tập YES. Không tính khi tập truy vấn rỗng. Hòa thì mã giảm dần như 005. Khi chốt, chỉ chấp nhận trùng chính xác tập khác rỗng với cùng phạm vi nhãn và còn quyền. Không để điểm gần đúng thành căn cứ.
4. Khi người dùng rút quyền, chặn đóng góp ở lần đọc tiếp theo. Cập nhật tổng, vô hiệu phiên bản và dẫn xuất nào không còn đủ điều kiện. Nếu từ 5 xuống 4 thì dừng cả mẫu đang dùng ngay cả khi cache chưa hết hạn. Kiểm các bản liên quan trước khi thay con trỏ. Giữ bằng chứng thao tác tối thiểu theo quyền.
5. Nếu không xác định được tập bị ảnh hưởng, ngừng dùng lát dữ liệu đó, mở phiếu và tái tạo từ đóng góp hiện còn quyền. Không phục hồi từ bản sao cũ trước khi phát lại yêu cầu rút.

**Ví dụ.** Người dùng sửa “đã gửi phí” thành “chưa gửi” ở vụ B. Lời khuyên về khoản đã trả mất ngay. Nếu có đóng góp, rút bản chiếu cũ trước khi xem xét bản mới. Nếu không có, số liệu KB cộng đồng không đổi. Mọi trường hợp giữ dữ kiện vụ A và không tự thêm mẫu lời khuyên vào kho.

**Nghiệm thu.** Thử bốn tổ hợp quyền với hết hạn, xóa, phát lại lệnh và hai tài khoản. Ghi số hàng thay đổi trong kho riêng, hàng đợi, tổng hợp, chỉ mục và biên nhận. Mẫu âm gồm cùng chủ gửi năm lần, sai chữ ký, một phần giao, mã ngoài danh mục và quyền hết hạn ngay trước hiển thị.
