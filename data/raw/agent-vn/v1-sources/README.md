# 29 bản chụp HTML dùng kiểm chứng RAG của Agent V1

[Hướng dẫn chạy EV04](../../../../eval/agents/v1_quality/README.md) · [Đặc tả nguồn](../../../../docs/specs/005-agent-evaluation/04-knowledge-rag/spec.md) · [SHA-256 của từng tệp nén](SHA256SUMS)

Kho lưu đúng 29 tệp `<id>.html.gz` đã thu thập ngày 27 và 29/12/2026 theo UTC. Tổng dung lượng nén là 1.181.356 byte. Sau khi giải nén có 5.808.317 byte HTML. Git lưu trực tiếp các tệp nhị phân này. Không cần Git LFS, tài khoản dịch vụ hoặc bản sao từ máy khác.

| Nhóm | Số tệp | Tra URL gốc, tiêu đề, thời điểm lấy và mã băm HTML |
|---|---:|---|
| A01–A16 | 16 | [sources.json](../../../../src/phisinglenai/agents/vn_scope8/sources.json), danh sách `sources` |
| VN81-B2, C0, D0, D4, G3, S2 | 6 | [additions.json](../../../../src/phisinglenai/agents/vn_scope81/additions.json), danh sách `sources` |
| mbsfee, secfees, secreview, vcbf, vnaccount, vncase, vndak | 7 | [v1_review.json](../../../../v1/overlay/src/phisinglenai/agents/v1_review.json), bảng `sources` theo ID |

## Kiểm chứng độc lập

Từ thư mục gốc dự án, dùng Python 3.12 hoặc 3.13. Lệnh đầu chỉ cần thư viện chuẩn. Lệnh thứ hai chạy đánh giá đầy đủ ba tiêu chí với kho gốc và cần uv.

```sh
python -B -S -X utf8 -m eval.agents.v1_quality.verify_sources
uv run --locked --inexact python -B -X utf8 -m eval.agents.v1_quality.replay --bundled
```

Để tự kiểm mà không dùng bộ chấm, chạy `sha256sum -c SHA256SUMS` ngay trong thư mục này trên Linux. Với PowerShell, chạy `Get-FileHash -Algorithm SHA256 -LiteralPath ./A01.html.gz` rồi so với dòng A01 trong `SHA256SUMS`. Đây là băm của tệp **nén**. Để kiểm **HTML gốc**, giải nén gzip ra bộ nhớ, so độ dài với `size` và băm SHA-256 trực tiếp trên byte với `payload_sha256` trong bảng nguồn. Không đổi bảng mã hoặc chuẩn hóa xuống dòng trước khi băm.

## Dùng dữ liệu để phát triển RAG

Thí dụ sau dùng Python với môi trường đã cài theo `uv.lock`. Chạy ở gốc repo. [Bộ đọc của V1](../../../../src/phisinglenai/agents/vn_scope8/evidence.py) kiểm từng HTML, loại script và xác minh số khối. Mỗi khối có thể được định vị bằng cặp mã nguồn và số thứ tự bắt đầu từ 0.

```python
from eval.agents.v1_quality.verify_sources import ARCHIVE, sources, verify
from phisinglenai.agents.vn_scope8.evidence import _read

verify()
total = 0
for source_id, meta in sources().items():
    blocks = _read(meta, ARCHIVE)
    total += len(blocks)
    print(source_id, meta["retrieved_utc"], len(blocks))
assert total == 2775
```

2.775 là tổng khối theo bộ đọc đã ghim, có cả nội dung điều hướng và khối lồng nhau. Khi thử tìm kiếm, loại phần không liên quan và giữ ánh xạ về khối gốc. Lưu chỉ mục thử ở `artifacts/runs/`. Giữ [sổ vị trí đáp án](../../../../eval/agents/v1_quality/anchors.json) và nhãn ngoài chỉ mục. Khi thay cách chia đoạn, lưu ấn bản riêng và ánh xạ về vị trí cũ để so sánh.

**Phạm vi sử dụng** · Đây là dữ liệu kiểm thử ở trạng thái `REVIEW_ONLY`. HTML có thể chứa mã phía trình duyệt, trường biểu mẫu, thông tin phiên và địa chỉ IP tại thời điểm tải. Đọc như dữ liệu không tin cậy, không chạy script, không mở thành trang web và không gửi HTML thô vào log, prompt hoặc dịch vụ bên ngoài. Chỉ dùng các đoạn phù hợp đã rà soát. Việc tải được tệp không cấp quyền xuất bản nội dung của từng nguồn làm lời khuyên. Giữ nguyên ấn bản này khi trang gốc thay đổi.
