# M6 · Giải thích dự đoán B1/B3 và đối chiếu bản chụp

**Phạm vi** · `feature/xai-snapshot-evidence` từ `develop@f6ab000`. [Kế hoạch](../docs/KE_HOACH_TICH_HOP.md) · [T012 và T031](../docs/specs/002-hax-postgresql-handover/tasks.md) · [Cách tính](../src/phisinglenai/evidence/README.md) · [Giao diện](../frontend/src/features/assessment/README.md)

XAI giúp người xem biết yếu tố nào ảnh hưởng đến kết quả, theo hướng nào và có thể kiểm lại ở đâu. Ví dụ ở một trang mẫu của bộ thử trình duyệt, B3 chấm P1 xấp xỉ 0,8521. Chuỗi truy vấn dài 19 ký tự có đóng góp +2,06. Độ đầy đủ cấu trúc 2/5 có đóng góp −1,36. Đây là các giá trị trên thang nội bộ của mô hình trước khi hiệu chuẩn. E01 cho người đọc kiểm lại số ký tự mà không lộ truy vấn. Hai con số không chứng minh trang lừa đảo và không cộng trực tiếp được vào P1.

## Đối chiếu trọng số thật trên tập phát triển

Dùng lại [cặp Phase 5, run 016 của M5](m5-inference.md) ở chế độ `replay`. [Chương trình đánh giá](../eval/xai/replay_016.py) ghim hash ba tệp, gói, hiệu chuẩn và ngưỡng. Không huấn luyện, chọn lại ngưỡng hay mở test cuối. [Kết quả tổng hợp](m6-pilot-016.json) ghi revision, split hash và sai số. Mỗi mô hình chỉ chấm những dòng đủ đầu vào.

| Kiểm tra | B1 | B3 |
|---|---:|---:|
| Lượt validation | 1.554 | 1.543 |
| TP / FP / TN / FN ở ngưỡng đã khóa | 490 / 9 / 932 / 123 | 501 / 12 / 920 / 110 |
| Chênh lệch P1 lớn nhất so với bộ suy luận | 0 | 0 |
| Sai số cộng lớn nhất, yêu cầu dưới 0,001 | 7,11 × 10⁻¹⁵ | 1,16 × 10⁻¹⁴ |
| p95 tính điểm và XAI từ vector trên máy thử | 62,37 ms | 17,72 ms |

B1 kiểm riêng LinearSVC và ExtraTrees. Sai số lớn nhất lần lượt khoảng 3,55 × 10⁻¹⁵ và 4,44 × 10⁻¹⁶. [Kiểm thử độc lập](../tests/unit/test_snapshot_xai.py) so thuật toán cây với toàn bộ hoán vị trong một mô hình nhỏ có nhiều lần tách trên cùng một biến. B3 đối chiếu TreeSHAP với đầu ra thô CatBoost và kiểm bước hiệu chuẩn Platt. Toàn bộ 3.097 lượt giữ nguyên quyết định, trong đó có các trường hợp cảnh báo nhầm. Các vector không kèm bản chụp nên không dùng tập này để tính tỷ lệ E-ID.

## Đối chiếu nguồn qua API

[Phát lại HTTP](../tests/integration/test_model_replay.py) trên PostgreSQL 16 và 18 với cùng 12 đầu vào tổng hợp cho mỗi mô hình thật. Mỗi đầu vào được tạo, gửi lại cùng khóa và đọc lại theo chủ. Đối chiếu số đo với vector tham chiếu, mã bản chụp, hash gói, phiên bản và bản ghi PostgreSQL. Mỗi DB có đúng 24 kết quả, 24 snapshot và 24 khóa hoàn tất. Tính một lần cho mỗi cặp mẫu và mô hình.

| Phép đo | B1 | B3 |
|---|---:|---:|
| Lượt có ít nhất một E-ID | 11/12 | 12/12 |
| Cảnh báo HIGH hoặc CRITICAL có ít nhất một đóng góp kèm E-ID | 7/7 | 11/11 |
| Đóng góp có E-ID trên tổng số được hiển thị | 44/54 | 54/60 |
| Quy tắc khớp có E-ID, có thể dùng chung với đóng góp | 3/3 | 10/10 |
| Số E-ID đã kiểm trên tổng số phát ra | 44/44 | 64/64 |
| Sai lệch lớn nhất giữa P1 đọc lại và tham chiếu | 6,67 × 10⁻¹⁶ | 4,45 × 10⁻¹⁶ |

Một mẫu B1 trùng mốc nên không có đóng góp khác 0. Có 10 nhóm ký tự đã băm và 6 trường hợp không có mẫu số để đo tỷ lệ. Hệ thống nêu lý do và không gán E-ID cho 16 trường hợp này. Mẫu có quy tắc B0 tách riêng với thứ tự năm đóng góp. Chưa đo độ trung thực của cách diễn đạt qua thẩm định độc lập của con người.

## Từ trình duyệt tới kết quả

[Bài thử](../frontend/tests/browser.mjs) dùng React, HTTPS cục bộ, phiên thử OIDC, hai worker Uvicorn và PostgreSQL riêng. Sau đăng nhập, đo từ lúc bắt đầu bấm **Kiểm tra** tới khi tiêu đề biểu đồ xuất hiện với dữ liệu đã qua xác thực. Mỗi tuyến và DB có 20 lượt dùng khóa mới, 10 lượt Chromium 1440 px và 10 lượt Firefox 390 px. p95 theo hạng gần nhất là quan sát thứ 19 trong 20 giá trị tăng dần.

| PostgreSQL | B1 p95 | B3 p95 |
|---|---:|---:|
| 16 | 168 ms | 218 ms |
| 18 | 228 ms | 244 ms |

Đây là phép đo cục bộ đơn luồng với trang mẫu nhỏ, gồm cả chi phí tự động hóa thao tác. Không suy ra tốc độ khi nhiều người dùng đồng thời. Trình duyệt kiểm tra hướng đóng góp, cùng trục 0, chuyển tiêu điểm tới đúng E-ID, tải lại, không lộ dữ liệu và axe. Hai phản hồi được mô phỏng riêng để kiểm tra giao diện khi phép cộng sai hoặc mã bản chụp không khớp.

## Kiểm thử và tái lập

1. Dùng [hướng dẫn M5](../src/phisinglenai/inference/README.md) cho môi trường khóa phiên bản, PostgreSQL tạm, gói riêng đã kiểm và tập pilot. Nâng DB đến [0006](../migrations/versions/0006_snapshot_xai.py), cấp lại quyền. Không dùng DB đang phục vụ. Các bài thử trình duyệt cần cài Chromium và Firefox theo M4.
2. Chạy bộ kiểm thử thông thường với `uv run --locked --group ml pytest`, `npm --prefix frontend run test:api`, `npm --prefix frontend run typecheck`, `npm --prefix frontend run build` và các kiểm tra Workbench trong [CI](../.github/workflows/checks.yml). CI dùng gói số và CBM viết tay. Không đưa mô hình hoặc dữ liệu riêng lên GitHub.
3. Sau khi đặt `$root` và `$pilot` theo M5, chạy phần đối chiếu riêng. `$output` là tên tệp JSON chưa tồn tại. Đặt `M4_EVIDENCE_DIR` ngoài repo nếu cần giữ ảnh và thời gian trong `browser.json`.

```powershell
uv run --locked --group ml python -m eval.xai.replay_016 $root $pilot $output
$env:M5_REPLAY_ROOT = $root
$env:M6_TIMING = '1'
uv run --locked --group ml pytest -q -s tests/integration/test_model_replay.py
uv run --locked --group ml pytest -q frontend/tests/test_assessment_browser.py
Remove-Item Env:M6_TIMING
Remove-Item Env:M5_REPLAY_ROOT
```

[Kiểm thử lỗi](../tests/integration/test_snapshot_evidence.py) bao gồm chuyển từ B3 sang B1, timeout, hoàn tất muộn, sai snapshot, sai tổng, sai hệ số, rò dữ liệu, gửi lặp, cách ly tài khoản và lô. [Phục hồi](../tests/integration/test_assessment_persistence.py) đối chiếu cả dữ liệu cũ lẫn phép tính đã chốt. Khi quay lui, dừng ghi, bảo toàn dữ liệu mới và phục hồi bản sao đã kiểm chứng trong DB riêng theo [quy trình lưu trữ](../src/phisinglenai/persistence/README.md).

**Giới hạn phát hành.** Hoàn thành phần tích hợp T012. T031 và G2 vẫn mở. B1 thiếu một TP ở ngưỡng khóa của pilot và ECE vượt 0,05. Chưa có xác nhận độc lập đủ hai lớp cho các tuyến và dữ liệu Việt Nam, đánh giá chuyên gia hoặc kiểm thử tải nghiệm thu. Gói 016 vẫn là `RESEARCH_ONLY`. T01–T07 còn `ABSTAIN`. Không bật Agent/RAG hoặc P2.
