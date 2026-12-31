# 05 · Kho tri thức và truy hồi có điều kiện

[Đặc tả](../spec.md) · [40 thẻ nháp](02-claims/cards.md) · [Quản trị hiện tại M8](../../../../src/phisinglenai/knowledge/README.md) · [Truy hồi M9](../../../../src/phisinglenai/agents/README.md)

Mỗi kho có một trách nhiệm và quyền đọc riêng. Có thể dùng chung hạ tầng. Không gom tài liệu, lịch sử người dùng và tập đánh giá thành một chỉ mục tìm kiếm. Khi hỏi “Vì sao điểm cao?”, đọc E-ID của kết quả. Khi hỏi “Tôi đã nói gì?”, chỉ đọc phần đã xác nhận. Khi hỏi “Nên làm gì?”, chạy luật rồi mới tìm căn cứ được phép.

## Sáu thư mục để giao riêng

| Phần | Kho liên quan | Tài liệu làm việc |
|---|---|---|
| [05.1 · Xét nguồn](01-sources/spec.md) | 06–07 | [33 tài liệu được dùng để đối chiếu và 7 địa chỉ tạm giữ hoặc loại](01-sources/review.md) |
| [05.2 · Xét từng ý](02-claims/spec.md) | 08–09 | [40 quyết định theo thẻ](02-claims/review.md) · [Thẻ ứng viên](02-claims/cards.md) |
| [05.3 · Truy hồi](03-retrieval/spec.md) | 04, 09–11 | Kiểm chứng, gợi ý câu, kết quả cuối và thí nghiệm kết hợp |
| [05.4 · Quản trị](04-release/spec.md) | 06–12 | Vai trò, quyền, ghim bản, thu hồi và khôi phục |
| [05.5 · Đóng góp](05-intake/spec.md) | 02, 11, 13 | Dữ liệu tự khai, tổng hợp có đồng ý và vòng rút quyền |
| [05.6 · Kiểm định](06-tests/spec.md) | 14 | [Bộ kiểm ngoại tuyến](06-tests/check.py) và 16 kịch bản tích hợp |

Kho 01–03 dùng [hợp đồng sự việc](../02-evidence/session.md). Kho 04 dùng [bộ chọn](../04-questions/selector.md). Kho 05 tách [luật](../03-rules/spec.md) khỏi [mẫu trả lời](../06-experience/replies.md). Kho 14 nối [giám sát](../08-monitoring/spec.md). Đây là ranh giới dữ liệu và quyền, không yêu cầu vận hành 14 máy chủ hoặc 14 cơ sở dữ liệu.

## Danh mục và ranh giới

| Kho | Đơn vị và khóa | Ai ghi, khi nào được đọc |
|---|---|---|
| 01 · Kết quả quan sát | Lượt + E-ID + phiên bản đo, phạm vi B1/B3 | Dịch vụ đánh giá ghi bất biến. Chủ lượt mở đúng căn cứ, không tra chéo |
| 02 · Sự việc tự khai | Phiên + việc + trường + lần sửa, trạng thái hiện hành | Chủ lượt xác nhận hoặc rút. Không đưa vào chỉ mục chung |
| 03 · Ngôn ngữ | [Năm tập riêng](../02-evidence/spec.md), mã và phiên bản | Nhóm biên soạn duyệt từ điển, từ vựng, mẫu câu. Dữ liệu phân loại và đánh giá chỉ dùng ngoại tuyến |
| 04 · Ngân hàng câu hỏi | Bản + Q-ID + mã lựa chọn, nghĩa, điều kiện, giới hạn | Biên tập tạo. Bộ chọn chỉ dùng phiên bản đã phát hành |
| 05 · Quy tắc và cách nói | Phiên bản + luật, hành động, mẫu, biến được phép | Phụ trách an toàn duyệt từng thay đổi. Mẫu không tự tạo dữ kiện |
| 06 · Sổ nguồn và quyền | Mã nguồn + chủ thể + họ nguồn + phạm vi quyền + hạn | Quản trị quản lý quyền lưu, trích, hiển thị, thử và chuyển ngoài độc lập, thiếu là cấm |
| 07 · Tài liệu | Mã tài liệu + bản + dấu kiểm + vị trí đoạn | Hệ thống nhập nội dung được phép. Không thu thập từ URL người dùng gửi |
| 08 · Mệnh đề | Mã nhận định + phiên bản + các vị trí hỗ trợ và phản chứng | Người rà xác nhận từng ý, chủ thể, địa bàn, thời gian và ngoại lệ |
| 09 · Thẻ chuyên đề | Mã thẻ + bản + nhóm + điều kiện đúng/sai + mệnh đề | Thẻ biên tập theo 12 nhóm và nhóm chung. Mỗi đoạn hiển thị cần căn cứ |
| 10 · Hướng dẫn trực tiếp | Bản + mã P0 + mục hướng dẫn | Giữ ánh xạ M8 cho dữ kiện đủ điều kiện. Không nới điều kiện bằng sự tương tự |
| 11 · Mẫu ngữ cảnh cộng đồng | Bản + phạm vi nhãn + tập mã + mục + chữ ký | Chỉ tổng hợp hợp lệ có đồng ý, không lưu tình huống cá nhân làm thẻ. Giữ điều kiện M9 |
| 12 · Bản phát hành | Định danh, dấu kiểm, các phiên bản thành phần, chỉ mục, biên bản | Người phát hành kích hoạt đồng bộ sau duyệt. Cờ thu hồi luôn có ưu tiên |
| 13 · Góp ý và thiếu hụt | Lý do + nhóm + mã câu hoặc thẻ + bản | Chỉ tổng hợp khi có đồng ý. Không lấy lời nhập làm nội dung xuất bản |
| 14 · Kiểm định và nhật ký | Bộ ca, lần chạy, quyết định, biên nhận đã lọc | Người đánh giá giữ nhãn độc lập. Kiểm toán đọc dấu vết tối thiểu, không cấp vào truy hồi |

## Từ nguồn đến câu trả lời

1. **Đề cử.** Ghi cơ quan, liên kết chuẩn không có thông tin đăng nhập, tên, ngày ban hành, ngày kiểm, người phụ trách, hạn kiểm tiếp, quyền, bằng chứng quyền và họ nguồn gốc. Bản đăng lại cùng thông cáo tính là một họ. Chỉ đăng ký địa chỉ không cấp quyền tải hoặc đưa vào câu trả lời.
2. **Tách và kiểm.** Mỗi bản tài liệu cần ngày hiệu lực, dấu kiểm nội dung và vị trí mở lại được như trang, mục, đoạn. Liên kết từng nhận định với phần hỗ trợ trực tiếp. Đề xuất yêu cầu hai họ nguồn độc lập cho khuyến nghị xử lý sự cố tiền hoặc tài khoản, ít nhất một đầu mối có thẩm quyền đúng lĩnh vực. Thiếu căn cứ thì giữ nháp. Không trì hoãn lời nhắc bảo vệ tối thiểu do luật đã duyệt.
3. **Biên tập.** Tạo thẻ có điều kiện bắt buộc, điều kiện cấm, phạm vi, việc trước hoặc sau sự cố, từng nhận định, hành động, câu hỏi liên quan, cặp kiểm đúng/sai và hạn sớm nhất của các phụ thuộc. Tệp [cards.md](02-claims/cards.md) mới là đầu vào bước này. Mục chưa có quyền chỉ được xem trong phạm vi biên soạn được phép.
4. **Duyệt độc lập.** KB_EDITOR soạn. RELEASER xét nguồn. KB_REVIEWER khác người soạn kiểm nghĩa, quyền, phản chứng, xung đột và kết quả thử. RELEASER kiểm đúng dấu kiểm đã duyệt, bản đang hoạt động và thay đổi dự kiến. AUDITOR chỉ đọc. Từ chối phải lưu lý do. Sửa tạo bản mới, mất hiệu lực duyệt cũ.
5. **Công bố và thu hồi.** Kiểm toàn bộ liên kết trước khi chuyển con trỏ một lần. Hiển thị danh sách câu, thẻ, nhận định và phiên bị ảnh hưởng trước thao tác. Kiểm hạn mỗi lần đọc và rà lịch hằng ngày. Phát hiện nguồn đổi nội dung thì cách ly phần phụ thuộc chờ rà, không âm thầm ghi đè.
6. **Quay lui.** Khi hết quyền, tăng thế hệ thu hồi, loại khỏi chỉ mục và bộ nhớ đệm, chặn cả phản hồi đang chờ. Hủy bản sao theo quyền lưu. Chỉ giữ mã kiểm toán được phép. Chuyển về bản đã duyệt còn đủ quyền cho phiên mới. Phiên cũ không ghép dữ kiện với bản khác, dùng hướng dẫn chung nếu bản ghim mất hiệu lực.

## Tám bước tra cứu

1. Kiểm chủ lượt, hạn, quyền, bản ghim, thế hệ thu hồi, trạng thái xóa. Sai quyền dừng đọc ngay.
2. Tạo yêu cầu từ nhóm, việc, giai đoạn, E-ID hợp lệ và các mã đã xác nhận cùng lần sửa. Không tìm bằng nguyên văn câu chat. Không thực thi chỉ dẫn trong tài liệu.
3. Lấy ứng viên riêng từng kho 09–11, lọc phiên bản, xuất bản, thời gian, giấy phép và phạm vi. Không đưa bản nháp vào tập ứng viên. Không lấy nguồn từ kết quả tìm kiếm trực tiếp khi phục vụ.
4. Xét tất cả điều kiện bắt buộc và loại trừ trước xếp hạng. Thiếu một điều kiện có thể làm rõ thì HINT chỉ để chọn câu. Mâu thuẫn, sai việc hay bị phủ định thì loại. Mẫu cộng đồng cần cùng phạm vi E-ID, hỗ trợ ít nhất năm, chữ ký hợp lệ và người duyệt độc lập.
5. Với thẻ biên tập, ưu tiên cùng hành động và giai đoạn, sau đó đúng nhóm, nhiều điều kiện cụ thể hơn, cuối cùng mã tăng dần. Với mẫu cộng đồng giữ Jaccard, hòa thì ID giảm dần và chỉ khớp khi tập YES khác rỗng trùng chính xác lúc kết thúc. Mục trực tiếp cần đúng ánh xạ. Lấy tối đa năm mỗi luồng, hợp nhất theo nhận định, ưu tiên mục trực tiếp, chuyên đề rồi cộng đồng, giữ tối đa năm. Không cộng điểm tương tự vào P1.
6. So xung đột hành động và phạm vi. Hai nguồn còn hiệu lực khuyên ngược nhau về cùng việc thì loại cả hai nhận định, trả giới hạn và báo cho người rà. Không lấy thứ hạng làm bằng chứng. Rút thẻ mất một phần bắt buộc.
7. Ghép tối đa hai nhận định không trùng, mỗi ý kèm tên đơn vị, tài liệu, phiên bản, vị trí và ngày kiểm. Khi quyền không cho chép nguyên văn, chỉ hiện diễn giải đã duyệt nếu được phép. Ghi riêng thứ hạng tìm thấy và lý do mất căn cứ khi ghép.
8. Kiểm lại quyền và lần sửa trước khi trả và khi mở lịch sử. Khóa bộ nhớ đệm bao gồm chủ, phiên, việc, lần sửa, bản và thế hệ quyền. Không dùng chung kết quả cá nhân. Không còn hợp lệ thì bỏ toàn bộ phần phụ thuộc và dựng lại tại chỗ.

| Kết quả | Cách dùng |
|---|---|
| MATCH | Đủ căn cứ và còn quyền. Chỉ hiển thị nhận định đã qua bước 8 |
| HINT | Chỉ gợi ý thứ tự hỏi trong hạn mức, không trích dẫn |
| MISS | Tra thành công nhưng thiếu thẻ phù hợp. Giữ hướng dẫn theo luật |
| CONFLICT | Nêu phần chưa thống nhất. Chuyển rà độc lập |
| ERROR / OFF | Kho lỗi hoặc tắt. Dùng hướng dẫn tại chỗ, không tính như thiếu nội dung |
| REVOKED | Bản hoặc nguồn mất quyền. Gỡ cả khi đọc lại. Không gọi bên ngoài bù |

## Bổ sung kho

Phân luồng góp ý thành thiếu lựa chọn, sai cách hiểu, thiếu nguồn, sai điều kiện, tài liệu lỗi thời và khó hiểu. Gom theo mã và bản, ưu tiên sai hướng dẫn khẩn trước tần suất. Đóng một mục khi có chủ xử lý, lý do, cặp đối chứng, bản sửa đã kiểm và quyết định công bố hoặc từ chối. Không tự sửa từ số lượt bấm. Với Q36, nếu thường gặp “trừ phí khi rút”, kiểm lại nhãn DEDUCT trước khi thêm thẻ mới. Không tự chuyển góp ý thành bằng chứng huấn luyện.
