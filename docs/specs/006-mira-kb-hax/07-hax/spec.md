# 7. Hiển thị theo 18 HAX và ranh giới giữa USER với Admin

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 7.1. Ba lớp thông tin

| Lớp | Được xem | Không hiển thị |
|---|---|---|
| Người dùng, mặc định | Mức rủi ro bằng chữ, phạm vi đã kiểm, việc cần làm, điều chưa biết, một câu nếu có ích, điều khiển sửa và dừng | Trace, UUID, nhãn nội bộ, tỷ lệ dưới dạng xác suất bị lừa, chi tiết mô hình và giá trị đóng góp thô |
| Người dùng, khi chủ động mở “Vì sao?” hoặc “Xem căn cứ” | Danh sách dấu hiệu bằng tên dễ đọc, trích đoạn đã che, vị trí dễ hiểu, nguồn công khai còn quyền, thời điểm, giới hạn, góp ý đúng mục | Mã nguồn nội bộ, mã snapshot, phiên bản triển khai, raw HTML, prompt, chuỗi tham số, step log. Không ẩn chứng cứ bằng cách xóa nút xem |
| Hỗ trợ và quản trị có quyền | Tra cứu thông qua nghiệp vụ được phép. Trace đầy đủ theo phạm vi đã che, trạng thái thẻ, lý do bỏ câu, phiên bản, điểm kỹ thuật, thời gian, retry, audit | Bí mật, nội dung chat thô, OTP, khóa hoặc dữ liệu hồ sơ khác ngoài phạm vi. Không truy vấn bằng quyền người dùng thông thường |

Ở hai lớp USER, tránh mã cả trong `aria-label`, `title`, tooltip, nút sao chép, dòng lỗi, trạng thái đọc bằng trình đọc màn hình, bản in và nội dung lưu từ UI. Phân biệt tên hiển thị với mã cần thiết trong giao thức. ID điều phối cần cho API có thể nằm trong dữ liệu xử lý của client. Không đưa nhật ký vận hành vào payload người dùng. Kiểm quyền tại backend. Ẩn bằng CSS không phải kiểm soát truy cập.

### 7.2. Bản thay chữ cụ thể

| Hiện tại hoặc dễ gặp | Cách thay đề xuất | Điều kiện chính xác |
|---|---|---|
| `Điểm P1 0,76`, `76%` | “Rủi ro cao. Hãy tạm dừng trước khi tiếp tục.” | Không gọi 76% là xác suất bị lừa. Nếu người dùng yêu cầu con số, giải thích đó là chỉ số của mô hình, không phải tỷ lệ thiệt hại. |
| `B1`, `URL_ONLY` | “Mình mới kiểm tra địa chỉ liên kết, chưa đọc nội dung trang.” | Không nói đã mở website. |
| `B3` | “Mình đã kiểm tra địa chỉ và nội dung bản chụp bạn cung cấp.” | Chỉ khi thực sự dùng cả hai. |
| `HTML_INSUFFICIENT` | “Bản chụp chưa đủ để kiểm tra toàn bộ trang. Kết quả này chỉ dựa vào địa chỉ.” | Chỉ dùng vế sau nếu đúng tuyến thực tế. Không gán thiếu dữ liệu thành an toàn. |
| `E01`, `hostname_length`, mũi tên tăng | “Phần tên máy chủ trong địa chỉ này dài 44 ký tự.” | Chỉ nêu con số thật từ bằng chứng. Muốn nói “bất thường” phải có mốc so sánh được duyệt. |
| `SHAP`, `mốc tham chiếu` | “Dấu hiệu này góp phần làm mức đánh giá tăng. Chỉ riêng dấu hiệu đó chưa đủ kết luận.” | Chỉ nói có hướng tăng giảm khi có attribution hợp lệ. Nếu không có thì mô tả quan sát, không bịa nguyên nhân. |
| `ITEM:...`, `CARD:...` | “Nguồn hướng dẫn” kèm tên tổ chức, tên tài liệu, mục liên quan, thời điểm kiểm và cách mở an toàn | Nếu nguồn chưa công khai hoặc đã thu hồi, bỏ liên kết và nêu giới hạn. Không biến hướng dẫn nội bộ thành trích dẫn cơ quan thật. |
| `T02 · BELOW_THRESHOLD` | “Chưa đủ dấu hiệu để kết luận có mạo danh.” | Không kết luận danh tính thật. Giải thích giới hạn khác với không đánh giá được. |
| `Mã truy vết yêu cầu`, `Mã bản chụp` | “Yêu cầu hỗ trợ” rồi “Tạo mã hỗ trợ” khi có nhu cầu | Mã hỗ trợ phải là bí danh ngẫu nhiên có hạn, không hiện trace gốc hoặc UUID đầy đủ cho USER. |
| `NOT_READY` hoặc lỗi tải danh sách | “Hiện chưa kiểm tra được liên kết này. Bạn có thể thử lại sau hoặc nhờ hỗ trợ.” | Cho biết mục nào đã xử lý, tránh tạo lại cả lô nếu chỉ một mục lỗi. Chỉ hiện nút thử lại nếu lệnh có thể phát lại an toàn. |
| `Gemini chưa bật` | “Mira đang dùng hướng dẫn có sẵn.” | Chỉ hiện khi trạng thái này có ích. Nếu có diễn giải ngoài, người dùng được biết dịch vụ, mục đích, dữ liệu gửi và cách tắt. |

Mẫu trả lời “Vì sao?” gồm **dấu hiệu cụ thể → ảnh hưởng hoặc giới hạn → cách đối chiếu**. Ví dụ với đúng fixture E01 có giá trị 44, “Phần tên máy chủ trong địa chỉ dài 44 ký tự. Dấu hiệu này góp phần làm mức đánh giá tăng, nhưng riêng độ dài chưa đủ để kết luận. Bạn hãy đối chiếu tên miền với trang chính thức mà bạn đã biết.” Nếu không có căn cứ kiểm chứng, nói “Mình chưa có đủ dữ liệu để giải thích dấu hiệu cụ thể.” Không điền mẫu bằng thông tin do LLM tạo.

### 7.3. Ma trận nghiệm thu đủ 18 hướng dẫn

Đối chiếu [kiểm kê G1–G18](../../002-hax-postgresql-handover/prototype-audit.md), [biên bản đã có](../../../../reports/handover-acceptance.md) và [nghiên cứu người dùng](../../../../reports/hax-study-protocol.md). Mỗi dòng là yêu cầu phải kiểm, chưa phải kết luận đã đạt. Ký hiệu P, B, T, E, U trỏ vào [tình huống chạy được](../../../../eval/agents/mira_hax/cases.json). Dòng yêu cầu trình duyệt, DB hoặc người thực cần bằng chứng bổ sung riêng.

| Mã | Kỳ vọng đối với Mira | Tình huống và bằng chứng chấp nhận |
|---|---|---|
| G1 · Nêu khả năng | Nói được Mira kiểm gì và chỉ hướng dẫn, không tự truy cập tài khoản hay xử lý giao dịch | U-result và màn đầu. Người dùng mô tả lại đúng đầu vào và việc Mira không làm. |
| G2 · Nêu giới hạn | Tách điểm thấp, thiếu dữ liệu và không thể phân tích | U-limited, lỗi 503 và B1/B3. Không đưa ra kết luận an toàn hoặc phần trăm bị lừa. |
| G3 · Đúng thời điểm | Hướng dẫn khẩn xuất hiện trước câu hỏi. Không cắt ngang thao tác sửa | P12, P14, B04, B06. Đo thứ tự DOM và thời gian tới lời khuyên đầu. |
| G4 · Sát ngữ cảnh | Câu dựa trên trường thiếu, đúng giao dịch và đổi hành động nếu được trả lời | P01–P18 và B13–B17. Đối chiếu câu, lý do, lựa chọn và hành động tiếp theo. |
| G5 · Đúng chuẩn giao tiếp | Từ ngữ trung tính, không trách nạn nhân, không bắt đọc log | U-result, U-completed và E-SCORE. Người thẩm định đọc từng mẫu và lời dự phòng. |
| G6 · Giảm thiên lệch | Không tăng rủi ro chỉ do tên người, vùng miền, lỗi gõ hoặc người lạ | T03, T05, T30 và cặp đổi giọng cùng nghĩa. So tỷ lệ sai và hỏi lại từng nhóm viết. |
| G7 · Chủ động yêu cầu | Người dùng tìm được trợ giúp mà không mất trạng thái hiện tại | Mở “Vì sao?” và “Tự kiểm tra thêm” khi đủ quyền, trở về đúng câu ban đầu. Kiểm bằng bàn phím. |
| G8 · Từ chối dễ dàng | Phân biệt bỏ qua một câu, dừng hỏi, tắt diễn giải và đóng cửa sổ | B05, B21, B22 và trình duyệt. Không hỏi bù, không gọi ngoài sau khi dừng. |
| G9 · Sửa lỗi | Cho xem trước, sửa, hủy và rút đúng một ý | P01–P04, P06, P08. Kiểm lại DB khi hai tab gửi đồng thời và khi mất phản hồi. |
| G10 · Thu hẹp khi không chắc | Giữ phần chắc chắn, tránh suy diễn ý thiếu, cho phép chọn thủ công | T07, T12, T17, U-limited, B12. Chưa rõ không biến thành NO. |
| G11 · Giải thích được | Mỗi khẳng định có thể mở căn cứ phù hợp bằng tên dễ hiểu | E-SCORE, E-EVIDENCE, E-COVERAGE, E-NEXT. Đối chiếu đúng dấu hiệu khi có nhiều E-ID và thử thu hồi nguồn. |
| G12 · Nhớ tương tác gần đây | Giữ đúng chủ, vụ và lần giao dịch, không lặp thông tin đã xác nhận | P05–P12, B18, B24. Đổi tài khoản, trở lại từ lịch sử, xóa phiên và tải lại. Không rò dữ liệu. |
| G13 · Thích nghi có quyền | Người dùng có thể chọn ngắn hoặc chi tiết, không tự bật ghi nhớ hay đóng góp | T27 và API preferences. Bỏ quyền rồi đăng nhập lại, kiểm không học từ nội dung chat. |
| G14 · Cập nhật thận trọng | Ghim nguồn, bộ câu, phiên bản. Không âm thầm đổi nghĩa giữa phiên | B03, B07–B10 và hai bản phát hành trên DB. Kiểm cache và rollback. |
| G15 · Góp ý theo mục | Cho đánh dấu “Hỏi lại”, “Hiểu nhầm”, “Nguồn chưa đúng”, “Khó hiểu” trên đúng câu hoặc bước | Gửi trùng, sai đối tượng, sai chủ, xóa quyền. Kiểm dedupe và hàng đợi biên tập. |
| G16 · Giải thích tác động | Nói rõ việc xác nhận, sửa hoặc xóa thay đổi gì và phần nào vẫn giữ | P03, P04 và DELETE phiên. Kiểm lời xác nhận không hứa xóa kết quả gốc khi chỉ xóa trao đổi. |
| G17 · Quyền kiểm soát chung | Mời xác minh, diễn giải ngoài, ghi nhớ, đóng góp và mức chi tiết độc lập | Đổi từng tùy chọn ở hai tab, kiểm 409 và đọc lại. Tắt gửi ngoài vẫn dùng cục bộ. |
| G18 · Thông báo thay đổi | Báo ngắn gọn khi nguồn hoặc khả năng thay đổi ảnh hưởng câu trả lời | B07, B08, B10. Khi đang đọc nguồn bị thu hồi, gỡ ngay và thay bằng thông báo có ích. |

### 7.4. Điều kiện nghiệm thu giao diện và hỗ trợ

- Kiểm mọi màn từ nhập, đơn lẻ, danh sách thành công hoặc lỗi một phần, phiên hỏi, đã hoàn thành, nguồn bị thu hồi, lịch sử, lỗi đăng nhập lại và lỗi mất mạng. Bộ chạy hiện dựng bốn dạng React bằng dữ liệu giả. Mở rộng bằng Playwright, cây trợ năng và kiểm trực tiếp trên màn hình rộng 320, 390, 768 và 1440 px. Không chỉ dùng ảnh chụp để kết luận.
- Với USER, chịu lỗi nếu trong nội dung hiển thị có mã thô hoặc thông tin vận hành, kể cả khi mở toàn bộ “chi tiết”. Với vai trò vận hành được cấp, cần mở được chuỗi trace đúng chủ và có lý do truy cập. Thử truy cập sâu sai vai trò phải bị chặn ở API.
- Điều hướng bàn phím có thứ tự, nhóm lựa chọn có legend, nhãn không phụ thuộc màu. Mỗi lần cập nhật chỉ thông báo thay đổi ngắn qua live region. Chuyển tiêu điểm tới bản xem trước khi cần và trả về lựa chọn khi hủy. Không tự cuộn khỏi cảnh báo khẩn. Không đòi người dùng dán mã kỹ thuật để tiếp tục.
- Đo với người chưa biết hệ thống. Khóa trước nhiệm vụ “nêu việc cần làm”, “nói phần chưa kiểm tra”, “sửa thông tin”, “dừng hỏi”, “mở căn cứ”, “liên hệ hỗ trợ”. Ghi tỷ lệ đúng, thời gian, yêu cầu trợ giúp và lỗi nguy hiểm. Mục tiêu đề xuất ≥90% hoàn thành độc lập từng nhiệm vụ và 0 tác vụ nguy hiểm do hiểu sai. Báo cỡ mẫu, khoảng tin cậy và các trường hợp khó. Chưa có người dùng thật thì để trạng thái chưa kiểm chứng.
