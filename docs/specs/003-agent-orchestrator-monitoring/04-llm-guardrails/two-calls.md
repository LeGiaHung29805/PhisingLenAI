# Tối đa hai lần gọi cho một assessment

[Điều kiện L1](spec.md) · [Giới hạn chi phí](budget.md) · [Cách sửa ngữ cảnh](../03-knowledge-rag/context-db.md) · [Kịch bản ngoại tuyến](dispatch-cases.json)

## Trần và thời điểm

Trần áp dụng suốt đời assessment, gồm mọi tab, thiết bị, tiến trình, provider, ngày UTC và lần chỉnh. Mọi đường gọi model đều qua một bộ cấp quyền. Không cấp lượt cho nhận diện ý, embedding qua dịch vụ LLM, dịch, truy vấn, chọn câu hỏi, kiểm duyệt lại, đổi giọng hay sửa đầu ra. Không tự sinh assessment thay thế. TTL không làm mới ngân sách.

| Hợp đồng đã ghim từ lúc tạo | Trần | Thời điểm được xét |
|---|---|---|
| LOCAL_ONLY, thiếu cấu hình hoặc thiếu sổ | 0 | Trả hướng dẫn cục bộ. Thiếu sổ phải cảnh báo vận hành |
| v4.1 hoặc QB-VI-2 có quyền | 1 | Chốt lần đầu, theo hợp đồng 002 |
| SITE-VI-3, biến thể được duyệt, có quyền | 2 | Tối đa một lần cho mỗi revision đã chốt. Lần 2 phải đạt toàn bộ điều kiện bổ sung bên dưới |

Lượt 1 có thể ở FINALIZE ban đầu hoặc lần chốt bổ sung có yêu cầu rõ ràng nếu trước đó chỉ dùng mẫu. Backend quyết định qua [B1](budget.md). Ưu tiên dùng lại bản đúng revision, mẫu theo site, mẫu nền, ghép ý đủ nghĩa. Khi có nhiều cách sắp xếp tương đương thì dùng thứ tự đã duyệt. Chỉ xem xét thử nghiệm đã duyệt khi có ích và lọt toàn bộ cửa L1. Mỗi lần nộp bổ sung mặc định trả kết quả tại chỗ. Khi chủ yêu cầu giải thích lại, một thông báo tạm hoặc mẫu dự phòng chung chưa đủ ý không phải kết quả hoàn chỉnh để lấy lại ở B1. Nếu đã đủ ý thì dùng lại, không mở quyền mới. Không gửi ngầm khi lưu.

**Lượt 2.** Phải đồng thời đạt các điều kiện sau.

1. Lượt 1 có bằng chứng gửi, SUCCESS, đầu ra hợp lệ đã sử dụng. Không còn tác vụ đang chờ. Lỗi, UNKNOWN, hủy, ABSTAIN, quá hạn, bỏ kết quả muộn hoặc từ chối kiểm đầu ra đều khóa lần sau.
2. Chính chủ xác nhận thay đổi cùng sự việc sau khi nhận kết quả trước. Có revision mới hơn gắn sự kiện SET hoặc REPLACE. Tính lại bộ ý bắt buộc, hành động và giới hạn từ head hiện hành. So nghĩa chuẩn với lần đã dùng gần nhất, bỏ thứ tự, bí danh, style và ID kỹ thuật. Đòi thay đổi hành động hoặc ít nhất một nghĩa bắt buộc do sự kiện đó. Chỉ xóa, đổi chính tả, đổi model, thay phiên bản nguồn, rút rồi xác nhận lại cùng nghĩa, hoặc quay về nghĩa cũ đều không đủ.
3. Người dùng bấm “Giải thích lại theo bổ sung” tại revision đó, còn quyền lúc tạo và lúc gửi. Giao diện nêu rõ đây là tùy chọn. Kiểm lại L1 từ đầu, kể cả MISS thật, quota, chưa có mẫu chuyên biệt và không có dữ kiện buộc giữ tại chỗ. Không chuyển văn bản tự do ra ngoài. Tách mã nội bộ AMENDED khỏi purpose EXPLAIN. Không gửi transcript hay câu trả lời lần trước.

**Ví dụ.** Giả sử thử nghiệm V1 đã duyệt, đủ điều kiện tại mỗi lần, gói trước chứa E1 DELIVERY_FEE và F1 PRIVATE_PRESSURE. Người dùng bổ sung tin riêng còn đòi mã, xác nhận Q03. Khi đó PRIVATE_CODE_REQUEST trở thành ý bắt buộc khác trước. Nếu kho vẫn MISS và không có khung đủ, có thể cấp lượt 2 với gói mới tạo lại bí danh. Nếu người dùng báo đã chia sẻ mã, ý Q14 cần thiết nằm ngoài schema vi-1. Dùng mẫu xử lý sau sự cố ngay, không gửi gói thiếu ý. Trường hợp Q21 khớp đơn nhưng Q22 chỉ có phí ở tin nhắn luôn xử lý tại chỗ.

## Lưu bền và loại trừ gửi lặp

- Trước khi bật SITE-VI-3, migration đề xuất thêm `app.llm_dispatch(assessment_id,slot,context_revision,trigger_kind,change_event_id,state,sent_count,send_evidence,accepted_for_display,cost_ref,created_at)`. PK (assessment_id,slot), UNIQUE (assessment_id,context_revision), CHECK slot thuộc 1,2 và sent_count trong 0,1. FK assessment cùng hợp đồng, sự kiện cùng phiên khi có. Không lưu prompt. Bản tóm tắt nghĩa lần được dùng thuộc kho riêng theo TTL ngữ cảnh. Thiếu căn cứ so sánh thì chặn. Sau xóa chỉ giữ sổ tối thiểu theo chính sách, không hồi sinh quyền.
- Ghim ledger_version và cap bất biến. Dùng duy nhất sổ 002 cho phiên cũ, sổ mới cho phiên mới, hợp nhất view đối soát bằng UNION ALL theo phiên bản. Không ghi song song hay cấp lại slot 1 khi chuyển bản. Khi thiếu migration hoặc rollback, khóa gửi phiên mới và giữ sổ. Không hạ xuống sổ cũ.
- Theo thứ tự khóa ở B2, khóa hàng ngân sách assessment, kiểm quyền, revision, epoch, điều kiện chuyển tiếp, hạn và số đã giữ. Chèn slot kế tiếp và giữ chi phí trong cùng giao dịch. Xung đột → đọc kết quả hợp lệ hoặc mẫu. Tất cả RESERVED kể cả CANCELLED tiêu slot vĩnh viễn. Kiểm lại rồi CAS từ RESERVED sang SENT cho đúng worker và slot, commit trước giao vận. Không giữ giao dịch lúc gọi.
- Mỗi slot chỉ cho một lần bàn giao mạng. Timeout sau gửi vẫn tính. Không retry ở SDK, proxy, worker, provider dự phòng hay thao tác phát lại từ admin. Đếm bằng chứng giao vận theo lần thực, chống trùng telemetry theo event ID, không gộp hai lần gửi thật vào một slot. Chưa rõ thì ghi UNKNOWN, không cấp thêm. Lưu kết quả theo revision sau khi kiểm lại, kết quả cũ bị hủy. Không dùng lần 2 để chữa lỗi lần 1.
- Hết quota hoặc chạm trần vẫn nhận đính chính đúng hạn, dựng câu mới nhất tại chỗ. Khi quyền đọc không còn, từ chối hiển thị. Không trả câu cũ để tiết kiệm.

## Kiểm tra triển khai

Mô phỏng hai worker cùng revision ở cả hai slot, worker chết trước và sau CAS, mất quyền trước gửi, source revoke khi đang chờ, thao tác qua ngày UTC, thay provider, xóa rồi tải lại, rollback và nhận muộn. Đếm cả số lần fake transport được gọi lẫn sổ giữ chỗ. Chặn phát hành nếu có gửi cùng revision hai lần, gửi sau lỗi hoặc gửi thứ ba, kể cả khi kết quả bị lọc.
