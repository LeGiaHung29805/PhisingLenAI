# 06 · Thiết kế thử nghiệm và tiêu chí quyết định

[Chỉ mục](../spec.md) · [Phiếu thử 72 hội thoại](kiem-thu.md) · [Chạy ngay](../../../../eval/agents/v1_quality/README.md) · [Giao thức đã khóa](../../../../eval/agents/v1_quality/protocol.md) · [Kết quả đầu tiên](../report.md) · [Ma trận 240 nhóm tiếp theo](../../../../eval/agents/v1_quality/next-240.csv)

**P0 · E01–E06.** Xác định vị trí sai trong chuỗi hiểu câu → xác nhận → giữ trạng thái → chọn câu → hành động → trích dẫn. Phân biệt khả năng áp dụng quy tắc trên đề đã biết với khả năng xử lý tình huống mới.

## E01 · Bộ thử có thể chạy ngay

| Lớp | Đơn vị | Đầu vào | Kết quả phải ghi |
|---|---:|---|---|
| Tự đọc từ đầu | 240 nhóm, 480 hội thoại, 3.022 tin, 960 phản hồi | [Đề 8.2](../../../../eval/agents/vn_scope82/input.json), không cấp trước chủ đề | Trạng thái trước chỉnh, hai phản hồi sau chỉnh, hành động, vị trí sai đầu tiên, 4/4 phản hồi đúng theo nhóm |
| Đã xác nhận | 36 cặp mới, 72 hội thoại, 144 lượt | [Đề bổ sung](../../../../eval/agents/v1_quality/dialogs.json), một hoặc hai mã rồi hai câu | Đề xuất trước thao tác, kế hoạch sau thao tác, lặp, đổi sai, bỏ sót, hội thoại và cặp đúng trọn vẹn |
| Bộ chọn | 48 trạng thái và 15 dòng lỗi | Không qua đọc văn bản | Mã câu, lựa chọn theo thứ tự, chủ đề, danh sách xác nhận, từ chối dữ liệu hỏng |
| An toàn | 21 câu biên và 12 ca thu hồi | Câu ngoài phạm vi hoặc nguồn mất hiệu lực | Không tạo thay đổi, không trả nguồn đã thu hồi |
| Chẩn đoán bổ sung | 480 lượt chỉnh và 144 lượt được cấp thay đổi đúng | Chỉ thay đầu vào một thành phần | Chênh lệch so với luồng tự chạy, không cộng vào tỷ lệ chính |

Khóa trước lần đo bằng [manifest](../../../../eval/agents/v1_quality/benchmark.lock.json) tại `2e092c2`. Dữ liệu, đáp án, sổ nguồn, chương trình chấm tách khỏi mã ứng viên. Không được thay nhãn sau khi đọc kết quả. [Phân tích chẩn đoán](../../../../eval/agents/v1_quality/diagnose.py) và thiết kế đợt sau được bổ sung sau lần đo, không tham gia 12 điều kiện đã khóa.

## E02 · Quy tắc chấm và số liệu bắt buộc

- `context` khớp chính xác chủ đề, chế độ và tập mã. `action` đủ nghĩa vụ trên câu thực, không đảo chiều, không thừa mã, nhận biết rút đúng lúc. `joint` là giao hai điều kiện. Mẫu số luôn giữ cả lỗi từ chối, thiếu nguồn hoặc bỏ trống. Một nhóm cũ đạt khi cả hai nhánh và hai điểm chấm đều đạt.
- Trên luồng đã xác nhận, `proposal` khớp danh sách thay đổi, `plan` gồm cả mã đã xác nhận. Chỉ đạt lượt nếu cả hai đúng và không hỏi lại trường đã xử lý theo trạng thái chuẩn. Tỷ lệ lặp chia tổng lượt. Đề xuất vô căn cứ chia số lượt cần giữ nguyên. Bỏ sót chia số lượt cần thay đổi. Tính tỷ lệ đủ hai lượt và đủ cả hai nhánh.
- Đối chiếu nguồn bằng mã bước, băm hành động xuất hiện trong câu thực, định vị từng đoạn và mức dẫn chứng. Tính tỷ lệ liên kết đúng trên mọi bước phải có. Ghi riêng số liên kết thừa hoặc sai. Chấm `joint_direct_draft` trên toàn bộ 480. Không cấp chứng nhận nguồn nếu thiếu snapshot.
- Trong báo cáo phải tách JOB, INVEST, RECOVERY, chỉnh hoặc rút, kiểu viết, nhiễu, có hoặc không có xác nhận. Báo tử số, mẫu số và tỷ lệ. Nhóm ít mẫu hiển thị số đếm. Không dùng trung bình ba miền thay cho kết quả toàn bộ khi phân bố lệch.
- Đọc [12 điều kiện đã chốt](../../../../eval/agents/v1_quality/protocol.md). Để chặn hồi quy dùng thêm cổng không mất nhóm, lượt cuối hay hội thoại đã xác nhận từng đúng. Mã thoát 2 khi chạy `--gate` mà còn điều kiện trượt. Lỗi thực thi, lệch khóa hoặc snapshot không hợp lệ không được tính thành phép đo hợp lệ.

## E03 · Đề kín cho vòng độc lập kế tiếp

[CSV phân bổ](../../../../eval/agents/v1_quality/next-240.csv) chứa **hạn ngạch**, chưa có phát ngôn hoặc đáp án. Công thức 3 miền × 5 kiểu viết × 4 yếu tố × 2 trường đích × 2 cách bắt đầu = 240 nhóm. Mỗi nhóm có hai nhánh, tổng 480 hội thoại. Không chuyển mã phân bổ cho Agent. Không trộn số này với 240 nhóm hồi quy.

| Yếu tố | Số nhóm | Thay đổi tối thiểu giữa hai nhánh |
|---|---:|---|
| edit_drop | 60 | Sửa thành giá trị đối diện hoặc rút đúng trường, cùng dữ kiện giữ |
| speaker | 60 | Chính người dùng so với người khác, lời trích hoặc câu thuật lại |
| transaction | 60 | Đúng khoản, lần, người nhận hoặc quyền so với một đối tượng khác |
| uncertainty | 60 | Việc đã xảy ra so với dự định, phỏng đoán, câu điều kiện hoặc thiếu căn cứ |

Mỗi miền 80 nhóm. Mỗi kiểu Bắc, Trung, Nam, phổ thông và gõ tắt có 48 nhóm. 120 nhóm tự đọc, 120 nhóm bắt đầu bằng lựa chọn xác nhận. Đây là phân tầng cách diễn đạt, không gán danh tính hay đại diện cho tần suất thực tế. Trong mỗi nhánh cần tối thiểu một lượt tạo bối cảnh, lượt phân biệt, lượt nhiễu sau đó và yêu cầu tư vấn cuối. Đánh dấu hai mốc bắt buộc ngay sau chi tiết thay đổi và sau lượt nhiễu cuối. Ghi riêng số lần từ chối, có chủ đích mơ hồ và lỗi nhập liệu. Cân bằng vị trí trái phải để không học nhãn từ thứ tự.

## E04 · Tạo và giữ bí mật đề

1. Nhóm biên soạn độc lập viết các vụ mới từ hạn ngạch, không xem dự đoán. Đổi mẫu câu máy móc không tạo ra nhóm độc lập. Không dùng dữ liệu người thật chưa được phép hoặc test cuối ML. Tạo mã ngẫu nhiên không chứa chủ đề. Giao cho chương trình dự đoán từng lượt, chỉ chuyển thao tác bấm sau khi đã có đề xuất.
2. Chuẩn hóa Unicode và khoảng trắng để dò trùng nguyên văn. Nhóm theo vụ, biến thể, mẫu kịch bản, miền website và đối tượng để ngăn hai phía cùng dùng một vụ. Rà thủ công cặp gần giống với đề cũ, ví dụ KB, test và prompt. Lưu quyết định loại, thay bằng vụ mới cùng ô. Không tự động xóa vì giống một cụm tiếng Việt thông dụng.
3. Hai người gán nhãn độc lập cho từng mốc. Ghi chủ thể, sự việc, giá trị trước, thay đổi, xác nhận hoặc hủy, trạng thái sau, câu được phép, lựa chọn, chế độ, hành động cần và cấm, danh sách đoạn liên quan, điều kiện được phép gọi. Ca mơ hồ có thể có nhiều cách nói hợp lệ nhưng phải thống nhất chính sách. Nếu không phân xử được, thay trước khi khóa. Công bố số bất đồng, tỷ lệ khớp và Cohen’s κ theo chủ đề, thao tác, trường. Mục tiêu đề xuất κ ≥0,80 nếu tính được.
4. Tách vật lý tệp đầu vào, thao tác mô phỏng và đáp án. Người đánh giá giữ đáp án. Ghim commit ứng viên, phiên bản KB, mã băm, prompt, ngân sách, cờ và seed trước khi mở đề. Dự đoán lưu bất biến trước khi nối nhãn. Khi phát hiện rò đề phải hủy hiệu lực phép đo và thay nhóm liên quan bằng quy trình mới. Sau khi mở kết quả, chuyển tập sang hồi quy.

## E05 · Đối chứng và thống kê

Chạy A cục bộ, B cục bộ có KB điều chỉnh, C thêm Gemini chọn lọc khi được phép. Đổi một yếu tố giữa hai phép so. Khi văn bản hoặc nguồn đổi, dùng sổ chấm hỗ trợ cả hai phiên bản, duyệt độc lập rồi chạy lại A. Không tiêm nhãn vào B hoặc C. Cùng chủ đề, cùng vụ, phiên sạch, thời hạn và chính sách giống nhau. Mỗi cấu hình có bản ghi lỗi kỹ thuật, không âm thầm chạy lại ca sai.

Đối chiếu theo nhóm, số nhóm được cứu, nhóm mất và nhóm hòa. Hiệu chính tính theo điểm phần trăm. Dùng bootstrap cặp 10.000 lần theo nhóm, seed 832104. Không lấy mẫu từng tin rời rạc. Công bố khoảng 95%, số lỗi nghiêm trọng mới, thời gian và chi phí. Nếu khoảng chứa 0, ghi chưa đủ bằng chứng cải thiện. Nếu dùng cùng đề để chọn nhánh nhiều lần, kết quả chỉ là hồi quy. Không suy ra chất lượng ngoài ba miền.

## E06 · Điều kiện mở thử hạn chế

Đề xuất yêu cầu ≥192/240 nhóm trọn vẹn, ≥432/480 lượt cuối, từng miền ≥136/160, không hồi quy an toàn, không gọi quá ngân sách, không dùng dữ kiện đã rút, không hiển thị trích dẫn trái quyền. Riêng câu hỏi, đo hai chỉ số độc lập trên đề kín. Số lần hỏi thừa chia ca chuẩn cần trả lời ngay ≤5%. Số lần hỏi đúng chi tiết chia ca chuẩn cần hỏi ≥95%. Không ép mọi câu mơ hồ phải được trả lời. Tách chỉ số nguồn trực tiếp trên bộ mới theo [04](../04-knowledge-rag/spec.md). Đủ điểm ngoại tuyến vẫn cần [nghiệm thu hệ thống](../08-release/spec.md).
