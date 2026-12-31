# Kế hoạch huấn luyện PhisingLenAI

**Quyết định sau lượt 014** · [Training 003](../docs/specs/training/003-b1-b3-lock/spec.md) khóa B1 LinearSVC + Extra Trees và B3 CatBoost F07. Các mục thử thuật toán và chọn biến bên dưới ghi quá trình nghiên cứu. Từ 015 theo [kế hoạch đã chốt](../docs/specs/training/003-b1-b3-lock/plan.md). Mục tiêu recall ≥ 80% và FPR < 2%, báo riêng mốc ≤ 1%. G2 chưa đạt, test đóng.

Từ lượt 005, áp dụng [quy định Kaggle Notebooks](../docs/specs/training/README.md) cho cả sáu phase. Chạy các lệnh xử lý dataset và train trong job GPU hoặc phiên đối chứng CPU riêng trên Kaggle. Ưu tiên dữ liệu trên Kaggle. Khi cần chuyển dữ liệu, kiểm checksum và dọn file tạm sau khi tải lên riêng tư.

**Lượt 002 · 20/12/2026** — Đã chạy [baseline](../reports/baseline.md), [ablation](../reports/p04-ablation.md) và [tuning](../reports/p05-selection.md) trên 6/56 tệp train. Xem [nhật ký tiếp nối](../docs/next_turn/README.md), [bài học](../docs/rut_kinh_nghiem/README.md) và [checklist Training 001](../docs/specs/training/001-ml-ablation-selection/tasks.md). Chưa đạt G2. Test vẫn đóng.

**Lượt 003 · 20/12/2026** — Sau [baseline](../reports/baseline.md), [ablation](../reports/p04-ablation.md) và [tuning](../reports/p05-selection.md), đã kiểm tra thêm [B1 Việt Nam](../reports/g2-vietnam.md) và [E-ID qua ASGI](../reports/g2-http-replay.md). Xem [nhật ký tiếp nối](../docs/next_turn/README.md) và [checklist Training 001](../docs/specs/training/001-ml-ablation-selection/tasks.md). Chưa đạt G2. Test vẫn đóng.

**Câu hỏi nghiên cứu** — Trên những miền chưa từng thấy, mô hình nào phát hiện được nhiều trang phishing nhất khi giới hạn báo nhầm ở 1% trang hợp lệ? Trên cùng snapshot, HTML và tương tác thương hiệu–miền giúp thêm bao nhiêu so với URL? Khi thiếu HTML, chất lượng và độ phủ còn bao nhiêu?

**Lượt 004 · 20/12/2026** — Đo theo mốc mới recall ≥ 80%, FPR < 2%. Toàn tuyến đạt trên tập xác nhận PhreshPhish mới. B1 chạy riêng và B1 Việt Nam còn thiếu. G2 chưa đạt, tập test vẫn khóa. [Báo cáo lượt 004](../reports/g2-b1-recall-fpr.md)

Đối chiếu [tài liệu 06 v4.1](../docs/specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx), [danh mục dữ liệu](../docs/DATASETS.md), [từ điển đặc trưng trong Explorer](../docs/specs/v4.1/ENG02_04_Architecture_Explorer_v4.1.html) và [T013–T015](../docs/specs/001-phishing-assessment/tasks.md). Các đường dẫn `ml/` trong backlog cũ tương ứng với `phisingml/` trong repo.

## Bảng theo dõi

Đánh dấu từng ô khi có đầu ra và đã chạy kiểm tra tương ứng. Sau mỗi lượt, ghi kết quả và bước tiếp trong hai nhật ký. Dùng tên nhánh trong bảng theo [quy trình duyệt](../.agents/skills/phisinglenai-workflow/SKILL.md).

Theo mẫu `<type>/<scope>-<description>`, dùng `feature/ml-…` khi xây dựng pipeline hoặc đóng gói mô hình và `experiment/ml-…` khi so sánh các phương án nghiên cứu.

| Phase | Nhánh dự kiến | Việc cần chốt | Báo cáo dự kiến trong `reports/` |
|---|---|---|---|
| 1. Dữ liệu | `feature/ml-data-pipeline` | G1, manifest, split, schema, chống rò rỉ | `p01-data.md` |
| 2. Benchmark | `experiment/ml-model-benchmark` | Xếp hạng mô hình URL, giữ tối đa 3 ứng viên | `p02-benchmark.md` |
| 3. Nhóm feature | `experiment/ml-feature-groups` | So B1, B2, B3 trên cùng mẫu | `p03-groups.md` |
| 4. Ablation và XAI | `experiment/ml-feature-ablation` | Chọn bộ biến, kiểm bằng chứng | `p04-ablation.md` |
| 5. Tối ưu | `experiment/ml-hyperparameter-tuning` | G2, mô hình, hiệu chuẩn và ngưỡng đã khóa | `p05-selection.md` |
| 6. Đánh giá cuối | `feature/ml-final-model` | Báo cáo test, model card và bundle | `baseline.md` |

Theo mốc v4.1, dự kiến khóa G1 tuần 4, G2 tuần 8, chạy kiểm thử tích hợp trên fixture trong tuần 9–12 và mở test tuần 13–14. Nếu thiếu bằng chứng thì dời mốc. Duyệt merge mã nguồn và nghiệm thu chất lượng mô hình là hai quyết định riêng.

## Giao thức dùng chung

- **Đơn vị** là một snapshot tại thời điểm thu thập. Nhãn dương là phishing. Phân loại nhị phân cho P1 tách khỏi T01–T07. Không đưa thông tin phát sinh sau P1, câu trả lời, P2, phản hồi, tên nguồn hoặc mã nhãn vào feature.
- **Train** dùng cho fit, thử feature, xếp hạng và tuning bằng kiểm định chéo theo nhóm. **Calibration** chỉ dùng để fit bộ hiệu chuẩn đã chọn. **Validation** dùng chốt ngưỡng và so ít ứng viên cuối. **Test** giữ kín đến phase 6. Benchmark gốc của tác giả giữ riêng khỏi bốn tập nội bộ.
- **Tiêu chí chọn đề xuất** là recall cao nhất với FPR ≤ 1% trên dữ liệu phát triển. Khi sát nhau, xem PR-AUC, Macro-F1, mức dao động giữa các fold, độ phủ, p95 và chi phí. Ưu tiên cấu hình đơn giản khi khác biệt chưa rõ. Chốt quy tắc trước khi xem điểm. Accuracy chỉ là chỉ số bổ sung.
- **Cách đo** dùng `FPR = FP / (FP + TN)`, `recall = TP / (TP + FN)` và `1.000 × FPR` cho số cảnh báo nhầm trên 1.000 trang hợp lệ. Báo cả số đếm. Nếu có 80 âm, chỉ 1 FP đã là 1,25%. Khi ít mẫu, báo độ bất định và tránh kết luận mạnh. Thiếu một lớp thì không tính AUC, thiếu mẫu số thì ghi N/A.
- **Cách so** giữ cố định ID mẫu, nhóm, fold, seed, phiên bản extractor và điều kiện đo thời gian cho từng cặp. Với chênh lệch chính, lấy mẫu lại theo cùng nhóm miền cho cả hai dự đoán, đề xuất 2.000 lần với seed 42. Báo khoảng tin cậy 95% theo phân vị 2,5% và 97,5%, số lượt không tính được và số nhóm độc lập.
- **Mục tiêu v4.1** áp dụng cho bản đề xuất sử dụng. B1 cần Macro-F1 ≥ 0,84. B3 cần Macro-F1 ≥ 0,90 và ROC-AUC ≥ 0,95. Kiểm FPR ≤ 1%, ECE ≤ 0,05 và Brier ≤ 0,08. Ghi p95 trên phần cứng và kích thước batch xác định. Chốt ngân sách p95 của tuyến ML trước khi so sánh. Mốc 800 ms của B4 chỉ áp dụng khi xét B4.

## Phase 1 — Chuẩn bị dữ liệu và khóa giao thức

**P01.1 · Kiểm tra repo và môi trường**

- [ ] Chạy từ gốc repo. Ghi commit, Python, CPU/GPU, RAM, dung lượng đĩa và thời gian tối đa dành cho mỗi mô hình.

```powershell
git status --short --branch
git rev-parse HEAD
uv sync --locked --group ml
uv run --locked --group ml pytest
```

- [x] Kiểm tra `pyproject.toml` và `uv.lock`. Trong nhánh triển khai, khai báo nhóm dependency ML cần thiết, cập nhật lockfile, kiểm tra import và ghi lại lệnh cài. Ban đầu repo chỉ có khung ứng dụng và test health. Các runner, config và báo cáo ML bên dưới là đầu ra cần xây dựng.
- [x] Chốt cấu hình trong `phisingml/experiments/baselines.json`. Đề xuất seed 42, chia theo nhóm xấp xỉ 70/10/10/10 theo thứ tự train/calibration/validation/test và 5 fold trong train. Ghi tỷ lệ thực đạt được. Giảm số fold nếu thiếu nhóm của một lớp và ghi lý do.

**P01.2 · Lập danh mục và xác minh nhãn**

- [x] Dùng PhreshPhish theo revision đã xác minh làm nguồn chính cho URL và HTML. Giữ test gốc riêng. Thử pipeline với mẫu nhỏ lấy từ phần train trước khi xử lý toàn bộ. Đọc theo lô khi giới hạn RAM hoặc đĩa.
- [ ] Để riêng PhishVN cho đánh giá URL tại Việt Nam sau khi rà định nghĩa nhãn. Tách các trường hợp scam khác hoặc báo thành lát riêng. Chỉ so HTML trên snapshot có HTML tương ứng. Lập tập âm khó gồm trang ngân hàng thật, hướng dẫn OTP và thanh toán hợp lệ. Không dùng demo Workbench để tính điểm nghiên cứu.
- [ ] Ghi `data/splits/<extractor>/pilot/manifest.json` gồm nguồn, revision, checksum, quyền dùng, ngày nhận, hạn lưu, số mẫu theo lớp và lý do loại. Cách ly mẫu chưa đủ quyền, nhãn mâu thuẫn hoặc chưa xác minh. Lưu `samples.parquet` và `labels.parquet` với khóa `snapshot_id`, thời gian, ngôn ngữ, độ phủ đầu vào và căn cứ nhãn.

**P01.3 · Chia tập và chống rò rỉ**

- [x] Viết `phisingml/datasets/split_groups.py`. Chuẩn hóa URL và host, ghi phiên bản danh sách hậu tố công cộng. Nhóm theo miền đăng ký eTLD+1 hoặc host chuẩn hóa nếu là IP. Nối thêm mẫu cùng chiến dịch đã xác nhận hoặc cụm nội dung gần trùng. Dùng thành phần liên thông để giữ các chuỗi liên kết trong cùng nhóm.
- [ ] Xử lý trùng giữa các nguồn và với benchmark gốc trước khi fit. Giữ benchmark gốc nguyên vẹn, loại bản trùng khỏi dữ liệu phát triển. Kiểm tra cụm quá lớn, trang lỗi và hash rỗng. Với lát miền mới theo thời gian, loại nhóm đi qua mốc và ghi số bị loại.
- [x] Xuất `data/splits/<extractor>/pilot/splits.csv` chứa `snapshot_id, group_id, split, fold, seed, split_version`. Lưu hash danh sách đã sắp xếp. Báo số nhóm, miền, mẫu, tỷ lệ dương, ngôn ngữ và thiếu HTML từng tập. Chỉ lấy mẫu lại trong phần huấn luyện của từng fold.

**P01.4 · Chuẩn hóa feature và kiểm tra G1**

- [ ] Định nghĩa schema A gồm 28 biến URL, B gồm 24 biến HTML/DOM, C gồm 10 biến tương tác. Ghi tên, kiểu, nguồn, cách tính khi thiếu, vị trí bằng chứng và phiên bản. Dùng chung `src/phisinglenai/features/` cho training và inference.
- [ ] Viết test với URL Unicode, địa chỉ IP, URL thiếu trường, HTML trống, trang lỗi và snapshot đầy đủ. So thứ tự cột, giá trị, kiểu và cờ thiếu giữa train/inference. Replay cùng snapshot với hai lịch sử hỏi đáp khác nhau, yêu cầu feature và P1 không đổi khi đã có inference.
- [ ] Kiểm thử âm bằng mẫu cố ý trùng nhóm, trùng hash, cột lấy sau P1 và nhãn lọt vào đầu vào. Pipeline phải chặn. Kiểm tra cùng seed tạo lại cùng hash split. Không đọc điểm test để làm kiểm tra này.

**Đạt G1** khi đã ghi manifest, quyền dùng, schema, hash split, phân bố lớp và kiểm tra giao nhóm, hash nội dung hợp lệ giữa các tập bằng 0. Nếu rò rỉ, dừng, tạo lại split và vô hiệu kết quả phụ thuộc.

## Phase 2 — Benchmark mô hình trên cùng đầu vào URL

- [ ] **P02.1** Viết runner `phisingml/training/train_baselines.py` và bộ đo `eval/ml/evaluate.py`. Chạy thử một fold trên fixture nhỏ để kiểm tra fit, predict, lưu và nạp lại. Ghi lệnh thật vào báo cáo ngay khi runner hoạt động.
- [x] **P02.2** Chạy E01 và E02 trước với cùng 28 biến A. Tách pipeline tiền xử lý theo mô hình. Imputation, scaler, chọn biến và mọi thống kê học từ dữ liệu chỉ fit ở phần train của fold.
- [ ] **P02.3** Mở rộng bảng dưới theo cùng ngân sách sàng lọc. Chưa tuning sâu. Mã S là thử nghiệm bổ sung, giữ nguyên ý nghĩa E01–E03 của tài liệu 06.

| Mã | Mô hình | Lưu ý khi sàng lọc |
|---|---|---|
| E01 | Logistic Regression | Chuẩn hóa A, ghi regularization |
| E02 | XGBoost B1 | Ghi số cây, độ sâu và seed |
| S01 | Decision Tree | Giới hạn độ sâu để kiểm tra quá khớp |
| S02 | Random Forest | Cố định số cây, số luồng |
| S03 | Extra Trees | Cùng ngân sách tài nguyên với S02 |
| S04 | LightGBM | Ghi số lá, độ sâu và số vòng |
| S05 | CatBoost | Ghi iterations, depth và chế độ CPU/GPU |
| S06 | SVM | Ưu tiên LinearSVC nếu dữ liệu lớn, dùng điểm quyết định và chuẩn hóa A |
| S07 | MLP nhỏ | Chuẩn hóa A, ghi kiến trúc và điểm dừng. Chạy sau khi nghiệm thu ML và XAI nếu áp dụng thứ tự học sâu v4.1 |

- [x] **P02.4** Tạo dự đoán ngoài fold cho từng mẫu train bằng chia nhóm phân tầng khi khả thi. Dùng đường ROC trên điểm giữ ra từng fold để ước lượng recall tốt nhất dưới ngân sách FPR. Đây là điểm sàng lọc. Không mang ngưỡng này sang test. Nếu dùng early stopping, tách nhóm con trong phần fit.
- [ ] **P02.5** Ghi điểm trung bình và độ phân tán theo fold, PR-AUC theo cùng một cách tính, thời gian fit, p95 dự đoán, RAM và dung lượng model. Ghi riêng timeout, lỗi hoặc hoãn. Nếu phải lấy mẫu nhỏ, cho mọi ứng viên trong cùng bảng dùng cùng tập con, sau đó kiểm lại ứng viên dẫn đầu trên toàn train.
- [x] **P02.6** Chọn tối đa ba ứng viên theo giao thức chung. Ghi lý do giữ và loại từng mô hình. Luôn chạy các đối chứng E01, E02 và E03 dù XGBoost không lọt Top 3. Nếu chưa đủ ứng viên hợp lệ, ghi rõ giới hạn.

**Hoàn thành** khi có bảng xếp hạng tái lập được, dự đoán theo fold và danh sách đi tiếp. Chưa chốt mô hình cuối trên URL.

## Phase 3 — Đo đóng góp của từng nhóm feature

- [x] **P03.1** Tạo danh sách ID theo độ phủ. Dùng cùng tập đủ đầu vào cho cả huấn luyện và đánh giá trong từng phép so cặp. Chạy B1 lần nữa trên tập cặp nếu B1 ở phase 2 dùng nhiều trang hơn. Báo riêng B1 trên toàn bộ URL.
- [x] **P03.2** Chốt ánh xạ từng biến vào nhóm từ schema trước khi chạy. Gọi L là phần lexical của A, D là phần miền còn lại, H là phần HTML tĩnh của B, J là phần tín hiệu script tĩnh nếu đã có trong schema. Không chạy JavaScript của trang. Không tự gán một biến cho hai nhóm.
- [x] **P03.3** Chạy các hàng đủ điều kiện cho từng ứng viên. Bắt buộc có XGBoost B2, B3 và B3 bỏ C. Chỉ gọi **XGBoost A+B+C** là E03. Các mô hình khác ghi tên thuật toán và mã cấu hình riêng.

| Cấu hình | Đầu vào | Phép so sánh |
|---|---|---|
| F01 | L | Mốc URL lexical |
| F02 · B1 | L + D = A (28) | F02 − F01 cho biết đóng góp của phần miền |
| F03 · B2 | B (24) | Đối chứng chỉ HTML/DOM, so với B1 cùng mẫu |
| F04 | A + H | Lợi ích từ HTML tĩnh so với F02 |
| F05 | A + B, bỏ J | Phần DOM còn lại so với F04 |
| F06 | A + B (52) | So F06 với F05 để đo J nếu có |
| F07 · B3 | A + B + C (62) | So F07 với F06 để đo 10 tương tác, với F02 và F03 để trả lời M01 |

Nếu J trống hoặc hai cấu hình trùng cột, tái sử dụng cùng kết quả và đánh dấu trùng. Tín hiệu JavaScript ngoài schema cần thí nghiệm riêng. Ba ứng viên × bảy cấu hình là tối đa 21 tổ hợp trong bảng trước khi tính các fold, đối chứng bổ sung và lượt lặp. Văn bản tự do thuộc nhánh mở rộng sau nghiệm thu ML.

- [ ] **P03.4** Với mỗi cặp, ghi số ID giống nhau, chênh lệch recall, Macro-F1, PR-AUC, p95 và khoảng tin cậy theo nhóm. Nếu một ứng viên không hỗ trợ đầu vào thì ghi thiếu, tránh so hai mẫu số khác nhau.
- [ ] **P03.5** Mô phỏng đủ HTML, mất DOM, thiếu chữ và URL không dùng được. Đo riêng B3 khi đủ dữ liệu và toàn tuyến có B1 dự phòng. Báo tỷ lệ hạ cấp, không đánh giá được và kết quả trên ca có điểm. Không đếm lỗi 503 hoặc không có điểm thành TN.

**Hoàn thành** khi có bảng mô hình × nhóm feature, tổ hợp đề cử cho từng độ phủ và giải thích thay đổi thứ hạng so với phase 2.

## Phase 4 — Loại thử feature và kiểm tra giải thích

- [ ] **P04.1** Trong mỗi phần fit, thống kê cột hằng, tỷ lệ thiếu, cặp trùng và tương quan cao. Xem lại biến có nguy cơ tiết lộ nguồn hoặc nhãn. Chặn rò rỉ trước khi tiếp tục. Tương quan hoặc importance thấp chỉ gợi ý biến cần thử.
- [ ] **P04.2** Bắt đầu với cấu hình đầy đủ. Lần lượt bỏ từng nhóm, huấn luyện lại cùng thuật toán, fold và ngân sách. Khi bỏ biến nguồn, bỏ cả tương tác phụ thuộc và ghi rõ phạm vi. So thêm A+B với A+B+C để cô lập C.
- [ ] **P04.3** Xếp ứng viên loại bằng permutation importance trên nhóm giữ ra bên trong train. Dùng TreeSHAP với XGBoost và kiểm tra dấu đóng góp. Tính lại danh sách lựa chọn trong từng fold nếu dùng điểm để tự động lọc biến. Kiểm tra biến tương quan theo nhóm.
- [ ] **P04.4** Bỏ từng biến nghi ngờ, fit lại, đo chênh lệch với bản đầy đủ. Sau đó fit lại **cả bộ rút gọn** để phát hiện tương tác. Chốt trước mức giảm recall có thể chấp nhận và chi phí cần tiết kiệm. Nếu chưa đủ bằng chứng, giữ bộ đầy đủ. Gắn schema mới cho bản rút gọn, giữ nguyên bản E03 đối chứng.
- [ ] **P04.5** Viết `eval/xai/evidence.py`. Lấy ví dụ TP, FP, TN, FN, trang thanh toán thật và hướng dẫn không cung cấp OTP. Đối chiếu bằng chứng E-ID với đoạn URL hoặc vị trí DOM thật trên snapshot. Kiểm dấu, độ lặp lại, độ trễ, trường bị thiếu và dữ liệu nhạy cảm. Ghi ca không giải thích được.

| Run gốc | Nhóm hoặc biến bỏ | Biến phụ thuộc | Δ recall | Δ Macro-F1 | Δ p95 | CI 95% | Quyết định và lý do |
|---|---|---|---|---|---|---|---|
| Chưa chạy | — | — | — | — | — | — | — |

**Hoàn thành** khi có schema đề cử cho B1 và tuyến đầy đủ, kết quả loại thử có run đối ứng, mẫu XAI đã rà và danh sách lỗi. Nếu một biến bị loại, cập nhật cả extractor, test và ánh xạ evidence.

## Phase 5 — Tuning, hiệu chuẩn và chọn ngưỡng

[Training 002](../docs/specs/training/002-b1-scale-up/spec.md) bổ sung thí nghiệm quy mô B1 trên CPU Kaggle sau lượt 010. So pilot, 50.000, 100.000 và toàn bộ phần train đủ điều kiện trước khi xét G2.

- [ ] **P05.1** Đã khóa kiến trúc theo Training 003. Còn chạy 6 cấu hình Optuna của B1 theo kế hoạch 015. Lưu seed, miền tìm kiếm, tiêu chí dừng, lượt lỗi và log. Không dùng calibration, validation hoặc test để early stop.
- [ ] **P05.2** Tối ưu trên các fold theo nhóm trong train. So với cấu hình gốc cùng fold. Kiểm tra độ ổn định bằng nhiều seed cho ứng viên cuối, đề xuất 42, 2026 và 2027. Giữ nhóm đánh giá cố định khi đo biến thiên do khởi tạo.

| Thành phần | Phạm vi lượt 015 |
|---|---|
| LinearSVC trong B1 | C thuộc 0,25 hoặc 1 hoặc 4, class_weight mặc định hoặc balanced |
| Extra Trees trong B1 | Giữ 400 cây, lá tối thiểu 2, max_features=sqrt |
| CatBoost B3 | Giữ nguyên F07, không tuning trong lượt 015 |

- [ ] **P05.3** So phân bố gốc và trọng số lớp trong phần fit. Lượt 014 đã thử 1:1, không lặp lại trong 015. Không cân bằng tập đánh giá.
- [ ] **P05.4** B1 kết hợp hai điểm bằng hồi quy logistic. B3 dùng Platt trên logit. Fit lại pipeline đã chọn trên toàn train, fit calibrator trên calibration. Lưu model, extractor, calibrator và hash. Đo Brier và ECE với biên khoảng đã ghi trước, ví dụ 10 khoảng đều nhau.
- [ ] **P05.5** Trên validation, dùng quy tắc `p ≥ t`. Quét các giá trị điểm duy nhất, giữ nguyên cả nhóm đồng điểm. Từ 015, dùng ngân sách chọn ngưỡng của Training 003 và báo riêng mốc FPR ≤ 1%. Trong ngân sách, ưu tiên recall cao nhất, sau đó FPR thấp hơn rồi ngưỡng cao hơn. Nếu chỉ có phương án không phát hiện dương nào, ghi chưa đạt. Khóa ngưỡng cho từng tuyến, xác nhận lại FPR toàn tuyến. Tách khỏi các mốc định tuyến 0,35 / 0,65 / 0,85.
- [ ] **P05.6** Kiểm chỉ tiêu chung, chi phí, XAI, lát tiếng Việt, âm khó thuộc phần phát triển và ca thiếu HTML. Ghi biên bản G2 gồm ID ứng viên, lý do chọn, ngưỡng, SHA, hash bundle, schema và kế hoạch test. Nếu không đạt, giữ test đóng, ghi nguyên nhân và phiên bản thử tiếp. Nếu đã khai thác validation nhiều vòng, dành nhóm xác nhận mới trước khi kết luận.

**Đạt G2** khi đã chọn được cấu hình đáp ứng các tiêu chí, tái lập được và khóa toàn tuyến. Mọi thay đổi ở model, calibrator hoặc feature sau G2 phải quay lại kiểm tra tương ứng trước khi mở test.

## Phase 6 — Chốt bản huấn luyện và đánh giá cuối

- [ ] **P06.1** Nạp đúng bản đã fit trên toàn train ở phase 5. Chạy lại trên fixture để kiểm tra tái lập, tương thích schema và dự phòng. Nếu buộc phải fit lại, thực hiện lại hiệu chuẩn, chọn ngưỡng và duyệt G2. Không gộp validation vào train rồi tái dùng ngưỡng cũ.
- [ ] **P06.2** Chốt danh sách đối chứng, lát dữ liệu, metric và lệnh chạy trước khi mở test. Chạy một đợt đánh giá cuối cho các cấu hình đã khóa. Tách test nội bộ, benchmark gốc, PhishVN và thử thách âm khó. Không dùng kết quả này để thay đổi mô hình hay ngưỡng.
- [ ] **P06.3** Báo TP, FP, TN, FN, precision, recall, Macro-F1, PR-AUC, ROC-AUC, FPR thực, cảnh báo sai/1.000 trang hợp lệ, Brier, ECE, p95, độ phủ và CI 95%. Phân biệt recall tại **ngưỡng khóa trên validation** với FPR thực trên test. Báo riêng tập chỉ có âm bằng số FP, mẫu số và FPR.
- [ ] **P06.4** Rà lỗi theo ngôn ngữ, chiến dịch, thời gian, độ phủ và miền mới. Kiểm XAI trên cả ca đúng và sai. Nếu không đạt, báo thất bại, giữ bản ổn định hoặc chưa phát hành. Sau khi dùng lỗi test để phát triển phiên bản mới, cần bộ đánh giá độc lập mới để xác nhận.
- [ ] **P06.5** Đóng gói `artifacts/models/<bundle_id>/` có model, calibrator, schema, extractor version, threshold, mapping, checksum và metadata. Thử nạp đúng phiên bản, từ chối schema sai, suy luận fixture và quay lại bundle cũ nếu có.
- [ ] **P06.6** Viết `reports/baseline.md` và model card gồm dữ liệu, giới hạn sử dụng, chỉ số, lỗi điển hình, chi phí, phiên bản, lệnh tái lập và quyết định. Chỉ đưa mã, cấu hình, test, báo cáo đã rà vào Git. Báo nhánh, kiểm thử và xin duyệt trước khi merge. Không tự triển khai model khi merge tài liệu.

**Hoàn thành** khi một người khác có thể truy từ báo cáo tới run, dữ liệu, code và bundle, tái lập phép đo và hiểu rõ có đủ điều kiện sử dụng hay chưa.

## Sau nghiệm thu ML và XAI

Theo [Training 004](../docs/specs/training/004-text-fusion/spec.md) sau Phase 6. Giữ nguyên B1 và B3 của Training 003. Chỉ mở từng hướng khi có dữ liệu, tài nguyên và tiêu chí đánh giá tương ứng. Nếu đã mở test ở phase 6, chuẩn bị tập xác nhận độc lập cho nghiên cứu tiếp theo. Có thể dừng ở baseline.

| Hướng | Nhánh dự kiến | Cách kiểm chứng |
|---|---|---|
| MLP bổ sung nếu đã hoãn | `experiment/ml-s07-mlp` | Chạy lại đối chứng với cùng fold, ghi bảng riêng |
| E04a và E04b | `experiment/ml-e04-url-text` | Character CNN trên URL tùy chọn. So PhoBERT và XLM-R trên văn bản cùng snapshot tiếng Việt. Báo theo ngôn ngữ, độ dài và phần bị cắt |
| E05, B4 | `experiment/ml-e05-late-fusion` | Fit tầng kết hợp trên điểm ngoài fold của B3 và E04b, đo E04a riêng nếu đủ điều kiện. Chỉ đề xuất thay B3 nếu cận dưới CI 95% của Δ Macro-F1 trên validation lớn hơn 0, đạt FPR và p95 ≤ 800 ms |
| T01–T07 | `experiment/ml-multilabel-tactics` | Hai người gán độc lập 100 trang, rà lại nếu đồng thuận dưới 85%, báo kappa. Bỏ UNKNOWN khỏi loss từng nhãn. Báo support, F1 và ABSTAIN. Cần ít nhất 50 dương và 100 âm đã thẩm định trên test mỗi nhãn để xét pilot |
| E06–E08 | `experiment/ml-multimodal-eval` | Chỉ sau đánh giá giai đoạn học sâu. Thử OCR, ảnh, tài liệu trên mẫu có quyền dùng và nhãn đối chứng |

## Hồ sơ chạy và cách tiếp tục

Mỗi run lưu ở `artifacts/runs/<run_id>/`. Lưu `run.json`, cấu hình thực dùng, lệnh, môi trường, danh sách ID hoặc hash, metric theo fold và lát, thời gian, dự đoán cần thiết cho so cặp và lỗi. Ghi rõ train/validation/test trong tên kết quả. Giữ dữ liệu nhận diện, snapshot và dự đoán chi tiết trên máy.

### Mẫu ghi kết quả trong báo cáo phase

```text
run_id / phase / experiment / nhánh / commit / trạng thái
dataset_revision / manifest_hash / split_hash / fold / seed / schema / coverage
lệnh chạy / môi trường / tài nguyên / tham số / thay đổi so với run gốc
tập đánh giá / số nhóm / số mẫu / tỷ lệ dương / threshold / TP / FP / TN / FN
recall / FPR / Macro-F1 / PR-AUC / ROC-AUC / ECE / Brier / p95 / CI95
run đối chứng / chênh lệch / quyết định / lý do / đường dẫn artifact
lỗi hoặc giới hạn / bước tiếp theo / điều kiện hoàn thành
```

### Nhật ký tiếp nối

| Ngày | Bước | Nhánh và commit | Run hoặc bằng chứng | Quyết định | Bước tiếp |
|---|---|---|---|---|---|
| 20/12/2026 | P01–P03, kiểm tra ban đầu P04 | `experiment/ml-feature-groups` · `b863bc5` | [baseline-20261220T104943Z](../reports/baseline.md) | Giữ CatBoost và XGBoost, chưa chốt G2 | Kiểm tra biến hằng, B1 và XAI. Bổ sung tập tiếng Việt |
| 20/12/2026 | P04–P05 | `experiment/ml-feature-ablation` · `790125b`, `experiment/ml-hyperparameter-tuning` · `349992a` | [ablation-001](../reports/p04-ablation.md), [tuning-001](../reports/p05-selection.md) | Giữ CatBoost và baseline XGBoost. G2 chưa đạt | Xác nhận dữ liệu Việt Nam, hiệu chuẩn B1, E-ID và độ trễ toàn tuyến |
