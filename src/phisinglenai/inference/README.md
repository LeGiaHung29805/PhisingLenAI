# M5 · Suy luận B1 và B3

[Hợp đồng mô hình](../../../docs/specs/training/003-b1-b3-lock/spec.md) · [Điều phối](../orchestrator/README.md) · [Bằng chứng M5](../../../reports/m5-inference.md) · [Quản trị](../api/README.md)

## Điều kiện phục vụ

1. Cài `uv sync --locked --group ml`. Nâng đến [0006](../../../migrations/versions/0006_snapshot_xai.py) và cấp lại quyền runtime. Tách kho model chỉ đọc khỏi repo, web và `SNAPSHOT_ROOT`. Đặt `MODEL_BUNDLE_ROOT` là đường dẫn tuyệt đối. Bỏ trống để tắt. Khởi chạy với `uv run --locked --group ml --env-file .env uvicorn phisinglenai.api.main:app --no-access-log`. Chỉ tài khoản quản lý artifact ghi được vào kho.
2. Mỗi thư mục `<bundle>` chứa `manifest.json` và đúng tệp trọng số của tuyến. [Manifest](bundle.py) dùng JSON UTF-8 chuẩn hóa bằng `encode`, không BOM hoặc newline. Ghim run, revision nguồn và dữ liệu, hash chia tập, hash artifact gốc và trọng số phục vụ, danh sách cột, thư viện, PSL, cách tiền xử lý, hiệu chuẩn và ngưỡng. Kiểm hash trước khi phân tích trọng số. Không đọc pickle trên API, không nhận URI mạng hoặc liên kết tệp. Hash chứng minh toàn vẹn so với bản đã đăng ký. Chủ kho và người duyệt chịu trách nhiệm xác minh nguồn và báo cáo.
3. Chủ dữ liệu đăng ký từng phiên bản riêng trong `app.model_bundle` ở trạng thái DRAFT. Ánh xạ `Manifest.identity(sha256(raw_manifest))` tới `id, mode, artifact_hash, feature_schema, extractor, calibration, artifact_uri` theo thứ tự. `artifact_hash` băm manifest, `calibration` băm JSON hệ số. URI tương đối cố định `<bundle>/manifest.json`. Chỉ quản trị độc lập mới được chuyển sang APPROVED hoặc REVOKED. Mỗi thay đổi nội dung phải có ID mới. API runtime không cấp duyệt, không chép model và không khởi tạo KB.
4. Registry nạp trước các deployment hợp lệ lúc khởi động, kiểm lại thông tin DB khi chấm và khóa lại trước khi ghi P1. Mỗi worker giữ tối đa một gói mỗi tuyến trong cache, kiểm dấu tệp và nạp lại khi gói thay đổi. Tệp thiếu, hỏng, sai schema, sai calibration hoặc DB thu hồi sẽ chặn sử dụng. Trước khi đổi phiên bản phải đặt đủ tệp giống nhau trên mọi worker. RELEASER chỉ đổi con trỏ sau khi kiểm gói. Xem [các API quản trị](../api/README.md).
5. `RESEARCH_ONLY` chỉ dùng tại `test` hoặc `replay` trên hạ tầng cô lập. Dùng DB và tài khoản riêng. Các môi trường khác đòi `RELEASE` có biên bản xác nhận tách nhóm, hai lớp và số đếm đạt ở quốc tế, Việt Nam và toàn tuyến tương ứng. Kiểm `5 TP ≥ 4 (TP + FN)` và `50 FP < FP + TN` trước làm tròn. Người duyệt vẫn phải xác minh độc lập các bằng chứng G2, XAI, lát khó và SLO. Cặp 016 bị chặn phát hành. Không có model mặc định.
6. `ready` đòi khóa OIDC, B1 hợp lệ, KB PUBLISHED còn hạn cùng mục và câu hỏi hợp lệ. `health` và lịch sử độc lập với model. B3 lỗi hoặc hết phần thời gian được chia thì thử B1 khi còn hạn. Không tạo P1 khi không có điểm hợp lệ. Không trộn điểm. Giữ nguyên Gate 2 ở 0,35 / 0,65 / 0,85. Đối chiếu ngưỡng nghiên cứu bằng `>=` riêng. B0 chỉ phát tín hiệu. [M6](../evidence/README.md) kiểm đóng góp và E-ID sau suy luận. Thiếu căn cứ, lỗi giải thích hoặc chuyển tuyến dự phòng thì trả DEGRADED. Chưa có model T01–T07 nên các nhãn vẫn ABSTAIN, P2 vẫn null.

## Định dạng và đối chiếu

- [B1](b1.py) dùng 28 biến float32 và n-gram ký tự 2–5 từ host và path. Hash dương 2²¹, giữ cột đã chọn lúc train, TF-IDF log và chuẩn L2. Chuẩn hóa 28 biến, chặn ±5 rồi nhân 0,12 cho LinearSVC. Extra Trees nhận giá trị gốc. Logistic nhận biên SVM và xác suất lớp 1 của rừng theo đúng thứ tự.
- `linear-forest.bin` có header PLA1, độ rộng và tổng số nút uint32. Tiếp theo là chỉ số cột int32 tăng dần, IDF float32, mean và scale 28 phần tử, hệ số SVM và intercept float64, 401 offset int32 cho 400 cây, rồi các nút gồm chỉ số trái, phải, feature int32 và ngưỡng hoặc xác suất float64. Tất cả little endian. Nút lá có ba chỉ số -1. Bộ nạp kiểm biên, thứ tự, số hữu hạn và chiều.
- [B3](b3.py) nhận 62 cột F07 theo thứ tự A/B/C. `catboost.cbm` phải là mô hình nhị phân với các cột số từ 0 đến 61. Chặn xác suất tại 10⁻⁷ và 1−10⁻⁷ trước logit và Platt.
- [Bộ chuyển đổi 016](../../../scripts/export_m5_016.py) chỉ nhận đúng hai tệp đã kiểm SHA của kernel riêng v1. Chạy một lần ở môi trường ngoại tuyến có sẵn dependency. Tạo thư mục mới ngoài repo. [Bước đóng gói](../../../scripts/pack_m5_016.py) kiểm hash của bản chuyển, hệ số, schema và extractor rồi ghi manifest cho môi trường phục vụ. Không dùng tệp từ người dùng cuối.

## Tái lập 016

`$source` chứa `research016.joblib` và `frozen016.cbm`. `$root` là đường dẫn tuyệt đối chưa tồn tại. `$pilot` chứa riêng ba tệp phát triển `phresh005.parquet`, `intl.npz` và `intl-keys.npz` từ tập riêng phresh-dev và lexical-006. [Chương trình phát lại](../../../eval/ml/replay_016.py) khóa SHA trước khi đọc và chỉ chấm phần validation. `$csv` là tệp mới. Cấp `CONTEXT_TEST_DSN` cho cụm PostgreSQL dùng một lần. Cài frontend và trình duyệt theo [M4](../../../frontend/src/features/assessment/README.md).

```powershell
uv run --no-project --python 3.12 --script scripts/export_m5_016.py $source $root
uv run --locked --group ml python scripts/pack_m5_016.py $root
uv run --locked --group ml python -m eval.ml.replay_016 $root $pilot $csv
$env:M5_REPLAY_ROOT = $root
uv run --locked --group ml pytest -q tests/integration/test_model_replay.py
uv run --locked --group ml pytest -q frontend/tests/test_assessment_browser.py
Remove-Item Env:M5_REPLAY_ROOT
```

`M5_REPLAY_ROOT` chỉ là biến của bộ test riêng. Các ca này đăng ký gói và KB tổng hợp trong DB tạm. Khi bỏ biến, CI chạy mô hình số tối giản và CBM viết tay cho M5 cùng kịch bản M4 chuẩn. Git chỉ giữ mã, tổng hợp và checksum.
