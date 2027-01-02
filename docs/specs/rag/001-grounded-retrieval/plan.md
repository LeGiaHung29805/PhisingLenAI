# RAG 001 · Kế hoạch triển khai

[Mục lục](../README.md) · [Spec](spec.md) · [Tasks](tasks.md) · [Báo cáo](report.md)

## Trình tự và phạm vi thay đổi

1. **Tái hiện, đã làm.** Đo lại [EV04](../../../../eval/agents/v1_quality/README.md) trên 29 bản lưu. Tách nhóm hội thoại, số bước thiếu và trần lý thuyết. Kiểm độc lập xếp hạng trên 24 đoạn xác định bằng vị trí và mã băm. Mã mới chỉ dưới [rag_quality](../../../../eval/agents/rag_quality/) và [test](../../../../tests/unit/test_rag_quality.py). Không sửa chỉ mục đang chạy.
2. **Phê duyệt dữ liệu.** Người biên tập đối chiếu từng ý, thiết lập thời hạn và quyền sử dụng. Người kiểm khác chủ biên đối chiếu năm bước. Chốt hồ sơ 02 trước khi chấm. Kiểm cả nguồn phủ định và các nguồn sao chép. Nếu chưa được cấp quyền, vẫn chỉ chạy thử ngoại tuyến.
3. **Thu thập ca kín song song.** Người khác nhóm phát triển lập 240 cặp dương và 300 ca không có câu trả lời, giữ đáp án riêng. Nghiệm thu chéo và ký mã băm trước khi giao đầu vào. Không dùng bộ công khai để ước lượng khả năng tổng quát.
4. **Chạy đối chứng.** Triển khai adapter sau điểm lấy dữ kiện của M9, trước phần dựng câu. Ban đầu chỉ so ngầm. Cùng người dùng giả, cùng release, cùng giới hạn top 5. Tách chi phí phân tích, tìm, kiểm lại, dựng câu. Chưa đưa Gemini vào đường mặc định.
5. **Tích hợp có điều kiện.** Thêm hợp đồng cho bước, đoạn và biên nhận, kiểm quyền sau render. Bắt đầu với cờ tắt. Khi mọi SC đạt và được duyệt mới cho phép thử hạn chế. Cấu hình dùng release trước đó phải qua kiểm tra thời hạn và thu hồi hiện hành.

## Bản đồ mã nguồn

| Điểm chạm | Trách nhiệm khi triển khai | Điều phải giữ |
|---|---|---|
| [M8](../../../../src/phisinglenai/knowledge/service.py), [collection](../../../../src/phisinglenai/knowledge/collection.py) | Trạng thái nguồn, cấp quyền từng mục, gắn hash, biên nhận thu hồi | Luồng duyệt tách vai, khóa lặp |
| [M9](../../../../src/phisinglenai/knowledge/retrieval.py) | Lấy dữ kiện và khóa phiên tại select, kiểm lại tại resolve | Không trộn phiên, epoch, KB, phiên bản câu |
| [Tìm kiếm thử](../../../../src/phisinglenai/knowledge/hybrid.py), [adapter embedding](../../../../src/phisinglenai/knowledge/embedding_provider.py) | Tách giao diện lấy danh sách ID khỏi thao tác cấp quyền | Chỉ dùng tín hiệu gợi ý, không tái sử dụng ma trận giả cho kho thật |
| [Bộ chọn](../../../../src/phisinglenai/agents/selection.py), [Mira](../../../../src/phisinglenai/agents/mira.py), [lời khuyên](../../../../src/phisinglenai/agents/advice.py) | Ưu tiên khẩn, chọn câu, tạo biên nhận các ý đã hiện | Hành động và E-ID bất biến khi diễn giải |
| [Giao diện xác minh](../../../../frontend/src/features/verification/), [Admin](../../../../frontend/src/features/admin/) | Hiển thị căn cứ đã lọc và kết quả mất quyền | Không đưa log nội bộ vào câu người dùng |
| [Hồ sơ V1](../../../../v1/overlay/src/phisinglenai/agents/reference_review.py) | Đối chiếu năm thay đổi. Dùng bản tham chiếu để đề xuất sổ 02 | Không thay đổi evaluator 01 hoặc chuyển hồ sơ duyệt thành bản phát hành |

## Cách chọn ứng viên

Khóa cấu hình trước lô kín. Nếu quyền hoặc an toàn trượt thì loại ngay. Trong nhóm còn lại chọn phương án đạt SC02 và SC03, so chỉ số thấp nhất theo miền, sau đó p95 và chi phí. Hai ứng viên chưa phân biệt được bằng khoảng tin cậy thì giữ cách ít phụ thuộc hơn. Không chọn kiến trúc chỉ vì có điểm cao nhất trên 72 câu phát triển.

**Bàn giao** · Có mã phiên bản, băm nguồn, bộ câu, tham số, chương trình chấm, bảng lỗi theo ca và cách tái lập. Tách trạng thái “có thể chạy”, “đã đối chiếu bằng máy”, “đã duyệt nghiệp vụ” và “được phép phát hành”.
