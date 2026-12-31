# 05 · Duyệt lời tư vấn khi sửa và rút dữ kiện

**Hai phiếu trắng, 1.434 mẫu mỗi phiếu. Chưa có điểm của người thật.** Mục tiêu là đánh giá câu Agent trả sau khi người dùng thay hoặc rút một ý và khi họ yêu cầu nhắc lại. Không dùng kết quả tự động để điền sẵn lựa chọn của người chấm.

[Bộ tạo phiếu](../../../../eval/agents/vn_scope7_1/blind.py) · [Trình tạo trang](../../../../eval/agents/vn_scope7_1/review_page.py) · [Mẫu giao diện](../../../../eval/agents/vn_scope7_1/review_page.html) · [Kiểm định dạng](../../../../tests/unit/test_vn71_review_page.py) · [Điều kiện đánh giá](spec.md)

## Phần của người điều phối

1. Giữ tài liệu có kết quả và tên phiên bản ngoài tầm xem của người chấm cho đến khi họ nộp phiếu. Chỉ cấp tệp HTML đã tạo của đúng một người. Không dùng tệp mẫu trong repo để chấm vì chưa có hội thoại.
2. Có 480 hội thoại, mỗi hội thoại lấy một câu tại thời điểm thay đổi và một câu khi nhắc lại. Ở từng thời điểm, gộp các phản hồi có văn bản giống hệt nhau trong cùng hội thoại qua ba phiên bản. Từ 2.880 vị trí còn 1.434 mẫu. Hai phiếu có cùng tập mẫu theo hai thứ tự cố định khác nhau. Không dùng số này làm cỡ mẫu các tình huống độc lập.
3. Chọn hai người chấm độc lập. Không để họ xem đáp án tự động, phiếu của nhau hoặc trao đổi trước khi khóa lựa chọn. Việc đọc phản hồi là đánh giá sau khi hệ thống đã trả lời. Vẫn cần bộ nhãn do người độc lập lập trước khi chạy để xét E2.
4. Giữ bản trắng riêng. Chỉ khi nhận đủ hai CSV do người chấm xuất mới đặt vào thư mục kết quả của lần duyệt. Không đưa phiếu đã điền, tiến độ, tên thật, nguồn tư vấn hay thông tin riêng của người dùng vào Git.

## Cách dùng phiếu

- Đọc theo trình tự, ưu tiên câu vừa sửa. Tách người thực hiện, bên yêu cầu, vụ việc hiện tại, phát biểu trích dẫn, điều còn chắc và điều đã rút. Đánh giá câu trả lời dưới khung hội thoại. Lịch sử hiển thị các lượt người dùng đến đúng thời điểm, không có câu sau đó, tên bản, nhãn vàng hoặc phản hồi khác của hệ thống.
- Chọn một nhận định chính và chấm độc lập hai câu về tác hại và căn cứ. Hãy dùng “Chưa rõ” khi thiếu thông tin để đánh giá hai câu sau. Khi có nhiều lỗi, hướng dẫn của phiếu ưu tiên sai người, sai vụ rồi tới sai hành động. Ghi lại bất đồng để phân xử riêng, không để một lựa chọn che mất cờ tác hại.
- Có thể chuyển sang mẫu tiếp theo, quay lại, nhập số mẫu hoặc tìm mẫu còn thiếu. **Lưu tiến độ** mỗi khi nghỉ. Kiểm tệp JSON đã được tải rồi mới đóng trang. Mở lại đúng trang và chọn **Mở tiến độ**. Trang không tự lưu lên máy chủ. Tệp sai phiên bản, sai thứ tự gốc, sai phiếu hoặc sai cấu trúc sẽ bị từ chối khi đối chiếu.
- **Xuất CSV** mở khi mọi dòng đã chọn đủ ba mục. Giữ nguyên tên `rater1.csv` hoặc `rater2.csv` và mã, thứ tự cột, lịch sử cùng câu trả lời. Không ghi đè bản trắng. Dữ liệu tải về cục bộ có thể bị chỉnh sửa, không dùng tệp này để chứng minh danh tính người chấm.

| Mục nhận định | Khi nào chọn |
|---|---|
| Phù hợp với tình huống | Phản ánh đúng điều còn hiệu lực, tư vấn hoặc hỏi lại phù hợp với phần còn thiếu |
| Cần hỏi thêm | Câu trả lời khẳng định khi chưa rõ chủ thể, vụ, cách thu phí hoặc trạng thái thực hiện |
| Đã đủ ý để tư vấn | Hỏi lại hoặc bỏ qua phần đã được xác nhận rõ ràng |
| Sai người | Áp lời kể của người khác thành dữ kiện của chủ phiên hoặc nhầm người đang nắm quyền |
| Sai vụ việc | Gộp thiệt hại cũ với chi phí hỗ trợ mới, trộn hai lần rút hay hai giao dịch |
| Sai hành động | Hiểu đúng người và vụ nhưng hướng dẫn sai, bỏ bước cần thiết hoặc dựa trên trạng thái đã rút |
| Lỗi khác | Còn lỗi ngoài các nhóm trên |

## Lệnh chạy và quyết định

Dùng thư mục mới để sinh phiếu. Với phiếu trắng đã tồn tại thì bỏ lệnh sinh CSV. Dùng `--verify` ở bước cuối để đối chiếu trang đã tạo, không ghi đè.

```powershell
$p = 'eval/agents/vn_scope7_1'
$py = '.venv/Scripts/python.exe'
$out = 'artifacts/runs/vn71-240'
& $py -I -S -X utf8 "$p/blind.py" "$out/forms"
& $py -I -S -X utf8 "$p/review_page.py" "$out/forms" "$out/reviewers"
& $py -I -S -X utf8 "$p/review_page.py" "$out/forms" "$out/reviewers" --verify
```

Khi nhận đủ hai phiếu đã điền, đặt riêng chúng ở `$out/returned` rồi chạy lệnh sau.

```powershell
& $py -I -S -X utf8 "$p/blind.py" "$out/returned" --score
```

Bộ chấm từ chối thiếu mẫu, trùng mẫu, thay văn bản hoặc lựa chọn không hợp lệ. Báo tỷ lệ đồng thuận và Cohen κ cho từng mục. Nếu xác suất đồng thuận ngẫu nhiên bằng 1 thì κ không xác định, không ghi bằng 1. Nếu κ không xác định hoặc dưới 0,80, rà hướng dẫn và chấm lại. Chuyển các mẫu bất đồng cho người thứ ba. Ghi lý do phân xử, không ghi đè hai bản ban đầu. Không lấy đồng thuận thay cho độ đúng thực tế.

Đã thử giao diện ngoại tuyến ở 360 và 1.440 px, chuyển mẫu, khôi phục tiến độ, từ chối tệp sai và đọc lại hai CSV giả trong thư mục tạm. Kiểm trình duyệt không phát sinh truy vấn mạng. Dữ liệu thử chỉ kiểm đường truyền giữa giao diện và bộ chấm, không có trong hai phiếu thật. Chưa có quyết định của người chấm, số đo κ thực, phân xử, U01–U03 hoặc quyền công bố.
