# Kết quả kết nối V1 trên máy cục bộ

[Đặc tả](spec.md) · [Bản ghim và cách chạy](README.md) · [Bằng chứng định lượng](evidence.json) · [Trình đối soát](receipts.py)

**Bản chạy cục bộ đã qua kiểm thử tích hợp.** Chưa merge, chưa triển khai công khai. Không đổi trọng số hay điều kiện mở tập kiểm thử ML. Trạng thái này cho phép dùng bản ghép để rà luồng V1. Chưa có quyết định phát hành.

Báo cáo này lưu kết quả trước khi bật hạ tầng cục bộ lâu dài. Đọc [báo cáo P0 mới](p0-report.md) để biết thay đổi, giới hạn còn lại và kết quả chạy lại.

## Kết quả có thể kiểm lại

| Hạng mục | Kết quả |
|---|---|
| Cây lắp thử | 576 tệp quản lý. SHA-256 của manifest trên máy thử là `1ae3b9bc593a8548e52b96aacb19914713f211e177a8254465c547c993100b50` |
| Kiểm cách ghép | 2/2 đạt, dừng khi trùng đầu vào, sinh lại tệp bị thiếu và giữ nguyên tệp đã sửa thủ công |
| Nhánh Agent độc lập | 652/652 kiểm thử trên PostgreSQL 16, thêm 126 ca kiểm tương thích được chạy riêng |
| PostgreSQL 16 | 834 test đạt trong 218,76 giây, 60/60 thao tác HTTP có phản hồi thành công và đủ 26 kịch bản |
| PostgreSQL 18 | 834 test đạt trong 217,63 giây, 60/60 thao tác HTTP có phản hồi thành công và đủ 26 kịch bản |
| React | OpenAPI, kiểm kiểu, 34/34 Node, build và kiểm tách demo đạt |
| Trình duyệt | 2 bài người dùng và Admin, 1 bài XAI replay đạt. 31 màn hình người dùng, 20 quản trị và 6 replay có kiểm axe. Chiều rộng 360, 390, 1.024 và 1.440 px tùy bài |
| Kiểm thử nối mới | 3 bài cho JOB, INVEST, RECOVERY và 1 bài đi từ B1/B3 tới VN8.2, xác nhận, lấy hướng dẫn từ KB quản lý. Bốn bài đã tính trong 834 |
| Phân quyền và kiểm toán | 20 tra cứu được phép, 20 bị từ chối, 40 sự kiện audit. Không phát sinh lượt gửi ngoài |
| Thu hồi | 20/20 lần chặn ngay lần đọc đầu tiên sau xác nhận thu hồi giữa hai worker, 0 lượt gửi. p95 đọc lại 23,45 ms trên PG16 và 22,11 ms trên PG18 |
| Cửa sổ trace | 2.000 lượt khác nhau qua 20 trang, có cờ chưa đầy đủ. Vẫn tìm thấy mục nằm ngoài cửa sổ khi tra ID chính xác. Làm mới thấy 2.002 lượt |
| Replay 016 | 12 cặp tổng hợp, 24 assessment, 24 trace. 170/170 lượt vào đủ biên nhận. 98/114 tín hiệu gắn được bằng chứng và 0 liên kết sai. 7 lần lấy mẫu tư vấn khớp, 17 lượt hướng dẫn chung. 0 lượt gửi |

PG16 và PG18 lặp cùng bộ kiểm. Không cộng thành 1.668 ca khác nhau. Một cảnh báo từ Starlette về thư viện dùng cho test client còn tồn tại. Cần kiểm tra tương thích trước khi đổi phụ thuộc.

## Đường chạy đã kiểm

- Người dùng đi qua OIDC tổng hợp và HTTPS loopback đến hai worker. Phần kiểm tra phiên có quay lại lịch sử, phiên bản cũ, thao tác đồng thời, hủy, sửa và xóa. [Phần giao diện mới](overlay/frontend/src/features/verification/ContextPanel.tsx) chỉ cho chọn từng mã. Bài trình duyệt bổ sung thao tác nhận việc đã cọc một phần, sửa thành chưa nộp, rút thông tin và hủy xem trước một thay đổi khác. Kiểm tra lại đồng hồ P1 sau từng hành động.
- [Đường Agent Python](overlay/src/phisinglenai/agents/context_bridge.py) nhận câu, tạo **đề xuất** rồi yêu cầu chủ xác nhận. Ba bài tích hợp kiểm database, quyền chủ phiên, trace đã lược dữ liệu, AgentOps, không gọi LLM và không tính lại P1. Bài B1/B3 khác chạy mô hình thật thuộc gói nghiên cứu, 4 lượt VERIFY B1 và 3 lượt VERIFY B3 nhận mẫu kèm dẫn nguồn từ bản KB JOB thử có đầy đủ bước biên tập, duyệt và phát hành nội bộ trong cụm tạm. Gói này chỉ là dữ liệu thử.
- Màn hình Admin kiểm dashboard, tra cứu, so sánh trace, trace thiếu dữ liệu, AgentOps, LLMOps, sự cố, quyền, xử lý phản hồi, xuất báo cáo, duyệt và thu hồi thẻ, tạo và dừng lịch thu thập. OIDC, tài khoản, phiếu và nguồn đều là dữ liệu thử. Không dùng admin thật.
- Phiên đánh giá riêng `feature/agent-vn-scope8@b8692be` ghi 38 lời gọi Gemini trên 480 hội thoại, không đi qua ngân sách sản phẩm. Không có provider trực tiếp trong luồng bổ sung P0. Không suy từ 38 lượt đo ra chất lượng của hệ thống thật.

## Thời gian phản hồi dưới tải ngắn

Hai worker cục bộ. Mỗi cấu hình B1/B3 chạy 60 yêu cầu. Tất cả 360 lượt HTTP 200 và khớp kết quả nền. Có 24 lượt nền. 10 tài khoản hỗ trợ đọc dashboard thêm 30 lần và cùng thấy 384 đánh giá.

| Tuyến | Đồng thời | p95 PG16 ms | p95 PG18 ms | So mục tiêu của dự án |
|---|---:|---:|---:|---|
| B1 | 1 | 53,98 | 54,10 | Dưới 150 |
| B1 | 10 | 281,97 | 282,55 | Vượt 150 |
| B1 | 30 | 803,44 | 872,69 | Vượt 150 |
| B3 | 1 | 49,38 | 46,88 | Dưới 500 |
| B3 | 10 | 140,63 | 137,47 | Dưới 500 |
| B3 | 30 | 479,59 | 428,58 | Dưới 500 ở hai lần đo cuối |
| Dashboard | 10 | 1.019,32 | 758,46 | 30/30 lượt thành công mỗi lần đo |

Mẫu B3 chỉ có HTML 31–43 byte. Bài PG18 trước khi thêm bài mô hình mới từng đạt p95 B3 583,65 ms khi đồng thời 30. Không diễn giải hai lượt sau là cải thiện do thay thuật toán. Máy còn có tiến trình kiểm thử khác. Chưa đủ điều kiện nghiệm thu công suất. Cần kiểm theo tải đại diện, sau làm nóng, 15 phút mỗi cấu hình trên hạ tầng mục tiêu.

## Các lỗi đã xử lý khi ghép

1. Lượt đầu trượt kỳ vọng số lần ghi ở biên thời gian AgentOps. Hệ thống lọc từ đầu khoảng đến trước cuối khoảng. Trên Windows một lượt từ chối có thể trùng nhịp đồng hồ với thời điểm lấy mốc. Bài thử [đợi đồng hồ qua mốc](cutoff.txt) và dùng biên cuối sau mốc đã quan sát 1 micro giây. Không thay điều kiện hay kết quả kỳ vọng của truy vấn nghiệp vụ. Các lượt cuối trên hai bản DB đều qua.
2. Màn hình Admin chờ đồng bộ khi chạy chung với cấu hình replay. Fixture tạo dữ liệu và vé theo môi trường test. Tách `browser` và `xai` để mỗi đường có môi trường nhất quán. Đã quan sát thêm một timeout khi tra trace thiếu dữ liệu ở lượt thử trung gian, chưa khẳng định nguyên nhân. Lượt chạy riêng và lượt đầy đủ sau đó đều đạt, không nới timeout hay bỏ kiểm tra.
3. Lần PG16 trung gian có 832 test đạt nhưng chưa cấu hình thư mục bằng chứng M11/M12 nên không thể xác nhận ma trận. Đã bật hai bộ thu trong [trình kiểm](verify.py), bật diễn tập thu hồi, bổ sung bài mô hình và chạy lại đầy đủ. Chỉ số bảng trên lấy từ các lượt cuối.

## Còn cần trước phát hành

- **Chất lượng Agent.** 106/480 hội thoại mới chưa đạt khi gọi Gemini chọn lọc. Xử lý 44 ca JOB, 38 INVEST, 24 RECOVERY ở đợt tiếp. Khi chưa phê duyệt, giao diện tiếp tục yêu cầu người dùng xác nhận từng mã. Chưa có nhập chat tự do từ web.
- **Nguồn.** Rà nhãn, điều kiện áp dụng và duyệt 12 mã trong bản KB triển khai. Phần kiểm tra nguồn của VN8.2 chỉ đạt 187/480 câu đúng cả hành động và căn cứ trực tiếp. Vẫn thiếu kiểm chứng trực tiếp cho 5 nghĩa vụ. Không tự chuyển nháp vào kho chung.
- **Nghiệm thu.** T039 còn phiên kiểm trình đọc màn hình và bằng chứng người dùng. U04 cần người vận hành độc lập. Kết quả axe không thay cho phiên này.
- **Mô hình.** Theo danh sách task của nhánh ghép, T029 gán đôi và phân xử, T031 kiểm mô hình và XAI trên tập độc lập, T037 thử shadow sau khi đạt điều kiện ML vẫn mở. Sử dụng gói `RESEARCH_ONLY` ở replay không cấp phép phục vụ thật.
- **Vận hành.** B1 còn vượt p95 khi tải tăng. Chưa chạy OIDC, HTTPS, tài khoản và cảnh báo thật, chưa chứng minh RPO/RTO và phục hồi cùng kho trên hạ tầng đích. Chưa có kết quả CI từ xa hay kiểm lại trên một SHA tích hợp của develop.
