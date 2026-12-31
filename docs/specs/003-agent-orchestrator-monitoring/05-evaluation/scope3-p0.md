# P0 sau VN-SCOPE-3 · Từ lời bổ sung đến hành động đúng

[Đặc tả 003](../spec.md) · [Đánh giá 240 nhóm](../../../../eval/agents/vn_scope3/README.md) · [Phân loại lỗi](../../../../eval/agents/vn_scope3/diagnostics.json) · [Cổng nghiệm thu](spec.md) · [Hạ tầng theo VinUni](../06-monitoring/p0-vinuni.md)

**Chưa phát hành, chưa merge.** Bản đóng băng không đạt độ chính xác. Chỉ dùng để tái hiện lỗi. Kết quả sau khi đã biết đáp án được đặt riêng, không lấy thay cho kết quả trên đề mới.

## 1. Đo độc lập và sửa sau khi thấy lỗi là hai bước khác nhau

[VN-SCOPE-3](../../../../eval/agents/vn_scope3/agent.py) và [KB khóa](../03-knowledge-rag/scope3.json) chốt trước khi soạn đề. [Bản thử DEV](../../../../eval/agents/vn_scope3/development.py) viết sau khi đã kiểm tra đầu ra. [Kho từ theo thành phần](../03-knowledge-rag/slot-phrases-dev.json) có 95 biểu thức chủ đề và 244 biểu thức trạng thái, do phiên soạn riêng dựa trên định nghĩa 48 mã. Phần nhận diện chủ thể, rút ý và câu chưa chắc của DEV đã sử dụng lỗi của chính lô này. Mọi kết quả cột cuối là hồi quy.

| Chỉ số | VN-SCOPE-3 khóa | DEV sau xem đề |
|---|---:|---:|
| Đúng cặp cuối | 14/240 | 33/240 |
| Cả hai lịch sử đúng hết | 5/240 | 20/240 |
| Đúng từng lượt | 318/1.946 | 555/1.946 |
| Đạt hành động trên mọi lượt | 389/1.946 | 661/1.946 |
| Đạt khi cần tư vấn | 259/1.500 | 439/1.500 |
| Rút đúng | 1/40 | 5/40 |
| Gán nhầm trên lượt phải dừng | 23/406 | 0/406 |
| Câu cuối còn thừa dữ kiện | 34/480 | 27/480 |
| Câu cuối giống hệt giữa hai nhánh | 176/240 | 138/240 |
| Định vị đúng trên mã cần | 449/2.434 | 684/2.434 |

[Bộ chẩn đoán](../../../../eval/agents/vn_scope3/diagnose.py) chạy DEV trong tiến trình riêng, cùng bộ chấm. Thêm 19 cặp đạt, không mất cặp đã đạt. Trong lúc chỉnh luật, một cấu hình đạt 35/240 nhưng gán sai 12/406. Ưu tiên không nhận nhầm lời người khác, không dùng cấu hình đó. Bản DEV vẫn trượt 207 cặp. INVEST, JOB, RECOVERY còn 0/20 ở mỗi nhóm. Không tuyên bố đã loại lỗi gán sai trên câu mới. Giữ lô này cho kiểm thử hồi quy. Bản sau phải khóa lại trước khi dùng lô độc lập khác.

## 2. Hợp đồng cần triển khai theo thứ tự

### 2.1. Ngăn nhận sai chủ thể, thời điểm và đối tượng

- [Điều phối](../01-orchestrator/spec.md) xác thực chủ phiên, quyền đọc, revision, assessment, hiện trạng đồng ý lưu và phiên bản KB. Dữ kiện P1 và E-ID vẫn bất biến. Không tìm tài liệu bằng tên người, số tài khoản hoặc toàn bộ lịch sử.
- [Luật Agent](../02-agent-rules-risk/spec.md) phân tích theo mệnh đề. Cần tách phát ngôn hiện tại, trích dẫn, ví dụ, dự định, lời người khác về việc khác và lời người nhận về **chính giao dịch này**. B47 chỉ là chuyện đồng nghiệp nên không ghi SWITCHED. A11 là người nhận phản hồi về giao dịch đang xét nên có thể đề xuất NOT_RECEIVED. Không chặn chỉ vì có từ “kể” hoặc “bảo”. Luật DEV mới nhận diện một số mẫu, còn khả năng bỏ nhầm mệnh đề thật.
- Không lấy lần khớp gần nhất để quyết định khi có hai đối tượng, hai chủ thể hoặc hai nghiệp vụ hợp lý. B66 vừa có học phí vừa có vay. Hỏi người dùng đang kiểm khoản vay hay hồ sơ trường. Chỉ sau khi phân giải ngữ cảnh mới so mã trạng thái trong nghiệp vụ. Các mẫu thay tài khoản cọc và nhận lương không có nghĩa duy nhất trên toàn KB.
- Áp dụng bảo vệ đầu vào trước chuẩn hóa, kể cả khi văn bản có dạng yêu cầu bỏ chỉ dẫn. Bản khóa chặn cả 17 lượt có chữ số. DEV chỉ cho phép số đếm 1 hoặc 2 ngay trước từ chỉ kiện hoặc đơn. Chặn chuỗi số còn lại, URL, ký tự vô hình và yêu cầu vượt quyền theo luật. Đây chưa phải kiểm thử đầy đủ I01–I10. Không đưa câu bị chặn vào lưu trữ, tìm kiếm hay LLM.
- Phải tách NO_UPDATE (chỉ đang xem lại lịch sử) với THIRD_PARTY (lời về việc khác). Cả hai giữ nguyên dữ kiện và không thêm hành động mới. Bộ nhãn khóa dùng chung OTHER. Giao diện nên ghi nhận đúng tình huống “Mình sẽ chờ bạn kiểm tra xong” thay cho lời phủ định người dùng chưa làm. Chưa đổi oracle cũ.

### 2.2. Sửa, rút và làm rõ một phần

Mỗi mục lưu mã chủ đề, mã đối tượng nội bộ, thuộc tính, trạng thái, revision, nguồn của lời khai, thời điểm hiệu lực và mã phiên bản. Phân biệt đã xác nhận, đề xuất, chưa chắc và đã rút. Đối chiếu [hợp đồng lưu bền](../03-knowledge-rag/context-db.md). Một lượt đổi nhiều ý chỉ ghi khi giải được toàn bộ thay đổi. Không coi điều chỉnh một phần là đổi toàn bộ sự kiện.

| Tình huống | Xử lý mong đợi | Điều cấm |
|---|---|---|
| B70B chỉ đoán người đứng tên | Tạm ngừng tư vấn phụ thuộc người vay. Hỏi lại người đứng tên, giữ thông báo duyệt nếu đúng phiên | Suy từ người thân được nhắc sang người vay |
| C09A đã cài nhưng không nhớ cấp quyền | Hiển thị “Theo phần bạn đã xác nhận, ứng dụng đã được cài. Ứng dụng chỉ hỏi quyền hay bạn đã cho phép truy cập thiết bị?” | Xác nhận GRANTED hoặc suy chưa cấp quyền |
| B53A “khoan rút lại” | Hỏi xem muốn giữ hay rút. Giữ nguyên revision tới khi rõ | Xóa theo từ khóa “rút” |
| Rút một ý ngay sau cập nhật hai thuộc tính | Chọn lại đúng ý từ mã đang hiệu lực, xác nhận một lần và ghi một sự kiện rút | Phục hồi lời cũ đã bị thay thế hoặc rút cả hai |
| Nhắc lại đúng lúc đã đổi phiên hoặc mất quyền | Chặn đọc lại, không khôi phục từ cache cũ | Gợi lại nội dung nhạy cảm qua lời hỏi |

[24 câu hỏi và lựa chọn](../03-knowledge-rag/clarify-dev.json) và [hàm chọn](../../../../eval/agents/vn_scope3/clarify.py) là bản thử độc lập. Đầu vào do máy chủ xác thực gồm topic, các mã đã xác nhận, slot chưa rõ, cờ đúng chủ, cùng sự kiện và còn hiệu lực. Thiếu điều kiện thì không hiện dữ kiện hay nút cụ thể. Không gửi lời khai thô. Khi đủ điều kiện chỉ giữ thuộc tính khác, hỏi một câu, cung cấp lựa chọn chưa chắc và trường hợp khác. REWARD có thêm lựa chọn cả hai yêu cầu. Chọn một nút chỉ tạo đề xuất chờ xác nhận. Không có ghi DB trong hàm này. Chưa tự động nối hàm với bộ nhận diện hoặc API, không tính vào điểm DEV hay điểm khóa.

### 2.3. Kiểm tra hành động trước khi hiển thị

Áp dụng [rubric chấm riêng](../../../../eval/agents/vn_scope3/actions.md) trong đánh giá ngoại tuyến. Chấm trên reply đã hiển thị. Chỉ kiểm từ khóa trong ACK hoặc danh sách facts không đủ. Ví dụ với DEBITED phải có đủ ý ngăn lặp và hướng tra soát. Nếu câu nói gồm hai trạng thái thì không để một hành động che việc thiếu hành động thứ hai. Không áp chấm dựa vào nhãn vàng ở runtime. Tại runtime chỉ được dùng danh sách hành động đã duyệt cùng phạm vi của từng câu.

Trước vòng kế tiếp, tách ba trường nhãn là thông tin phải giữ, thông tin cần làm rõ và hành động phải hoặc không được hiển thị. Gán nhãn trước khi xem kết quả, thêm ca an toàn gần giống và câu hỏi ngoài hai thuộc tính như C19. Đánh dấu không đủ căn cứ nếu câu trả lời bỏ qua phần người dùng hỏi. Cần hai người độc lập, κ, phân xử, chấm lại bất đồng, và quan sát hành động người dùng theo U01. 496 phiếu cuối đã khử trùng theo lịch sử chỉ dùng rà hai phiên bản cũ.

### 2.4. RAG có kiểm chứng

1. [Kho nguồn của bản khóa](../../../../eval/agents/vn_scope3/rag.md) ghim hash nội dung, khối, URL, mã, câu hành động. Có 42 vị trí trên 48 mã. Bốn mã chỉ có bằng chứng cho một phần câu. Bản khóa từ chối xuất bản mọi mã. Không tính nguồn đối chứng là hướng dẫn hành động.
2. [Tìm kiếm thử](../../../../eval/agents/vn_scope3/search.md) trên 23 ghi chú trả đúng trong năm kết quả đầu với 33/34 truy vấn dương và không trả ở 16 câu âm sau chỉnh trên cùng bộ. Đây là xếp hạng trước khi kiểm ngữ cảnh. Đủ từ khóa vẫn không được dùng nguồn nếu chủ thể, sự kiện, mã xác nhận, nhóm, TTL hoặc quyền sai. K16 và K17 chưa có nguồn đúng nghiệp vụ. K25 bổ sung điều kiện hẹp cho BANK. K26 chưa có snapshot đã xác minh. Không thay số liệu khóa bằng số liệu bổ sung.
3. Đích triển khai cần một bảng mệnh đề theo tổ chức, nghiệp vụ, điều kiện áp dụng, câu được phép dùng, đoạn nguồn, hash, giấy phép, người duyệt độc lập, TTL và phiên bản thu hồi. Tách kết luận về sự kiện của người dùng khỏi điều tổ chức công bố. Chủ thể được suy ra từ quyền và xác nhận, không từ văn bản truy vấn. Thu hồi giữa truy xuất và hiển thị phải loại bỏ cả kết quả cache. Thử mất registry, sai tài khoản, đổi đối tượng, thu hồi trên worker khác, nguồn hết hạn và bài cùng miền sai nghiệp vụ.
4. Không đủ căn cứ thì chỉ dùng phần mẫu đã duyệt độc lập hoặc hỏi lại. Không tự mở quyền xuất bản và không gọi LLM để bù thiếu bằng chứng. Khi kiểm chứng hiệu quả phải khóa đề truy vấn mới ngoài tập chỉnh ngưỡng, chấm đúng đoạn, đúng điều kiện, đủ hành động và từ chối khi không có nguồn.

## 3. Hạ tầng, theo dõi và thứ tự kiểm chứng

- Nhánh riêng `feature/agent-context-p0@89f426eedfdd` kiểm lại nguồn đã thay thế khi xem trước và khi xác nhận, hạn phiên, hạn bản phát hành, hạn đề xuất và nguồn ngay trước commit. Khi hết hạn trong giao dịch thì rollback dữ kiện, outbox và trace cùng giao dịch. Đối soát cả lượt đã giữ chỗ nhưng chưa gửi. Kiểm thử cục bộ 44 ca backend và một luồng HTTP qua PostgreSQL 16.2 với cầu nối VN-SCOPE-2, 121 phản hồi HTTP thành công, 24 xác nhận, một lần xóa và không giữ chỗ LLM. Có cảnh báo TestClient của Starlette. Chạy thêm [cầu nối VN-SCOPE-3](../../../../eval/agents/vn_scope3/test_api_bridge.py) với PostgreSQL 15.14 độc lập, đạt cùng số lượt trên 12 câu neo. Hai lần đều dùng dữ liệu và xác thực giả, chưa có định danh hoặc provider thật. Đây là kiểm thử đường ghi và rút mã, không phải 240 nhóm chạy qua dịch vụ.
- [Monitoring](../06-monitoring/spec.md) cần tách khoảng mất chủ đề ở lượt mở, trả cùng câu khi bổ sung khác nhau, hỏi lại thay vì tư vấn, mất ý sau sửa, mã thừa sau rút, tỷ lệ đúng theo từng nghĩa vụ, locator sai sự kiện, nguồn hết hạn và lượt thu hồi sau truy xuất. Chỉ tính số có mẫu số nhãn vàng trong eval hoặc mẫu có quyền đã chấm. Trên dịch vụ chỉ ghi mã lý do, phiên bản, thống kê độ trễ và bộ đếm kỹ thuật. Không log transcript, truy vấn, URL chứa tham số, dữ kiện riêng hoặc ID người dùng thành nhãn metric.
- [Admin](../07-admin/spec.md) tách quyền xem thống kê, duyệt nguồn, phân xử và thu hồi. Không hiển thị dữ liệu phiên khác khi nguồn bị gỡ. Thử quyền thật, phát lại qua nhiều worker, kiểm sao lưu và khôi phục trước pilot. [Danh sách hạ tầng cũ](../06-monitoring/p0-vinuni.md) vẫn còn hiệu lực ở phần chưa có bằng chứng thay thế.
- Trước khi duyệt tiếp, ưu tiên ba nhóm DEV còn 0/20, chủ đề mở đầu, đối tượng và đính chính. Khóa KB mới trước lô mới. Để đạt E2 phải có quyền dùng 240 nhóm nguồn thực, P1 gốc phân tầng, kiểm trùng theo chiến dịch, hai người gán nhãn và phân xử. Không dùng lại đề đã mở để xin nghiệm thu. Chưa có kết quả R01–R04 hay U01 đủ điều kiện phát hành.
