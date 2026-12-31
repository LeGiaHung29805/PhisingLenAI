# VN7.1 · Kiểm thử tải ngoại tuyến sau đánh giá

Giữ `051f8965b348` và đề `f5207dad5ba7`. Chạy riêng theo [E3](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/spec.md) để tìm sai lệch giữa các phiên khi dùng chung chỉ mục trong tiến trình. Không tăng cỡ mẫu đánh giá ngôn ngữ. Mỗi mức tải có cùng tập gốc và lịch phân bổ theo chỉ số chủ. Vòng hai ghép thêm bộ 12 ca bổ sung. Không kiểm hệ thống sản xuất, mô hình thật hay cắt giảm do quota.

1. Mỗi mức 100, 1.000, 10.000 và 100.000 chủ tổng hợp có hai vòng độc lập. Vòng đầu mỗi chủ có một assessment lấy từ 480 hội thoại của 7.1. Vòng sau mỗi chủ có hai assessment với hai đối tượng Agent tách biệt. Một dùng hội thoại đối chứng ở nhánh còn lại của cùng cặp, một dùng một trong 12 [ca bổ sung](load-probes.vi.json) cho sửa, rút, lời người khác và chưa chắc ở ba chủ đề. SHA-256 của tệp chuẩn hóa LF là `519f179224f98252a2e63a5df99274fd0dcef236cffa5d1c51c0fb1980d2e889`. 48 câu bổ sung không trùng toàn câu sau chuẩn hóa với lô 4 đến 7.1. Đây là câu mới do một người biết hệ thống soạn sau đánh giá.
2. Chủ là chỉ số nội bộ của bộ chạy, không phải tài khoản thật. Mỗi tiến trình xử lý xen kẽ tối đa 16 chủ. Mỗi vòng khởi động tiến trình mới, so sánh thời điểm khởi động và lô đầu với các lô sau. Chỉ dùng bảng điểm cục bộ và luật. Mỗi lượt phải chạy Agent.step thật. Không lưu kết quả vào cache để thay cho suy luận. Không gọi mạng hoặc đọc nhãn trong tiến trình con khi nhận câu.
3. Kiểm hàm băm trên từng hội thoại, gồm mọi câu trả lời và trace truy xuất. So với toàn bộ dự đoán đã khóa ở 7.1 hoặc lượt chạy cô lập ở ca bổ sung. Báo mọi thay đổi đầu ra, không chỉ điểm trung bình. Đo p50, p95 và p99 của thời gian xử lý một lượt, tách thời gian khởi động. Không dùng tổng số chủ như số người đồng thời hoặc quy đổi thành SLA.
4. Chấm 12 ca bổ sung riêng theo chủ đề, hành vi và trường. Giữ cả lỗi. Đếm theo mẫu gốc một lần. Những chỉ tiêu phải có người thật chọn hành động, đánh giá diễn giải, tích hợp DB, hạn ngày, dashboard hoặc nhà cung cấp vẫn chưa đo. Không đổi kết quả VN7.1 và không tự động duyệt phát hành.


## Kết quả đã đối chiếu

[Bảng số đo](session-load.json) · [Bộ chạy](load_sessions.py) · [Kiểm toán mẫu số và kiểm thử âm](../../../tests/unit/test_vn71_load.py) · [API và DB đo riêng](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/vn71-checks.md)

**333.300 phiên, 1.513.746 lượt, 0 phiên lệch câu trả lời hoặc trace** so với chạy riêng. Đọc lại và kiểm tra hash của đủ 48 lô, tính lại các phân vị từ số đếm thời gian từng lượt, khớp báo cáo đã lưu. Tổng thời gian 48 lô là 3.459,653 giây, gồm khởi động tiến trình con. Tách thời gian này khỏi p50, p95, p99 của `Agent.step`. Với ba tiến trình và tối đa 16 chủ mỗi tiến trình, số phiên mở xen kẽ tối đa là 48 và 96 ở hai vòng. Có tối đa ba lượt thực thi cùng lúc.

| Chủ | Phiên | Lượt Agent | p50 ms | p95 ms | p99 ms | Lượt/giây gồm khởi động |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 100 | 481 | 9,517 | 20,723 | 81,971 | 131,21 |
| 100 | 200 | 881 | 13,837 | 33,293 | 108,920 | 103,53 |
| 1.000 | 1.000 | 4.816 | 9,382 | 20,444 | 53,764 | 221,26 |
| 1.000 | 2.000 | 8.816 | 8,542 | 16,805 | 28,115 | 298,53 |
| 10.000 | 10.000 | 48.126 | 8,823 | 20,358 | 38,444 | 281,34 |
| 10.000 | 20.000 | 88.126 | 10,627 | 31,679 | 65,793 | 195,15 |
| 100.000 | 100.000 | 481.250 | 5,086 | 28,070 | 62,145 | 272,04 |
| 100.000 | 200.000 | 881.250 | 3,381 | 5,711 | 6,961 | 877,31 |

Windows, Python 3.12.10, mức ưu tiên nền. Máy cũng xử lý công việc khác trong một phần thí nghiệm. Thành phần hội thoại, tranh chấp CPU và thời gian khởi động biến thiên, chẳng hạn p95 khởi tạo worker ở hai vòng 100.000 chủ lần lượt là 6.391,411 và 427,643 ms. Không kết luận tăng số người làm giảm độ trễ. Đây là kiểm tính nhất quán theo phiên khi dùng chung chỉ mục trong bộ nhớ. Không có reverse proxy, DB, model sinh, cache phân tán, thử tải mạng hay đo chính sách xóa dữ liệu. Số lệch bằng 0 thể hiện tính lặp lại, không thể hiện mọi câu đều đúng.

### Lỗi cần giữ lại

11/12 hội thoại thêm có đủ mọi lượt đúng chủ đề, chế độ và mã, tương ứng 47/48 lượt. Ở ca INVEST số 4, sau khi báo chưa chắc khoản phí của mình hay người khác, người dùng nói “Em xác nhận lại với anh, họ trừ phí ngay trong số rút.” Nhãn yêu cầu `CREDITED` và `FEE_DEDUCT`. Agent tiếp tục `CLARIFY` và không đưa ra mã. Cần kiểm rõ lời xác nhận áp dụng cho lệnh rút nào trước khi dỡ trạng thái chờ. Giữ lỗi thành ca hồi quy.

### Chấm riêng hành động trên 12 hội thoại

[Kiểm từng phản hồi](check_load_actions.py) · [Kết quả trên từng nhóm và lượt sai](load-actions.json) · [Nghĩa vụ từng bước](../vn_scope4/obligations.md). Chấm bổ sung sau khi chạy tải. Mỗi tình huống chỉ tính một lần. Đối chiếu câu và trace 7.1 với bản tham chiếu dùng khi chạy tải. Tiến trình dự đoán chỉ nhận lời người dùng theo thứ tự và dấu mở phiên. Kiểm riêng trạng thái, nguyên văn, hành động và bước bắt buộc. Dùng căn cứ nguồn nháp ở bước sau khi chấm.

| Chỉ số | VN5.1 | VN7 | VN7.1 |
|---|---:|---:|---:|
| Hội thoại đúng mọi lượt /12 | 6 | 9 | 11 |
| Đúng trên mọi loại lượt /48 | 39 | 45 | 47 |
| Đúng hành động và ngữ cảnh /42 | 33 | 39 | 41 |
| Đúng ở lượt khác hoặc cần làm rõ /6 | 6 | 6 | 6 |
| Trong số lượt tư vấn đạt, đủ căn cứ trực tiếp dạng nháp | 10/33 | 10/39 | 10/41 |
| Có bước chỉ được hỗ trợ về bối cảnh | 21/33 | 24/39 | 26/41 |
| Có bước thiếu đoạn | 2/33 | 5/39 | 5/41 |

VN7.1 đạt 13/14 INVEST, 14/14 JOB và 14/14 RECOVERY trong phần tư vấn. Lượt 4 của ca số 4 thiếu cả giới hạn suy luận từ khoản tiền đã nhận lẫn cách kiểm điều kiện khấu trừ và giới hạn về chuyển thêm phí. Cả năm lượt đúng nhưng có bước thiếu đoạn đều thuộc INVEST. Không có lượt đủ quyền công bố. Đây là đối chứng tự động sau chấm, chưa có người duyệt độc lập. Không lấy số lượt lặp trong bài thử tải làm mẫu đánh giá lời tư vấn.

### Cách chạy lại

Từ gốc repo, dùng thư mục checkpoint cũ để đối soát trên cùng máy và phiên bản Python, hoặc chọn thư mục trống để đo lại. `--small` chỉ thử 100 chủ ở hai vòng. Khi đo lại, thời gian sẽ khác. Bỏ `--write` để không ghi đè báo cáo.

```powershell
$p = 'eval/agents/vn_scope7_1'
& .venv/Scripts/python.exe -I -S -X utf8 "$p/load_sessions.py" --directory artifacts/runs/vn71-240/load --workers 3
if ($LASTEXITCODE) { throw 'load_sessions' }
& .venv/Scripts/python.exe -I -X utf8 "$p/check_load_actions.py" --raw
if ($LASTEXITCODE) { throw 'check_load_actions' }
```

Bộ chạy kiểm chữ ký phiên, hash kết quả, số bước và số phiên. Khi thay đầu vào, chương trình hoặc Python, dùng thư mục mới. Chỉ lưu trên Git tổng hợp không có câu hội thoại. Các tệp checkpoint chứa histogram cục bộ, không cần chuyển cùng báo cáo.
