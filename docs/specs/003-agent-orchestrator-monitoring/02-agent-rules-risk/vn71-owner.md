# 02 · Dữ kiện đã xác nhận và quyền tự sửa của chủ phiên

[Luật 7.1](scope7_1.md) · [Sáu trường và 12 giá trị](../03-knowledge-rag/scope7_1/manual-fields.vi.json) · [Đặc tả lưu lịch sử](../03-knowledge-rag/context-db.md) · [Kiểm API](../08-acceptance/vn71-checks.md) · [Kết quả Agent tự hiểu](../../../../eval/agents/vn_scope7_1/README.md)

**HOLD.** Có thể lưu chính xác một đề xuất sai. Cũng có thể lưu nguyên dữ kiện cũ vì người dùng đã sửa nhưng Agent chỉ hỏi lại. Tách ba phép đo dưới đây. Tất cả dùng hội thoại mô phỏng, không có người dùng thật. Hai lần mô phỏng chủ phiên và lần chủ động sửa cùng dùng 480 hội thoại đã xem, không tăng cỡ mẫu độc lập.

## 1. Khi mã đến từ dự đoán

[Bộ dựng đề xuất](../../../../eval/agents/vn_scope7_1/proposals.py) chỉ dùng mã chủ đề, chế độ, danh sách dữ kiện Agent trả về và trạng thái đã xác nhận. Không đọc lời giải để bù trường thiếu. `ANSWER` chỉ đề xuất mã mới hoặc thay đúng trường. Bỏ sót khi trả lời không được hiểu thành rút ý. `RETRACT` chỉ tạo yêu cầu rút nếu so với phiên bản hiện hành bỏ đúng một trường, cùng vụ và không thay giá trị khác. `CLARIFY` và `OTHER` không ghi. Một lần có hai thay đổi cần hai đề xuất tuần tự.

Giữ nguyên đầu ra từng lượt của mỗi bản. Sau khi dựng xong đề xuất, mô phỏng hai người chủ. Một người luôn chọn đồng ý để đo rủi ro nếu chỉ dựa vào một nút xác nhận. Người còn lại kiểm từng mã với nhãn ở chính lượt đó rồi từ chối mã sai. Không thêm dữ kiện khi thiếu. Quyết định từ chối không quay ngược vào mô hình hội thoại đã khóa. Số đề xuất khác nhau giữa hai chính sách vì mã bị từ chối có thể được đề xuất lại.

| Số hội thoại có toàn bộ mã cuối đúng /480 | VN5.1 | VN7 | VN7.1 |
|---|---:|---:|---:|
| Đồng ý mọi đề xuất | 246 | 379 | 385 |
| Chỉ xác nhận mã đúng | 246 | 381 | 388 |

[Chi tiết từng nhóm](../../../../eval/agents/vn_scope7_1/proposal-impact.json). Với VN7.1, nếu luôn đồng ý, 23/1.302 đề xuất được nhận sai. Nếu đối chiếu từng mã, có 1.317 đề xuất và 32 lần từ chối. Tổng 1.285 xác nhận gồm 908 thêm, 189 sửa và 188 rút. Hai chính sách cùng đúng 385 hội thoại, cùng sai 92, ba hội thoại chỉ đúng khi từ chối. Còn 71 hội thoại giữ ít nhất một giá trị cũ trái với yêu cầu cuối, gồm 35 sửa và 36 rút. Có 29 hội thoại thiếu ít nhất một trường, 8 hội thoại nằm trong cả hai nhóm lỗi. Phần lưu bền có thể giữ giá trị cũ dù Agent đang tạm dừng tư vấn. Vì vậy 71 hội thoại này khác chỉ số 17 nhánh đã **nói ra** lời tư vấn cũ.

Ví dụ `INVEST-01 B`. Người dùng nói “Xin bỏ chi tiết nhận tiền, giữ cách bên dự án đòi phí.” Bản 7.1 hỏi lại ở cả lượt đó và lượt tóm tắt. Không có lệnh rút hợp lệ nên DB vẫn còn `DISPLAY` và `FEE_EXTRA`. Trình bày lại cả hai ý sẽ trái ý người dùng. Khi họ xác nhận rút riêng phần tiền thực nhận, chỉ được dùng `FEE_EXTRA`. Không đổi `DISPLAY` thành `CREDITED`.

## 2. Chọn rõ một trường sau khi đã chốt hội thoại

[Thử sửa có chủ đích](../../../../eval/agents/vn_scope7_1/manual_repair.py) là phép thử độ khôi phục có thêm dữ liệu do chủ cung cấp. Mô phỏng người dùng nhấn sửa hoặc rút trên một trường. Tạo lựa chọn từ đúng **phần thay đổi** giữa hai trạng thái chuẩn. Không chuyển cho bộ dựng phản hồi trường còn lại, văn bản gốc hoặc nhãn phán đoán. Đọc lại mã hiện hành, khởi tạo Agent trống và dựng tóm tắt theo mã vừa đọc. Kiểm theo cùng bộ chấm ngữ cảnh, hành động và nghĩa vụ ở riêng câu cuối.

| Chủ đề | Trạng thái đúng trước thao tác /160 | Đúng sau thao tác /160 | Đúng thêm | Chưa đủ sau thao tác |
|---|---:|---:|---:|---:|
| INVEST | 122 | 150 | 28 | 10 |
| JOB | 129 | 150 | 21 | 10 |
| RECOVERY | 137 | 151 | 14 | 9 |
| Tổng | 388 | 451 | 63 | 29 |

[Danh sách thiếu và số lần ghi](../../../../eval/agents/vn_scope7_1/manual-repair.json). 402 lựa chọn trùng trạng thái đã lưu nên giữ nguyên, chỉ ghi 7 lần thêm, 35 lần sửa và 36 lần rút. Khôi phục 63 hội thoại, không làm sai hội thoại đang đúng trong bài mô phỏng. Còn 14 trạng thái trống cần hỏi lại và 15 trạng thái chỉ có một ý trong khi cần cả hai. Đúng đồng thời hai **câu cuối** ở 225 cặp. Đầu vào đã có trợ giúp từ người dùng mô phỏng và chỉ chấm sau khi sửa. **Không lấy 451/480 hoặc 225/240 thay cho điểm tự hiểu 161/240.** Không có dữ liệu về tỷ lệ người thật sẽ mở trình sửa, chọn đúng hoặc bỏ dở.

## 3. Hợp đồng cần đưa vào sản phẩm

1. Người dùng luôn có thể mở phần dữ kiện đã xác nhận của đúng vụ. Chỉ đưa ra trường thuộc chủ đề đã xác định. Nếu có nhiều vụ, chọn vụ trước. Không yêu cầu người dùng gửi lại bí mật. Hiển thị mã đã diễn đạt thành tiếng Việt, cho sửa, giữ, rút riêng hoặc báo chưa chắc. Không tự chọn giá trị đang bị tranh chấp.
2. Đọc owner, assessment, session, release, revision, epoch và nguồn còn hiệu lực tại server. Phiếu cũ hoặc mất quyền phải dừng. Không coi dữ kiện riêng là E-ID. Trong thí nghiệm đơn vụ, object_key là `A`. Không áp dụng ngầm trường A cho nhiều vụ thực.
3. Tách ba ý. Rút nghĩa là bỏ giá trị, chưa chắc nghĩa là tạm ngưng dùng trường đang tranh chấp, phủ định là một giá trị xác định nếu chủ xác nhận. Trong phép thử chỉ thao tác rút rõ ràng mới dùng `None`. Không ánh xạ nút chưa chắc vào `None`. Dữ kiện không đổi không cấp revision mới. Khi chưa có giá trị để rút, báo hiện chưa có ý đó và không tạo lệnh rút giả.
4. Khi ghi, hiển thị ý nào sẽ thay, ý nào còn giữ. Mỗi đề xuất phải được xác nhận với phiên bản đang xem. Khi có xung đột, tải lại và chờ người dùng quyết định. Sau lỗi mất phản hồi, đối chiếu bằng biên nhận gốc. Không tự cấp mã yêu cầu mới. Cần vô hiệu cả đề xuất đã từ chối trên tab cũ. Trong bản thử, từ chối chỉ có nghĩa là không gọi confirm, chưa có endpoint hủy riêng.
5. Đọc lại dữ kiện sau ghi trước khi dựng phản hồi. Chặn tư vấn theo trường đang chờ. Không lấy lời nhắc cũ, cache hay câu trả lời trước làm nguồn khôi phục. Chỉ hỏi phần thiếu khi nó cần thiết, không hỏi lại trường đã rút tự nguyện. Nếu mất nguồn hoặc chưa đủ quyền, không hiển thị hướng dẫn phụ thuộc. P1 và E-ID không thay đổi. Không tự gọi LLM khi người dùng sửa.
6. Giữ ranh giới nghĩa khi ghép kho. `Q35_DISPLAY` và `Q35_CREDITED` nói về tiền đã vào tài khoản. `Q36_DEDUCT` chỉ có từ 3.1. `Q36_INFO` không có nghĩa đã khấu trừ. `Q25_REQUIRED` là yêu cầu ứng tiền, không có nghĩa đã ứng. `Q42_ASKED` là yêu cầu phí, không có nghĩa đã gửi phí. `Q15_DONE` là đã cài, không phải đã cấp quyền điều khiển. Bảng mã thử riêng chưa thay cho mapping được phát hành.

Xem [kiểm thử dự đoán qua API](../../../../eval/agents/vn_scope7_1/test_suggested_context.py), [kiểm giữ nguyên trường khác](../../../../tests/unit/test_vn71_manual.py) và [phần còn thiếu khi tích hợp](../08-acceptance/vn71-checks.md). Không ghi nhãn chuẩn, câu tự do hay lựa chọn thử vào kho dùng chung.
