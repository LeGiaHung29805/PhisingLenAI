# Phụ lục kỹ thuật · Chuyển phiên xác minh sang lựa chọn có nghĩa

[Đặc tả](spec.md) · [Căn cứ](research.md) · [Hồi quy](07-evaluation/spec.md)

## Vì sao người dùng chỉ thấy ba nút

| Tầng hiện tại trên develop | Điều cần thay đổi ở phiên mới |
|---|---|
| [Hợp đồng phát hành](../../../src/phisinglenai/knowledge/contracts.py) giới hạn 1–7 câu theo CTX_R01–07, Question không có danh sách lựa chọn riêng | Phân phiên bản bộ câu, tách số câu trong kho khỏi trần phát. Khai báo kiểu chọn, nhãn, điều kiện, loại trừ và ánh xạ độc lập |
| [Dịch vụ](../../../src/phisinglenai/verification/service.py) chọn câu theo mã và thông tin đã có | Trả đầy đủ lựa chọn, căn cứ hỏi, đối tượng, giới hạn và số lượt còn lại từ bản đã ghim |
| [Answer](../../../src/phisinglenai/api/routes/verification.py) chỉ nhận YES, NO, UNKNOWN hoặc skip. Bỏ qua kết thúc theo luồng cũ | Lưu tập mã theo lượt trả lời mới, không nhét mã mới vào cột ràng buộc ba giá trị. Bỏ qua khác dừng |
| [VerificationPage](../../../frontend/src/features/verification/VerificationPage.tsx) dựng bộ nhãn chung | Hiển thị nguyên bộ lựa chọn từ máy chủ, không suy ngược lựa chọn chi tiết từ YES |
| [V1 guided](../../../v1/overlay/src/phisinglenai/agents/guided.py) chỉ mở khe ngữ cảnh sau lần sửa đổi đầu, đúng bản quản lý, một chủ đề, đối tượng A và không có dữ kiện rủi ro khác NO | Đưa lựa chọn theo nhóm vào ngay câu đầu đủ điều kiện, không đòi người dùng gõ trước để mở khóa |

Không thể sửa bằng cách thêm thẻ RAG hoặc đổi lời nhắc Gemini. Cả quy trình phát hành, truyền đáp án, lưu lịch sử và giao diện phải giữ được cùng nghĩa.

## Hợp đồng đề xuất, chưa triển khai

Duy trì nguyên đường dẫn cũ cho phiên cũ. Nhánh mới dùng tiền tố đề xuất `/api/v2/phishing/verify`. Tạo bằng POST `/sessions` với assessment_id, deep_check, idempotency_key. Đọc qua GET `/sessions/{id}`, ghi POST `/sessions/{id}/commands`, xóa DELETE `/sessions/{id}` có khóa chống lặp. Không dùng GET để xác nhận, gọi ngoài hoặc phát thêm câu.

Ví dụ phần câu trong phản hồi, mã việc do máy chủ cấp. Bản thử chỉ dùng dữ liệu tổng hợp. Bản phục vụ phải tham chiếu bộ đã duyệt.

```json
{
  "schema": 2, "edition": "MIRA-QB-1", "session_version": 4,
  "object_id": "job-1", "issued": 2, "limit": 3,
  "question": {
    "id": "Q43", "field": "JOB_PAYMENT",
    "prompt": "Bạn đã nộp tiền cọc nhận việc đến đâu?",
    "why": "Chọn đúng phần bạn đã trả.",
    "min": 1, "max": 1, "exclusive": ["UNKNOWN"],
    "options": [
      {"code":"UNPAID","label":"Chưa nộp"},
      {"code":"PART_PAID","label":"Đã nộp một phần"},
      {"code":"FULL","label":"Đã nộp đủ"},
      {"code":"UNKNOWN","label":"Tôi chưa rõ"}
    ]
  }
}
```

Sau khi xem trước và xác nhận, gửi một lệnh.

```json
{
  "edition":"MIRA-QB-1", "session_version":4, "idempotency_key":"demo-job-1-4",
  "action":"ANSWER", "object_id":"job-1", "question_id":"Q43",
  "codes":["PART_PAID"]
}
```

- ANSWER đúng câu đang chờ. SUPPLEMENT bổ sung ý tự khai thuộc danh mục còn quyền. REPLACE thay nguyên tập, WITHDRAW rút cả ý. Hai thao tác sau cần mã lần xác nhận đang hiệu lực. Muốn rút một mục Q49 thì REPLACE bằng tập còn lại, rút hết dùng WITHDRAW.
- SKIP và NO_FIT đóng câu hiện hành, không kèm mã. NO_FIT có thể dẫn sang SUPPLEMENT sau khi người dùng diễn đạt và xác nhận. STOP chốt không phát thêm. Không gửi văn bản thô. Mỗi lần bổ sung riêng cần bản mới nhất.
- Khóa theo chủ và phiên. Kiểm quyền, xóa và hạn trước đọc lại biên nhận. Sau đó tra khóa chống lặp trước khi so phiên bản. Chỉ kiểm phiên bản hiện hành cho lệnh chưa có biên nhận. Cùng khóa, cùng nội dung chuẩn hóa trả biên nhận cũ đã lọc quyền, không tính lượt mới. Cùng khóa khác nội dung hoặc sai phiên bản trả 409. Sai trường, kiểu, số lượng, tổ hợp, mã hoặc lệnh trả 422. Chưa đăng nhập 401, thiếu vai trò 403, sai chủ hoặc đã xóa 404, chủ hợp lệ nhưng phiên hết hạn 410.
- Trong một giao dịch, kiểm bản và câu, chuẩn hóa tập mã, ghi thay đổi bất biến, thay con trỏ hiện hành và phép chiếu, tính lại luật, vô hiệu kết quả cũ, cấp hoặc đóng câu, tăng phiên bản và ghi biên nhận. Trả phiên bản, thay đổi, lý do dừng, hành động, căn cứ, trạng thái kho và câu kế nếu có. Không giữ khóa khi chờ mạng.
- Mỗi lần ghi có thể trả hướng dẫn cấp thiết trước. Phần tra cứu đến sau chỉ được ghép nếu còn đúng lần sửa và quyền. Sau chốt do cảnh báo, cho phép SUPPLEMENT tự nguyện, REPLACE và WITHDRAW trong hạn. Sau STOP, đủ ý hoặc hết lượt chỉ nhận REPLACE và WITHDRAW trong hạn. Lệnh STOP khi đang ở trạng thái cảnh báo cũng đóng quyền SUPPLEMENT. Nếu cùng lúc chạm trần và cần cảnh báo, ưu tiên nguyên nhân cảnh báo, trừ khi đã STOP. Không tự phát câu hoặc cấp ngân sách mới. EXPLAIN_ONLY không tạo phiên hỏi.

## Đối chiếu V1 một chiều

| Nhóm | Mã V1 | Đọc trong từ điển mới khi cùng nghĩa |
|---|---|---|
| INVEST | DISPLAY, CREDITED | Q35.DISPLAY, Q35.CREDITED |
| INVEST | FEE_EXTRA, FEE_DEDUCT | Q36.TRANSFER, Q36.DEDUCT |
| JOB | UNPAID, PART_PAID | Q43.UNPAID, Q43.PART_PAID |
| JOB | SAME, CHANGED | Q44.SAME, Q44.CHANGED |
| RECOVERY | FEE_UNPAID, FEE_SENT | Q45.FEE_UNPAID, Q45.FEE_SENT |
| RECOVERY | ACCESS_DENIED, ACCESS_GIVEN | Q46.ACCESS_DENIED, Q46.ACCESS_GIVEN |

Không tự di chuyển phiên. Giữ nguyên nhãn cũ nếu không có đối chiếu chắc chắn. Không gộp FULL vào PART_PAID, VIEW vào ACCESS_GIVEN hay INFO vào DEDUCT. Cột chiếu trong [danh mục](04-questions/spec.md) chỉ dành cho bảy trường đã có, không đủ để tái dựng lịch sử chi tiết.

## Thứ tự chuyển đổi

1. Kiểm bộ câu và thẻ ngoại tuyến. Khi biên soạn bản phát hành, bổ sung điều kiện máy kiểm được, khóa phụ thuộc, nguồn và duyệt. Tệp trong đặc tả không được nạp thẳng.
2. Thêm cấu trúc lưu mới song song, kiểm đọc lại phiên cũ, chạy so sánh không tác động người dùng và không gửi ngoài.
3. Nối giao diện, thử từng nhóm, các ca sửa, mất mạng, truy hồi và thu hồi. Kiểm trên thiết bị thật. Bật riêng từng tính năng theo nhóm thử được phép.
4. Sau nghiệm thu mới cho phiên mới dùng mặc định. Khi lỗi, ngừng cấp phiên mới, giữ trình đọc lịch sử đúng bản, dữ kiện có thể xóa và hướng dẫn cục bộ. Không hạ cấp bằng cách ép mã mới về ba lựa chọn.
