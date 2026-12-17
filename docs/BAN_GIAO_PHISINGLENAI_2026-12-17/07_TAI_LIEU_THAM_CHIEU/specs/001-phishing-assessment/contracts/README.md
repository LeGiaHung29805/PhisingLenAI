> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Hợp đồng tích hợp

[OpenAPI v4.1](../../../docs/specs/v4.1/ENG02_OpenAPI_v4.1.json) là hợp đồng thiết kế. Đường dẫn dưới `/api/v1/phishing/` phục vụ health, ready, analyze, analyze/batch, assessments, verify và feedback. Nhóm `/api/v1/admin/` phục vụ tra trace, review/publish tri thức, promote mô hình và rollback. Nhóm `/api/v1/context/` cung cấp thẻ tư vấn và quyết định ngữ cảnh.

Hiện có thể gọi `GET /api/v1/phishing/health` để nhận HTTP 200 và `{"status":"ok"}`. Khi bổ sung route, dùng operation tương ứng trong JSON để chọn method, request, response và lỗi. Với route đánh giá, kiểm quyền trước khi trả lại kết quả idempotent. Client chỉ hiển thị điểm sau khi backend đã ghi P1.
