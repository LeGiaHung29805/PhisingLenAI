# Thử tìm thẻ bằng câu hỏi tiếng Việt có kiểm tra nguồn

[Đoạn bổ sung](supplement.json) · [Thuật toán](search.py) · [Truy vấn](queries.json) · [Bảng kết quả](search-results.json) · [Kiểm nguồn trên bản khóa](rag.md) · [Kiểm thử điều kiện](../../../tests/unit/test_vn3_search.py)

**Chỉ dùng để phát triển.** Thử nghiệm này tách khỏi đánh giá 240 nhóm. Không thay đổi bản khóa hoặc nội dung phản hồi ở VN-SCOPE-2 và VN-SCOPE-3. Các nhãn truy vấn được thiết kế sau khi biết tài liệu. Chưa có quyền phát hành hoặc dùng riêng một thẻ để kết luận website an toàn.

## Đã kiểm tra gì

1. Gọi bộ xác minh nguồn [RAG](rag.py) với thư mục dữ liệu gốc. Đối chiếu 89 HTML cục bộ và các khối của 24 hướng dẫn cũ. Thêm bản chụp [Hỏi và đáp BIDV](https://bidv.com.vn/vn/hoi-va-dap) lấy công khai bằng HTTPS, không theo chuyển hướng. HTML trước nén có 298.390 byte, băm SHA-256 và trích 394 khối. Khối 278 nêu điều kiện về phản hồi của ngân hàng nhận, khối 280 nêu cách xử lý khi đã ghi nợ. Chỉ cho phép ứng viên K25 khi dịch vụ gắn đủ bốn điều kiện BIDV, chuyển nhanh, đã ghi nợ và chưa có kết quả. Không tự suy điều kiện từ một từ khóa trong câu nói. Không áp dụng cho mọi giao dịch hoặc cam kết thời hạn nhận lại tiền.
2. [Tài liệu hoàn tiền MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/payment-api/refund/) phân biệt hoàn một phần với hoàn toàn bộ. Máy thu gặp lỗi TLS khi xin snapshot, không tắt kiểm chứng TLS. Đánh dấu K26 HOLD, loại khỏi index. Tài liệu kỹ thuật API cũng không phải bằng chứng người dùng đã nhận lại tiền.
3. Chỉ xếp hạng ghi chú tiếng Việt do dự án soạn. Hai thẻ đối chứng K11 và K18 không được đưa vào. Mục thử có 22 thẻ bối cảnh cũ cùng K25 có điều kiện, tối đa 23. Thời điểm thử 20 giờ UTC ngày 26/12/2026. Cửa sổ kết thúc đầu ngày tiếp theo theo chính sách thử. Loại khỏi tập trước khi tính điểm nếu khác release, hết thời gian, không công khai, sai thẻ gốc, bị thu hồi hoặc đang ở chế độ mặc định. Nếu thiếu payload ở chế độ xác minh, cả lượt đo thất bại. Không tự cấp quyền sử dụng dựa trên tên miền hoặc độ tương đồng.
4. BM25 với k1=1,2 và b=0,75 trên token bỏ dấu, lọc từ phổ biến, tối đa năm ứng viên. Ngưỡng ban đầu yêu cầu ít nhất ba từ chung và 30% số từ phân biệt của truy vấn. Sau rà lỗi, thử ít nhất bốn từ, 45% và một cặp từ liên tiếp. Có truy vấn hai nguồn phù hợp, tính Recall@5 trung bình theo từng truy vấn dương. Precision@1 tính trên mọi truy vấn trả kết quả, kể cả âm. Không đưa tên nhóm hoặc mã đáp án vào truy vấn.

## Từ ứng viên đến kiểm tra phạm vi

| Bước | Đầu vào và kết quả |
|---|---|
| `rank` | Tìm tối đa năm ghi chú liên quan tới câu hỏi. Không cần cặp câu trả lời Q cho 22 thẻ cũ ở bước này. Riêng K25 cần đủ bốn mã mới vào tập xếp hạng. Một tên thẻ ở đây chỉ cho biết độ gần về từ vựng. |
| `lookup` | Dùng ngưỡng chặt và kiểm thêm phạm vi do dịch vụ xác nhận. Cần định danh chủ, phiên, sự việc, snapshot, revision dương, đúng nhóm và SELF_CURRENT_SAME_EVENT. Tập mã phải khớp chính xác `required` của thẻ cũ hoặc `requires` của K25. Thiếu, trùng, mâu thuẫn, thừa mã hay còn hơn một thẻ đều trả danh sách rỗng. |
| `recheck` | So sánh phạm vi cũ với phạm vi dịch vụ vừa đọc. Tính lại từ câu và mã hiện tại, thời điểm có múi giờ và danh sách thu hồi. Chỉ giữ ID nếu toàn bộ phạm vi và ID đều khớp, kể cả revision. |

Ví dụ khi đã gắn đủ bốn mã của K25, câu “BIDV chuyển nhanh chưa bị trừ tiền chưa có kết quả” vẫn trúng từ khóa. Bước hai phát hiện phủ định và loại thẻ. Câu “BIDV chuyển nhanh đã bị trừ tiền khi chưa có phản hồi kết quả” được giữ khi phạm vi phù hợp. Kiểm tra phủ định chạy trước khi loại từ phổ biến. Thử cả câu không dấu, sửa ý, chuyện của người khác, yêu cầu cam kết hoàn tiền, thay đổi trạng thái và thu hồi nguồn sau lần tìm đầu.

Hai thẻ cũ chỉ giữ ở bước xếp hạng để tái lập phép đo. K16 nói về cọc phòng nhưng dẫn cảnh báo mạo danh chứng khoán. K17 nói về rút tiền đầu tư nhưng dẫn cảnh báo duyệt hồ sơ tín dụng. Cả hai cần nguồn đúng nghiệp vụ trước khi xem xét tiếp.

**Giới hạn.** Cả ba bước chỉ trả ID thử nghiệm, chế độ mặc định từ chối cả ba. Các dấu hiệu phủ định, lời kể và sửa ý là bộ lọc bảo thủ, có thể loại cả câu đúng hoặc bỏ lọt diễn đạt mới. `Scope` và mã xác nhận do bộ thử cung cấp độc lập với câu gõ. Chưa có xác thực chủ phiên thật, khóa giao dịch hay cơ chế lan truyền thu hồi giữa tiến trình. Kết quả metadata chưa xác nhận lại payload. Kể cả khi đã so hash HTML, không hiển thị thẻ, hành động hay trích dẫn cho người dùng từ bản này.

## Đánh đổi ở lô phát triển

Bảng chỉ đo `rank`. Không suy từ đây ra tỷ lệ gán đúng sự việc, chất lượng hành động, tỷ lệ thẻ hợp lệ sau `lookup` hay độ chính xác trên người dùng thật.

| Chỉ số | Ban đầu | Sau chỉnh trên cùng lô |
|---|---:|---:|
| Recall@5 | 100% | 97,06% |
| Hit@5 | 34/34 | 33/34 |
| Precision@1 | 34/38 | 33/33 |
| MRR@5 | 1,0000 | 0,9706 |
| Có kết quả dù không có nguồn phù hợp | 4/16 | 0/16 |

Bốn nhiễu ban đầu gồm điều kiện ra trường, sửa địa chỉ hóa đơn nước, thời gian chuyển tiền quốc tế và xác thực lớp học. Đổi ngưỡng làm mất một câu hỏi ngắn về ứng tiền trước khi đi làm. Khi thiếu căn cứ cần hỏi rõ nguồn yêu cầu, không gán lời khuyên cho một đơn vị khác. Đây là chọn ngưỡng trên tập đã xem, chưa đủ để xác nhận cổng R01–R04.

## Tái lập

Dùng `uv run --locked --group ml python eval/agents/vn_scope3/search.py` tại gốc repo. Cần kho snapshot ngoài Git ở `data/raw/agent-vn/20261226` và `data/raw/agent-vn/vn3-supplement/BIDV.html.gz`. Không thay bằng phiên bản trang mới nếu muốn kiểm lại kết quả cũ. Kiểm thử unit có thể chạy ngoại tuyến chỉ với metadata và sẽ để raw_verified ở false. Không có chức năng trả lời tự động bằng văn bản lấy từ HTML.

Chạy `uv run --offline --locked --group ml pytest -q tests/unit/test_vn3_search.py tests/unit/test_vn3_rag.py tests/unit/test_vn3_protocol.py` để kiểm tra điều kiện, đối chiếu nguồn và chạy lại so sánh hai phiên bản.
