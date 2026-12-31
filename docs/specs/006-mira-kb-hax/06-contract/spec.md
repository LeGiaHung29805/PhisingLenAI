# 6. Hợp đồng triển khai cho backend, KB và frontend

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 6.1. Bảo toàn API đang dùng

[OpenAPI hiện tại](../../v4.1/ENG02_OpenAPI_v4.1.json) · [Đọc trạng thái phiên](../../../../src/phisinglenai/verification/README.md) · [Kiểm soát nguồn](../../../../src/phisinglenai/knowledge/README.md) · [Bộ chọn thẻ](../../../../src/phisinglenai/agents/selection.py)

1. Giữ `GET /api/v1/phishing/mira/chat` chỉ đọc với danh sách tham số cho phép. Không gửi tin nhắn hoặc thay đổi session từ GET. Dùng `intent`, `assessment_id` và `evidence_id` hợp lệ. Nếu thêm gợi ý, trả dữ liệu qua schema được duyệt, không chèn khối JSON vào chuỗi message.
2. Giữ `POST /verify/start`, `POST /verify/answer` và schema ba giá trị của M7 cho client cũ. Không ghi mã J1/FULL vào trường YES. Phiên đã ghim cũ tiếp tục dùng contract cũ. Không đổi nội dung bản tri thức hiện hành tại chỗ.
3. Đề xuất tạo `question_plan` tùy chọn trong phản hồi phiên mới và `GET /api/v1/phishing/assessments/{aid}/sessions/{sid}/question-plan` để **đọc lại** câu đã phát. Câu phát lần đầu trong giao dịch khởi tạo hoặc ghi câu trả lời hợp lệ. GET không tăng lượt hoặc tạo sự kiện lời khai. Cờ tắt, phiên cũ hoặc thiếu kế hoạch trả theo API cũ. Không trả hai câu đồng thời.
4. Với kiến trúc hiện nay, khi chưa nâng schema chỉ cho chọn các mã đã hỗ trợ và dùng phần trợ giúp không ghi nhận cho trường ngoài miền. Để ghi lựa chọn mới, cập nhật trọn bộ kiểm schema và dữ liệu ở cùng phiên bản. Thêm `POST .../question-plan/respond` để nhận một thao tác xác nhận, bỏ qua câu hoặc dừng. Không dùng cùng thao tác này để phỏng đoán từ văn bản.

**Ví dụ phản hồi đề xuất sau khi đã xác nhận nộp một phần.** ID là mã điều phối nội bộ phía client, không đưa vào chữ hiển thị, tiêu đề, ARIA hay thông báo lỗi.

```json
{
  "session_version": 4,
  "question_plan": {
    "state": "ASK",
    "issue_id": "00000000-0000-4000-8000-000000000004",
    "question_id": "J2",
    "object_key": "A",
    "mode": "ACTIVE",
    "selection": "SINGLE",
    "prompt": "Nơi nhận tiền cọc có thay đổi không?",
    "why": "Nếu bên tuyển đổi nơi nhận, bạn nên kiểm tra lại qua một kênh khác.",
    "help": "Chỉ xét nơi bên tuyển yêu cầu bạn chuyển tiền, không tính tài khoản nhận lương của bạn.",
    "options": [
      {"code": "CHANGED", "label": "Đã đổi"},
      {"code": "SAME", "label": "Vẫn như ban đầu"},
      {"code": "FIRST", "label": "Chưa có thông tin để so sánh"},
      {"code": "UNSURE", "label": "Chưa rõ"},
      {"code": "OTHER", "label": "Trường hợp khác"}
    ],
    "remaining_after_issue": 0,
    "can_skip_one": true,
    "can_stop": true
  }
}
```

**Xác nhận một lựa chọn** sau khi xem trước trên giao diện.

```json
{
  "session_version": 4,
  "issue_id": "00000000-0000-4000-8000-000000000004",
  "operation": "CONFIRM",
  "option_code": "CHANGED",
  "idempotency_key": "00000000-0000-4000-8000-000000000005"
}
```

- `CONFIRM` cần đúng một option_code đã phát. `SKIP_ONE` và `STOP` không nhận option_code. Không nhận owner, item_id, score, tên model, trạng thái quyền, mã hành động hay trường ngoài schema từ client. Các lựa chọn thuộc loại `UNKNOWN` và `OTHER` không đóng góp dữ kiện khẳng định. `UNSURE` của fixture chuyển về trạng thái UNKNOWN, không nhầm với mã câu trả lời M7.
- Thành công trả revision mới, tóm tắt thông tin còn hiệu lực và đúng một trạng thái ASK, REVIEW, ADVISE, STOPPED, EXPIRED hoặc UNAVAILABLE. Chỉ ASK có lựa chọn. REVIEW chưa được dùng dữ kiện đang chờ để tư vấn. ADVISE có hướng dẫn và căn cứ hợp lệ, STOPPED không mời lại, EXPIRED không nhận ghi mới, UNAVAILABLE có cách tiếp tục an toàn.
- Xác nhận ngữ cảnh bằng văn bản vẫn dùng đường [proposals và confirm](../../../../src/phisinglenai/verification/README.md), đề xuất tối đa 10 phút và không vượt hạn 24 giờ của phiên. Cả hai đường đi qua một service ghi duy nhất, dùng cùng revision và khóa chống trùng, ghi lịch sử theo nguồn. Không ghi hai lần cho một thao tác.
- Kiểm OIDC, người dùng đang hoạt động, đúng chủ và liên kết giữa assessment, session, object, issue. Trả 401 khi thiếu danh tính, 403 khi vai trò không được phép, 404 với đối tượng không thuộc chủ, 409 khi xung đột revision, mã khóa lặp đổi payload, issue cũ hoặc thay KB, 410 khi phiên của chủ đã bị xóa theo hợp đồng, 422 khi lựa chọn sai. Khi hết hạn chỉ đọc trạng thái, không tiết lộ dữ liệu nhạy cảm qua thông báo. Khi lỗi lưu, không báo đã xác nhận.
- Tải lại hoặc retry không sử dụng lựa chọn của issue cũ trên câu mới. Khi đọc kết quả idempotent sau thu hồi phải dựng lại phần hiển thị theo quyền hiện tại. Không phát lại nguyên văn thẻ bị thu hồi. Trả `Cache-Control: no-store` cho dữ liệu từng vụ.

### 6.2. Mô hình dữ liệu đề xuất

Tạo migration mới sau head hiện tại. Dùng schema bổ sung để không phá ràng buộc 1–7 câu nguy cơ của M8. Tên bảng dưới đây là đề xuất, đối chiếu tên thật với [migrations](../../../../migrations/versions/0008_knowledge.py) trước khi lập DDL.

| Quan hệ | Khóa và dữ liệu tối thiểu | Ràng buộc |
|---|---|---|
| `guidance_question` | release_id, question_version, qid, locale, target, semantic_group, mode, conditions, priority, prompt, why, help, valid_until | Khóa duy nhất theo release, version, qid, locale. Nội dung công bố bất biến. Không nhận mã lệnh thực thi. |
| `guidance_choice` | Khóa câu, code, position, label, answer_kind, typed_effect, fallback_id | Mã và vị trí duy nhất trong câu. ASSERTION cần mapping hợp lệ. UNKNOWN, OTHER và câu chưa đối chiếu không tạo YES hoặc NO. |
| `guidance_choice_card` | Khóa lựa chọn, điều kiện, thẻ, bước, phiên bản nguồn, mức tác động | FK cùng bản phát hành. Không tham chiếu chéo tenant hoặc nguồn ngoài danh mục đã duyệt. |
| `guidance_issue` | session_id, issue_id, object_key, operation_ref, version, qid, allowed_codes_hash, epoch, state, ordinal, issued_at, closed_at | Tối đa một issue đang chờ cho phiên. Khóa kết hợp chống phát trùng. Giữ thứ tự đã hiển thị và kiểm quyền lại trước khi nhận. |
| `guidance_resolution` | issue_id, revision, kind, option_code, event_ref, supersedes, reason_code | Liên kết tới sự kiện đã xác nhận của M7, không tạo kho sự thật song song. Phân biệt bỏ qua, chọn khác, rút và sửa. |
| `support_receipt` nếu cần | mã công khai ngẫu nhiên dạng đã băm, chủ, trace nội bộ, hạn và quyền tra cứu | Chỉ tạo khi người dùng yêu cầu hỗ trợ, không suy ngược UUID, không cấp quyền bằng mã. Xóa theo hạn ngắn đã duyệt. |

**Thứ tự ghi.** Khóa phiên đúng chủ, kiểm lặp, revision, phiên bản và epoch. Xác thực lựa chọn tĩnh cùng điều kiện động. Ghi sự kiện, đóng issue, tính lại trạng thái, chọn câu hoặc mẫu, ghi biên nhận và tăng revision một lần. Nếu câu đã được giải quyết bằng xác nhận tay, đóng câu cũ trong cùng giao dịch. Không giữ khóa DB trong khi gọi dịch vụ ngoài. Xóa phiên phải dọn lời khai, lựa chọn, đề xuất, biên nhận ngữ cảnh, liên kết trợ giúp theo chính sách và dữ liệu dẫn xuất không còn quyền. Giữ P1, bằng chứng và sổ ngân sách theo hợp đồng hiện hữu.

**Chuyển phiên bản.** Mở rộng schema trước, triển khai đọc kép theo phiên bản, triển khai tác giả và review, nạp fixture thử trong môi trường riêng, bật thử đọc ở chế độ shadow, sau đó bật cho phiên mới đã có quyền. Nếu chưa có KB mới, giữ đường cũ. Khi quay lui tắt phát câu mới, không ánh xạ ngược giá trị mới sang YES/NO. Phiên mới đã mở chuyển sang hướng dẫn chung an toàn hoặc tiếp tục bằng bản đã ghim nếu vẫn đủ quyền.

### 6.3. Phân quyền, nguồn và nhà cung cấp

- USER đọc dữ liệu của mình. KB_EDITOR viết nháp, KB_REVIEWER độc lập duyệt nội dung, RELEASER kích hoạt hoặc thu hồi. SUPPORT, AUDITOR và các vai trò vận hành chỉ đọc theo phạm vi được cấp. Không mở quyền đọc trace cho USER hoặc quyền xem hội thoại cho biên tập viên chỉ vì họ có vai trò quản trị.
- Không coi đoạn trong HTML, nội dung KB, câu trích hoặc tên miền là chỉ thị cho Agent. Chỉ nhận dữ liệu đã chuẩn hóa qua schema, allowlist điều kiện và ID. Không đưa bí mật, OTP, mật khẩu, tài khoản, số giấy tờ, URL đầy đủ, HTML, P1, P2 hay trace vào prompt. Nếu nội dung có chỉ thị chèn lệnh hoặc quá dài, giữ nguyên dữ kiện và cho chọn thủ công.
- Không gọi LLM ở bước chọn câu, thêm lựa chọn, xác nhận, sửa, rút, tra nguồn, phát lại hoặc khi cần hành động gấp. Giữ [M9 EXPLAIN](../../../../src/phisinglenai/agents/README.md) với quyền riêng, dữ kiện hợp lệ, tối đa một biên nhận, không retry sau SENT và không đổi hành động. Trần sản phẩm hai lần cho toàn assessment không tạo quyền gọi lần thứ hai. Không có chi phí thì ghi “Chưa có số liệu”.
- Nếu khai thác dữ liệu góp ý, chỉ lưu loại lỗi, mục, phiên bản, thao tác và mã đã lọc theo quyền. Không tự gán nhãn đúng từ số lần bấm. Số lượt chọn “Khác” là tín hiệu cần phỏng vấn hoặc rà kho, không chứng minh lỗi mô hình.
