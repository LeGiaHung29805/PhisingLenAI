# Ghép lời khuyên và phản hồi hội thoại

[Kho câu tiếng Việt](templates.json) · [Các đường dự phòng](fallback.md) · [Đầu vào riêng](inputs.md)

REPLY-VI-2 là bản nháp dùng để duyệt 42 mẫu với 84 cách diễn đạt. Mẫu có id, loại, điều kiện, câu ngắn và câu hướng dẫn. Số cách viết không phải bằng chứng chất lượng. Mỗi câu có thể được kiểm riêng với cả trường hợp đủ và thiếu căn cứ. Nội dung phát hành phải có nguồn hoặc policy chịu trách nhiệm, phiên bản, quyền và thời hạn. Không dùng nội dung DRAFT làm chỉ dẫn thật.

## 1. Bộ chọn lời đáp

1. Kiểm quyền trước mọi việc. Khi thiếu P1 chỉ trả NO_SCORE và mã hỗ trợ nếu có, không lấy REVIEW. Nếu P1 hợp lệ, đóng băng mức P1, hành động gốc, danh sách cảnh báo bắt buộc và giới hạn. Câu đầu phải nêu việc cần làm. Trạng thái xác nhận không che cảnh báo.
2. Chọn mẫu ACTION theo action_id. PROTECT và STOP_INSTALL đối chiếu cờ SECRET và INSTALL. Giữ cảnh báo thứ hai nếu cả hai cùng đúng. Nếu INSTALLED=DONE, thay riêng lời nhắc trước cài bằng mẫu INSTALLED để dừng thao tác tiếp theo. Nếu SHARED=DONE, dùng SHARED để dừng chia sẻ thêm. Nếu PAID=DONE hoặc PARTIAL, thay đề nghị thanh toán trong tương lai bằng PAID hoặc PART_PAID. Giữ nguyên action_id và yêu cầu bảo vệ khác. Khi context đã thực hiện đến từ bổ sung tự nguyện mà chưa có cờ tương ứng, thêm hướng dẫn sau sự cố theo lời khai, không tự tạo B0 hoặc R03/R06.
3. Lấy tối đa hai ý giải thích nổi bật ngoài cảnh báo và giới hạn bắt buộc. Thứ tự ưu tiên là bằng chứng giải thích hành động, lời tự khai ảnh hưởng bước kế, hướng dẫn còn quyền. Không biến lời người dùng thành kết luận kỹ thuật. Gắn E-ID chỉ vào câu mô tả quan sát, tham chiếu tự khai gắn revision nội bộ, trích dẫn KB gắn đúng mệnh đề. Mọi câu chuyên biệt ngoài policy cần quyền nguồn.
4. Xét từng CONTEXT theo so sánh chính xác khóa và giá trị. UNKNOWN, RETRACT, ý chưa xác nhận hoặc giá trị không có mẫu thì bỏ câu chuyên biệt. Không tự đoán lựa chọn gần nhất. Không ghép CHECKED khi CHECK_PATH=SAME hoặc CHECK_RESULT=DENY. Hiện CONFLICT khi hai lời khai không tương thích. Nếu đã đối chiếu qua kênh riêng và có kết quả thì không lặp hướng dẫn bắt đầu kiểm tra. Với DENY giữ yêu cầu dừng. Không dùng AGREE để hạ mức.
5. Ghép đủ LIMIT theo coverage và tình trạng nguồn, khử trùng câu cùng ý. Câu STATUS chỉ phát khi có sự kiện thật của revision đó. SAVED chỉ sau commit. RETRACT chỉ khi ghi rút thành công. Không ghi “đã lưu” khi mới tiếp nhận. Không nhắc đã rút nguồn nếu chỉ bị timeout.
6. SHORT chọn câu ngắn và cho mở rộng lý do. GUIDED tách thành quan sát, bạn đã cho biết, giới hạn và bước tiếp theo. Không rút gọn bằng cách bỏ cảnh báo. Dùng bản đã ghim cho toàn phiên, không random khi tải lại. Tùy chọn “Nói cách khác” chọn biến thể còn lại của cùng tập ý, không tăng câu hỏi, không thay fact, không gọi LLM. Việc hiển thị lại cùng revision giữ nguyên biến thể người dùng đã chọn.
7. Lưu danh sách ID mẫu, variant, phiên bản, nguồn phụ thuộc và revision trong phạm vi riêng. Khi rút nguồn hoặc dữ kiện, gỡ toàn bộ câu phụ thuộc kể cả status cũ, ghép lại từ bản hiệu lực. Không trả chuỗi cached nếu không kiểm được phụ thuộc. Không dùng câu đã ghép của người khác làm ví dụ.

## 2. Danh mục đọc nhanh

Bảng cho thấy câu ngắn. File JSON lưu cả hai biến thể. Mệnh đề quan sát được ghép riêng từ kho E-ID đã che, không lấy nguyên văn trang làm lời Agent.

| Mã | Loại | Điều kiện | Câu ngắn |
|---|---|---|---|
| PROTECT | ACTION | SECRET | Dừng nhập hoặc chia sẻ mã và mật khẩu. |
| STOP_INSTALL | ACTION | INSTALL | Dừng cài đặt từ liên kết này. |
| VERIFY_CHANNEL | ACTION | VERIFY_CHANNEL | Tạm dừng và đối chiếu yêu cầu bằng kênh bạn tự tìm. |
| LIMITED | ACTION | LIMITED | Chưa đủ căn cứ để xác nhận yêu cầu. |
| REVIEW | ACTION | REVIEW | Đối chiếu địa chỉ và mục đích. Kết quả này không bảo đảm trang an toàn. |
| PRESS | FACT | CTX_R01=YES | Bạn cho biết người gửi đang giục làm ngay. |
| STRANGER | FACT | CTX_R02=YES | Bạn cho biết người gửi là người lạ. |
| CODE | FACT | CTX_R03=YES | Bạn cho biết người gửi yêu cầu mã xác nhận hoặc mật khẩu. |
| BRAND | FACT | CTX_R04=YES | Bạn cho biết họ tự xưng đại diện một tổ chức. |
| CHECKED | FACT | CTX_R05=YES | Bạn cho biết đã đối chiếu riêng. Nếu có khác biệt, hãy dừng lại. |
| LINK_INSTALL | FACT | CTX_R06=YES | Bạn cho biết họ yêu cầu cài ứng dụng từ liên kết khác. |
| REWARD | FACT | CTX_R07=YES | Bạn cho biết có lời hứa thưởng trong tin riêng. |
| PAID | CONTEXT | PAID=DONE | Bạn cho biết đã thanh toán. Kiểm tra lại giao dịch với đơn vị thanh toán qua kênh chính thức. |
| PART_PAID | CONTEXT | PAID=PARTIAL | Bạn cho biết đã trả một phần. Tạm dừng khoản tiếp theo và kiểm tra lại giao dịch. |
| SHARED | CONTEXT | SHARED=DONE | Bạn cho biết đã chia sẻ thông tin xác thực. Dừng chia sẻ thêm và mở kênh bảo mật chính thức của dịch vụ. |
| INSTALLED | CONTEXT | INSTALLED=DONE | Bạn cho biết đã cài ứng dụng. Dừng làm theo các yêu cầu tiếp theo trong ứng dụng đó. |
| DOWNLOADED | CONTEXT | INSTALLED=DOWNLOADED | Bạn cho biết chỉ mới tải về. Đừng mở tệp để cài. |
| NO_ORDER | CONTEXT | ORDER=NONE | Bạn cho biết không chờ đơn. Hãy đối chiếu khoản thu với lịch sử mua hàng. |
| CHECK_SAME | CONTEXT | CHECK_PATH=SAME | Bạn mới hỏi lại người gửi. Hãy chọn kênh khác mà bạn đã biết. |
| DENIED | CONTEXT | CHECK_RESULT=DENY | Bạn cho biết kênh đối chiếu đã phủ nhận yêu cầu này. |
| CHANGED | CONTEXT | CHANGE=CHANGED | Bạn cho biết nơi nhận tiền đã đổi. Đối chiếu với thỏa thuận ban đầu. |
| QR | CONTEXT | ORIGIN=QR | Bạn cho biết đã quét mã QR. Hãy tự kiểm tra địa chỉ đích. |
| PERSONAL | CONTEXT | RELATION=PERSONAL | Bạn cho biết đây là người quen. Hãy kiểm tra qua cách liên hệ bạn đã lưu trước đó. |
| UNEXPECTED | CONTEXT | EXPECTATION=UNEXPECTED | Bạn cho biết khoản thu nằm ngoài dự kiến. Kiểm tra lại thỏa thuận gốc. |
| SUBMITTED | CONTEXT | VISIT=SUBMITTED | Bạn cho biết đã gửi biểu mẫu. Chưa rõ loại thông tin đã gửi. |
| URL_ONLY | LIMIT | URL_ONLY | Mới kiểm tra được địa chỉ, chưa đọc nội dung trang. |
| CONFLICT | LIMIT | CONFLICT | Các thông tin đang khác nhau. Bạn có thể xem lại lựa chọn đã xác nhận. |
| NO_SOURCE | LIMIT | SOURCE_UNAVAILABLE | Chưa có nguồn hướng dẫn phù hợp còn hiệu lực. |
| NO_ID | LIMIT | IDENTITY_UNVERIFIED | Chưa xác nhận được danh tính bên liên hệ. |
| NO_TEXT | LIMIT | TEXT_MISSING | Chưa đọc được phần chữ trên trang. |
| PROPOSE | STATUS | CANDIDATE | Bạn có muốn xác nhận cách hiểu này không? |
| SAVED | STATUS | COMMITTED | Đã lưu lựa chọn trong lượt này. |
| RETRACT | STATUS | RETRACTED | Đã bỏ dữ kiện khỏi hướng dẫn hiện tại. |
| UNKNOWN | STATUS | UNCLEAR | Chưa rõ ý bạn. Hãy chọn một mục hoặc bỏ qua. |
| SENSITIVE | STATUS | SENSITIVE | Đừng nhập bí mật ở đây. Chỉ cần chọn tình trạng. |
| STALE | STATUS | STALE | Phiên vừa thay đổi. Hãy tải lại trước khi gửi. |
| SAVE_FAILED | STATUS | DB_WRITE_FAILED | Chưa lưu được lựa chọn. Bạn có thể thử lại. |
| REVOKED | STATUS | REVOKED | Nguồn từng được dùng đã bị rút. Hướng dẫn đã được thay thế. |
| TIMEOUT | STATUS | TIMEOUT | Phần giải thích bổ sung đã quá hạn. Hướng dẫn chính vẫn có sẵn. |
| STOP | STATUS | STOPPED | Đã dừng hỏi. Bạn vẫn có thể đọc cảnh báo ban đầu. |
| NO_SCORE | STATUS | NO_P1 | Chưa đánh giá được trang. Hãy thử lại sau. |
| SAFE_BASE | STATUS | BASE_ONLY | Đang dùng hướng dẫn cơ bản. |

## 3. Đoạn hội thoại nghiệm thu

**Ca giao hàng.** Người dùng mở mục bổ sung và chọn Q13_PARTIAL. Agent chỉ hỏi xác nhận lựa chọn, không hỏi số tiền. Sau commit mới đưa lời khuyên.

> Bạn cho biết đã trả một phần. Tạm dừng khoản tiếp theo và kiểm tra lại giao dịch. Trang có yêu cầu nộp phí giao lại [E02]. Chưa xác nhận được danh tính bên liên hệ.

**Ca chỉ tải ứng dụng.** Sau Q15=DOWNLOADED, giữ hành động STOP_INSTALL. Không nói đã cài đặt.

> Bạn cho biết chỉ mới tải về. Đừng mở tệp để cài. Hãy đối chiếu nguồn ứng dụng qua kênh phát hành chính thức.

**Ca sửa trước chốt.** Người dùng sửa PAID=PARTIAL thành NOT_DONE. Trình bày lại chỉ dẫn trước thanh toán và bỏ câu “đã trả một phần”. Nếu sửa thất bại, chỉ báo chưa lưu và giữ bản đã xác nhận trước đó có nhãn “Dữ liệu đã lưu trước lần sửa”.

**Ca bí mật.** Nhận chuỗi nghi có mã thật thì không echo, không gọi provider, không lưu nội dung.

> Đừng nhập bí mật ở đây. Chỉ cần chọn tình trạng.

**Ca mất nguồn.** Hiển thị đúng mẫu hành động độc lập và trạng thái, không dẫn nguồn đã rút. Tải lại không phát âm lặp thông báo cho cùng sự kiện.
