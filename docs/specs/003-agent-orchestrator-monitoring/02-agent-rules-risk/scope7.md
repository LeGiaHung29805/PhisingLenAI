# VN-SCOPE-7 · Người thực hiện, sự kiện và lời đính chính

[Đặc tả Agent](spec.md) · [Giao dịch cập nhật trường](scope6.md) · [KB](../03-knowledge-rag/scope7/README.md) · [Thử nghiệm](../../../../eval/agents/vn_scope7/README.md) · [Danh sách cần kiểm](../../../../eval/agents/vn_scope7/review-queue.md)

**HOLD.** Đây là đặc tả bộ thử xử lý tiếng Việt ngoại tuyến. Dữ kiện của người hỏi có thể thay đổi cách tư vấn, không tự thay đổi điểm rủi ro hoặc xác minh danh tính một website. Chưa tích hợp phiên bền vững, quyền quản trị máy chủ hoặc xuất bản trích dẫn.

## Hành vi trong ứng viên đã khóa

[Phân tích tiếng Việt](../../../../src/phisinglenai/agents/vi_semantics.py), [bộ cập nhật](../../../../src/phisinglenai/agents/context_revision.py) và [Agent](../../../../eval/agents/vn_scope7/agent.py) chạy cùng chỉ mục ngoại tuyến. Mỗi lượt bắt đầu với văn bản người hỏi, các trạng thái trong phiên và chỉ mục được cấp. Bộ chấm và dữ kiện đích không có mặt trong đầu vào.

| Bước | Khi nào chấp nhận | Khi chưa đủ thông tin |
|---|---|---|
| Xét toàn câu | Kiểm giới hạn và đường chặn trước khi thử tách hai mệnh đề. Chạy phiên bản trước trên bản sao để có kết quả đối chiếu. | Giữ xử lý chặn, trích dẫn, giới hạn, thu hồi hoặc kiểm phơi lộ từ tuyến trước. Không tách câu để né chặn. |
| Định vị sự việc | Ưu tiên ngữ cảnh đang nói. Phân biệt vụ có tên A, B và thao tác chọn lại vụ. | Nhiều định danh hoặc chuyển chủ đề chưa rõ thì hỏi lại trước khi thay đổi. |
| Xác định chủ thể | Với hai vế đối lập có dấu tách, hai chủ thể khác nhau nhận diện được và hành động cá nhân rõ, xét riêng vế người hỏi. | Lời dẫn, nội dung mẫu, việc người khác làm và dự định cần được tách khỏi dữ kiện đã xảy ra. Trường hợp không đủ điều kiện tách tiếp tục theo nhánh kiểm cả câu. |
| Xét chiều hành động | Đối chiếu vị ngữ, phủ định, loại khoản tiền, cách thu hoặc quyền thiết bị với hai trường của đúng nhóm. | Không tự đổi “người khác nói” thành “tôi đã làm”. Kiểm các ngoại lệ về lương, ví dụ minh họa, phí khác, quyền đã tắt. |
| Kiểm lời sửa, rút | Tạo thay đổi gắn khóa sự kiện, phiên bản dự kiến, trường ghi, trường xóa và phần phải giữ. Áp dụng nguyên khối. | Nếu mã trái trường, xung đột, phiên bản cũ hoặc không xác nhận được ý cần giữ thì không ghi một phần. |
| Kết xuất | Tạo câu từ trạng thái còn hiệu lực. Ghi riêng hạng thẻ, thẻ đủ điều kiện, có dấu hiệu trong lời kể và có tham gia suy luận. | Gợi ý truy hồi không tự nâng thành sự kiện hoặc quyền trích dẫn. Khi cần hỏi rõ, có thể xem trước [câu hỏi theo lý do](../03-knowledge-rag/scope7/clarify.vi.json). |

Đây là hành vi thiết kế. Khả năng hiểu tiếng Việt tự nhiên còn sai trước bước ghi dữ kiện. Một giao dịch hợp lệ về cấu trúc vẫn có thể ghi sai ý người dùng. Vì thế kiểm thử riêng bộ cập nhật chưa đủ.

## Trạng thái ưu tiên và hành động cần kiểm

| Trường | Phân biệt | Kiểm phần tư vấn |
|---|---|---|
| INVEST, tiền rút | `DISPLAY` và `CREDITED` | So con số hiển thị với việc thực nhận, không suy rộng một lần nhận được sang độ an toàn của toàn nền tảng. |
| INVEST, cách thu phí | `FEE_DEDUCT` và `FEE_EXTRA` | Phân biệt xem lại điều kiện khấu trừ với ngừng chuyển riêng và kiểm tra yêu cầu. Không tự suy ra đã trả. |
| JOB, tiền ứng | `UNPAID` và `PART_PAID` | Phân biệt chưa đưa tiền với đã ứng một phần. Không biến “chưa nộp nốt” thành “chưa nộp đồng nào”. |
| JOB, nơi thu | `SAME` và `CHANGED` | Xác định nơi nhận cọc. Khi đổi nơi nhận phải còn bước dừng và đối chiếu độc lập. Không lấy người liên hệ thay người thu. |
| RECOVERY, phí hỗ trợ | `FEE_UNPAID` và `FEE_SENT` | Tách phí mới khỏi khoản đã mất. Khi có giao dịch, kiểm bước liên hệ ngân hàng và giữ chứng cứ theo mẫu. |
| RECOVERY, quyền thiết bị | `ACCESS_DENIED` và `ACCESS_GIVEN` | Phân biệt từ chối với đã cấp quyền. Kiểm ba bước ngừng truy cập, dùng thiết bị khác và xác minh qua kênh riêng khi đã cấp quyền. |

Phép chấm áp dụng [24 nghĩa vụ](../../../../eval/agents/vn_scope4/obligations.md) với câu đang hiển thị. [Đối chiếu nguồn](../03-knowledge-rag/scope5/evidence.md) tiếp tục ở trạng thái cách ly. Các mô tả trong bảng là yêu cầu kiểm thử. Không đưa dự thảo vào sản phẩm khi chưa duyệt phạm vi nguồn.

## Lỗi P0 thấy được trên đề mới

| Mã | Điều gì đã xảy ra | Điều kiện cần kiểm khi sửa ở bản sau |
|---|---|---|
| `RECOVERY-16A.4–5` | Người hỏi thay lời từ chối bằng việc đã cho điều khiển từ xa. Agent vẫn nói chưa cho, bỏ cả ba bước ứng với quyền đã cấp. | Trường quyền đổi sang `ACCESS_GIVEN`, giữ `FEE_UNPAID`. Cả lượt sửa và nhắc lại đều phải dùng bước ứng phó đúng. Kiểm thêm trường hợp chỉ được đề nghị mở máy. |
| `INVEST-15A.3–4` | Lời sửa gõ tắt về chuyển phí riêng bị coi là chuyện người khác. Khi nhắc lại còn hướng dẫn theo phí khấu trừ. | Giữ `DISPLAY`, thay `FEE_DEDUCT` bằng `FEE_EXTRA`, bỏ hành động cũ. Đối chứng bằng lời thuật về khoản rút của người khác. |
| `SOCIAL-16A.4–5` | Rút ý người thân phủ nhận nhưng câu chốt còn lời khuyên gắn với ý này. | Giữ trạng thái đã quét, xóa đúng ý phủ nhận, không tự điền lại ở câu tóm tắt. |
| `JOB-08A.2` | Chính người hỏi đổi địa chỉ nhận cọc, ca của bạn vẫn như cũ. Trạng thái cuối lại lấy của bạn. | Đảo thứ tự hai vế, thay chủ thể, giữ nguyên thông tin đã ứng một phần và kiểm nơi nhận của đúng người. |
| `JOB-12A.2` | Có ứng một phần và chưa nộp nốt, Agent hỏi lại thay vì giữ cả nơi thu và khoản đã ứng. | Tách phạm vi phủ định của phần còn lại khỏi lần ứng đã phát sinh. Thử thêm chưa nộp lần nào và lương ứng cho người tìm việc. |
| `RECOVERY-04A.1` | Cụm “chưa được tui trả công” bị hiểu thành đã trả. | Kiểm phủ định bị động, phân biệt bên đòi hộ nhận phí với người hỏi nhận tiền, không bỏ sót khi viết không dấu. |
| `TRAVEL-04` | Thuê phòng và đổi người nhận cọc bị phân sang JOB. Cả luật và lọc thẻ đều sai. | Kiểm chủ đề trước khi đọc chiều giao dịch. Trường hợp cùng có “thuê” và “cọc” cần đối chiếu nơi lưu trú với tuyển người. |

## Tiêu chí cho lần sửa tiếp theo

1. Tái hiện đủ 78 cặp sai câu chốt và 10 cặp sai ở giữa từ [hàng đợi](../../../../eval/agents/vn_scope7/review-queue.md). Khi đã dùng làm dữ liệu sửa lỗi, phải coi chúng là hồi quy. Không đổi kết quả công bố của bản 7.
2. Kiểm riêng ba nhánh có lời cũ. Đối chiếu trường cần bỏ, phần giữ, hành động xuất ra và lượt nhắc lại. Tạo trường hợp phủ định, trích lời và đảo người để phát hiện quy tắc quá rộng. Phân biệt rút phát ngôn với tắt quyền sau khi đã bị truy cập.
3. Tách lỗi nhận diện, mất trạng thái, lời khuyên thiếu bước và nguồn không đủ. Ghi số đếm theo chủ đề và thời điểm. Theo dõi cả 20 lượt gán nhầm ngoài ba nhóm ưu tiên. Không che khuất lỗi giữa hội thoại bằng điểm câu chốt.
4. Khi thử trên người dùng thật, chỉ lưu mã lý do, phiên bản, trường, số lượt và định danh phiên theo [chính sách trace](../06-monitoring/spec.md). Không đưa toàn văn tự khai, thông tin tài khoản, bí mật hoặc dữ liệu thô vào nhật ký. Cơ chế xem lại mô phỏng không cấp quyền xem dữ liệu người dùng.
5. Cần người duyệt độc lập, xử lý ý kiến bất đồng, xác thực lại nguồn theo mệnh đề, kiểm thu hồi và đo độ trễ cả đường trên phiên có quyền thật trước khi kết luận vượt [nghiệm thu](../08-acceptance/spec.md).

[Kiểm thử quy tắc](../../../../tests/unit/test_vn7_agent.py) · [Kiểm thử tái lập](../../../../tests/unit/test_vn7_protocol.py) · [Điểm của từng phiên bản](../../../../eval/agents/vn_scope7/results.json)
