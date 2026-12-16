# ENG-02 v4.1 · Ưu tiên ML và XAI
Mở ENG02_Workbench_v4.1.html. Chọn mẫu có HTML để xem phạm vi và căn cứ. Link rút gọn minh họa B1. Dữ liệu tự nhập chỉ chạy quy tắc cục bộ.
Trong Quản trị → Quản lý mô hình, xem E01–E03 và ba điều kiện xác nhận ML. Sau khi xác nhận mô phỏng mới có thể thử E04a Character CNN, E04b XLM-R, E05 Late Fusion và kiểm XAI. Xác nhận đủ nguồn lực để mở E06 OCR, E07 Vision Model và E08 Document Understanding. Bỏ chọn bất kỳ điều kiện nào để khóa lại các thử nghiệm. P1 vẫn do nhánh ML minh họa. B4 trong API dành cho tương lai.
Đọc 06 về thực nghiệm, 07 về XAI và 11 về nghiệm thu. Chưa có kết quả huấn luyện thật. Không có thiết kế database trong gói.

## Xác minh nhiều bước, tối đa một lần gọi LLM
Giải nén và mở ENG02_Workbench_v4.1.html bằng Edge hoặc Chrome. Chỉ nhập dữ liệu giả. Mọi trạng thái nằm trong tab và được đặt lại khi tải lại trang. Không cần server, khóa API hoặc cài đặt.

## Kiểm thử nhanh
1. Chọn Link rút gọn → Xem cách xác minh → Trả lời câu hỏi. Chọn Có / Không / Không. Có thể sửa trước khi xác nhận. Các bước này không gọi LLM.
2. Xác nhận và xem lời khuyên. Trong Quản trị → AgentOps và LLMOps, xem lượt mô phỏng EXPLAIN và các mã đã xác nhận. Chọn tình huống timeout hoặc tắt diễn giải để thử lần sau.
3. Quản trị → Quản lý tri thức → Đề xuất mới. Chọn Duyệt. Mẫu chưa được truy xuất. Chọn Xuất bản rồi Về người dùng → Kiểm tra mới. Lặp lại bước 1 và 2. Khi khớp, màn hình Admin ghi MATCH và 0 lượt.
4. Thu hồi rồi thử lượt mới. Không dùng lại mẫu đã thu hồi. Lịch sử giữ nguyên kết quả cũ.
5. Quản lý tri thức → Thu thập định kỳ. Bật lịch 30 giây hoặc Quét thử hai lần để xem phát hiện trùng trên nguồn S03 giả lập. Xem bản nháp K03 có sẵn ở KB và câu hỏi.

## Phạm vi
Tài liệu 01–11 và OpenAPI mô tả thiết kế đích. Quy tắc một lượt tính trên từng assessment online. Nhiều người cùng URL có ngữ cảnh riêng. Không chuyển câu trả lời giữa các lượt. Chỉ dẫn được ghép từ thư viện mẫu. Trong kịch bản Link rút gọn, bản thử yêu cầu trả lời hết và có ít nhất một câu Có để xét EXPLAIN. Đây là điều kiện minh họa, không phải ngưỡng đã hiệu chuẩn.
Các tính năng ML, RAG, gọi LLM, nguồn crawl, vai trò và giám sát là mô phỏng ngoại tuyến. Chưa có crawler Internet, chạy đa worker hay cam kết chống trùng sau khi đóng tab. Thiết kế lưu trữ để riêng. Không dùng prototype để kết luận an toàn cho website thật.
