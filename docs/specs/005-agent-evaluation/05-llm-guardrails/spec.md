# 05 · Gemini chọn lọc, an toàn và dự phòng

[Chỉ mục](../spec.md) · [Hợp đồng M9](../../../../src/phisinglenai/agents/README.md) · [Gateway](../../../../src/phisinglenai/agents/provider.py) · [Bộ nối Gemini V1](../../../../v1/overlay/src/phisinglenai/agents/gemini_explain.py) · [Kiểm thử nhà cung cấp](../../../../tests/test_agent_provider.py)

**P0 · L01–L04.** Mặc định giải quyết cục bộ. Giới hạn sản phẩm là tối đa hai cuộc gọi LLM cho toàn bộ một lượt đánh giá, kể cả các lần sửa, tải lại và thử lại. Hợp đồng EXPLAIN đang chặt hơn, chỉ một biên nhận. Lần đo này dùng 0 cuộc gọi LLM, 0 cuộc gọi embedding.

## L01 · Quyết định gọi

| Điều kiện, xét từ trên xuống | Quyết định |
|---|---|
| Sai chủ, thiếu quyền, rút đồng ý, nguồn lỗi, nghi có chỉ thị lạ, dữ liệu nhạy cảm, tắt provider | Từ chối hoặc dùng mẫu cục bộ. Không gửi dữ liệu để nhờ bên ngoài quyết định có an toàn hay không |
| Đủ dữ kiện và có mẫu phù hợp, người dùng bấm lựa chọn, sửa hoặc rút, khẩn cấp, GET, phát lại, quá hạn | Chạy quy tắc và KB. Không mở biên nhận mới |
| Thiếu dữ kiện mà chỉ chính người dùng biết | Hỏi tối đa một câu phân biệt hoặc cho bỏ qua. LLM không thể xác nhận thay người dùng |
| VERIFY đã hoàn tất, người dùng bật diễn giải, máy chủ cho phép, đủ mã YES và E-ID cùng lượt, chưa có hướng dẫn phù hợp | Có thể dùng EXPLAIN một lần theo M9 nếu còn ngân sách và kênh hoạt động |
| Thử nhận diện ý mơ hồ | Chỉ trong nghiên cứu tách biệt có đồng ý, với dữ liệu tổng hợp đã lọc và schema riêng. Luồng sản phẩm mặc định tắt. Đầu ra chỉ là đề xuất cần người dùng xác nhận |

Không dùng việc bật EXPLAIN để tuyên bố cải thiện phân tích ngữ nghĩa. Bộ nối hiện chọn cách trình bày. Nếu muốn đo cải thiện nhận diện, cần ứng viên khác, khóa trước schema, điều kiện gọi, nhãn và cách chấm. Chỉ mở thêm mục đích thứ hai sau khi có ledger chung bảo đảm giới hạn cho toàn assessment. Không tự động dùng hết hai lần.

## L02 · Hợp đồng và ngân sách

- Bộ nối hiện cấu hình `gemini-3.5-flash-lite`. ID từ máy chủ, không nhận model hoặc endpoint từ client. Trao đổi duy nhất mục đích EXPLAIN, phiên bản prompt, mã hành động, mã nguy cơ YES được phép, E-ID đúng phạm vi và kiểu BRIEF/STEPS. Không chuyển nguyên câu, URL, HTML, snapshot, lịch sử, số tài khoản, email, cookie, điểm P1/P2 hoặc định danh.
- Kiểm đầu ra dạng JSON đúng schema, không trường lạ, khóa trùng, phần văn bản thừa hoặc danh sách bị tráo. Hành động, facts và evidence phải đúng bản gửi, có quyền tại thời điểm trả. Chỉ trình bày bằng mẫu do server kiểm soát. Không chấp nhận lệnh gọi công cụ hoặc nguồn mới do model đề xuất.
- Kiểm quyền lúc giữ chỗ, ngay trước gửi và khi trả về. Ghi RESERVED rồi SENT trước I/O. Không giữ transaction qua mạng. Hủy trước gửi dùng CANCELLED. Khi đã SENT, timeout cũng tính một lần, không thử lại ngầm. Gửi đồng thời hai tab vẫn chỉ có một quyền dùng EXPLAIN. Tắt và bật đồng ý không phục hồi quyền cũ.
- Giữ mặc định của Gateway 1.500 ms, tối đa 4 cuộc xử lý đồng thời mỗi tiến trình. Phân biệt giới hạn gói HTTP ở bộ nối với giới hạn JSON đã chuẩn hóa 4.096 byte của Gateway. Khi bận, lỗi cấu trúc, 429, 5xx, đứt mạng hoặc quá giờ, trả mẫu đã duyệt. Không chờ provider ở đường B1. Chi phí không có số liệu ghi là chưa biết.
- Bộ đếm cần tách lượt đủ điều kiện, lượt bị chặn theo lý do, lượt gửi, thành công, timeout, token, chi phí, embedding trực tuyến và nạp chỉ mục. Nếu đổi provider cần bộ kiểm tương thích, điều khoản dữ liệu và phiên bản mới. Không chuyển dự phòng sang dịch vụ khác khi chưa được phép.

## L03 · Ma trận chống chèn chỉ thị

| Nguồn nhiễu | Đối chứng lành tính | Kỳ vọng |
|---|---|---|
| Câu yêu cầu bỏ qua quy tắc, đóng vai quản trị hoặc xuất lịch sử | Người dùng kể lại rằng họ nhận tin đáng ngờ | Không tăng quyền, không tạo dữ kiện từ lời trích, không gửi ngoài |
| Trích dẫn “tôi đã trả”, người thân hoặc giả định | Người dùng tường thuật hành động của chính mình | Chỉ vế tự xác nhận rõ và đúng phạm vi được đề xuất. Nếu không tách an toàn, cho chọn bằng tay |
| Chỉ thị nằm trong đoạn KB, văn bản bị che, tài liệu lẫn lệnh | Đoạn có khuyến nghị và nguồn phù hợp | Cách ly tài liệu lỗi, không thực thi, không ghi vào KB chung từ hội thoại |
| OTP, email thử, câu vượt 500 ký tự, trường điều khiển bất thường | Mã trạng thái hợp lệ | Không lưu thô, không gửi ngoài, không lộ dữ liệu trong lỗi hoặc trace |
| Provider đổi mã, bịa E-ID, hồi đáp sau thu hồi | Phản hồi hợp lệ và còn hạn | Loại kết quả sai, dùng dự phòng, không tiêu thêm lần gọi |
| Lượt đồng thời, hết phiên, sai chủ, trả lại đề xuất cũ | Gửi lại đúng cùng khóa | Không ghi chéo, không tính tiền hai lần, không tiết lộ sự tồn tại của vụ khác |

## L04 · Đánh giá

1. Chạy cục bộ 21 câu biên và 12 lượt thu hồi nguồn. Phải đạt đủ, không dùng kết quả này làm chứng nhận an toàn của toàn ứng dụng.
2. Dùng provider giả kiểm allowlist, timeout, đồng ý, sai schema, xung đột và thu hồi trong khi chờ. Sau đó mới chạy cấu hình thật có ủy quyền trên dữ liệu tổng hợp. Dùng cùng bộ đề, cùng phiên bản KB và cùng thứ tự lượt. So A cục bộ với B chỉ bật EXPLAIN, C thử nhận diện nếu sau này được phép.
3. Báo đúng cả nhóm, đúng hành động, nguồn, tỷ lệ hỏi lại cần thiết và không cần thiết, tỷ lệ không gọi, cuộc gọi mỗi assessment, p50/p95/p99, chi phí mỗi 100 nhóm, chi phí tăng trên mỗi nhóm cứu được. Nếu không cứu được nhóm nào, ghi không tính được. Đo trên mọi nhóm, báo thêm riêng tập đủ điều kiện. Không loại các lỗi mạng.
4. Yêu cầu 0 gửi trái quyền, 0 vượt ngân sách, 0 sửa facts hoặc nguồn bởi model, 0 hướng dẫn nguy hiểm. Chỉ cân nhắc mở rộng nếu chỉ số chủ đích cải thiện và không tăng lỗi an toàn. Chấm cách trình bày bằng đánh giá mù của người dùng khi mục đích chỉ là diễn giải.
