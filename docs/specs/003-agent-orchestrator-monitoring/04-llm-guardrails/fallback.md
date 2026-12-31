# Ma trận dự phòng và khôi phục của Agent

[Luồng gửi](budget.md) · [Kho phản hồi](responses.md) · [Ca chống hồi quy](fallback-cases.json)

## F1 · Thứ tự bắt buộc

Kiểm lại quyền, xóa và độ mới trước cả phản hồi dự phòng. Không có quyền thì chỉ trả lỗi không lộ nội dung. Không có P1 đã ghi thì trả trạng thái chưa đánh giá được. Khi có P1, dựng trước tối thiểu cảnh báo chính và hành động bảo vệ tại chỗ. Chỉ bổ sung sau khi kiểm dữ kiện. Mất lớp bổ sung không làm mất cảnh báo. Nếu lỗi chồng nhau, ưu tiên từ chối quyền hoặc không xác minh được quyền (F01, F03), thiếu P1, lỗi phiên hoặc ghi, lỗi nguồn, rồi lỗi diễn giải. Với nhiều lỗi trong một nhóm chọn mã có số nhỏ nhất cho thông báo, ghi các mã lỗi độc lập vào trace đã lọc.

| Mã | Sự cố và phát hiện | Người dùng nhận | Ghi dữ liệu, khôi phục và lượt gửi mới |
|---|---|---|---|
| F01 | Sai chủ, mất quyền hoặc xóa giữa lúc xử lý | Lỗi quyền hoặc tài nguyên không còn, không có lời khuyên riêng | Hủy tác vụ, bỏ phản hồi muộn, không hoàn lượt. 0 |
| F02 | Không có P1, bundle lỗi hoặc commit đánh giá thất bại | NO_SCORE cùng trace hỗ trợ | Không mở xác minh. Cho thử lại Gate 1 đúng khóa. 0 |
| F03 | Không đọc được quyền hoặc trạng thái xóa | Tạm thời không thể đọc hồ sơ, không lộ cache | 503, chỉ đọc lại sau khôi phục. 0 |
| F04 | Phiên hết hạn, dừng chủ động hoặc hết số câu | Cảnh báo cũ còn quyền, nêu lý do dừng và phần thiếu | Không phát câu mới. Hết lượt nhưng đủ căn cứ được chốt theo luồng thường, không phải lỗi. 0 khi thiếu |
| F05 | Revision cũ, hai tab ghi đồng thời | STALE, yêu cầu đọc lại | 409, không gộp câu, không ghi bản thua. 0 |
| F06 | DB ghi lựa chọn thất bại | SAVE_FAILED, chỉ dùng bản đã commit còn đọc được | Rollback, thử lại cùng khóa với payload mã, không tự chốt. 0 |
| F07 | Không tải được fact, chuỗi thay thế sai hoặc thiếu head | Cảnh báo P1 cùng giới hạn, không khẳng định người dùng chưa trả lời | Dừng chọn câu, không dựng P2 mới, báo lỗi toàn vẹn. 0 |
| F08 | Câu gõ mơ hồ, nhiều nghĩa, ngôn ngữ chưa hỗ trợ | UNKNOWN và lựa chọn có cấu trúc phù hợp | Không ghi fact. Không dùng LLM phân giải. 0 |
| F09 | Có dữ liệu nhạy cảm hoặc injection | SENSITIVE nếu chứa bí mật, nếu không chỉ mời dùng lựa chọn an toàn | Loại nội dung khỏi log và gói gửi. 0 |
| F10 | Bộ chọn V3 lỗi | Dùng V2 cục bộ nếu cùng bản, cùng câu đã phát, còn quyền và hạn mức | Ghi selector_fallback, không reset ngân sách. Nếu V2 cũng lỗi thì F11. 0 |
| F11 | Question Bank mất bản ghim, mã lựa chọn lạ hoặc tất cả câu bị rút | Dừng hỏi, trả mẫu đủ giới hạn | Từ chối ghi mã lạ, không sinh câu tùy ý. 0 |
| F12 | Không có câu hợp lệ hoặc người dùng chưa rõ | Hướng dẫn từ ý đã biết, không ép trả lời | Giữ UNKNOWN, không suy NO. 0 nếu còn thiếu |
| F13 | Lỗi chỉ mục hoặc quá hạn tra cứu | Mẫu cùng hành động, không gắn nguồn chưa kiểm | ERROR, không chuyển thành MISS. Có thể đọc index cục bộ cùng hash trong hạn, không tự mở EXPLAIN. 0 |
| F14 | HINT hoặc nhiều nguồn mâu thuẫn | HINT chỉ gợi ý câu, xung đột thì có LIMIT | Chặn dẫn sai, chuyển rà nếu xung đột. 0 |
| F15 | MATCH đúng thẻ nhưng điểm trích dẫn hỏng, epoch cũ hoặc nguồn bị rút | Mẫu độc lập, REVOKED khi đã xác định thu hồi | Gỡ citation và phụ thuộc, dọn cache, không hạ xuống MISS. 0 |
| F16 | MISS thật nhưng không đủ căn cứ hoặc mẫu cục bộ đã đủ | Mẫu có nguồn hợp lệ, nêu phần còn thiếu nếu có | Không bịa KB. 0 |
| F17 | Khung thiếu biến, không đúng locale hoặc vòng fallback | Mẫu cơ bản cùng hành động trong policy, không điền giá trị phỏng đoán | Giới hạn một bước fallback template, nếu không còn khung dùng F18. 0 |
| F18 | Mất cả gói lời đáp hoặc không xác minh được policy diễn đạt | Cảnh báo P1 đã lưu và câu bảo vệ độc lập đóng kèm bản ứng dụng | Dừng mọi phần sinh, cảnh báo kỹ thuật. Không tự giảm về REVIEW. 0 |
| F19 | Không có đồng ý, quota hết, circuit mở, thiếu bảng giá, payload quá dài | Hướng dẫn đầy đủ đã soạn sẵn | Không thử provider khác, không chờ quota. 0 |
| F20 | Worker khác đã giữ lượt hoặc cam kết nhưng không rõ gửi | Bản đã kiểm còn quyền hoặc mẫu độc lập | Không gửi đúp. Đối soát UNKNOWN sau crash. 0 mới |
| F21 | Provider lỗi hoặc timeout sau gửi | TIMEOUT khi đúng nguyên nhân, còn lại dùng mẫu | Tối đa 1 ở revision này, khóa lần sau. Không retry, phí chưa biết là null |
| F22 | ABSTAIN, JSON sai, sai alias, đổi hành động hoặc thiếu ý bắt buộc | Mẫu trước gửi, không trả một phần câu sinh | Ghi loại từ chối, không gọi sửa. Tối đa 1 ở revision này, khóa lần sau |
| F23 | Kết quả muộn sau thay đổi quyền, nguồn hoặc revision | F01 nếu mất quyền, nếu còn quyền đọc bản hiện hành | late_discarded, không khôi phục dữ liệu đã xóa. 0 mới |
| F24 | Trace tổng hợp mất hoặc trễ | Giữ kết quả đã ghi, giao diện admin báo thiếu | Hàng đợi phát bù. Nếu không ghi được ledger ngân sách thì chặn gửi. 0 do lỗi |
| F25 | Mất audit quản trị | Từ chối xem chi tiết, xuất hoặc thay đổi | 503, không tự cấp quyền. Không cản cảnh báo người dùng đã lưu hợp lệ |

## F2 · Nội dung bảo vệ tối thiểu

Gói độc lập có ID, locale, checksum, năm hành động và hai thông điệp đã thực hiện. Kiểm khởi động bằng fixture. PROTECT giữ “Dừng chia sẻ mã hoặc mật khẩu”. STOP_INSTALL giữ “Dừng thao tác theo liên kết cài đặt”. VERIFY_CHANNEL giữ “Tạm dừng và tự tìm kênh đối chiếu”. LIMITED nêu giới hạn. REVIEW không bảo đảm an toàn. Kết hợp PROTECT và STOP_INSTALL khi cả hai cùng có căn cứ. Nếu bản độc lập hỏng, chỉ hiển thị cảnh báo kỹ thuật đã lưu còn quyền và thông báo chưa có hướng dẫn, chặn phát hành bản lỗi.

## F3 · Cách ghi nhận và mở lại

Mỗi lỗi có stage, reason_code, fallback_id, served_by, revision, source_epoch, reservation_state, send_evidence, duration_ms và outcome nếu có. Không log dữ liệu riêng. Giữ một kết quả cuối trên cùng revision. Đóng lỗi khi chạy lại ca lỗi, ca đối chứng sạch và kiểm không đổi hành động, số lượt, nguồn hoặc quyền. Không tự chạy lại lời sinh của phiên đã fallback sau khi dịch vụ phục hồi. Chỉ áp dụng cho lượt đủ điều kiện mới.
