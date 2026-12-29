# M9 · Chọn câu và đưa ra hướng dẫn

[Phiên xác minh](../verification/README.md) · [Nguồn và phiên bản](../knowledge/README.md) · [Kiểm thử](../../../tests/integration/test_advice.py) · [Kết quả đánh giá](../../../reports/m9-agent.md)

## Đường đi trong API

1. [Gate 1](../assessment/service.py) ghi P1, mã bằng chứng và bản tri thức bất biến. M9 ghim thêm bộ chọn câu. Chỉ lưu phiên bản mô hình diễn giải cùng thế hệ đồng ý khi có yêu cầu `include_explanation=true`, tuyến VERIFY, quyền `allow_explain` đang bật và máy chủ đã nối đầu nhận. Các lượt cũ mặc định cục bộ.
2. [Gate 2](../verification/service.py) đọc đúng chủ, khóa lượt và phiên, xác minh bản đã ghim. V2 mặc định giữ thứ tự ưu tiên trong ngân hàng câu hỏi. Chỉ khi chạy thử hoặc phát lại mới cho phép `create_app(..., selector="V3")`. V3 ưu tiên R03 nếu có bằng chứng đếm trường mật khẩu hoặc OTP, rồi ưu tiên mã có trong nhiều thẻ phù hợp. Chỉ sắp lại câu được phép, giữ câu đang chờ, không hỏi lại dữ kiện đã biết và không vượt giới hạn M7.
3. Khi kết thúc, [phần tư vấn](advice.py) đọc lại các dữ kiện đã xác nhận mới nhất. Bỏ qua, hết hạn, thiếu thông tin, có UNKNOWN, nguồn lỗi hoặc bị thu hồi đều có hướng dẫn chung. SKIP và EXPLAIN_ONLY không dùng diễn giải ngoài. Không đưa P2 ra API.
4. [Bộ chọn](selection.py) chỉ đọc thẻ PUBLISHED cùng bản và cùng nhóm nhãn có E-ID. `scope` là các nhãn YES đã sắp thứ tự nối bằng dấu chấm. Không có nhãn đủ căn cứ thì không dùng thẻ. Kiểm hạn, nguồn, người duyệt khác tác giả, số hỗ trợ ít nhất 5, danh sách mã có thứ tự và không lặp. `signature` là SHA-256 trên JSON UTF-8 gọn của mảng gồm nhóm, mảng mã, bản hướng dẫn và ID mục. M9 không tự tạo hoặc phát hành thẻ.
5. Xếp tối đa năm thẻ theo Jaccard của hai tập mã YES, hòa thì ID lớn trước. HINT chỉ giúp sắp câu. MATCH cần hoàn thành, có tập YES khác rỗng khớp chính xác với thẻ hoặc có hướng dẫn trực tiếp cho mã P0 đã xác nhận còn hiệu lực. Kiểm lại [liên kết nguồn M8](../knowledge/retrieval.py) và revision của dữ kiện. Chỉ dùng văn bản đã duyệt. Thu hồi, sửa hoặc rút làm mất hiệu lực kết quả phụ thuộc dữ kiện cũ.

## Đầu nối tùy chọn

Ứng dụng mặc định không cài đầu nối. Để kiểm thử, truyền `explainer=Gateway(model, transport)` vào [factory](../api/main.py). `transport` nhận byte JSON cùng số giây còn lại và trả byte JSON. Chỉ cấu hình máy chủ được truyền đầu nhận. Bộ nối HTTPS `Gateway.https(model, endpoint, bearer)` dùng một POST trực tiếp, không theo chuyển hướng. Không chuyển khóa qua frontend. Chỉ kết nối thật sau khi duyệt chất lượng, quyền dữ liệu và hạ tầng đích đã tắt retry. Các bài thử dùng đầu nhận giả.

- Trước khi gửi cần một lượt VERIFY đã kết thúc bằng trả lời có cấu trúc, đủ mã YES để chọn được một hành động và E-ID của chính lượt này, thiếu hướng dẫn phù hợp. GET, khôi phục, phát lại, sửa giữa phiên và thao tác P0 không gọi. Kiểm quyền, nguồn và lựa chọn khi giữ chỗ, trước khi tiêu quyền gửi và trước khi trả. Tắt rồi bật lại diễn giải không cấp quyền cho lượt cũ.
- [Migration 0009](../../../migrations/versions/0009_advice.py) chỉ cấp một biên nhận theo assessment. Mỗi bên tranh quyền dùng một mã ngẫu nhiên, DB chỉ giữ hash. Bên được cấp mới có thể chuyển RESERVED thành SENT. Commit SENT trước mạng. Không giữ giao dịch khi chờ. Hủy trước khi gửi dùng CANCELLED. Lỗi, timeout và mất phản hồi không cấp lại lượt. Khôi phục sau sự cố phải đối chiếu sổ gửi trước khi mở dịch vụ.
- [Giao thức](provider.py) chỉ cho gửi `purpose=EXPLAIN`, `prompt_version=m9-1`, mã model, mã hành động, danh sách mã YES và E-ID, cùng hai kiểu trình bày BRIEF và STEPS. Không có URL, HTML, câu tự do, P1, P2, ID tài khoản hay phiên. Phản hồi phải có `style`, `action`, `facts`, `evidence`. Ba trường cuối khớp chính xác yêu cầu. `tokens` là số nguyên tùy chọn, `cost` là chuỗi số thập phân tùy chọn, thiếu thì null. Không nhận văn bản tự sinh. Backend dựng nội dung từ từ vựng cố định.
- Giới hạn mặc định 1.500 ms và bốn lần xử lý đồng thời mỗi tiến trình. Tối đa 4.096 byte phản hồi. Yêu cầu hết giờ trả mẫu ngay. Tác vụ chậm còn chiếm chỗ cho tới khi kết thúc, không thể ghi nội dung muộn. Không gửi lại để sửa.
- Khi đọc, kiểm lại chủ phiên, revision, policy, phiên bản và hiệu lực nguồn, quyền diễn giải và E-ID. Kiểm nội dung được lưu với kết quả dựng lại. Gói thay đổi làm mất hiệu lực cache qua `epoch`. Đọc không cấp thêm quyền gửi.

## Quan sát và phục hồi

[Trace](../observability/service.py) chỉ ghi giai đoạn, mã trạng thái và thời gian theo danh sách cho phép. `llm_reserved` là giữ chỗ. `dispatch_committed` ghi quyền gửi đã tiêu. `llm_sent` cần xác nhận bằng phản hồi hợp lệ. Nếu bị gián đoạn giữa hai bước thì không suy ra dịch vụ ngoài đã nhận. Đối chiếu sổ với đầu nhận. Không tính giá hoặc số token chưa biết bằng 0.

Dùng `uv run --locked alembic upgrade head` và cấp lại quyền theo [hướng dẫn DB](../persistence/README.md). Khi cần ngắt gọi ngoài, bỏ đầu nối ở mọi worker. Giữ sổ ngân sách và xử lý các yêu cầu xóa khi phục hồi vào DB riêng. Không tái phát lệnh RESERVED hay SENT từ bản sao.

## Thử nghiệm xử lý hội thoại

[VN-SCOPE-8](../../../docs/specs/vn-scope8/spec.md) xử lý dữ kiện tổng hợp theo từng trường cho INVEST, JOB và RECOVERY. [Đợt đo đã khóa](../../../eval/agents/vn_scope8/README.md) có một nhánh dùng Gemini chọn lọc. [Bản sửa sau đo](context_revision.py) chỉ chạy cục bộ. Hai đường thử tách khỏi API và sổ ngân sách M9.

[VN-SCOPE-8.1](../../../docs/specs/vn-scope81/spec.md) có đường kiểm tra nguồn bổ sung, đối chiếu hai cấu hình và [bảng từng ca](../../../eval/agents/vn_scope81/review.md). Lớp `ScopedProposal` chỉ dành cho phân tích sau khi chấm.

[VN-SCOPE-8.2](../../../docs/specs/vn-scope82/spec.md) phân tách sự kiện, mệnh đề sửa và phạm vi rút. Xem [giao thức và kết quả](../../../eval/agents/vn_scope82/README.md) trước khi sử dụng đề trong các lượt phát triển tiếp theo.
