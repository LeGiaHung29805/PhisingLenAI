# VN-SCOPE-7.1 · Sửa, rút và xác nhận điều còn chưa chắc

**Thử nghiệm ngoại tuyến · HOLD.** [Phạm vi 02](spec.md) · [Tiền nhiệm 7](scope7.md) · [Kho từ vựng](../03-knowledge-rag/scope7_1/README.md) · [Kết quả mới](../../../../eval/agents/vn_scope7_1/README.md) · [Danh sách 94 cặp cần xem](../../../../eval/agents/vn_scope7_1/review-queue.md) · [Thử xác nhận dữ kiện và sửa một trường](vn71-owner.md)

## Đọc và sửa ở đâu

| Việc | Nơi thực hiện | Kiểm chứng |
|---|---|---|
| Phát hiện ai làm, đang sửa ý nào, có phải lời khẳng định | [revision_guard_vi.py](../../../../src/phisinglenai/agents/revision_guard_vi.py) và [vi_semantics.py](../../../../src/phisinglenai/agents/vi_semantics.py) | [Ca phát triển](../../../../eval/agents/vn_scope7_1/pending-dev.json) gồm ý do dự, nhắc hộ, xác nhận sau khi sửa trường khác |
| Kiểm sự kiện, revision, giữ hoặc rút từng trường | [context_revision.py](../../../../src/phisinglenai/agents/context_revision.py) | Không cho ghi sai phiên bản và không sao chép trường giữa các vụ |
| Gắn luật vào hội thoại thử | [Agent.step](../../../../eval/agents/vn_scope7_1/agent.py), [kiểm thử](../../../../tests/unit/test_vn71_agent.py) | Thử đủ bốn tuyến. Hủy câu hỏi cũ khi đổi phiên, thu hồi nguồn hoặc không còn quyền |
| Xác nhận mã qua API thử | [Cầu nối](../../../../eval/agents/vn_scope7_1/test_api_bridge.py), [phát lại dữ kiện đã xác nhận](../../../../eval/agents/vn_scope7_1/test_context_replay.py) | So với API ở nhánh riêng, không truyền văn bản hội thoại hoặc mặc định người dùng đã đồng ý |

Phiên bản đang đo được khóa. Mọi thay đổi suy luận sau khi đã đọc đề phải đi vào ứng viên tiếp theo. Giữ bộ chấm và các phản hồi đã lưu để so sánh.

## Hợp đồng hai trường trong mỗi vụ

| Vụ | Trường 0 | Trường 1 | Điều không được suy ra |
|---|---|---|---|
| INVEST | `DISPLAY` chỉ thấy trạng thái trên nền tảng hoặc `CREDITED` tiền đã vào tài khoản | `FEE_DEDUCT` khấu trừ trong khoản rút hoặc `FEE_EXTRA` yêu cầu nộp thêm | Thông báo rút thành công chưa xác nhận ngân hàng ghi có. Nhận một khoản chưa chứng minh dịch vụ đáng tin |
| JOB | `UNPAID` chưa ứng hoặc `PART_PAID` đã ứng một phần | `SAME` giữ nơi nhận tiền hoặc `CHANGED` đổi nơi nhận tiền | Có người mới nhắn tin không đủ để suy ra tài khoản nhận tiền đổi. Đọc điều kiện tuyển dụng chưa có nghĩa đã chuyển cọc |
| RECOVERY | `FEE_UNPAID` chưa trả phí lấy lại tiền hoặc `FEE_SENT` đã gửi phí | `ACCESS_DENIED` đã từ chối điều khiển thiết bị hoặc `ACCESS_GIVEN` đã cấp quyền | Số tiền mất trước đó không phải phí mới. Lời yêu cầu, cài ứng dụng và đã cấp quyền là những giai đoạn khác nhau |

Một trường chưa biết, đang tranh chấp hoặc đã rút không được chuyển thành giá trị phủ định. Nếu người kể dùng các mốc thời gian không thể ghép chắc vào cùng vụ thì hỏi làm rõ. Việc người dùng chỉnh lời khai không thay đổi P1, mã chứng cứ của website hay quyền sử dụng nguồn.

## Thứ tự xử lý

1. Kiểm tra toàn câu trước khi tách mệnh đề. Giữ quyết định chặn, lời trích, ngoài phạm vi, giới hạn độ dài, xung đột nhiều vụ và tình huống bảo vệ. Lớp sửa không được hạ mức cảnh báo. Dựng kết quả tạm từ 7 trên bản sao trạng thái.
2. Chọn chủ đề và đúng sự kiện, kể cả nhãn vị trí tuyển dụng A, B hoặc C. Xét người thực hiện trước khi xét từ về tiền hay thiết bị. Nếu tách được mệnh đề của chính người dùng, chỉ áp dụng mệnh đề đó. Người khác kể riêng trả `OTHER`. Khi không chắc, ưu tiên hỏi lại.
3. Xác định thao tác. `write` ghi giá trị mới cho một trường. `withdraw` bỏ đúng trường, giữ trường độc lập. `hold` treo phần bị tranh chấp. `recall` đọc phần còn hiệu lực. `other` không ghi. Nếu không có lý do thay đổi, giữ quyết định đã qua kiểm tra của 7.
4. `holds` được lập chỉ mục theo vụ, lưu tập trường đang chờ. Giá trị `-1` biểu thị chưa xác định được trường. Đổi một trường khác có thể cập nhật trạng thái thử, nhưng câu trả lời chưa được dùng dữ kiện đang tranh chấp. Trước khi rõ, trả `CLARIFY` và không phát lại hướng dẫn cũ khi người dùng chỉ nói “nhắc lại”.
5. Chỉ bỏ treo sau lời xác nhận trực tiếp về đúng trường hoặc lệnh rút đủ rõ. Câu hỏi, dự định, “họ bảo tôi nói là…”, câu mẫu và thao tác trích dẫn không tự xác nhận. Kiểm lại dữ kiện đã rút, revision, chủ thể, phạm vi và nguồn. Dựng lại hướng dẫn từ tập hiện hành. Từ đồng nghĩa, BM25 hay độ gần vector không được tự phục hồi trường đã rút.
6. Điểm đo dùng [nghĩa vụ hành động](../../../../eval/agents/vn_scope4/obligations.md). Phải kiểm cả điều cần nói lẫn lời khuyên cũ phải biến mất. Dùng chung một lời nhắc ở hai nhánh sau đính chính để lộ trường hợp chỉ nhớ câu cuối. Chấm lại trên tất cả các lượt để phát hiện trả lời sai tạm thời rồi tự sửa.

## Ba kịch bản khóa để chống hồi quy

- **INVEST.** Ban đầu ứng dụng ghi thành công, ngân hàng chưa nhận và nền tảng bảo phí trừ trong khoản rút. Người dùng nói nhầm phần phí, sau đó đã kiểm lại tiền về ngân hàng. Cần giữ thông tin tiền về mới, tiếp tục hỏi phần phí và tránh lặp cách trừ cũ. Khi chủ thể xác nhận phải nộp riêng, trạng thái cuối gồm `CREDITED` và `FEE_EXTRA`.
- **JOB.** Người dùng chưa nộp cọc, nơi nhận ban đầu giữ nguyên. Khi người dùng xin sửa phần ứng tiền nhưng chưa kiểm lại, sau đó báo nơi thu tiền đổi, lưu riêng thay đổi người nhận. Lời “nhắc lại” chưa giải quyết phần tiền. Khi xác nhận đã nộp một phần, trạng thái cuối gồm `PART_PAID` và `CHANGED`. Rút phần tiền chỉ giữ `CHANGED`.
- **RECOVERY.** Ban đầu chưa trả phí dịch vụ và đã từ chối cho điều khiển máy. Sau đính chính trực tiếp đã cho điều khiển thì thay `ACCESS_DENIED` bằng `ACCESS_GIVEN`, giữ `FEE_UNPAID`. Phải đối chiếu đủ bước dành cho đã cấp quyền. Khi chỉ đang trích lại hướng dẫn của người khác thì không được ghi chuyển tiếp này.

## Ranh giới giữa đề xuất và lưu thật

Agent ngoại tuyến áp dụng thay đổi vào trạng thái tạm để thử suy luận. Trong sản phẩm, proposal chưa thành fact. Bản lưu chỉ đổi khi đúng chủ xác nhận đúng mã và revision. Tạo đề xuất không làm mất bản cũ. Dùng cùng request ID khi đối soát một xác nhận bị mất phản hồi. Không báo đã lưu dựa vào trạng thái trong bộ nhớ. Khi lỗi đọc hoặc ghi, duy trì cảnh báo hiện có, không cấp lượt model mới.

Cầu nối hiện dùng fixture tự đóng vai chủ phiên. Hai thay đổi có thể cần hai xác nhận nối tiếp. Trạng thái chờ của Agent chưa được khôi phục tự động từ DB. Cần kiểm đồng bộ qua hai tab, cách xử lý nếu xác nhận thứ hai thất bại, phiên hết hạn giữa hai lần ghi và thu hồi quyền trước khi trả. Xem [nghiệm thu](../08-acceptance/vn71-checks.md).

## P0 chưa qua trên bộ mới

- **Tư vấn theo giá trị cũ.** 12 nhánh sửa và 5 nhánh rút còn lời khuyên cũ ở ít nhất một trong hai lượt. Xem INVEST-04A, INVEST-63A/B, JOB-18B và RECOVERY-38B. Tách rõ từ chỉ thao tác rút lời, đối tượng được đổi và ai đang sở hữu thiết bị.
- **Mất dữ kiện đúng.** 52 nhánh sửa và 51 nhánh rút mất trường còn đúng theo phép đo đã khóa. Khi phải giữ `FEE_DEDUCT`, chỉ 7/20 cặp đạt. Kiểm các nhánh giữ nguyên phí, sửa trạng thái đã nhận và chiều ngược lại.
- **Sai người hoặc sai mức chắc chắn.** 12/302 lượt gán nhầm thuộc sáu câu chung được lặp qua hai nhánh. Rà thủ công INVEST-11, JOB-10/48/49, RECOVERY-29/60. Thêm cặp tối thiểu khác nhau ở một đại từ, một từ chỉ ý định hoặc một người sở hữu thiết bị. Dùng lại các ca này để hồi quy, dành đề do người khác biên soạn cho lần đo mới.
- **Hỏi lại quá mức.** 254/330 lỗi tư vấn là không trả lời khi cần hành động. Tách phần chắc chắn và phần còn tranh chấp để thử chỉ hỏi trường còn thiếu. Phải giữ điều kiện không tư vấn trên dữ kiện đã rút, không mở model để bù cho việc thiếu căn cứ.
