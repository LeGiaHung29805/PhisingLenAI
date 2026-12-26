# VN-DIALOGUE-2 · Từ địa phương và cách giữ đúng ý qua nhiều lượt

[Kho nền 48 trạng thái](dialogue.md) · [Bản bổ sung khóa trước đo](dialogue-regional.json) · [Bổ sung sau khi đọc lỗi](dialogue-review.json) · [26 lượt trước và sau sửa](../05-evaluation/no_llm/v2/regression.md) · [Đánh giá](../05-evaluation/no_llm/v2/README.md)

## 1. Phạm vi và thứ tự

VN-DIALOGUE-2 mở rộng bộ nhận diện. Giữ 24 câu phân biệt, 48 trạng thái và mẫu hành động của [bản gốc](dialogue-kb.json) để đo riêng thay đổi ở cách hiểu. Thêm 399 cụm gợi ý vào 224 cụm cũ, 67 cụm nhận chủ đề, 52 mục thay thế khai báo, 44 cách nhờ nhắc lại, 14 cách rút ý, 21 chỉ dấu lời dẫn, 24 chỉ dấu chưa rõ, 5 mẫu chặn. Một số mục ghi đè hoặc trùng sau chuẩn hóa. Không cộng thành số cách nói độc lập. Sau hợp nhất còn 124 khóa thay thế trước khi gộp chuỗi không dấu.

Trong [tham chiếu V2](../05-evaluation/no_llm/v2/candidate.py), đầu vào mỗi lần là một câu. Chỉ giữ nhóm, hai ý, vị trí vừa đổi và cờ tạm ngừng. Mã nằm trong spec, không có kết nối DB hay dịch vụ. Sản phẩm cần áp dụng thêm [hợp đồng xác nhận](context-db.md) và [giới hạn câu hỏi](../02-agent-rules-risk/spec.md). Chưa xuất bản các mục này.

1. Kiểm đầu vào gốc trước khi thay từ. Chặn dữ liệu nhạy cảm theo chính sách, không lặp lại mã. Bản tham chiếu chặn cả chữ số, cần đo chặn nhầm trên các câu có số lượng và thời điểm trước khi áp dụng. Câu chặn không xóa ý trước.
2. Giữ bản NFC có dấu trong RAM. Tách động từ điều khiển khỏi từ chủ đề. Chỉ sau đó mới tìm gần theo kênh không dấu. “Rút lại” là thao tác hội thoại, “rút lãi” thuộc đầu tư. “rut lai” chưa đủ ý thì hỏi lại, không chuyển nhóm. “Chuyển của tôi” không được cắt thành “chuyện của tôi”.
3. Nhận diện mục đích và người nói trước khi gắn hành động. Lời trích, giả định, đọc báo, chuyện hồ sơ khác không tạo dữ kiện. Câu mơ hồ tạm ngừng dùng ngữ cảnh cũ. Khi đã chuyển nhóm, không kế thừa cả hai ô từ nhóm cũ. Nếu có hơn một vai hoặc nhiều đối tượng cùng nhóm mà không tách được, cần xác nhận phạm vi. Bộ luật hiện tại chỉ dùng dấu hiệu câu, chưa có mô hình liên kết tất cả các vai.
4. Chọn cụm dài nhất trong các cụm lồng nhau. Nếu cùng ô có hai giá trị trái nhau, hỏi lại. Giữ ý khác ô khi sửa. Rút chỉ bỏ ô mới nhất khi đích rõ, không hồi sinh ý cũ. Sau thao tác đổi đồng thời hai ô, yêu cầu chỉ rõ ô cần rút. Khi gắn với hệ thống thật, đối chiếu turn đích và head trước ghi. Bản thử chỉ mô phỏng rút ý cuối, chưa hỗ trợ rút tùy ý theo ID.
5. Dựng câu theo mã đã xác nhận và nguồn còn quyền. Không dùng câu địa phương để dự đoán nơi ở, địa vị, độ tin cậy hoặc điểm rủi ro. Không lưu văn bản vào trace. Tách lỗi chủ thể, lệch nhóm, sai phủ định, bỏ sót và câu sai mẫu theo mã tổng hợp. Mọi nhánh trong phép đo dùng 0 LLM.

## 2. Cụm từ có thể đổi nghĩa sau khi bỏ dấu

| Tín hiệu | Ý cần phân biệt | Khi thiếu dữ kiện |
|---|---|---|
| Mạ, má, u, tía, ổng | Người đứng tên hay người kể lại | “Ai là người đứng tên khoản này?” |
| Răng chừ, chừ làm chi, mần sao | Muốn biết bước tiếp theo hoặc đang hỏi nguyên nhân | Dùng lại ý hợp lệ, không tạo sự kiện mới |
| Chưa thấy đồng mô, có chơi đâu | Phủ định ở cuối vế, khác câu hỏi địa điểm | “Bạn đã thực sự tham gia đợt đó chưa?” |
| Bấm máy từ xa, cho bấm thay | Đã cho quyền hay chỉ nhìn thấy lời mời | “Bạn đã bấm cho phép hay vừa thấy yêu cầu?” |
| Gửi vô số khác, đổi tên nhận | Đổi người hưởng hay đổi người chat | “Họ đổi nơi nhận tiền hay chỉ đổi người nhắn?” |
| Học bạ mình, ba mình | Tên giấy tờ hay quan hệ gia đình | Chỉ gắn chủ thể sau khi phân giải cụm danh từ |
| Sạp và sắp, ban tổ chức và bạn tớ | Tên nơi chốn hoặc tổ chức bị nhầm thành ý định hoặc lời kể | Giữ dấu và biên từ của cả cụm |
| Nêu và nếu, gọi hỏi họ và hỏi hộ | Nhắc lại, điều kiện, trực tiếp xác minh và kể thay | Ưu tiên câu hỏi chỉ rõ người làm |
| Dồi và đổi, gòi và gói, tớ và tờ | Từ kết câu, đổi người nhận, kiện hàng và giấy tờ | Không dùng thay thế toàn cục sau bỏ dấu |

## 3. Bổ sung riêng sau đánh giá

[Phiên bản REVIEW](../05-evaluation/no_llm/v2/review.py) thêm tầng phân biệt học, dịch, tập huấn, trích từ truyện hoặc giải nghĩa câu, cùng các phủ định về việc đã nói. Phân biệt “đã cài tệp vừa tải” với “mới tải”, khắc phục các va chạm dấu trong bảng và mở rộng câu nhờ nhắc lại. Không thay hash V2. Các tình huống đã xem chỉ còn giá trị hồi quy.

| Nhóm | Câu bổ sung để kiểm khi triển khai | Điều cần giữ trong câu trả lời |
|---|---|---|
| BANK | “Em đọc hộ dòng thông báo, tiền trong tài khoản của em không đổi.” | Không nhận giao dịch trong văn bản là của người đọc |
| DELIVERY | “Sạp em nhận chung, riêng thùng đồ khô vừa đối lại mã.” | Chỉ cập nhật kiện đã xác định, không gán cho cả lô |
| PUBLIC | “App đã cài, song quyền đó em chưa bật.” | Tách cài đặt và quyền, không suy ra quyền đã bật |
| JOB | “Người nhắn thay ca, nơi nhận tiền vẫn vậy.” | Không suy ra đổi tài khoản từ người gửi mới |
| SHOP | “Món trả sau còn chờ, món đầu về ví rồi.” | Chỉ xác nhận phần thực về, hỏi món nào khi cần |
| SOCIAL | “Ban tổ chức có nhờ, còn máy nhận đăng nhập em không biết.” | Lời nhờ có thật không xác nhận thiết bị |
| EDU | “Mẹ ký đơn, em là người có tên trên giấy.” | Tách người ký, chủ giấy và người nộp |
| TRAVEL | “Tui gọi hỏi họ chuyện cọc, họ chỉ xác nhận phòng.” | Giữ trạng thái phòng, để trống xác minh cọc |
| INVEST | “Tôi đang dịch điều khoản rút lãi cho lớp.” | Không tạo khoản rút hoặc khoản phí |
| LOAN | “Tía đứng tên, tui chỉ cầm điện thoại nghe.” | Tách người nhận cuộc gọi khỏi chủ khoản vay |
| REWARD | “Hồi hội chợ có dự, đợt trên tin không dự.” | Chốt đợt đang được hỏi trước khi ghép |
| RECOVERY | “Đang tìm hiểu tình huống người khác trả phí chuộc tiền.” | Không hướng dẫn như thể người đọc đã mất thêm phí |

Đây là yêu cầu thiết kế cho những tình huống khó, chưa chấm tự động bảng này. Đo riêng câu kết hợp ý học thuật và việc thật, ví dụ người dùng vừa đọc cảnh báo vừa nói mình đã chuyển khoản. Chặn toàn câu có thể bỏ sót nhu cầu khẩn. Bản kế tiếp cần tách từng vế, gỡ mệnh đề không thuộc chủ rồi xác nhận vế còn lại. Không tự thay đổi quyền, tạo giao dịch, hoặc gọi LLM để lấp ý thiếu.
