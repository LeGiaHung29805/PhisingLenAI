# Huấn luyện mô hình

Từ 015, áp dụng [kiến trúc B1 và B3 đã khóa](../../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch chạy](../../docs/specs/training/003-b1-b3-lock/plan.md). Các lệnh cũ phục vụ tái lập.

Mọi lượt fit mới chạy trong [Kaggle Notebooks trên GPU](../../docs/specs/training/README.md). Các đường dẫn artifact bên dưới tính trong job. Phải lưu đầu ra cần giữ trước khi job kết thúc.

Theo [kế hoạch huấn luyện sáu phase](../KE_HOACH_TRAIN.md) để chọn công việc và điều kiện hoàn thành.

Đặt entry point fit và calibration tại đây. Đọc manifest và split từ pipeline `phisingml/datasets/`, cấu hình từ `phisingml/experiments/`, dùng extractor trong `phisinglenai.features`. Fit preprocessing trên train, hiệu chuẩn trên calibration, chọn ngưỡng bằng validation và dành test cho đánh giá cuối.

Mỗi lần chạy lưu run_id, code revision, dataset revision, split, seed, schema, ngưỡng và artifact liên quan dưới `artifacts/runs/`. Xuất bundle có phiên bản vào `artifacts/models/` để inference kiểm tương thích. Bắt đầu với T013–T015 trong [backlog](../../docs/specs/001-phishing-assessment/tasks.md).

## B1 nghiên cứu lượt 020

[Quy tắc và hàm suy luận](b1_020.py) áp dụng riêng với bundle research020.joblib. Chỉ dùng artifact Kaggle riêng đã đối chiếu SHA-256 trong hyperparameters.json trước khi nạp. Gọi `predict_b1(bundle, urls)` với danh sách URL HTTP(S) gốc để nhận xác suất và quyết định. Hàm kiểm phiên bản quy tắc và extractor, gọi cùng encode như lúc chuẩn bị dữ liệu. B3 vẫn dùng snapshot và URL gốc qua web.extract. Không đưa URL B1 đã đổi vào nhánh B3.

Quy trình tái lập dùng thư mục tạm ngoài repo, metadata và khóa nhóm đã xác minh từ 011. Dùng cùng phiên bản thư viện theo lockfile.

1. Lấy riêng split011.npz từ dataset Kaggle scale-011. Dùng `python -m phisingml.datasets.roots_020 DIR` đọc cột URL theo revision train đã khóa và đối chiếu khóa nhóm, mã băm từng URL. Chỉ giữ gốc không có path trong thư mục tạm.
2. Đặt bản PhiUSIIL và RMIT khớp SHA 017 trong DIR. Chạy `python -m phisingml.datasets.patch_020 DIR external`, sau đó `python -m phisingml.datasets.patch_020 DIR dev`. Chỉ đưa DIR/derived lên Kaggle riêng tư, kiểm manifest và dọn dữ liệu tạm. Dùng lại dataset root-020 đã khóa để phát lại đúng byte.
3. Chạy `python -m phisingml.training.stage_020 DIR/job` để đóng gói. Kiểm metadata trước khi gửi lên Kaggle CPU cho sklearn. Không chạy fit trên máy cá nhân. Giữ bundle trong Kaggle, chỉ nhận kết quả tổng hợp. Xem [spec](../../docs/specs/training/003-b1-b3-lock/spec.md) và [báo cáo](../../reports/kaggle-020.md).

## Kiểm tra chống leakage

Từ gốc repo chạy `python -m phisingml.training.history_082 --check` trước và sau lượt. CI đối chiếu 001–081 và kết quả [082](../../reports/kaggle-082.md). Chỉ tái tạo history.csv khi có lý do sửa hồ sơ lịch sử, rà diff từng dòng.

1. Trước mọi fit, gọi `leakage_guard.check_split` với ID mẫu ổn định, ID thành phần liên thông cuối, danh sách ID kỳ vọng lấy độc lập từ manifest train và bốn vai trò learn, cal, tune, held. Kiểm hai lớp và nhóm của pool ngoài riêng. Lưu proof trả về. Không dùng thứ tự dòng giữa các revision.
2. Fit biến đổi và mô hình trên learn, hiệu chuẩn trên cal. Chọn ngưỡng trên tune rồi gọi `bind_cut` với proof, route gồm tên cấu hình, SHA thực của bundle và calibrator, threshold và budget_per_mille (15 cho 1,5%). Lưu `pin_cut(cut)` độc lập trước khi chấm.
3. Trước held dựng lại proof từ các hàng thực tế, gọi `verify_cut` với pin đã khóa và tham số thực tế. Dừng khi sai. Không tạo pin từ tệp đang kiểm. Ghi một lần dự báo mỗi mẫu mỗi seed cho từng cấu hình.
4. Từ 083 lưu kết quả theo fold tại reports/kaggle-NNN/folds.csv. Cột bắt buộc cho hàng có ngưỡng gồm seed, fold, route, model_sha, calibration_sha, threshold, budget_per_mille, split_sha256 từ proof lúc chấm và cut_sha256 từ pin trước chấm. Đặt cuts.json cạnh CSV theo dạng `{ "<pin>": {"split": <proof>, "cut": <cut>} }`. Xem [kiểm thử](../../tests/unit/test_leakage_082.py). CI kiểm tính nhất quán cho folds.csv có threshold hoặc cut, kể cả thư mục con. Job phải tự gọi guard trước khi học và chấm. CI không phát hiện bằng chứng bị viết lại đồng thời hay job bỏ xuất báo cáo.
