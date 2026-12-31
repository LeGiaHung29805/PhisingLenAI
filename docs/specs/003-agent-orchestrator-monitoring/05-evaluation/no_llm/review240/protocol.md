# Đối chiếu REVIEW với V2 trên lời thoại mới

Khóa tại cây nguồn `b42cd0a337c5` theo [SHA-256 chuẩn LF](freeze.json), bao gồm bộ so mệnh đề của V1. Mỗi ứng viên chỉ nhận lời thoại tuần tự và tín hiệu xóa phiên. Tắt hoàn toàn mô hình và mạng. Cùng phiên bản trình dựng, so đúng chủ đề, mode, tập mã và câu trả lời theo bộ so cũ. Không điều chỉnh điểm hay sửa ứng viên theo đề.

## Lấy mẫu trước khi chấm

- 12 nhóm, mỗi nhóm 20 tình huống viết mới. Mỗi tình huống có hai nhánh đối chứng dài 3–6 lượt, cùng câu hỏi cuối, khác sự kiện hoặc người thực hiện. Đếm một cặp là một đơn vị. Đảo thứ tự ca, giấu tên nhóm và đáp án. Kiểm trùng câu với đề cũ, trùng cặp và gần trùng theo cụm từ. Không dùng kho ứng viên để sinh câu hoặc đáp án.
- Trong mỗi nhóm có bốn tình huống mỗi lối nói giả lập Bắc, Trung, Nam, gõ tắt và phổ thông. Mỗi nhóm chia bốn ô thiết kế P1 giả lập, năm tình huống mỗi ô. Không dùng P1 làm đầu vào, không có website hay điểm ML thực gắn kèm. Đưa vào câu của người khác, lời trích, câu chưa chắc, phủ định, học thuật, đính chính, hội thoại có nhiều vế và lời nhờ nhắc lại.
- Lô này là mô phỏng tách khỏi lịch sử đã dùng để phát triển. Không thể xác nhận độc lập người biên soạn, miền, chiến dịch, nguồn hay Cohen κ của [E2](../../spec.md). Không dùng làm căn cứ duy nhất mở thử. Cần báo rõ mức độ lặp cấu trúc.

## Thước đo đã chọn

Chính là số cặp đúng cả hai câu cuối trên 240. Báo thêm cặp đúng trọn hai nhánh, số hội thoại đúng, độ đúng lượt, kết quả khi xóa lịch sử, số cặp được sửa và thoái lui, tỷ lệ gán sai ở lượt OTHER hoặc CLARIFY hoặc BLOCK và tỷ lệ bỏ sót cập nhật thật. Tách từng nhóm, cách nói và loại nhiễu. Với câu kể hộ còn giữ ý cũ, đo cả lỗi đem hành động sai sang câu cuối. So mã ngoài tập cho phép riêng với thiếu mã. So hai tỷ lệ bằng điểm phần trăm, lấy mẫu lại theo chủ đề 10.000 lần, seed 2407, khoảng percentile 95%. Luôn giữ nguyên cặp và hai phiên bản khi lấy mẫu. Không suy ra độ phủ tiếng Việt toàn dân. Giữ HOLD khi thiếu đánh giá mù hoặc còn gán nhầm. Dữ liệu phát triển sau đánh giá không được nạp vào hai ứng viên.
