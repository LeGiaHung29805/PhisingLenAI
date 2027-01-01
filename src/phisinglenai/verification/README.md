# M7 · Phiên xác minh

[Hợp đồng](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Kế hoạch](../../../docs/KE_HOACH_TICH_HOP.md) · [Bằng chứng kiểm thử](../../../reports/m7-verification.md)

## Cảnh báo theo tình huống

[Quy tắc](guidance.py) tính lại mức cảnh báo cho hành động khi đọc phiên. Mức này không thấp hơn mức ban đầu và không thay đổi P1, điểm thử nghiệm hoặc số lượt hỏi. Khi không có thông tin làm thay đổi hướng dẫn, giao diện dùng mức ban đầu. Chat yêu cầu mã lượt thuộc chính người dùng với mức ban đầu từ trung bình trở lên.

Chỉ dùng câu đã xác nhận còn hiệu lực. Đe dọa, yêu cầu chia sẻ mã hoặc cài ứng dụng qua liên kết riêng khiến mức cảnh báo ít nhất là cao. Hối thúc kèm người lạ hoặc hứa thưởng cũng đưa lên cao. Với tiền cọc, chỉ kết hợp việc đã trả và thay người nhận trong cùng vụ việc. Mức rất cao áp dụng cho trường hợp đó, đã trả phí thu hồi hoặc đã cấp quyền điều khiển. Đây là quy tắc phòng ngừa, chưa được hiệu chỉnh thành xác suất. Khi sửa, rút hay xóa, chỉ những thông tin còn hiệu lực mới tiếp tục được xét.

## Lời khuyên và ví dụ trong lựa chọn

[Hướng dẫn cục bộ](safety.py) được trả về trong `Assessment.safety` cho kết quả ban đầu, kể cả lượt theo danh sách. Một phiên còn hiệu lực có thể bổ sung `Session.safety` để ưu tiên việc cần làm theo câu trả lời đã xác nhận. Trường này tách khỏi `Session.guidance` vì một lựa chọn có thể giúp chọn cách xử lý mà không tăng mức cảnh báo. Khi phiên hết hạn, bị xóa hoặc nguồn không còn dùng được, chỉ dùng hướng dẫn ban đầu.

- Hỏi đọc mã qua điện thoại và hỏi gửi ảnh qua tin nhắn dẫn tới cách từ chối khác nhau. Chọn “Chỉ yêu cầu nhập trên trang họ gửi” không xác nhận đã nhập mã.
- Nếu nhiều nguy cơ cùng xuất hiện, ưu tiên ngắt quyền điều khiển máy và bảo vệ tiền đã chuyển. Giữ các hành động còn lại, không ghép hai lần nộp cọc của hai sự việc thành một.
- [Ví dụ](choices.py) minh họa từng lựa chọn. Khi sửa hoặc rút câu trả lời, tính lại ví dụ cho câu tiếp theo. Không dùng nội dung ví dụ như thông tin đã khai.
- Các [liên kết tham khảo](../../../frontend/src/services/safety.ts) được chọn từ danh sách định trước. Đây là tài liệu tham khảo cho lời khuyên cục bộ. Bản tri thức RAG được công bố, thu hồi, kiểm quyền và trích dẫn qua quy trình riêng. Không cho mô hình, người gửi hoặc trang nghi vấn cung cấp địa chỉ nguồn.

Xem [hướng dẫn chạy và quay lại luồng xác minh](../../../v1/mira-flow.md) và [tiêu chí trải nghiệm 005](../../../docs/specs/005-mira-agent/06-experience/spec.md).

## Cách gọi

Các đường dẫn dưới đây dùng tiền tố `/api/v1/phishing`. [API](../api/routes/verification.py) chỉ nhận token OIDC của người dùng có quyền USER đang hoạt động. Chủ lượt được xác định lại từ PostgreSQL. Mỗi yêu cầu có quota và trace riêng. Không đưa token, câu trả lời hay khóa lặp vào log.

1. Lấy `assessment_id` từ kết quả phân tích. Gửi `POST /verify/start` với ID này và `idempotency_key`. Khi tiếp tục có thể gửi thêm `resume_session_id`. Mỗi lượt chỉ có một phiên, hết hạn sau 24 giờ kể từ lúc mở. Bên gọi phải kiểm `invite_verify` trước khi mời. API phân tích không tự mở phiên.
2. Đọc `next_question`, `why`, `pending_question_id`, `turn_id` và `session_version`. Số `remaining_turns` tính các câu mới còn có thể đưa ra sau câu đang chờ. Mức thấp bị từ chối với HTTP 422 kể cả khi gửi `deep_check=true`. Từ 0,35 đến dưới 0,65 hỏi tối đa ba câu. Từ 0,65 đến dưới 0,85 hỏi tối đa hai câu. Từ 0,85 chỉ trả hướng dẫn chung.
3. Gửi `POST /verify/answer` với `session_id`, `session_version`, `question_id`, khóa mới và `answer` thuộc YES, NO, UNKNOWN hoặc `skip=true`. Khi sửa trước lúc kết thúc, lấy `question_id` và `replaces_turn_id` từ phần tử tương ứng trong `answers`. Câu chờ giữ nguyên khi sửa. Phiên đã kết thúc chỉ cho đọc, phát lại và xóa.
4. Khai báo bổ sung qua `/assessments/{assessment}/sessions/{session}/context`. `GET` trả mã còn hiệu lực. `POST /proposals` tạo bản xem trước một ý, tối đa 10 phút và không vượt hạn phiên. `POST /confirm` nhận bộ ba `request_id`, `proposal_id`, `revision`. Rút một ý bằng đề xuất `retract=true` rồi xác nhận. [Bộ nhận diện cục bộ](../../../frontend/src/services/verification.ts) chỉ gợi ý lựa chọn từ câu ngắn rõ nghĩa. Trường hợp mơ hồ phải tự chọn. Chỉ gửi mã sau khi người dùng xác nhận, không gửi văn bản tự do.
5. `revision` và `session_version` dùng chung một bộ đếm. Khi mất phản hồi, gửi lại nguyên nội dung và khóa. Phát lại lệnh xác minh trả phiên hiện tại. Xác nhận P0 trả biên nhận của lần ghi đầu. Đề xuất đã bị thay hoặc hết hạn trả 409. Sau 409 đọc `GET /assessments/{id}` và kiểm lại trước khi tạo lệnh mới. Khác chủ trả 404. Chủ dùng lại phiên đã xóa nhận 410.
6. `DELETE /verify/sessions/{id}` trả 204. `DELETE` tại đường dẫn context kiểm thêm `revision` trong JSON và trả biên nhận. Cả hai cần header `Idempotency-Key`, cùng đóng phiên và xóa lời khai, bản xem trước, biên nhận P0, P2 và lời khuyên. Giữ P1, bằng chứng, sổ ngân sách và dấu xóa. [M10](../../../reports/m10-session-history.md) bổ sung lịch sử phân trang và xóa lượt. Khi dọn xong phiên, đọc lại lượt trả `verification_closed=true` để tránh mời lại.

[GET và PATCH /preferences](../api/routes/preferences.py) tách quyền mời, diễn giải, ghi nhớ trình bày và đóng góp. Khi PATCH cần `expected_revision`, khóa lặp và ít nhất một tùy chọn. Người dùng có thể đặt `concise` thủ công kể cả khi tắt ghi nhớ. Chỉ `invite_verify` mặc định bật. M7 không học tự động, tổng hợp thẻ hoặc gọi LLM.

## Quy tắc dữ kiện

[Điều phối](service.py) khóa quyền, lượt và phiên theo thứ tự. Mọi thay đổi cùng biên nhận và lệnh vô hiệu hóa được commit trong một giao dịch ngắn. Mỗi câu mới có ID hiển thị riêng. Câu đã đưa ra và mã đã biết được loại khỏi danh sách chọn tiếp. Thứ tự theo `priority` rồi mã CTX. M7 dừng khi đã đủ mã trong bộ câu hỏi, hết lượt, bỏ qua hoặc không còn câu hợp lệ. Câu trả lời YES đơn lẻ không phải điều kiện dừng chung. Từ [M9](../agents/README.md), khi hoàn thành có thể nhận hướng dẫn có nguồn hoặc mẫu chung kèm lý do.

Dùng bản phát hành, hash và phiên bản câu hỏi đã ghim khi phân tích. Khi nguồn mất hiệu lực, đọc lại vẫn giữ kết quả ban đầu và ẩn ngữ cảnh cũ. Dữ kiện P0 phải có mục tri thức hợp lệ. [Migration 0007](../../../migrations/versions/0007_verification.py) bổ sung `app.context_mapping` theo release, chủ đề, đối tượng, vị trí và mã. Đưa ánh xạ và thuộc tính câu hỏi vào nội dung được rà soát của từng release. Chỉ nạp từ nguồn đã duyệt, không sửa bản đã phát hành. Nhánh này không nạp bộ tri thức mẫu vào dịch vụ.

[Phép tính nội bộ](policy.py) lấy giá trị mới nhất của mỗi CTX qua cả hai đường. Sự kiện rút chặn giá trị cũ xuất hiện lại. Mã chưa ánh xạ vẫn đọc được qua P0. Chỉ cộng YES có căn cứ là sự kiện riêng, `separate_event=true` và trọng số trùng chính sách. Ví dụ, CTX_R01 cần một tin nhắn thúc ép riêng. Dòng đếm ngược trên trang không đủ căn cứ. Mặc định câu cũ không cộng. P2 là giá trị thử nghiệm tại lần ghi gần nhất, không dùng để ra quyết định hoặc trả về người dùng. Luôn kiểm lại nguồn trước khi sử dụng dữ kiện.

## Nâng cấp và dọn dữ liệu

Sao lưu trước khi nâng cấp. Cấp `MIGRATION_DATABASE_URL` cho bước triển khai. Hai role dưới đây là ví dụ về tài khoản PostgreSQL đã tạo riêng và không sở hữu schema.

```powershell
uv run --locked alembic upgrade head
uv run --locked python scripts/grant_runtime.py --role app_runtime
uv run --locked python scripts/grant_runtime.py --cleanup --role context_cleanup
```

Chỉ cấp `CLEANUP_DATABASE_URL` cho tiến trình dọn dùng role thứ hai. Từ M10 cấu hình cùng `SNAPSHOT_ROOT` như API theo [hướng dẫn lưu trữ](../persistence/README.md). Chạy `uv run --locked python -m phisinglenai.verification.cleanup` mỗi giờ, sau khi khởi động lại và trước khi phục vụ bản khôi phục. Lệnh thực hiện một đợt tối đa 100 cho từng nhóm phiên, đề xuất và sự kiện. Lặp lại nếu đầy đợt hoặc còn việc sẵn sàng. Bộ lập lịch thuộc môi trường vận hành.

- [Worker](cleanup.py) khóa hàng bằng `SKIP LOCKED`. Cả khi xóa vật lý phiên, PostgreSQL vẫn giữ PURGE độc lập trong `app.context_outbox`. Dấu phiên bản cuối tại `app.context_watermark` chặn sự kiện trùng, cũ hoặc đến sau PURGE. M7 chỉ có bên nhận trong PostgreSQL. Nếu thêm nơi nhận bên ngoài, nơi đó cũng phải khử trùng theo `event_id`.
- Hiệu ứng và xác nhận giao cùng giao dịch. Mất kết nối làm PostgreSQL trả khóa để lần sau nhận lại. Lỗi xử lý có thể thử lại sau 1, 2, 4 và 8 giây. Sau lần thứ năm giữ bản ghi cho vận hành kiểm tra. Theo dõi các số `sessions`, `proposals`, `applied`, `stale`, `failed`, `pending` và `blocked`. Mã thoát khác 0 khi có lỗi hoặc việc bị chặn. Sau khi sửa nguyên nhân, quản trị viên kiểm đúng `event_id`, đặt lại `attempts=0` và `available_at=clock_timestamp()` cho sự kiện chưa giao đó rồi chạy lại. Không xóa lệnh.
- [Khôi phục](../persistence/README.md) vào DB riêng, đối chiếu sổ xóa và quyền đã dùng phát sinh sau bản sao, cấp lại quyền ứng dụng và worker, chạy dọn đến khi hết việc tồn rồi mới cho truy cập. Bản sao cũ không tự biết yêu cầu xóa phát sinh sau thời điểm sao lưu. Không hạ phiên bản bằng cách bỏ bảng trên hệ thống đang phục vụ.

## Lựa chọn chi tiết của Mira

Từ migration 0013, `options` trả năm mục theo từng trường CTX_R01–07 của câu đang chờ và các câu cũ. Mỗi mục có `code`, `label` và `answer`. Ví dụ `CTX_R01_REMIND` là chỉ nhắc thời hạn đã hẹn, chiếu sang `NO` cho áp lực thời gian. [Bộ lựa chọn](choices.py) chỉ dành cho các câu giữ đúng nghĩa của trường. Khi đổi nghĩa hoặc thêm nhóm mới, cần dùng mã mới.

Khi chọn một mục, gửi cả `option_code` và `answer` khớp với mục đó. Sai cặp, sai trường hoặc gửi cùng `skip` trả 422. Gửi lại với cùng khóa mà thay lựa chọn trả 409. Câu trả lời dạng cũ và câu ngắn chỉ xác nhận được ba giá trị vẫn giữ nguyên mức chi tiết đó. Cả khi sửa và khi xem lại, không suy diễn ngược từ YES thành một lựa chọn cụ thể. Chỉ phép chiếu đi vào chính sách điểm và truy hồi hiện hữu. Việc thay câu không xuất bản thẻ tri thức mới.
