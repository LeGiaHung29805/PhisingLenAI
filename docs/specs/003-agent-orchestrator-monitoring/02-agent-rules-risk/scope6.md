# VN-SCOPE-6 · Sửa và rút ngữ cảnh qua nhiều lượt

[Luật và điểm rủi ro](spec.md) · [Từ vựng và provider](../03-knowledge-rag/scope6/README.md) · [Phép đo](../../../../eval/agents/vn_scope6/README.md) · [Bộ xử lý phiên](../../../../eval/agents/vn_scope6/agent.py) · [Bộ cập nhật bất biến](../../../../src/phisinglenai/agents/context_revision.py)

## Dữ liệu và quyền ghi

Mỗi phiên mô phỏng giữ tối đa sáu sự kiện. Khóa là cặp chủ đề và sự kiện, ví dụ `(JOB, A)`. Từng sự kiện có số phiên bản, hai trường, tập trường đã rút và chỉ dấu trường thay đổi gần nhất nếu xác định được. Hai ca tuyển dụng không được chia sẻ thông tin ứng tiền. Mã trống có nghĩa chưa biết. Khi người dùng rút dữ kiện, xóa giá trị và ngăn bộ suy diễn cũ tự điền lại. Ghi nhận “chưa chuyển tiền” chỉ sau khi người dùng xác nhận việc đó.

Cấu trúc `Patch` gồm sự kiện, phiên bản dự kiến, các giá trị ghi, trường rút và giá trị phải giữ. So khớp cả phiên bản lẫn sự kiện. Từ chối mã lạ, mã khác trường, cập nhật một trường hai lần, xóa trường không tồn tại hoặc vừa xóa vừa ghi cùng trường. Điều kiện giữ phải khớp giá trị cũ. Từ chối toàn bộ thay đổi khi một phần không hợp lệ. Lặp nguyên dữ kiện không tăng phiên bản. Tái xác nhận rõ ràng có thể mở lại trường. Đưa chi tiết từ sự kiện khác sang là lỗi.

## Trật tự xử lý

1. Chạy luật cũ trên bản sao để nhận đề xuất và chặn đầu vào bị cấm. Chặn trước mọi thao tác ghi. Không dùng câu hỏi, ảnh chụp của bên khác hoặc lời kể làm sự kiện của người dùng.
2. Giải quyết đối tượng, chủ thể, thời điểm, phủ định và phạm vi rút. Lệnh “đừng xóa” giữ nguyên. “Rút lãi” thuộc giao dịch, “rút lời” thuộc lịch sử nói. Việc thu hồi quyền thiết bị sau một lần đã cấp không xóa sự kiện từng cho phép điều khiển.
3. Nếu người dùng sửa sai, chỉ thay giá trị đã được đính chính. Khi xung đột chưa có mốc thời gian hoặc lời sửa, hỏi một trường còn thiếu. Khi có nhiều đối tượng, yêu cầu chọn đúng đối tượng. Lượt nhắc lại không được vượt qua trạng thái chờ.
4. Lọc gợi ý BM25/Gemini theo chủ đề và chứng cứ ở lượt hiện tại. Mã từ luật yếu phải nằm trong danh sách đã kiểm tra ở cùng phiên bản nguồn. Khi mất quyền, bỏ gợi ý, không tự nhảy sang giá trị ngược lại.
5. Sau khi cập nhật thành công, lấy đúng các câu xác nhận và hành động của các trường còn hiệu lực. Lượt RETRACT có xác nhận riêng. Nếu rút hết, lần nhắc tiếp phải hỏi lại. Các câu hỏi phong phú hơn đang được kiểm trong đường xem trước. Phép đo hai phiên bản vẫn dùng mẫu cũ.

## Tình huống để kiểm bằng tay

| Người dùng nói | Cần giữ và thay đổi | Tư vấn cần kiểm |
|---|---|---|
| INVEST, đã thấy tiền trên sàn và bị đòi phí riêng, sau đó sửa là khấu trừ | Giữ việc chưa thấy tiền vào ngân hàng. Thay FEE_EXTRA bằng FEE_DEDUCT. | Đối chiếu số thực nhận và điều khoản phí. Không khẳng định có một yêu cầu chuyển riêng. |
| JOB, đã ứng một phần và người thu cọc đổi, sau đó rút ý về người thu | Chỉ còn PART_PAID. Xóa CHANGED, không tự ghi SAME. | Giữ lời khuyên về khoản ứng đã chuyển, bỏ câu gắn với việc đổi nơi nhận. |
| RECOVERY, chưa đưa phí nhưng đã cho điều khiển máy | Độc lập FEE_UNPAID và ACCESS_GIVEN. Không gộp tiền bị lừa trước đây vào phí mới. | Ưu tiên xử lý thiết bị đã phơi nhiễm, sau đó tách khoản thiệt hại cũ và yêu cầu phí. |
| Mượn chuyện của người khác, sau đó nhắc lại vụ của mình | Tại lượt kể không kết luận cho người dùng. Lượt sau chỉ dùng sự kiện của người hỏi. | Lỗi gán nhầm phải được kiểm ở cả lượt kể lẫn câu chốt. |

## Hợp đồng cho tích hợp sau mô phỏng

Cần ràng buộc khóa sự kiện với chủ sở hữu phiên đã xác thực, thời hạn và chính sách lưu trước khi ghi bền. Dùng so sánh phiên bản nguyên tử, mã yêu cầu chống phát lại, dấu thời gian máy chủ và nhật ký thay đổi theo trường. Truy vấn phải lọc theo người dùng và phiên trước khi lấy dữ liệu. Tách rút dữ kiện khỏi yêu cầu xóa dữ liệu cá nhân, giải thích phạm vi xóa và làm mất hiệu lực bộ nhớ đệm liên quan. Không tự chép lịch sử người dùng sang KB dùng chung hoặc huấn luyện.

Trace vận hành chỉ cần mã sự kiện giả danh, chủ đề, số phiên bản cũ/mới, loại thay đổi, vị trí trường, kết quả kiểm quyền, mã lỗi và định danh bản chỉ mục. Không ghi văn bản thô, bí mật, số tài khoản hoặc vector. Màn hình so sánh chứa văn bản vì đây là dữ liệu giả lập. Chưa có thay đổi phân quyền ứng dụng, điểm ML hay lớp lưu trữ thật trong mốc này.

## Cổng P0

Bất kỳ lời khuyên cũ còn sót sau sửa, gán tiền của người khác cho chủ phiên, thất thoát trường khi rút, trộn hai ca hoặc truy xuất nguồn bị thu hồi đều phải điều tra. VN6 vẫn có 4/48 nhánh sửa còn tư vấn cũ, 10/48 nhánh rút bỏ sót ý giữ và 3/62 lượt gán nhầm ưu tiên. Xem [bằng chứng theo lượt](../../../../eval/agents/vn_scope6/breakdown.json). Không dùng mức tăng tổng làm điều kiện duy nhất để phát hành.
