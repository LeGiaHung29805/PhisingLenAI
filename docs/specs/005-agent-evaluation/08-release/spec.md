# 08 · Nghiệm thu, phát hành có kiểm soát và quay lui

[Chỉ mục](../spec.md) · [Các việc còn mở của 002](../../002-hax-postgresql-handover/tasks.md) · [Liên thông 004](../../004-frontend-backend-integration/spec.md) · [Báo cáo M11](../../../../reports/m11-monitoring.md) · [Bằng chứng bàn giao](../../../../reports/handover-acceptance.md)

**P0 · R01–R05.** Đánh giá Agent là một phần của quyết định đưa V1 vào sử dụng. Không lấy phần trăm task đã đánh dấu thay chất lượng hội thoại, khả năng vận hành hoặc bằng chứng người dùng.

## R01 · Các điều kiện riêng biệt

| Cửa kiểm | Bằng chứng cần có | Khi chưa đạt |
|---|---|---|
| Đánh giá cục bộ | Đề và đáp án khóa, mã ứng viên, ma trận ngữ cảnh, hành động và nguồn, danh sách hồi quy, môi trường chạy | Cho phép nghiên cứu và sửa theo nhóm lỗi, chưa bật ứng viên cho người dùng |
| Đánh giá độc lập | Hai người gán nhãn, phân xử, nhật ký chống trùng, 240 nhóm mới, dự đoán lưu trước khi mở nhãn, chênh lệch ghép cặp | Không công bố mức cải thiện ngoài đề cũ |
| KB và bảo mật | Duyệt độc lập, hiệu lực nguồn, giấy phép, thử thu hồi, che log và giới hạn gửi bên ngoài | Tắt công bố nội dung chưa duyệt, dùng mẫu dự phòng đã xác minh |
| Liên thông | OIDC và vai trò thực ở staging, DB có quyền giới hạn, HTTPS, backup và restore, thử trình duyệt, hợp đồng API, cảnh báo, tải B1/B3 | Giữ bản ổn định, không nới ngưỡng để chuyển trạng thái |
| Bàn giao | CI trên đúng SHA, kiểm người dùng, người trực, chủ sở hữu sự cố, runbook và chữ ký duyệt | Giữ trạng thái chờ nghiệm thu. Không tự đóng task |

## R02 · Kịch bản từ đầu đến cuối

1. USER tạo assessment trên HTTPS, nhận đúng P1 và bằng chứng, mở phiên, xác nhận dữ kiện, sửa, rút, tải lại, quay lại lịch sử. Đối chiếu chỉ mã còn hiệu lực ảnh hưởng đến câu, nguồn và hành động. Thử mất phản hồi sau ghi, đổi tab, hết hạn và xóa phiên. Kiểm 409 khi revision cũ, 404 khi khác chủ, 410 với phiên đã xóa theo đúng hợp đồng.
2. Đăng nhập tài khoản khác trên cùng máy, kiểm cache, truy vấn trực tiếp và trang lịch sử không lộ phiên trước. Thử từ chối diễn giải và thu hồi trong khi chờ. Không cấp biên nhận mới khi phát lại. Đếm traffic tại gateway và xác minh không gửi ngoài trên đường mặc định.
3. KB_EDITOR tạo bản nháp. Thử tự duyệt bị chặn. Người có quyền độc lập duyệt và phát hành ở staging. Mở hai phiên khác phiên bản, thu hồi nguồn giữa lúc chờ, kiểm cache và đường quay lui. Không phục hồi nguồn đã bị thu hồi khi quay về bản cũ.
4. Kiểm chuỗi trace và quyền Admin, mô phỏng mất DB, worker dừng, thiếu heartbeat, độ trễ tăng, mất kết nối khi ghi và restore. Chỉ xác nhận đủ khi đối soát được biên nhận, hành động, nguồn và tình trạng cảnh báo thật. Người trực độc lập làm U04, phân biệt đọc đúng với đọc kịp thời.
5. Người dùng thực hiện bằng bàn phím, thiết bị nhỏ và trình đọc màn hình thật. Ghi hệ điều hành, trình duyệt, phần mềm hỗ trợ, nhiệm vụ, thời gian, số lần trợ giúp và lỗi nghiêm trọng. Không đưa danh tính vào báo cáo công khai.

## R03 · Bốn việc còn mở trong đặc tả 002

| Mã | Đầu ra cần bổ sung | Giới hạn của đợt này |
|---|---|---|
| T029 | Sổ tay nhãn, hai người gán 100 mẫu, bất đồng, phân xử và quy tắc loại UNKNOWN | Tập nhãn nghiên cứu ML riêng, không dùng hội thoại giả lập thế chỗ |
| T031 | Đánh giá artifact thật với CI 95% theo nhóm, recall ≥80%, FPR <2%, PR-AUC, ECE, Brier, lát cắt, mức phủ, p95 và kiểm XAI | Không chạy lại huấn luyện, không mở tập cuối. Đánh giá Agent không chứng minh chất lượng mô hình URL |
| T037 | Sau khi đủ điều kiện ML, đánh giá cặp E04a/b và E05 ở chế độ shadow, kèm bằng chứng XAI | Không thay P1 trực tuyến bằng điểm thử |
| T039 | Biên bản dùng trình đọc màn hình thật và kết quả người dùng | Kiểm tự động và cây ARIA chỉ là một phần |

## R04 · Hồ sơ mỗi lần đề nghị nghiệm thu

Ghi nhánh, SHA, ID bản ghép nếu có, cấu hình, phiên bản dữ liệu, băm bộ chấm, nguồn, danh sách tính năng bật, ngày giờ có múi giờ và người chạy. Đính kèm lệnh, mã thoát, số đạt, trượt, bỏ qua, lần chạy lại và nguyên nhân. Phải có bảng thay đổi hành vi, mã ca mất, giới hạn, người xử lý và phép đo sau sửa. Tách kết quả trên lớp Python, ứng dụng đã ghép, staging và bài có người thật. Không cộng số phép đo khác bản dựng thành một chứng nhận.

## R05 · Tắt tính năng và khôi phục

Khi sai chủ, sai quyền, lộ dữ liệu, nguồn bị thu hồi còn xuất hiện, gọi trái phép hoặc khuyến nghị nguy hiểm, dừng đường bị ảnh hưởng ngay. Vô hiệu provider, quay về mẫu an toàn đã duyệt hoặc hạ bộ chọn về bản ghim trước nếu còn hợp lệ. Tăng thế hệ cache, hủy đề xuất cũ, giữ nguyên bằng chứng và nhật ký. Xác minh quyền sau khôi phục, chạy lại ca gây sự cố, cặp âm, toàn bộ hồi quy và kiểm tải liên quan. Không phục hồi dữ kiện người dùng đã xóa.

Bản đề xuất đi từ nhánh công việc sang `develop` sau khi được duyệt. Chạy lại kiểm thử trên bản đã tích hợp. Phát hành `develop` sang `main` cần duyệt riêng. Đợt này chỉ bàn giao specs và kiểm thử, chưa merge và chưa triển khai VN-SCOPE-8.3.
