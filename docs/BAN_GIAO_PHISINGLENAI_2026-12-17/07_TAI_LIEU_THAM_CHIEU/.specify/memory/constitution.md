> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Nguyên tắc phát triển PhisingLenAI

Phiên bản 1.0.0 · 15/12/2026

1. **Quyết định có thể truy vết.** Mỗi assessment ghi thành công đúng một P1 với định danh snapshot và phiên bản bundle. Xác minh và P2 shadow giữ nguyên P1.
2. **Giải thích có căn cứ.** Evidence tham chiếu nguồn và vị trí trong snapshot. Dữ kiện do người dùng khai mang nhãn SELF_DECLARED. Trace che dữ liệu nhạy cảm.
3. **Thực nghiệm tái lập được.** Manifest ghi phiên bản dữ liệu, nhóm chia tập, seed và extractor. Train và inference dùng chung cách tính đặc trưng.
4. **Hợp đồng đi trước tích hợp.** Thay đổi hành vi công khai đi kèm tiêu chí nghiệm thu, cập nhật đặc tả và kiểm thử thích hợp. UI phân biệt trạng thái chưa có kết quả với điểm rủi ro thấp.

Khi sửa nguyên tắc, ghi lý do, ngày và ảnh hưởng tới spec, kế hoạch hoặc kiểm thử trong cùng pull request.
