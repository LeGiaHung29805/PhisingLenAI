# Chấm truy hồi RAG 001

[Đặc tả](../../../docs/specs/rag/001-grounded-retrieval/spec.md) · [Hướng dẫn và bài nộp ngoài](../../../docs/specs/rag/001-grounded-retrieval/quickstart.md) · [Bằng chứng](../../../docs/specs/rag/001-grounded-retrieval/results.json)

Từ gốc repo chạy `uv run --locked python -B -X utf8 -m eval.agents.rag_quality --suite audit --agent`. So sánh sáu cấu hình xếp hạng và chạy EV04 riêng. Thêm `--gate` để kiểm ngưỡng. Kết quả hiện tại còn trượt.

| Bộ | Đầu vào | Đáp án tách riêng | Mục đích |
|---|---|---|---|
| dev | [72 truy vấn](queries.tsv) | [Nhãn](qrels.tsv) | Phát triển |
| challenge | [48 truy vấn](challenge.tsv) | [Nhãn](challenge-qrels.tsv) | Đối chứng gần nghĩa, đã dùng để chỉnh intent |
| audit | [36 truy vấn](audit.tsv) | [Nhãn](audit-qrels.tsv) | Kiểm sau khi khóa intent. Cần bộ kín mới trước khi phát hành |

[Danh sách đoạn](passages.tsv) chứa nguồn, khối, chỉ số câu từ 0, cận phải không bao gồm và SHA-256 đoạn đã chuẩn hóa. [Bộ từ gợi tìm](concepts.tsv) phục vụ thử nghiệm. [Bộ chấm](grade.py) nhận danh sách sau khi xếp hạng, không đưa nhãn vào [bộ tìm](search.py) hoặc [bộ kiểm ý định](intent.py). Chỉ sử dụng ngoại tuyến, không hiển thị bản lưu, không gọi nhà cung cấp.
