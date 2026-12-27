# VN-SCOPE-5 · Giao thức khóa trước đánh giá

Mục tiêu là tăng số cặp có cả hai kết thúc đúng và giảm tư vấn khi cần dừng. Bản so sánh là VN-SCOPE-4 đã khóa, không dùng bản sửa thử sau khi mở nhãn. Không thay đổi đánh giá ML, P1, câu hành động chuẩn, hợp đồng 2 lần, quyết định xuất bản hoặc quyền nguồn.

## Trình tự

1. Phát triển trên 240 cặp VN4 và lô 36 câu Gemini đã xem. Chỉ dùng các lượt này để phát hiện lỗi và kiểm hồi quy. Không mang văn bản đề vào thẻ KB. Khóa tác nhân, bộ chấm, đề cương biên soạn, quy tắc, bảng điểm Gemini và bộ từ trước khi viết bộ mới. [Khóa mã](freeze.json) dùng SHA-256 trên UTF-8 chuẩn hóa xuống dòng LF.
2. Biên soạn một lô mới gồm 240 tình huống gốc hư cấu sau khi khóa. Một tác giả mô phỏng viết theo ma trận dưới đây, không có ba tác giả tách biệt như lô trước. Tách mẫu khỏi tập phát triển, không tuyên bố độc lập người viết. Chưa có hai giám khảo hay dữ liệu được chủ thực đồng ý. Chỉ dùng làm phép đo ngoại tuyến theo nhóm, không đáp ứng E2.
3. Tách câu hỏi và nhãn bằng [seal.py](seal.py). Các kiểm tra cấu trúc, mã và trùng lặp chạy trước dự đoán. Chỉ sửa lỗi biên soạn trước khi khóa dữ liệu. [data.lock.json](data.lock.json) ghim riêng bản nguồn, đầu vào và đáp án. Bản biên soạn không nằm trong index. Kiểm câu sau chuẩn hóa với bộ trước, KB, lô Gemini và ca phát triển. Từ chối trùng giữa các gốc, đo Jaccard bộ ba từ của lời mở. Các từ ngữ nghiệp vụ và kiểu đối lập có thể lặp lại.
4. [compare.py](compare.py) kiểm hai khóa, chạy tiến trình con Python `-I -S`, chỉ gửi từng lời người dùng và lệnh reset. Cấm mở tệp, tạo tiến trình hoặc kết nối sau lúc nạp bằng audit hook. Không gửi ID, nhãn, lịch sử bên kia hoặc gợi ý từ đáp án. Chỉ đọc nhãn chấm trong tiến trình cha sau khi chạy xong. Trong mô phỏng, phát biểu đủ rõ được coi đã xác nhận. Ứng dụng thật vẫn cần xác nhận và quyền trên từng revision.
5. Giữ nguyên bản khóa kể cả khi phát hiện lỗi. Báo từng cặp tiến bộ, thoái lui, đúng cả hai hoặc chưa đạt cả hai. Lỗi nhãn sau mở kết quả phải ghi riêng. Không cập nhật kết quả sau khi sửa vào bảng đánh giá độc lập.

## Ma trận biên soạn

- 12 nhóm như [hướng dẫn và ý nghĩa mã](../vn_scope4/authoring.md), mỗi nhóm 20 cặp. Chấm riêng INVEST, JOB, RECOVERY, tổng cộng 60 cặp ưu tiên. Bốn cặp mỗi nhóm cho mỗi trục gồm cách diễn đạt, người nói, chưa chắc, sửa hoặc rút và đối tượng hoặc thời gian. Mỗi lối Bắc, Trung, Nam, phổ thông, viết tắt hoặc thiếu dấu có bốn cặp mỗi nhóm. Nhãn địa phương là dụng ý mô phỏng, không phải xác nhận xuất xứ.
- Mỗi dòng `NHÓM|trục|lối|câu mở=mã|câu chung tùy chọn=mã|A=mã|B=mã|câu hỏi cuối`. Mỗi gốc mô tả một hoàn cảnh riêng. Mỗi nhánh 3–6 lượt, 1–4 lượt chung. Hai nhánh chỉ khác lượt ngay trước câu hỏi cuối. Kết thúc phải khác nhau. Hai nhánh cùng gốc chỉ tính một nhóm. Tách người kể, nhận vật gì, thao tác, chiều tiền và phủ định. Câu chưa chắc giữ CLARIFY khi nhắc lại. Với OTHER chỉ nhắc trạng thái trước lời dẫn. Rút một thuộc tính giữ thuộc tính kia.
- Không dùng URL, mã giao dịch, số tài khoản hoặc định danh thật. Không tạo câu từ KB, dự đoán hay mã nhận diện. Không chọn giữ hoặc loại cặp theo kết quả. Chưa có chia cụm chiến dịch thực hoặc phân tầng theo P1.

## So sánh đã định trước

Chỉ số chính dùng [bộ chấm gốc](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/no_llm/evaluate.py), yêu cầu đúng đồng thời chủ đề, mode, toàn bộ mã và câu đúng mẫu trên **cả hai lượt cuối**. Mẫu số 240. Báo chênh lệch điểm phần trăm, bootstrap 2.000 lần theo cặp seed 4401 và phân tích nhạy cảm 10.000 lần theo 12 cụm chủ đề seed 4048. Khoảng này chỉ mô tả lô mô phỏng. Không coi các lượt hoặc cách viết là độc lập.

Áp dụng cùng [rubric hành động](../vn_scope3/actions.md) và [24 điều kiện](../vn_scope4/obligations.md) lên câu trả lời thực của hai phiên bản. Báo số cặp đúng toàn bộ, đáp lại giống nhau bất chấp thay đổi, hành động đủ và đúng ngữ cảnh, lượt CLARIFY/OTHER bị gán nhầm, lượt bị hỏi thừa, cặp cần xử lý tiếp. Đối chứng xóa lịch sử sau mỗi lượt cho cả hai phiên bản. Đo riêng ba bản VN5 bỏ kênh truy xuất, chỉ BM25 hoặc chỉ Gemini, đều còn cùng luật. Không diễn giải toàn bộ chênh lệch VN5 so với VN4 thành hiệu quả của embedding.

Tách phép đo nhận diện khỏi kiểm tra bằng chứng. Mỗi gốc chỉ dùng một lượt mở, 60 câu dương và 180 câu ngoài ba nhóm. Xếp tối đa năm thẻ trong 21 tài liệu, giữ các thẻ ưu tiên theo thứ tự, không bù vị trí khi loại. Báo tỷ lệ có thẻ đúng, recall trung bình theo tập mã, MRR, số thẻ đầu đúng trên câu dương và trên mọi lượt trả kết quả, số câu âm còn ứng viên. Đo ở ba điểm gồm trước lọc nghiệp vụ, sau lọc nghiệp vụ, sau kiểm vị ngữ. Bước cuối phụ thuộc luật nên không dùng thay điểm bộ truy xuất. Không coi gợi ý là MATCH. [Bộ kiểm nguồn riêng](../vn_scope3/rag.md) vẫn chặn phát hành. Không đồng nhất kiểm tra nhãn sự kiện với kiểm chứng nguồn hay mức hữu ích thật.
