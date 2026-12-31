# 05.4 · Duyệt độc lập, phát hành và thu hồi

[M8 và API đang có](../../../../../src/phisinglenai/knowledge/README.md) · [Dịch vụ](../../../../../src/phisinglenai/knowledge/service.py) · [Kiểm tra định kỳ](../../../../../src/phisinglenai/knowledge/collection.py) · [Rà nguồn](../01-sources/spec.md)

**Giao cho quản trị và backend.** Giữ nguyên vai trò M8. Bốn quyết định độc lập là chọn tài liệu để đọc, cấp quyền cho nguồn, duyệt gói biên tập và kích hoạt cho phiên mới. Chỉ bước đầu đã thực hiện trong sổ tham khảo của 005.

| Bước | Người và lệnh dưới API quản trị hiện tại | Kiểm bắt buộc và kết quả |
|---|---|---|
| Tiếp nhận | KB_EDITOR, `POST /sources` | URI HTTPS đúng quy định M8, giấy phép, hash bytes, thời hạn có múi giờ. Tạo PENDING. Không cấp quyền từ trường tự khai trong JSON |
| Xét nguồn | RELEASER, `PATCH /sources/{id}` | So expected_revision, ghi lý do. PENDING sang APPROVED hoặc REJECTED. APPROVED có thể sang REVOKED. Không khôi phục bằng đảo cờ |
| Gửi gói | KB_EDITOR, `POST /knowledge/drafts` | Diff theo bản, khóa lặp và hash. Các nguồn đủ hạn cho mọi mục. Bản sửa có ID mới, làm mất phê duyệt cũ |
| Đọc và duyệt | KB_REVIEWER, `GET /knowledge/releases` và `POST /knowledge/review` | Khác tác giả kể cả kiêm vai. Kiểm mệnh đề, biến thể từ chối, quyền nguồn, ngôn ngữ, liên kết và báo cáo thử nghiệm. Ghi hash, kết luận và lý do |
| Kích hoạt | RELEASER, `POST /knowledge/publish` | So lại hash và current_version trong giao dịch khóa chung. Ghi cặp KB, bộ câu và audit cùng lúc. Thất bại không thay con trỏ |
| Thu hồi | RELEASER, `PATCH /sources/{id}` hoặc `POST /knowledge/revoke` | Phân biệt SOURCE qua API nguồn với RELEASE, ITEM, CARD qua API tri thức. Tăng epoch. Không dùng rollback để cho phép đọc bản đã rút |
| Quay lui | RELEASER, `POST /rollback`, scope KNOWLEDGE | Chỉ dùng đích từng phát hành, hiện còn đủ điều kiện và đúng bản đang thay. Không còn đích tốt thì tắt đường phụ thuộc, giữ hướng dẫn cục bộ |
| Điều tra | AUDITOR, đường đọc được cấp quyền | Xem quyết định, lý do và dấu kiểm đã lọc. Không sửa bản và không xem lời nhập gốc |

## Phần mở rộng cần triển khai

Đóng gói `manifest` có schema version, danh mục câu và option, từ điển, bảng tương đương, luật, mệnh đề, đoạn nguồn, thẻ, mẫu, chỉ mục và phiên bản bộ chọn. Mỗi thành phần có định danh bất biến cùng hash. M8 hiện giới hạn 1–7 câu CTX_R01–07. Bản 49 câu cần hợp đồng phiên bản mới theo [chuyển đổi](../../contracts.md). Không gửi thẳng 49 câu hoặc các tệp duyệt nguồn vào API cũ.

Màn hình duyệt hiển thị trước và sau với các trường thay đổi, danh sách câu và lựa chọn bị mất tác dụng, số phiên còn ghim, hướng dẫn khẩn bị ảnh hưởng, số nhận định còn đủ hai họ nguồn và cặp đối chứng mới trượt. Tách quyền trích, lưu và gửi ngoài. Nút phát hành chỉ có hiệu lực sau kiểm lại ở máy chủ. Khi người khác vừa xuất bản, từ chối bản cũ, hiển thị khác biệt và yêu cầu rà lại.

**Trình tự cập nhật.** Dựng tài nguyên bất biến bên ngoài khóa. Kiểm tính đầy đủ và chạy đối chứng. Trong giao dịch đọc lại quyền, con trỏ và quyết định của đúng hash, rồi đổi con trỏ cùng biên nhận và sự kiện vô hiệu cache. Khi giao dịch hỏng, con trỏ cũ nguyên trạng. Sau commit, công việc dọn dẹp có thể chạy lại theo epoch. Quyền đọc luôn kiểm DB kể cả khi hàng đợi chưa chạy.

## Diễn tập theo hai bản

1. R1 và R2 là bản thử riêng. Ghim lượt A vào R1. Thay mẫu hoặc điều cấm rồi phát R2. Lượt B nhận R2. A không ghép câu R1 với thẻ R2.
2. Rút quyền của nguồn chỉ ở R1 khi A đang mở màn hình. M8 vô hiệu cả cặp R1. Xóa trích và HINT, chặn lệnh mới theo M7, giữ P1 cùng đường xóa. B vẫn hoạt động nếu độc lập. Nếu cùng nguồn thì cả hai phải dừng.
3. Tạm dừng worker dọn cache, phát lại một biên nhận cũ và mở lịch sử. Vẫn phải chặn theo epoch. Khởi động worker lại và kiểm số dẫn xuất chưa dọn về 0.
4. Thử quay về R1 khi nguồn còn bị rút. Từ chối. Bản đã sửa phải có định danh khác, đủ bằng chứng rồi mới được phê duyệt. Khôi phục DB từ sao lưu phải đối chiếu sổ thu hồi trước khi mở đọc.

Đầu ra bắt buộc gồm mã bản, epoch trước và sau, tổng phụ thuộc, số lần đọc bị chặn, thời gian từ quyết định đến lần chặn đầu tiên, mốc dọn dẫn xuất cuối, nguyên nhân và kết quả kiểm lịch sử. Không công bố tình huống riêng trong báo cáo.
