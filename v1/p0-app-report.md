# V1 · B1, Gemini, căn cứ tư vấn và kiểm thử tích hợp

[Đặc tả V1](spec.md) · [Chạy trên Windows](runtime/README.md) · [Kết quả hệ thống](p0-app-evidence.json) · [Kết quả tại máy](p0-live-evidence.json) · [Biên bản trước](p0-report.md)

Ngày 29/12/2026 theo đồng hồ máy thử. **Đã nối và kiểm trên cụm HTTPS cục bộ. Chưa đủ điều kiện phát hành**. Công việc nằm trên `feature/integration-v1`, xuất phát từ `452130d9c63e` của nhánh này, đích dự kiến `develop@3427da227d87`. Không merge, push hoặc mở PR. Không chỉnh bộ 8.2, không tạo 8.3, không huấn luyện hoặc mở test cuối ML.

Bản lắp 584 tệp có SHA-256 manifest `54745d284712e5a6fc83e1aba62a477d4775654004869577fe5833fa452046d1`. Cụm chính của phép thử có hai API, React, OIDC, TLS và PostgreSQL 15 trên máy Windows. Kiểm PG16 và PG18 dùng cụm tạm độc lập. Đầu vào là hội thoại và URL tổng hợp. Hai gói B1, B3 vẫn ở `RESEARCH_ONLY`. Đường ra ngoài gồm truy cập nguồn công khai trong bước chuẩn bị bản lưu và các lần thử Gemini có chủ đích từ server.

## 1. B1

[Thay đổi có kiểm tra khi lắp](optimize.py) · [Ghi snapshot và dự đoán](assessment_write.txt) · [Phép đo truy vấn](runtime/measure.py)

Trước khi sửa, một lượt có thể thực hiện năm câu lệnh ghi riêng cho snapshot, assessment, bằng chứng, nhãn và liên kết. Bản mới gom chúng thành một câu lệnh, giữ giao dịch, khóa, kiểm đồng ý, niêm phong tập bằng chứng và kiểm lại release trước commit. Dùng lại cấu trúc SQL theo hai tên gói cố định, ưu tiên kết nối vừa hoạt động. Từng lần đọc vẫn đi qua DB. Phương án thử hàng đợi lệnh psycopg không được giữ vì không cho kết quả ổn định.

Trên cùng kết nối của tài khoản dịch vụ, đảo thứ tự đối chứng sau 12 lượt làm nóng, 100 cặp, ba lần chọn gói B1 mỗi lần đo. Kiểm khớp các trường gói ở cả ba vị trí. Trung vị giảm **3,187 → 2,894 ms**, p95 **6,759 → 5,531 ms**. Đây chỉ là chi phí chọn gói.

### Thời gian client chờ hết phản hồi

Mỗi ô là p95 tính bằng ms của 60 yêu cầu riêng sau khởi động. Cột 1, 10 và 30 là số yêu cầu đồng thời. Trên PG18 chạy riêng, tái dựng nhánh cũ từ commit `452130d9c63e` rồi đo cùng đầu vào, hai API và cùng thư viện native. Các bộ kiểm thử tổng hợp chạy vào thời điểm khác.

| Kịch bản | B1 ×1 | B1 ×10 | B1 ×30 | B3 ×1 | B3 ×10 | B3 ×30 |
|---|---:|---:|---:|---:|---:|---:|
| PG18 đối chứng chạy lại | 48,05 | 276,17 | 406,47 | 60,29 | 140,85 | 411,16 |
| PG18 bản mới chạy riêng | 44,59 | 182,98 | 356,86 | 46,69 | 158,04 | 418,64 |
| Bộ tích hợp PG16 chạy lại | 35,82 | 164,24 | 323,70 | 44,77 | 134,67 | 412,66 |
| Bộ tích hợp PG18 | 55,63 | 269,96 | 300,21 | 49,34 | 162,87 | 477,86 |
| HTTPS PG15 lượt 1 | 49,28 | 325,31 | 488,84 | 84,35 | 253,25 | 693,11 |
| HTTPS PG15 lượt 2 | 37,65 | 139,27 | 383,09 | 52,20 | 128,25 | 392,45 |
| HTTPS PG15 lượt 3 | 46,17 | 198,63 | 505,04 | 86,76 | 147,35 | 489,15 |

Trong cặp PG18, p95 B1 giảm 7,2%, 33,7% và 12,2%. B3 tăng 17,19 ms ở mức 10 và 7,48 ms ở mức 30. Dashboard SUPPORT tăng 719,40 → 765,72 ms ở mức 10. Một cặp ngắn chưa đủ để suy ra mức tăng tốc bền vững. [Lượt trước](p0-report.md) có lần B1 PG18 đạt 292,51 ms ở mức 30 và HTTPS đạt 326,02 ms, tốt hơn số đo mới. Giữ cảnh báo B1 mở. Trong ba lượt HTTPS chỉ mức một yêu cầu luôn đạt ngưỡng B1 150 ms. B3 cũng có lượt vượt 500 ms.

Tại lượt HTTPS thứ ba, 192 trace B1 tính cả 12 lượt làm nóng có thời gian trung bình phía server 160,14 ms. Từ lúc nhận đến mốc kiểm quyền trung bình 40,77 ms, từ quyết định tuyến đến mốc ghi assessment 31,80 ms, từ mốc ngay trước kết thúc tới kết thúc 22,53 ms. Các mốc chọn gói, suy luận và kiểm chứng cứ ghi thời lượng trung bình 12,63, 6,20 và 8,63 ms. Các khoảng bao gồm công việc và thời gian chờ khác nhau. Không thể gán toàn bộ một khoảng cho một câu SQL. Cần thêm thời gian chờ pool, truy vấn và commit riêng trên staging, với tải đại diện tối thiểu 15 phút mỗi mức.

## 2. Gemini 3.5 Flash-Lite

[Đầu nối](overlay/src/phisinglenai/agents/gemini_explain.py) · [Điều kiện điều phối](spec.md#giới-hạn-gọi-gemini) · [Thử giao diện](runtime/probe.mjs) · [Kiểm thử âm](overlay/tests/unit/test_v1_gemini.py)

Sử dụng mã [gemini-3.5-flash-lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) qua REST, phản hồi [JSON theo schema](https://ai.google.dev/gemini-api/docs/structured-output). Giữ hợp đồng EXPLAIN của M9. Gemini chỉ chọn trình bày ngắn hoặc theo bước, server giữ câu tư vấn và mã bằng chứng. Đầu nối này không làm nhiệm vụ sửa ngữ cảnh của phép thử chọn lọc VN8.2 hoặc tạo embedding.

- Hai lượt thử đầu đi qua đăng nhập trình duyệt và API. Lượt thứ ba dùng cả React để bật đồng ý tài khoản, chọn diễn giải cho lượt cụ thể, phân tích B1, mở VERIFY, xác nhận từng câu và đọc lời khuyên. Ba assessment khác nhau, mỗi assessment gửi một lần. Thời gian phía gateway là **765, 1.109 và 954 ms**, mỗi phản hồi ghi 77 token, tổng 231. Cả ba có bản ghi nhận hợp lệ, đúng hạn. Chưa đo chi phí hóa đơn. Ba phản hồi chưa đủ để kết luận p95 Gemini.
- Trên React, KB không tìm thấy mẫu, kết quả chuyển sang EXPLAIN với bốn mã chứng cứ hợp lệ. Điểm P1 giữ nguyên khi đọc lại. Gửi lại đáp án cuối không tăng số gửi. Cả ba ca thiếu quyền hoặc đã rút quyền đều nhận GENERAL. Tùy chọn đã được khôi phục về tắt.
- Kiểm thử mặc định trên cụm và bài tải không tạo thêm lượt gửi. Sổ gửi tổng tích lũy và số 15 phút trên Dashboard đo hai khoảng khác nhau. 23 kiểm thử riêng dùng mô phỏng mạng, gồm lỗi định dạng, lệnh chèn vào trường mã, 429, 503, chuyển hướng, hủy và kiểm số lần gửi.
- API hiện bật hỗ trợ Gemini. Chỉ truyền khóa cho tiến trình API khi khởi động. Cần thay khóa từng gửi qua hội thoại và khởi động lại với khóa mới trước khi tiếp tục sử dụng lâu dài.

## 3. Kho nguồn và kiểm theo từng bước

[Hồ sơ duyệt ở Admin](overlay/frontend/src/features/admin/ReferenceCheck.tsx) · [Đọc và kiểm lại](overlay/src/phisinglenai/agents/reference_review.py) · [Manifest mới](overlay/src/phisinglenai/agents/v1_review.json) · [Ca sai lệch](runtime/rag_check.py)

Đã kiểm 16 tệp VN5, 6 tệp VN8.1 và 7 tệp mới. Trong **29 bản lưu**, 27 tệp được liên kết với ít nhất một bước hiện hành. Có 12 mã, 24 bước, 19 bước có căn cứ trực tiếp ở trạng thái nháp, 1 có điều kiện, 4 tổng hợp. Mỗi bước có vị trí và digest. Không nâng mức chỉ dựa vào số lượng tài liệu.

| Bước cần kiểm | Bằng chứng và giới hạn |
|---|---|
| INVEST · FEE_DEDUCT.terms | [Investor.gov](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/updated) đề cập kiểm phí trên chứng từ. [Biểu phí MBS](https://www.mbs.com.vn/bieu-phi-giao-dich/) phân biệt dịch vụ và thời kỳ. Chưa biết tổ chức, dịch vụ và ngày áp dụng của người hỏi. Giữ có điều kiện. |
| INVEST · FEE_DEDUCT.limit | [VCBF](https://www.vcbf.com/quy-mo/hoi-dap/) có trường hợp khấu trừ từ khoản nhận. [Investor.gov về phí trả trước](https://www.investor.gov/introduction-investing/investing-basics/glossary/advance-fee-fraud) mô tả một yêu cầu khác. Không tự gán yêu cầu chuyển riêng khi người dùng chỉ nêu khấu trừ. |
| JOB · SAME.limit | [Bộ Công an](https://mps.gov.vn/bai-viet/canh-giac-voi-chieu-tro-tuyen-dung-viec-nhe-luong-cao-de-thue-muon-tai-khoan-ngan-hang-1792292719) khuyến cáo kiểm tra bên tuyển. Việc tài khoản nhận tiền chưa đổi do người dùng khai không chứng minh được danh tính bên tuyển. |
| RECOVERY · FEE_UNPAID.separate | [Cổng Chính phủ về lần lừa thứ hai](https://xaydungchinhsach.chinhphu.vn/canh-giac-voi-dich-vu-lay-lai-tien-dang-bi-treo-tren-mang-de-khong-bi-lua-dao-lan-2-119231223140919045.htm) và [VKSND Bắc Ninh](https://vksbacninh.gov.vn/chuyendephapluat/59/15898) giúp phân biệt các giai đoạn. Tách tổn thất gốc với phí hỗ trợ chưa trả là quy tắc diễn giải. |
| RECOVERY · FEE_SENT.records | [Công an Đắk Lắk](https://congan.daklak.gov.vn/hoat-dong-cua-dia-phuong/canh-giac-cuoc-goi-gia-danh-cong-an-yeu-cau-chuyen-tien-de-xac-minh-vu-an-15052.html) nêu việc giữ chứng từ. [VKSND Bắc Ninh](https://vksbacninh.gov.vn/chuyendephapluat/59/15898) xem xét từng lần chuyển. Tách hai bộ chứng từ vẫn là tổng hợp của ứng dụng. |

Admin chỉ hiện hồ sơ qua quyền KB, có audit. Thử ba nhóm trên màn hình nhỏ, kiểm liên kết đối chiếu, 4 lượt không có quyền bị chặn. Đã thử 11 trường hợp lỗi gồm sai hướng dẫn, mã mục, chủ đề, hash nguồn, slot, rút mục, lặp mục, thiếu tệp và 3 trường hợp sửa nội dung. Cả 11 bị chặn. Khi phục hồi đã kiểm lại cả kho. Snapshot thô không nằm trong Git.

**Phạm vi triển khai**. Kho tham chiếu mới đang ở REVIEW_ONLY. Cụm thử có một nguồn KB tổng hợp đang duyệt dùng, 12 hướng dẫn và ba câu hỏi. Câu tư vấn vẫn cần ITEM đúng release hoặc E-ID của đánh giá. Chưa có phê duyệt tái sử dụng cho 29 bản lưu, chưa chuyển chúng thành tài liệu PUBLISHED.

### Hồi quy 240 nhóm của VN-SCOPE-8.2

[Trình chấm](runtime/rag_replay.py) dùng input, nhãn, tiêu chí hành động, mốc đoạn văn đã ghim trong Git. Mỗi nhóm có hai nhánh, mỗi nhánh chấm câu cuối. Tổng 480 phản hồi. Không thêm đề, không đổi parser, không gọi LLM. Đề tổng hợp cũ, đã biết kết quả và chưa có giám khảo độc lập mới. Không dùng các số này làm ước lượng ngoài thực tế.

| Nhóm | Đúng ngữ cảnh và hành động | Hỏi lại | Đúng và đủ trực tiếp | Đoạn khớp khi tự dự đoán mã |
|---|---:|---:|---:|---:|
| JOB | 104/160 | 45 | 68/160 | 414/600 |
| INVEST | 116/160 | 30 | 80/160 | 428/600 |
| RECOVERY | 131/160 | 26 | 30/160 | 610/720 |
| Tổng | **351/480** | **101** | **178/480** | **1.452/1.920** |

Cách chấm lấy năm tham chiếu đầu **theo từng bước của mã**, so đúng nguồn, khối, biên câu và hash đoạn với đáp án cũ. 1.440 nghĩa vụ có 1.920 vị trí kỳ vọng. Khi cấp mã chuẩn, thu đủ 1.920/1.920. Khi lọc theo mã local trả lời, còn 1.452/1.920, tương đương 75,63%. Vẫn có thể đúng một phần khi sai một mã khác. Đây là độ bao phủ khi tra theo mã, không đo khả năng xếp hạng truy vấn văn bản mở, không tự xác nhận chất lượng bảy nguồn mới. Chỉ số trực tiếp yêu cầu đúng cả hành động và ngữ cảnh, mọi bước có đủ vị trí trực tiếp.

Còn 129/480 phản hồi chưa đạt ở nhánh cục bộ, trong đó 101 hỏi lại và 28 ca khác. JOB có nhiều lỗi ngữ cảnh nhất. RECOVERY có nhiều phản hồi đúng nhưng thiếu căn cứ trực tiếp. [Biên bản cũ](report.md) có số 374/480 và 187/480 ở nhánh gọi mô hình chọn lọc để hiểu ngữ cảnh. Hai tác vụ đó khác phép thử Gemini trình bày của V1.

## 4. Tích hợp và vận hành

| Phép kiểm | Kết quả |
|---|---|
| PostgreSQL 16 | Lần đầu 867 đạt, một lỗi `WinError 10054` khi đọc phản hồi Dashboard SUPPORT trong bài tải. Sáu mức B1/B3 đã trả HTTP 200. Chạy lại toàn bộ riêng đạt 868/868 trong 183,17 giây. Chưa xác định nguyên nhân ngắt kết nối, chưa khẳng định hết lỗi chập chờn. |
| PostgreSQL 18 | 868/868 trong 206,34 giây. Hai phiên bản đều có 60/60 thao tác OpenAPI thành công và 26 kịch bản. Lộ trình duyệt nguồn nội bộ kiểm riêng qua HTTPS. |
| Frontend và trình duyệt | 2 kiểm thử lắp, typecheck, 34 kiểm thử API frontend, bản dựng và kiểm tra tách demo đạt. Hai bài trình duyệt và một bài XAI đạt, axe đạt 31 màn hình người dùng, 20 admin và 6 XAI. Cả ba bộ Python có cảnh báo tương thích TestClient/httpx. |
| Quyền và trace | 7 tài khoản OIDC, 22 phản hồi từ chối chủ đích. Trace mẫu có 11 giai đoạn, đã ghi audit và thu hồi phiếu. Không thấy dấu thử dữ liệu nháp ở bốn bảng. Triage tự động mỗi PG đúng 20/20, từ chối 20/20, có 40 audit. |
| Ngữ cảnh và nguồn | Đúng 12/12 hướng dẫn, giữ P1. Sáu ca sửa, rút hoặc tách sự việc. Chín đề xuất từ tiếng Việt trên thiết bị. Lỗi tải worker vẫn chọn mã thủ công. Mỗi phiên bản PG chặn ngay 20/20 lần đọc sau thu hồi và không phát sinh lượt gửi. |
| XAI | So khớp 12 mẫu B1 và 12 mẫu B3. Liên kết được 44/54 tín hiệu B1 và 54/60 B3. Còn 10 nhóm đặc trưng băm B1 và 6 trường hợp B3 thiếu mẫu số. Một mẫu B1 ở trạng thái DEGRADED. |
| Phục hồi | 23 phép đối chiếu khớp. Kiểm bổ sung 1.476 snapshot ứng dụng, 2 bundle, 1 nguồn KB, 29 bản lưu nghiên cứu, 3 bản ghi giữ chỗ và 3 kết quả. Có 45.034 trace event, 222 audit, 201 sự kiện ngữ cảnh và 117 bản hướng dẫn. Sao lưu 2,637 giây, phục hồi và kiểm 8,838 giây. Bản sao bị sửa đã bị chặn. Diễn tập P0 trùng tạo một incident trong DB tạm. |

**Hàng đợi**. Cảnh báo OUTBOX_AGE có ngưỡng 300 giây, chu kỳ bảo trì cũ là 900 giây. Đã thêm [worker ngắn](runtime/outbox.py) có nhịp 30 giây. Lần đầu ghi nhận 24 sự kiện đã áp dụng và 55 phiên bản cũ, 0 lỗi, 0 chờ. Kiểm lại sau các lần thử vẫn không còn bản ghi chờ. Không tự chuyển trạng thái P95_B1 và OUTBOX_AGE. Cả hai đang OPEN.

## 5. Điều kiện còn thiếu

1. B1 cần đạt p95 ở tải 10 và 30 một cách lặp lại, kiểm lại B3 và ngắt kết nối Dashboard, theo dõi đủ cửa sổ khỏe và xác nhận xử lý incident theo vai trò.
2. Cần người duyệt nội dung và quyền sử dụng nguồn, phạm vi dịch vụ, hạn áp dụng. Cần bộ đánh giá độc lập cho truy xuất văn bản mở và đánh giá riêng bảy tài liệu bổ sung. Phần cải tiến parser giữ lại cho mốc sau.
3. Chưa có kết quả staging của tổ chức, IdP và chứng thư chính thức, lưu trữ và bản sao ngoài máy, phục hồi sau xóa, cảnh báo tới tổ vận hành, hạn mức và chi phí Gemini ở tải thật. Chưa có bằng chứng đầy đủ cho ma trận lỗi F01–F25 trên hạ tầng đích.
4. Các mốc T029, T031, T037 về rà nhãn, kiểm độc lập và đủ điều kiện ML, T039 về trình đọc màn hình và U04 về người trực độc lập vẫn cần đối chứng như [biên bản trước](p0-report.md#6-việc-còn-thiếu-trước-khi-phát-hành). CI trên bản tích hợp chưa chạy.
5. Muốn tắt gửi ra ngoài, dừng cụm thử rồi chạy `start`. Để đối chiếu mã cũ, dựng lại commit `452130d9c63e` ở vùng thử riêng. Không thay trạng thái nguồn, không xóa database gốc hoặc đổi mô hình để ép qua cổng.
