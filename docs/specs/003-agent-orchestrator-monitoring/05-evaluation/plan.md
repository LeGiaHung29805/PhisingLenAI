# 05 · Đánh giá và quyết định thử

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận ca riêng, nhãn khóa, corpus theo thời điểm, danh sách biến thể, manifest và trace đã lọc. Trả phiếu có tử, mẫu, coverage, CI95 và quyết định. Dựng runner ngoại tuyến bằng log tổng hợp.

Luôn đưa LOCAL_ONLY làm mốc chi phí. So cùng bộ quyền, phiên bản và tình huống. Không cho phép V1 có thêm dữ liệu so với mẫu đối chứng.

## Nơi triển khai

Bắt đầu trong [eval/agents](../../../../eval/agents/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `eval/agents/split.py` | Chặn giao nhóm gốc, snapshot, kịch bản và đáp án nằm trong index. |
| 2 | `eval/agents/replay.py` | Cấp câu trả lời theo mã câu thực sự hỏi và tách nhãn khỏi runtime. |
| 3 | `eval/agents/metrics.py` | Tính từng chỉ số theo đơn vị và lát, trường thiếu và nhóm cụm. |
| 4 | `eval/agents/efficiency.py` | Đối soát số gửi, chưa rõ, fallback, tỷ lệ tránh gọi và chi phí theo cohort. |
| 5 | `eval/agents/report.py` | Xuất BLOCK trước HOLD trước đề nghị thử, kèm manifest. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_agent_eval.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm E-01, E-02. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `eval/agents/context.py`. Tách labels khỏi dữ liệu đưa cho Agent. Gắn D01–D08 vào phiếu đo với tử số, mẫu số và độ phủ.

## [Đánh giá tiếng Việt](site-eval.md)

Tách bộ nạp đầu vào và oracle, chấm theo ý và bản sửa cuối. Báo từng nhóm và số lỗi trái ý. Không coi kiểm schema là điểm NLP.

## SITE-VI-3.1 · [Bộ đối chứng](website-controls.md)

Vị trí triển khai dự kiến `eval/agents/`. Chạy A/B trên cùng dữ liệu và báo cả số họ độc lập, ca không đủ bằng chứng.
