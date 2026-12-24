# 07 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **07.1** Lập ma trận operation, role, scope và phân tách người soạn, duyệt, phát hành. Kiểm tại `src/phisinglenai/api/permissions.py`. Đổi role giữa các trang làm mất quyền ngay.
- [ ] **07.2** Cố định snapshot phân trang, kiểm phiếu và lỗi chuẩn. Kiểm tại `src/phisinglenai/api/routes/admin.py`. Cursor khác chủ hoặc bộ lọc bị từ chối.
- [ ] **07.3** Ghi truy cập, thay đổi, từ chối và sự cố audit. Kiểm tại `src/phisinglenai/observability/audit.py`. Không cho xem chi tiết hoặc thao tác đặc quyền nếu không ghi được.
- [ ] **07.4** Dựng bảng lọc, chi tiết, so sánh và focus khi quay lại. Kiểm tại `frontend/src/features/admin/TraceView.tsx`. Hiện rõ trước P1, UNKNOWN, PARTIAL và trống ở 360 px.
- [ ] **07.5** Hiện hàng thiếu khung theo nhóm đủ ngưỡng, diff, nguồn và ca loại. Kiểm tại `frontend/src/features/admin/KnowledgeReview.tsx`. Không hiển thị tổ hợp hiếm hoặc lời khai, cấm tự duyệt.
- [ ] **07.6** Khử định danh, che nhóm nhỏ, giới hạn một lần tải. Kiểm tại `src/phisinglenai/api/routes/exports.py`. Hết hạn hoặc mất quyền giữa lúc tạo và tải thì chặn.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| A-01 | Thử mọi hàng A1 bằng vai cho phép và vai bị cấm qua giao diện lẫn yêu cầu trực tiếp | Quyền đúng ở server. Không cấp thêm quyền khi biết ID. Audit có kết quả cho cả hai |
| A-02 | SUPPORT so hai trace, thử xuất. AUDITOR yêu cầu xuất rồi bị rút quyền trước tải | So trong phạm vi, cấm SUPPORT xuất, chặn tải sau rút quyền, nhóm nhỏ bị che |
| A-03 | Qua ranh giới trang khi có lượt mới. Đổi bộ lọc với cursor cũ, thử 8 ngày, xem tập trống | Không trùng hoặc mất dòng cùng as_of. Cursor sai bị từ chối, 8 ngày trả 422, tập trống khác lỗi |
| A-04 | 20 ca điều tra gồm 5 lỗi trước P1, 5 lỗi nguồn, 5 lỗi LLM, 5 lỗi phiên | Đo U04 từ khi nhận mã đến chọn bước lỗi và phiên bản. Với ca chưa ghim, đáp án là chưa có phiên bản |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX7** Thử đổi nghĩa một lựa chọn sau duyệt. Kiểm cấm phát hành tập đánh giá, không cho mở lời khai từ bảng tổng hợp.

## [Duyệt thẻ và xem lượt gọi](spec.md)

- [ ] **SITE-VI-3** Thêm trace theo revision và kiểm quyền duyệt từng nguồn, không lộ lời khai. Từ chối xuất dữ liệu riêng và kiểm rollback khi mất quyền.

- [ ] **3.1** [Kiểm soát nguồn](../03-knowledge-rag/vn-reference.md) · Thử tách biên tập, duyệt, phát hành và từ chối tự duyệt cùng người dù có nhiều vai.
