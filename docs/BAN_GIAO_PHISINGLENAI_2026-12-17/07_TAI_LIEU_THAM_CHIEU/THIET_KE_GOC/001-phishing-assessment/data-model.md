> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Thực thể và vòng đời

| Thực thể | Khóa và quan hệ | Ràng buộc nghiệp vụ |
|---|---|---|
| Snapshot | snapshot_id, URL và nguồn đầu vào | `Snapshot.coverage` ghi độ phủ URL/DOM/text cùng lý do hạ cấp |
| Assessment | assessment_id, snapshot_id, trace_id, versions | `Assessment.p1` ghi đúng một lần khi thành công, điểm thuộc [0,1]. Snapshot mới mở lượt mới |
| Evidence | evidence_id, snapshot_id, source, locator, excerpt | `Evidence.locator` dẫn về quan sát trong snapshot đã ghim |
| VerificationSession | session_id, assessment_id, revision, answers | `VerificationSession.answers` giữ nhãn SELF_DECLARED; sửa câu trả lời làm mất hiệu lực lời khuyên phụ thuộc |
| KnowledgeVersion | version, trạng thái duyệt, nội dung và nguồn | `KnowledgeVersion.state` chỉ cho truy xuất phiên bản đã xuất bản còn hiệu lực |
| TrainingRun | run_id, dataset revision, seed, extractor, bundle | `TrainingRun.split` giữ toàn bộ nhóm miền/cụm nội dung trong một tập |

Đây là mô hình nghiệp vụ để thiết kế schema và giao dịch. Bản v4.1 để riêng thiết kế lưu trữ vật lý. Trước PR ghi P1, nhóm cần chọn cơ chế bền vững bảo đảm ràng buộc duy nhất cả khi có hai worker.
