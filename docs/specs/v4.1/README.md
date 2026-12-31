# Bản thử mới và hướng dẫn dễ đọc

Mở [Workbench có Mira](ENG02_Workbench_Demo_2026-12-17.html). Bản thử chạy tại máy, dùng sáu tình huống mẫu và không gọi mô hình thật. Chọn **Phí giao hàng** để xem căn cứ, trả lời, sửa hoặc bỏ qua. Chọn **Xác thực tài khoản** để xem cảnh báo dừng sớm. Với URL tự nhập, Mira không đưa ra điểm minh họa.

Chạy `npm --prefix frontend run dev:demo` rồi mở đường dẫn trên ở cổng 5174. Khi đã cài Chromium của Playwright, chạy `node frontend/tests/mira-workbench.mjs` để kiểm tra bảy trạng thái ở hai chiều rộng. Khi sao chép bản demo, giữ hai trang người dùng và quản trị cùng thư mục với `phishlens-theme.css`, `mira.css` và `mira.webp`. Ứng dụng React chỉ dùng chung kiểu hiển thị và ảnh Mira. Căn cứ và phiên xác minh của React đến từ API.

- [Chức năng người dùng](CHUC_NANG_NGUOI_DUNG.md)
- [Chức năng quản trị viên](CHUC_NANG_QUAN_TRI.md)
- [Kết quả kiểm tra trên trình duyệt](KET_QUA_KIEM_TRA_BAN_MOI.md)

Bản giao diện hiện tại được duy trì trong `ENG02_Workbench_Demo_2026-12-17.html`. Sau khi sửa, chạy `node scripts/sync_admin_page.cjs` để đồng bộ trang quản trị. Script `create_workbench_demo.cjs` dành cho bản cũ và có thể ghi đè giao diện mới. Phần dưới đây mô tả bản gốc.

# ENG-02 v4.1 · Ưu tiên ML và XAI
Mở ENG02_Workbench_v4.1.html. Chọn mẫu có HTML để xem phạm vi và căn cứ. Link rút gọn minh họa B1. Dữ liệu tự nhập chỉ chạy quy tắc cục bộ.
Trong Quản trị → Quản lý mô hình, xem E01–E03 và ba điều kiện xác nhận ML. Sau khi xác nhận mô phỏng mới có thể thử E04a Character CNN, E04b XLM-R, E05 Late Fusion và kiểm XAI. Xác nhận đủ nguồn lực để mở E06 OCR, E07 Vision Model và E08 Document Understanding. Bỏ chọn bất kỳ điều kiện nào để khóa lại các thử nghiệm. P1 vẫn do nhánh ML minh họa. B4 trong API dành cho tương lai.
Đọc 06 về thực nghiệm, 07 về XAI và 11 về nghiệm thu. Chưa có kết quả huấn luyện thật. Thiết kế database bổ sung ở [bàn giao PostgreSQL](../002-hax-postgresql-handover/HANDOVER.md).

## Xác minh nhiều bước, tối đa một lần gọi LLM
Giải nén và mở ENG02_Workbench_v4.1.html bằng Edge hoặc Chrome. Chỉ nhập dữ liệu giả. Mọi trạng thái nằm trong tab và được đặt lại khi tải lại trang. Không cần server, khóa API hoặc cài đặt.

## Kiểm thử nhanh
1. Vào User → Tùy chọn, bật “Đóng góp mẫu đã lọc cho các lượt thử sau” để thử hàng chờ mẫu; mặc định đóng góp tắt. Chọn Link rút gọn → Xem cách xác minh → Trả lời câu hỏi. Chọn Có / Không / Không. Có thể sửa trước khi xác nhận. Các bước này không gọi LLM.
2. Xác nhận và xem lời khuyên. Trong Quản trị → AgentOps và LLMOps, xem lượt mô phỏng EXPLAIN và các mã đã xác nhận. Chọn tình huống timeout hoặc tắt diễn giải để thử lần sau.
3. Quản trị → Quản lý tri thức → Đề xuất mới. Chọn vai tri thức Người duyệt, bấm Duyệt và nhập lý do. Mẫu chưa được truy xuất. Đổi vai Người phát hành rồi chọn Xuất bản và nhập lý do rồi Về người dùng → Kiểm tra mới. Lặp lại bước 1 và 2. Khi khớp, màn hình Admin ghi MATCH và 0 lượt.
4. Với vai Người phát hành, Thu hồi, nhập lý do rồi thử lượt mới. Không dùng lại mẫu đã thu hồi. Lịch sử giữ P1, nhưng lời khuyên từ mẫu đã thu hồi chuyển sang hướng dẫn chung.
5. Quản lý tri thức → Thu thập định kỳ. Bật lịch 30 giây hoặc Quét thử hai lần để xem phát hiện trùng trên nguồn S03 giả lập. Xem bản nháp K03 có sẵn ở KB và câu hỏi.

## Phạm vi
Tài liệu 01–11 và OpenAPI mô tả thiết kế đích. Quy tắc một lượt tính trên từng assessment online. Nhiều người cùng URL có ngữ cảnh riêng. Không chuyển câu trả lời giữa các lượt. Chỉ dẫn được ghép từ thư viện mẫu. Trong kịch bản Link rút gọn, bản thử yêu cầu trả lời hết và có ít nhất một câu Có để xét EXPLAIN. Đây là điều kiện minh họa, không phải ngưỡng đã hiệu chuẩn.
Các tính năng ML, RAG, gọi LLM, nguồn crawl, vai trò và giám sát là mô phỏng ngoại tuyến. Chưa có crawler Internet, chạy đa worker hay cam kết chống trùng sau khi đóng tab. Thiết kế lưu trữ được chốt trong [bàn giao mới](../002-hax-postgresql-handover/HANDOVER.md), chưa tích hợp vào API. Không dùng prototype để kết luận an toàn cho website thật.

## Bổ sung HAX ngày 17/12/2026

User → Tùy chọn: tắt mời xác minh cho lượt mới, diễn giải, đóng góp mẫu; chọn giải thích ngắn. Góp ý có thể chọn E-ID/câu hỏi/lời khuyên. Admin → Phản hồi xem đối tượng đã chọn. Tất cả vẫn chỉ trong tab, tải lại đặt lại. Thu hồi mẫu chặn lời khuyên tương ứng khi đọc lại kết quả. Chưa có bằng chứng để tuyên bố đạt 18/18 HAX; xem ma trận và ca nghiệm thu trong bàn giao.

## Kết quả rà khớp P1/P2

[Bảng rà prototype](../002-hax-postgresql-handover/prototype-audit.md) liệt kê đủ từng chức năng user/admin, phần mô phỏng và backend còn thiếu. Ghi nhớ cách trình bày và đóng góp mẫu là hai tùy chọn độc lập. Lịch sử không nhận sửa sau kết thúc. Có thể sửa câu cuối ở màn xác nhận. Vai tri thức chỉ mô phỏng editor/reviewer/releaser.
