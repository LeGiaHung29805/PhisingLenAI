# Checklist chất lượng đặc tả Mira

**Ngày rà** 31/12/2026 · [Đặc tả 005](../spec.md) · [Đối chiếu](../research.md)

## Chất lượng nội dung

- [x] Đặc tả chính mô tả hành vi. Hợp đồng kỹ thuật tách riêng.
- [x] Nêu giá trị đối với người nhận liên kết và người biên tập.
- [x] Có tình huống bằng tiếng Việt cho người đọc nghiệp vụ.
- [x] Đủ kịch bản, yêu cầu, thực thể, tiêu chí và giả định.

## Độ đầy đủ

- [x] Không còn chỗ trống yêu cầu làm rõ.
- [x] Mỗi yêu cầu có kết quả quan sát được.
- [x] Có ngưỡng, mẫu số và cách đo.
- [x] Tiêu chí chính không phụ thuộc lựa chọn ngăn xếp kỹ thuật.
- [x] Có tình huống chấp nhận theo từng mục tiêu người dùng.
- [x] Có tình huống biên về chủ thể, mất mạng, sửa, xóa và thu hồi nguồn.
- [x] Nêu giới hạn áp dụng, dữ liệu và hành động không được phép.
- [x] Nêu phụ thuộc vào phiên, chính sách, quyền và phiên bản nội dung.

## Sẵn sàng lập kế hoạch

- [x] FR01–12 dẫn tới A01–24.
- [x] Luồng hỏi, dừng, hướng dẫn và quản trị có phép kiểm độc lập.
- [x] SC01–05 gắn với chuẩn nghiệm thu đo được.
- [x] Phân biệt hiện trạng, phần tham khảo và thay đổi đề xuất.

## Cách kiểm lại

Từ thư mục gốc chạy `python docs/specs/005-mira-agent/validate.py` với Python 3.11 trở lên. Kiểm tra các tệp cục bộ, không cần mạng, không gọi mô hình. Liên kết tham chiếu GitHub được kiểm tra đường dẫn theo cây Git tại thời điểm biên soạn. Các ô trên đánh giá độ đầy đủ của tài liệu. [Nghiệm thu ứng dụng](../07-evaluation/spec.md), cấp quyền xuất bản nguồn, thử người dùng và phát hành là các bước riêng chưa thực hiện.

Chạy thêm `python -X utf8 docs/specs/005-mira-agent/05-knowledge/06-tests/check.py` để kiểm các quyết định đối chiếu. Xem [phạm vi kiểm](../05-knowledge/06-tests/spec.md) trước khi báo số liệu.
