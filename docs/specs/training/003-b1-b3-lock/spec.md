# Training 003 · Khóa kiến trúc B1 và B3 trước lượt 015

[Đối chiếu 001–014](../../../../reports/ml-review-001-014.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Quy định chung](../README.md)

## Quyết định Phase 5

Từ lượt 015, dùng một hệ thống cho cả Việt Nam và quốc tế. Chọn tuyến theo dữ liệu có thể trích xuất. Không dùng quốc gia, nguồn dataset, nhãn ngôn ngữ, ID, fold, thời gian hoặc nhãn thật làm đầu vào. Mỗi yêu cầu hợp lệ nhận một điểm từ một tuyến. B2 chỉ phục vụ nghiên cứu.

| Điều kiện | Tuyến | Thuật toán cố định | Đặc trưng |
|---|---|---|---|
| URL hợp lệ, snapshot đủ HTML và 62 giá trị hữu hạn | B3 chính | CatBoostClassifier và Platt | F07 gồm A + B + C |
| URL hợp lệ, thiếu HTML hoặc không đủ B3, đủ đầu vào B1 | B1 dự phòng | LinearSVC và ExtraTreesClassifier kết hợp bằng hồi quy logistic | 28 cột A và n-gram ký tự của host, path |
| Không trích xuất được B1 hợp lệ | Không chấm | Ghi lý do và tỷ lệ không có điểm | Không tính thành âm đúng |

Khi đo B1 riêng, chấm mọi URL hợp lệ. Khi đo toàn tuyến, mỗi mẫu chỉ đi qua một tuyến. Không lấy trung bình hai tuyến hay chọn điểm cao hơn. B1 gồm hai bộ ước lượng nội bộ tạo một điểm chung. Không có mô hình thứ ba dành riêng cho Việt Nam.

## Hợp đồng đặc trưng

Khóa theo [schema.json](../../../../src/phisinglenai/features/schema.json) và [web.py](../../../../src/phisinglenai/features/web.py). Chỉ số dưới đây bắt đầu từ 0, cận phải bị loại. [Danh sách bắt buộc](features.json) ghi từng tên, thứ tự và SHA-256 nội dung Git dùng LF. Từ chối tráo cột, sai phiên bản extractor, thiếu giá trị hoặc tự điền số 0. Khóa cả tài nguyên tra cứu và phiên bản thư viện khi đóng gói.

| Nhóm | Vị trí | Nội dung | Tuyến |
|---|---|---|---|
| A | [0, 28) | Cấu trúc URL, host, miền, giao thức, thương hiệu | B1 và B3 |
| B | [28, 52) | HTML và DOM tĩnh, form, liên kết, script, văn bản | B3 |
| C | [52, 62) | Tương tác thương hiệu, biểu mẫu và miền | B3 |

### B1 · Cố định theo lượt 011

1. Dùng [url_text](../../../../phisingml/training/b1_candidates.py) trên URL chuẩn hóa. Ghép host, một dấu cách và path. Bỏ query và fragment trong nhánh chữ. Vẫn giữ biến số về query trong A.
2. Dùng [HashingVectorizer](../../../../phisingml/datasets/scale_freeze.py) theo ký tự thường, n-gram 2 đến 5, 2^21 ô, alternate_sign=False, norm=None, float32. Trong phần fit, giữ ô xuất hiện ở ít nhất hai hàng, học TF-IDF sublinear, IDF làm trơn, chuẩn L2. Lưu mặt nạ và IDF cùng model.
3. [LinearSVC](../../../../phisingml/training/scale_011.py) nhận TF-IDF nối A sau StandardScaler, cắt về [−5, 5] rồi nhân 0,12. Mốc ban đầu C=1, dual=True, max_iter=5000. Extra Trees nhận A gốc, 400 cây, lá tối thiểu 2, max_features=sqrt. Giữ toàn bộ mẫu fit, không lấy mẫu 1:1.
4. Trên calibration riêng, fit LogisticRegression theo đúng thứ tự biên quyết định SVM và xác suất dương Extra Trees, C tham chiếu 10000. Lấy xác suất lớp 1. Không dùng tỷ lệ 85/15 của thí nghiệm Việt Nam. Không chuyển ngưỡng 0,5929289009159101 sang bản fit mới.

### B3 · Cố định theo CatBoost F07

Dùng cả 62 cột, giữ tín hiệu script tĩnh J, hai cột từng hằng và 10 tương tác C. Không nối n-gram của B1 vào B3. Mốc [tuning-001](../../../../reports/p05-selection.md) có 180 vòng, sâu 6, learning rate 0,08, seed 42 và phân bố gốc. Theo [fit](../../../../phisingml/training/train_baselines.py), chặn xác suất vào [10⁻⁷, 1−10⁻⁷], lấy logit rồi fit Platt trên calibration đủ HTML. Không tái sử dụng ngưỡng cũ sau khi fit lại.

## Phạm vi khóa và nghiệm thu

- **SC-01** Mỗi tuyến dùng chung một bộ trọng số, hiệu chuẩn và ngưỡng cho hai thị trường. Khóa thuật toán, cách ghép và feature. Phase 5 chỉ chỉnh siêu tham số đã đăng ký, trọng số lớp, hiệu chuẩn và ngưỡng. Muốn đổi thuật toán hoặc feature phải nêu lỗi có bằng chứng, mở lại bước tương ứng và cập nhật spec trước khi chạy.
- **SC-02** Đánh giá riêng B1, B3 đủ HTML, phần rơi về B1 và toàn tuyến. Tách quốc tế, Việt Nam và tổng hợp theo số đếm. Trên từng tập xác nhận mục tiêu phải có hai lớp và thỏa 5 × TP ≥ 4 × (TP + FN), 50 × FP < FP + TN. Báo thiếu dữ liệu nếu không đo được. Không bù một lát yếu bằng trung bình chung.
- **SC-03** Chỉ tiêu lượt train là recall ≥ 80% và FPR < 2%. Vẫn báo mốc FPR ≤ 1% và kiểm các yêu cầu v4.1, hiệu chuẩn, XAI, độ trễ, lưu P1, âm khó và độ phủ theo [kế hoạch G2](../../../../phisingml/KE_HOACH_TRAIN.md). Chưa có bằng chứng xác nhận toàn tuyến với đúng cặp vừa khóa. G2 còn mở, test đóng. Chưa duyệt triển khai hay chuyển Phase 6.

## SC-016 · Phase 5 · Fit, hiệu chuẩn và kiểm tuyến dự phòng

Đầu vào là [bàn giao 015](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/docs/next_turn/2026-12-20-015-b1-tuning.md) và [bài học 015](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/docs/rut_kinh_nghiem/2026-12-20-015-b1-tuning.md). Trial 4 tăng 16 TP và giảm 2 FP ở seed 42 so với mốc. Mức tăng nhỏ trên cùng fold nên chỉ chọn siêu tham số.

- **SC-016a** Fit đúng B1 C=4, class_weight=None, seed 42, giữ đủ âm. Hiệu chuẩn riêng trên phần calibration của 011. Giữ B3 CatBoost F07 và Platt của tuning-001. Chỉ chọn lại ngưỡng. Không dùng trọng số, ngưỡng CV hoặc ngưỡng vận hành cũ của B1.
- **SC-016b** Kiểm chứng điểm B3 bằng ngưỡng lịch sử trước khi ghép. Chọn ngưỡng B1 trước và giữ cố định khi tối ưu ngân sách FP còn lại cho B3. Báo riêng B1, B3 đủ HTML, B1 thiếu HTML, toàn tuyến và độ phủ. Lưu cặp ngưỡng và hash. Nạp lại, đối chiếu điểm và mọi quyết định trên validation.
- **SC-016c** Hai validation đều đã sử dụng. Kết quả chỉ chứng minh quy trình fit, hiệu chuẩn và định tuyến. Xác nhận mới phải không giao nhóm với các lượt trước, đủ lớp, có quyền dùng, giao thức gốc và đủ snapshot cho từng phép đo. Thiếu nguồn thì để trống chỉ số xác nhận, không đổi tên validation thành confirmation. Không tự merge, không triển khai, không mở test.

## SC-017 · Phase 5 · Kiểm tính độc lập và nghiệm thu kỹ thuật

Theo [bàn giao](../../../next_turn/2026-12-20-016-calibration.md) và [bài học 016](../../../rut_kinh_nghiem/2026-12-20-016-calibration.md), B1 thiếu một TP trên pilot và chỉ 11 hàng đi qua tuyến dự phòng. Giữ nguyên hai bundle, hiệu chuẩn, feature và thresholds.primary. Không fit, không tối ưu và không mở test.

- **SC-017a** Đối chiếu PhreshPhish, PhishVN v4 và PhishVN Content Study. Tách số đã dùng, mẫu bị loại, phần được bảo vệ và phần chưa xác minh. Không lấy chênh lệch số lượng làm bằng chứng có dữ liệu mới. Kiểm nguồn Việt Nam trước rồi nguồn quốc tế.
- **SC-017b** Xác nhận đầy đủ cần quyền sử dụng, thời gian, nhãn hai lớp đúng nghĩa, URL gốc, miền và cụm không giao với các lần trước, HTML cùng snapshot cho B3. Không dùng tin nhắn, URL giả định giao thức hay test. Một nguồn chỉ có URL có thể cung cấp phép đo bổ sung B1 khi kiểm được giao thức, nhãn và miền. Báo rõ thiếu thời gian, HTML hay khóa đối chiếu. Không tính phép đo bổ sung vào G2.
- **SC-017c** Trên Kaggle kiểm SHA trước nạp, phát lại 016 trên pilot với số đếm bất biến, đo độ trễ suy luận và kiểm giải thích thành phần. Báo riêng phát lại, thử ngoài nguồn, xác nhận độc lập và mục chưa đủ dữ liệu. Thiếu xác nhận thì không merge hoặc triển khai.

## SC-018 · Phase 5 · Giảm báo nhầm B1

Theo [bàn giao](../../../next_turn/2026-12-21-017-independent-audit.md) và [bài học](../../../rut_kinh_nghiem/2026-12-21-017-independent-audit.md), kiểm giả thuyết URL hợp lệ có path dài tối đa một ký tự bị thiếu đại diện khi fit. Đo riêng HTTPS, giao thức khác, path ngắn và dài theo nguồn và nhóm miền. So với 016 trên cùng hàng. Giữ B3, schema B1, phép chuẩn hóa và tập chia. Chỉ thay trọng số train B1. Không suy diễn nguyên nhân từ tương quan.

Đích trên từng tập hai lớp là recall ≥ 80% và FPR < 2% theo số đếm, theo dõi cả suy giảm recall và FPR theo nhóm. Dừng đề xuất thay thế khi trượt mục tiêu hoặc thiếu xác nhận mới. V05 vẫn bắt buộc. Không mở test hay confirmation, không chọn mô hình hoặc ngưỡng theo RMIT, UCI. Tìm thêm nguồn Việt Nam theo SC-017b.

## SC-019 · Phase 5 · Truy nguyên báo nhầm B1

Theo [bàn giao](../../../next_turn/2026-12-21-018-b1-fpr.md) và [bài học 018](../../../rut_kinh_nghiem/2026-12-21-018-b1-fpr.md), tách ba câu hỏi. Thành phần nào báo nhầm ở cùng ngân sách FP phát triển? Bao nhiêu trong 8.280 FP tăng thêm do đổi ngưỡng trên cùng điểm 018? Hình thức biểu diễn URL gốc có làm đảo quyết định trên cùng host không?

Giữ nguyên B1 016 và 018, B3 không tham gia. Chỉ chẩn đoán, không fit, không chọn ứng viên theo nguồn ngoài, không mở test hay nhãn confirmation. Phân biệt tương quan theo nguồn, tác động của can thiệp trên mô hình và nguyên nhân thu thập chưa kiểm chứng. Không suy rộng thành kết luận Việt Nam. W05 và V05 vẫn mở.

## SC-020 · Phase 5 · Chuẩn hóa root đồng nhất riêng B1

Theo [bàn giao](../../../next_turn/2026-12-21-019-b1-diagnosis.md) và [bài học 019](../../../rut_kinh_nghiem/2026-12-21-019-b1-diagnosis.md), so với 016 bằng một lượt fit lại không tăng trọng số. Đưa path rỗng về / sau normalize, trước khi tính cả A và n-gram trong train, calibration, validation và inference B1. Giữ nguyên query, port, giao thức, www và path không rỗng. Không sửa web.py, 62 cột hoặc model, Platt và ngưỡng B3.

Bắt buộc kiểm biểu diễn cũ khớp trước thay thế, không thiếu hàng, không đổi nhóm hoặc nhãn. Hai dạng root cùng URL phải có đặc trưng và điểm B1 giống nhau. Không chọn theo PhiUSIIL, RMIT, không mở test hoặc nhãn confirmation. Báo riêng recall ≥ 80%, FPR < 2% theo số đếm và trạng thái V05. Không triển khai khi thiếu xác nhận độc lập.

## SC-021 · Phase 5 · Tăng recall B1 sau chuẩn hóa

Theo [bàn giao](../../../next_turn/2026-12-21-020-b1-root.md) và [bài học 020](../../../rut_kinh_nghiem/2026-12-21-020-b1-root.md), giữ nguyên encode và predict_b1 của 020, schema, split và B3 của 016. B1 020 bỏ sót 70/294 mẫu dương validation có path khác root. Kiểm tra liệu tăng trọng số dương cho nhóm này hoặc cho HTTPS có cải thiện recall ở cùng ngân sách FP. Đối chiếu với chỉ đổi ngưỡng 020.

Mục tiêu trên mỗi tập đủ lớp là recall ≥ 80%, hướng tới ≥ 90%, FPR < 2% xét theo số đếm. Không đổi tiêu chí để đạt 90%. Chỉ chọn trên validation 011, không dùng pilot, PhiUSIIL, RMIT để chọn. Không mở test, nhãn confirmation hoặc nguồn Việt Nam để dành. Thiếu xác nhận mới đủ điều kiện thì không tự merge, không thay bản phục vụ.

## SC-022 · Phase 5 · Tối ưu cách kết hợp B1

Theo [bàn giao](../../../next_turn/2026-12-21-021-b1-recall.md) và [bài học 021](../../../rut_kinh_nghiem/2026-12-21-021-b1-recall.md), giữ nguyên LinearSVC và ExtraTrees của B 021, 28 cột A, n-gram, chuẩn hóa và predict_b1 020, B3 016. Chỉ train logistic kết hợp từ hai điểm liên tục, không bổ sung nguồn, nhãn hoặc đặc trưng URL. Phân tích riêng khi hai thành phần bất đồng và khi cùng bỏ sót.

Mục tiêu lượt này là recall ≥ 90% và FPR < 2% theo số đếm trên từng tập đủ lớp. Validation cần ít nhất 819 TP trong 910 mẫu dương và tối đa 61 FP trong 3.090 mẫu âm. Không thay mục tiêu sau khi xem kết quả. Chỉ chọn trên validation. Giữ test, nhãn confirmation và nguồn Việt Nam dành riêng đóng. Không tự merge khi thiếu bằng chứng độc lập.

## SC-023 · Phase 5 · Baseline B1 022 và mẫu dương khó

Chốt [022](../../../../reports/kaggle-022.md) làm baseline B1 từ lượt này. Giữ nguyên bundle research022.joblib, SHA-256 6960452cdfcb9ae49810242f346eea799c6e56f202983638da1d83091c98a5f3, ngưỡng 0,534131775186149. Mọi ứng viên có tên riêng. Giữ chuẩn hóa 020, schema và B3 016 với ngưỡng 0,8097757217068369.

Theo [bàn giao](../../../next_turn/2026-12-21-022-b1-fusion.md) và [bài học 022](../../../rut_kinh_nghiem/2026-12-21-022-b1-fusion.md), 97/108 FN trên validation đều dưới hai ngưỡng thành phần 021. Đánh giá liệu tăng trọng số các mẫu dương tương tự do hai mô hình cùng bỏ sót ngoài fold trong train có giúp giảm FN ở cùng ngân sách. Không lấy mẫu validation để huấn luyện. Giữ test, nhãn confirmation và nguồn Việt Nam để dành đóng.

Mục tiêu recall ≥ 90%, FPR < 2% theo số đếm trên từng tập đủ lớp. Validation cần ≥ 819 TP và ≤ 61 FP. Chỉ chọn trên validation. Không thay baseline theo kết quả ngoài nguồn. Thiếu xác nhận mới đủ điều kiện V05 thì không tự merge.

## SC-024 · Phase 5 · Kiểm nhãn và bổ sung đặc trưng B1

Theo [bàn giao](../../../next_turn/2026-12-21-023-b1-hard-positives.md) và [bài học 023](../../../rut_kinh_nghiem/2026-12-21-023-b1-hard-positives.md), giữ [022 làm baseline B1](baseline-b1.json), chuẩn hóa 020, B3 016, test và nhãn confirmation đóng. Mục tiêu recall ≥ 90% và FPR < 2%, tương ứng ít nhất 819 TP và tối đa 61 FP trên validation. Không dùng validation để tìm mẫu train. Tách kiểm tính nhất quán của nhãn nguồn khỏi xác minh thực địa. Không tự sửa nhãn hoặc loại mẫu.

Cho phép thử nghiệm riêng B1 với cột dẫn xuất từ 28 biến A và ma trận n-gram sau chuẩn hóa. Không đổi schema chung hay bundle 022. Chỉ chấp nhận kết quả có kiểm tương thích suy luận, không tự merge khi thiếu nghiệm thu độc lập V05.

## SC-025 · Phase 5 · Tách thống kê n-gram theo thành phần B1

Theo [bàn giao 024](../../../next_turn/2026-12-21-024-b1-features.md) và [bài học 024](../../../rut_kinh_nghiem/2026-12-21-024-b1-features.md), L dùng chung tăng 4 TP validation nhưng mất 8 TP pilot, 7 TP RMIT và 4.055 TP PhiUSIIL. Thử L chỉ trên LinearSVC (LS) và chỉ trên ExtraTrees (LT). Mỗi cấu hình giữ đầu vào và dự đoán của thành phần còn lại như 022. Giữ nguyên TF-IDF ký tự, chuẩn hóa 020, [baseline 022](baseline-b1.json), B3 016. Không mở test hay nhãn confirmation.

Mục tiêu recall ≥ 90%, FPR < 2% tương ứng ≥ 819/910 TP và ≤ 61/3.090 FP validation. Báo cả hai cấu hình, độ ổn định ngoài fold và thay đổi so 022. Chỉ đo ngoài nguồn cho ứng viên đã khóa. Tách kết quả phát triển với nghiệm thu V05, không chỉnh ngưỡng theo nguồn ngoài.

## SC-026 · Phase 5 · Tách hostname và path cho LinearSVC

Theo [bàn giao](../../../next_turn/2026-12-21-025-b1-ngram.md) và [bài học 025](../../../rut_kinh_nghiem/2026-12-21-025-b1-ngram.md), không thêm thống kê L. Kiểm giả thuyết n-gram giống nhau có giá trị khác nhau trong hostname và path. Chỉ đổi đầu vào văn bản của LinearSVC. Giữ [022](baseline-b1.json), chuẩn hóa 020, 28 biến số, ExtraTrees 400 cây đã fit từ 022, B3 016 và nhãn confirmation cùng test đóng.

Điều kiện phát triển là recall ≥ 90% và FPR < 2% (≥819 TP và ≤61 FP trên validation). Không dùng nguồn ngoài để chọn mô hình hay ngưỡng. Xác nhận mới V05 vẫn cần riêng trước khi tích hợp.

## SC-027 · Phase 5 · Hai LinearSVC và ExtraTrees

Theo [bàn giao](../../../next_turn/2026-12-21-026-b1-host-path.md) và [bài học 026](../../../rut_kinh_nghiem/2026-12-21-026-b1-host-path.md), P cứu 326 dương và mất 397 dương ngoài fold với quy tắc báo nếu một thành phần vượt ngưỡng. Kiểm xem tín hiệu riêng của P có giúp phân biệt các mẫu [022](baseline-b1.json) bỏ sót với âm dễ báo nhầm. Chỉ học lớp kết hợp trên calibration. Giữ SVM 022, SVM P 026, ExtraTrees 022, chuẩn hóa 020, B3 016, test và nhãn confirmation đóng.

Cần ≥819 TP và ≤61 FP trên 4.000 validation để đạt recall ≥90% và FPR <2%. Đối chiếu số đếm chưa làm tròn. Không thay 022, không dùng nguồn ngoài để chọn, không coi dữ liệu đã dùng là xác nhận mới V05.

## SC-028 · Phase 5 · Kiểm độ ổn định của AVG ngoài fold

Theo [bàn giao](../../../next_turn/2026-12-21-027-b1-fusion.md) và [bài học 027](../../../rut_kinh_nghiem/2026-12-21-027-b1-fusion.md), AVG tăng 8 TP và 1 FP validation nhưng mất 2 TP và thêm 1 FP pilot. So hai quy trình đã cố định, [022](baseline-b1.json) và AVG 027. Mỗi mẫu train phải được chấm đúng một lần ngoài fold cho từng quy trình và từng ngân sách. Nhóm được chấm không tham gia học đặc trưng, mô hình, calibration hay chọn ngưỡng của fold đó.

Báo riêng đạt mục tiêu recall ≥90% và FPR <2% trên tổng ngoài fold và số fold đạt đồng thời. Đánh giá lợi thế AVG bằng chênh lệch ghép cặp theo nhóm. Không chọn lại cấu hình bằng kết quả này. Đây là kiểm tra nội bộ trên train đã dùng nghiên cứu. Giữ 022, B3 016, chuẩn hóa 020, test và nhãn confirmation đóng. Chưa thay thế xác nhận mới V05.

## SC-029 · Phase 5 · Chẩn đoán phishing bị bỏ sót ngoài fold

Theo [bàn giao](../../../next_turn/2026-12-21-028-b1-stability.md) và [bài học 028](../../../rut_kinh_nghiem/2026-12-21-028-b1-stability.md), kiểm tra nguyên nhân có thể quan sát trong B1. Phân biệt thiếu tín hiệu URL, thành phần bất đồng và điểm sát ngưỡng. Đo cả số lỗi lẫn tỷ lệ theo mẫu số từng nhóm. Không suy ra nhãn sai hay quan hệ nhân quả từ tương quan. Giữ [022](baseline-b1.json), B3, test và nhãn confirmation đóng. Mục tiêu ≥90% recall, FPR <2%, không điều chỉnh bằng nhãn ngoài fold.

## SC-030 · Phase 5 · Giá trị của feature và phụ thuộc giao thức

Theo [bàn giao](../../../next_turn/2026-12-21-029-b1-errors.md) và [bài học 029](../../../rut_kinh_nghiem/2026-12-21-029-b1-errors.md), 2.961/2.995 FN chung là HTTPS nhưng AVG báo nhầm 352/894 âm HTTP. Kiểm tra riêng ảnh hưởng trực tiếp, dấu vết gián tiếp và giá trị dự đoán khi học lại. Tách độ nhạy của điểm số khỏi khả năng khái quát. Không kết luận nhãn hay nguyên nhân thực địa từ URL. Giữ [022](baseline-b1.json), B3, test và nhãn confirmation đóng. Mục tiêu recall ≥90%, FPR <2%. Không chọn lại bằng nhãn ngoài fold.

## SC-031 · Phase 5 · Giá trị bổ sung của độ dài và độ sâu path

Theo [bàn giao](../../../next_turn/2026-12-21-030-b1-feature-audit.md) và [bài học 030](../../../rut_kinh_nghiem/2026-12-21-030-b1-feature-audit.md), hoán vị độ dài làm AVG mất 1.023 TP nhưng chưa đo khả năng học lại. So bốn cấu hình trên cùng nhóm để xem hai biến bổ sung hay thay thế nhau. Giữ [baseline 022](baseline-b1.json), chuẩn hóa 020, B3, test và nhãn confirmation đóng. Không dùng phần giữ lại để chỉnh ngưỡng. Đánh giá ≥90% recall và FPR <2% theo số đếm, không thay xác nhận mới V05.

## SC-032 · Phase 5 · Trọng số phishing ngoài gốc

Theo [bàn giao](../../../next_turn/2026-12-21-031-b1-path-ablation.md) và [bài học 031](../../../rut_kinh_nghiem/2026-12-21-031-b1-path-ablation.md), giữ đủ 28 biến, kể cả độ dài và độ sâu. Kiểm tra liệu x3 có cứu thêm phishing ngoài gốc với chi phí bỏ sót ở gốc hoặc tăng báo nhầm. So AVG chính và quy trình 022 đối chứng. Đo recall ≥90% và FPR <2% theo số đếm chưa làm tròn, từng fold và gộp. Không thay [baseline 022](baseline-b1.json), B3 hay chuẩn hóa 020. Đóng test và nhãn confirmation. OOF không thay V05.

## SC-033 · Phase 5 · Sai số theo giao thức và path

Theo [bàn giao](../../../next_turn/2026-12-21-032-b1-path-weights.md) và [bài học 032](../../../rut_kinh_nghiem/2026-12-21-032-b1-path-weights.md), tái lập 1.540 FN HTTPS ngoài gốc và 189 FP HTTP gốc của AVG x3. Phân biệt độ phủ dữ liệu, ảnh hưởng của giao thức lên từng thành phần và sai số còn lại. Mục tiêu recall ≥90% và FPR <2% theo số đếm ngoài fold. Không chỉnh theo nhãn held, không thay [022](baseline-b1.json), chuẩn hóa 020 hoặc B3. Giữ test và nhãn confirmation đóng, không thay V05.

## SC-034 · Phase 5 · Che cờ HTTPS riêng cho LinearSVC

Theo [bàn giao](../../../next_turn/2026-12-21-033-b1-protocol-errors.md) và [bài học 033](../../../rut_kinh_nghiem/2026-12-21-033-b1-protocol-errors.md), kiểm tra liệu học lại hai SVM khi che cờ HTTPS có cải thiện AVG, nhất là 1.540 FN HTTPS ngoài gốc và 189 FP HTTP gốc, mà không làm tăng lỗi ở lớp đối diện. Mục tiêu recall ≥90%, FPR <2% theo số đếm từng fold và gộp. Giữ [baseline 022](baseline-b1.json), B3, chuẩn hóa 020, x3. Đóng test và nhãn confirmation, không dùng OOF thay V05.

## SC-035 · Phase 5 · Độ phủ dữ liệu

Theo [bàn giao](../../../next_turn/2026-12-21-034-b1-svm-https.md) và [bài học 034](../../../rut_kinh_nghiem/2026-12-21-034-b1-svm-https.md), kiểm tra độ phủ theo lớp của dữ liệu fit và sai số ngoài fold, ưu tiên âm HTTP gốc và dương HTTPS ngoài gốc. Recall ≥90%, FPR <2% là mục tiêu nghiên cứu. Không ép B1 đạt mốc bằng cách học đặc điểm nguồn, chỉnh ngưỡng theo held hoặc mở test. Giữ [baseline 022](baseline-b1.json), B3, chuẩn hóa 020, FULL x3 và nhãn confirmation đóng. Phân biệt nguồn bổ sung train và xác nhận mới V05.

## SC-036 · Phase 5 · Thiên lệch dữ liệu và nguồn

Theo [bàn giao](../../../next_turn/2026-12-21-035-b1-coverage.md) và [bài học 035](../../../rut_kinh_nghiem/2026-12-21-035-b1-coverage.md), kiểm tra phân bố nhãn, dấu hiệu nhận biết đợt lấy mẫu và lỗi ngoài fold. Một nguồn PhreshPhish, hai đợt pilot và fresh theo chỉ mục có sẵn. Không suy nguồn từ nhãn hoặc coi các đợt là hai nhà cung cấp độc lập. Mục tiêu recall ≥90%, FPR <2% không biện minh việc chỉnh theo held. Giữ [022](baseline-b1.json), B3, FULL x3, 020, test và nhãn confirmation đóng. Không thay V05.

## SC-037 · Phase 5 · Nguồn bổ sung và xác nhận độc lập

Theo [bàn giao](../../../next_turn/2026-12-22-036-b1-source-bias.md) và [bài học 036](../../../rut_kinh_nghiem/2026-12-22-036-b1-source-bias.md), ưu tiên nguồn Việt Nam trên Kaggle có URL, hai nhãn đúng nghĩa, thời gian, xuất xứ và giấy phép. Tách nguồn phát triển khỏi ứng viên xác nhận trước khi phân tích. Không suy nhãn từ đuôi miền, thứ hạng hay danh sách chặn. Không dùng lại nguồn đã xem làm xác nhận mới. Giữ [022](baseline-b1.json), B3, 020, x3, test và nhãn confirmation đóng. Không fit, chấm điểm hay đổi ngưỡng.

## SC-038 · Phase 5 · Tương thích ba nguồn đã chốt

Theo [bàn giao](../../../next_turn/2026-12-22-037-dataset-audit.md) và [bài học 037](../../../rut_kinh_nghiem/2026-12-22-037-dataset-audit.md), giữ tách nguồn theo mục đích. Theo yêu cầu mới, hoãn Mowar–Jain, kiểm toán PhreshPhish, PhishVN v4 và PhishVN Content Study. Đối chiếu từng biến B1, B3 và n-gram, chỉ rõ phần có thể ghép sau tái trích xuất. Không tự gán giao thức thực hoặc nhãn. Giữ [022](baseline-b1.json), B3, 020, x3, test và nhãn confirmation đóng. Không fit hoặc chấm điểm.

## SC-039 · Phase 5 · Hostname chung

Theo [bàn giao](../../../next_turn/2026-12-22-038-feature-compatibility.md) và [bài học 038](../../../rut_kinh_nghiem/2026-12-22-038-feature-compatibility.md), tạo bộ đầu vào chỉ từ hostname cho PhreshPhish và PhishVN v4. Kiểm trùng miền đăng ký thay vì dựa vào chuỗi có path. Không nhập bronze, val, challenge, test, confirmation, nguồn 037 hoặc Content Study. Giữ [022](baseline-b1.json), 020, B3 và x3 ở quy trình gốc. Không fit hoặc chọn ngưỡng.

## SC-040 · Phase 5 · Đối chứng nguồn B1

Theo [bàn giao](../../../next_turn/2026-12-22-039-hostname.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-039-hostname.md), so PH, VN và BOTH trên 9 số hostname cùng n-gram 2–5. So tác động của cả quy trình fit và hiệu chuẩn theo nguồn trên cùng train ngoài fold. Không dùng đường dẫn, cờ giao thức, nguồn, nhóm hay mã hàng làm feature. Không suy x3 ngoài root từ hostname. Không sửa baseline 022, B3, x3 gốc, không dùng validation, confirmation hoặc test để fit hay đo. Thiếu khóa nội dung PhishVN nên BOTH chỉ là thí nghiệm phát triển, chưa chứng minh độc lập nội dung.

## SC-041 · Phase 5 · Trọng số nguồn B1

Theo [bàn giao](../../../next_turn/2026-12-22-040-hostname.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-040-hostname.md), so BOTH 040 tự nhiên và cân bằng 50/50 chỉ khi fit hai bộ phân loại. Kiểm giả thuyết PH lấn át VN qua AP, phân bố điểm và số đếm từng nguồn. Giữ 9 biến hostname, n-gram 2–5, baseline 022, B3, x3 gốc, test và confirmation đóng. Không coi nguồn dữ liệu là feature hoặc tuyến suy luận. Chỉ đánh giá phát triển do thiếu đối chiếu nội dung xuyên nguồn.

## SC-042 · Phase 5 · Trọng số hiệu chuẩn B1

Theo [bàn giao](../../../next_turn/2026-12-22-041-weights.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-041-weights.md), giữ fit 50/50 của 041 và so trọng số tự nhiên với 50/50 chỉ trong logistic hiệu chuẩn. Kiểm liệu cân bằng nguồn ở bước này cải thiện xác suất và phát hiện trên VN mà vẫn kiểm soát báo nhầm trên cả hai nguồn. Giữ baseline 022, B3 và x3 gốc. Không dùng nguồn làm feature hoặc chọn ngưỡng suy luận riêng. Test và confirmation đóng, không dùng validation để điều chỉnh.

## SC-043 · Phase 5 · B1 đầy đủ và lỗi chung

Theo [bàn giao](../../../next_turn/2026-12-22-042-calibration.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-042-calibration.md), dừng chỉnh calibration hostname. Theo yêu cầu mới quay lại PhreshPhish B1 đủ 28 biến và n-gram, tách kết quả VN chỉ hostname. Tổng kết 001–042 theo loại bằng chứng. Giữ baseline 022, chuẩn 020, x3, B3, test và nhãn confirmation đóng. Không tối ưu theo lỗi, không sửa nhãn, không xuất mô hình triển khai.

## SC-044 · Phase 5 · N-gram hostname và đuôi miền

Theo [bàn giao](../../../next_turn/2026-12-22-043-b1-errors.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-043-b1-errors.md), kiểm nguy cơ học thuộc các chuỗi hiếm và độ nhạy với đuôi miền trên B1 đầy đủ. Phân biệt khả năng khái quát sang nhóm miền mới với mức phụ thuộc tín hiệu. Giữ 022, 020, x3, B3, test và nhãn confirmation đóng. Không đổi mô hình hoặc ngưỡng theo kết quả held.

## SC-045 · Phase 5 · B3 bổ sung được gì cho B1?

Theo [bàn giao](../../../next_turn/2026-12-22-044-hostname.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-044-hostname.md), ngừng chỉnh n-gram, kiểm tính bổ sung trên pilot PhreshPhish. Đo B3 cứu bao nhiêu FN của B1, báo nhầm mới, lỗi chung và khả năng ghép ở ngưỡng gốc. Khóa B1 022, chuẩn 020, CatBoost F07 và hiệu chuẩn B3 016. Không fit, không chọn ngưỡng hay tuyến bằng pilot. Giữ test và nhãn confirmation đóng.

## SC-046 · Phase 5 · Kết hợp điểm ngoài fold

Theo [bàn giao](../../../next_turn/2026-12-22-045-b1-b3.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-045-b1-b3.md), so trung bình có trọng số và Logistic Regression trên cặp xác suất B1, B3 ngoài nhóm. Pilot train từng tham gia fit nên phải học lại bản đối chứng trong fold. Giữ nguyên artifact 022 và B3 016 cùng ngưỡng đã khóa. Không dùng pilot validation 045, test, confirmation hoặc nhãn nguồn ngoài để học hay chấm. Không xuất model triển khai.

## SC-047 · Phase 5 · Độ ổn định của ghép điểm

Theo [bàn giao 046](../../../next_turn/2026-12-22-046-score-fusion.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-046-score-fusion.md), kiểm tra 25/75 và 50/50 B1/B3 ở hai ngân sách FPR nghiêm ngặt 1,5% và 2%. Đo số lần vượt giới hạn 2% trên nhóm mới và Recall đánh đổi. Không thay 022, chuẩn 020, B3 016, không dùng pilot validation, test, confirmation hay nhãn VN. Chỉ chấm đối chứng trên pilot train, không xuất mô hình.

## SC-048 · Phase 5 · Vì sao một số fold vượt 2%?

Theo [bàn giao 047](../../../next_turn/2026-12-22-047-fusion-stability.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-047-fusion-stability.md), đo độ nhạy FPR khi thay riêng mẫu chọn ngưỡng và khi thay riêng thành phần nhóm website chấm. Đo mức tập trung và lặp lại lỗi. Giữ 25/75 và 50/50, ngân sách chọn ngưỡng <1,5%, không tối ưu bằng nhãn chấm. Không đổi B1 022, chuẩn 020, B3 016. Chỉ dùng pilot train, đóng pilot validation, confirmation và test.

## SC-049 · Phase 5 · Trung vị ngưỡng bootstrap

Theo [bàn giao 048](../../../next_turn/2026-12-22-048-fpr-diagnosis.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-048-fpr-diagnosis.md), so ngưỡng 047 với trung vị bootstrap theo nhóm cho B1/B3 25/75 và 50/50. Giữ FPR phần chọn ngưỡng <1,5% kể cả dự phòng B1. Kiểm số fold chấm vượt 2%, độ phân tán, chi phí Recall và nhóm báo nhầm lặp. Không thay B1 022, chuẩn 020 hoặc B3 016. Chỉ dùng pilot train, đóng pilot validation, confirmation và test.

## SC-050 · Phase 5 · Nhóm hợp pháp bị báo nhầm lặp lại

Theo [bàn giao 049](../../../next_turn/2026-12-22-049-bootstrap-median.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-049-bootstrap-median.md), điều tra 57 nhóm âm có FP cả 5 seed ở B1/B3 25/75 và đối chiếu 53 nhóm ở 50/50. Đo đóng góp điểm và đặc trưng, đối chiếu nhóm tương đồng và tìm dấu hiệu xung đột nhãn. Không học ngoại lệ, loại hàng hay đổi ngưỡng. Giữ 047 ở 1,5%, baseline 022, chuẩn 020 và B3 016. Chỉ pilot train. Pilot validation, confirmation và test đóng.

## SC-051–057 · Phase 5 · Từ lỗi bỏ sót đến kiểm chứng feature

Theo [bàn giao 050](../../../next_turn/2026-12-22-050-persistent-fp.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-050-persistent-fp.md), đo lỗi chung B1/B3, kiểm 62 biến và chỉ thử bổ sung tín hiệu có thể tính nhất quán. Giữ baseline 022, chuẩn 020, B3 016 và quy tắc 047 với ngân sách FPR <1,5%. Chỉ học bản đối chứng trên pilot train, giữ pilot validation, confirmation và test đóng. Không học theo ID hoặc nguồn. Không dùng dữ liệu chấm để fit, hiệu chuẩn hay chọn ngưỡng. Đây là nghiên cứu trước G2.

## SC-053–057 · Nhóm biến bổ sung cho B3 nghiên cứu

Từ 051, nhóm FN có ô mật khẩu, form sang miền khác và từ thúc giục nhiều hơn đối chứng. Thử tương tác có sẵn ở thời điểm suy luận. Không gán nhãn mới, không dùng trường nhận dạng, thống kê theo nhãn hay nguồn. Tất cả biến dưới đây có phạm vi toàn trang. 052 xác minh cùng tỷ lệ liên kết ngoài 0 có thể có hoặc không có anchor. Việc tách hai trường hợp cần DOM gốc trên toàn pilot.

## SC-058 · Phase 5 · Kiểm soát thiên lệch giao thức và cấu trúc URL

Theo [bàn giao 057](../../../next_turn/2026-12-22-057-study.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-057-study.md), đo chênh lệch có điều kiện và thử cân bằng một phần dữ liệu học B1. Ưu tiên giảm FN HTTPS ngoài gốc và FP HTTP gốc. Giữ nguyên ngưỡng số 047 ở mức 1,5%, B1 022, chuẩn 020 và B3 016. Chỉ chạy bản nghiên cứu trên pilot train. Không dùng biến bổ sung 055, pilot validation, confirmation hay test. Không xuất model hoặc ngoại lệ theo miền.

## SC-059 · Phase 5 · Đặc trưng DOM từ HTML gốc

Theo [bàn giao 058](../../../next_turn/2026-12-22-058-url-bias.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-058-url-bias.md), mở rộng bộ đo nghiên cứu, kiểm độ phủ và phân bố trên bốn nhóm giao thức × path trước khi fit. Không thay schema sản xuất, ngưỡng số 047, B1 022, chuẩn URL 020, B3 016. Không fit, không mở pilot validation, confirmation và test. Không truy cập website, chạy JS, tải tài nguyên trang hoặc gửi biểu mẫu.

## SC-060 · Phase 5 · Giá trị dự đoán của DOM

Theo [bàn giao 059](../../../next_turn/2026-12-22-059-dom-coverage.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-059-dom-coverage.md), so B3 016 gốc với Navigation, Form và Combined trên pilot train. Đo lợi ích trên bốn nhóm URL và lỗi chung 051. Giữ B1 022, chuẩn 020, ngưỡng số 047 và bản B3 đang khóa. Chỉ fit bản nghiên cứu. Không dùng lỗi 051 để chọn hàng học, không mở pilot validation, confirmation hay test.

## SC-061 · Phase 5 · Tách từng biến điều hướng

Theo [bàn giao 060](../../../next_turn/2026-12-22-060-dom-ablation.md) và [bài học](../../../rut_kinh_nghiem/2026-12-22-060-dom-ablation.md), đo riêng giá trị thêm vào B3 và giá trị khi có bốn biến còn lại. Kiểm nguy cơ dựa vào HTML thiếu điều hướng, cấu trúc URL hoặc một vài nhóm. Chỉ pilot train. Giữ baseline B1 022, chuẩn 020, B3 016, ngưỡng số 047. Đóng pilot validation, confirmation và test.

## SC-062 · Phase 5 · Số liên kết và tỷ lệ nội miền

Theo [bàn giao 061](../../../next_turn/2026-12-23-061-navigation.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-061-navigation.md), so giá trị của số đếm chính xác, phân khoảng và tỷ lệ nội miền. Kiểm tra lợi ích khi có đích hữu dụng, với HTML ngắn và số đếm chưa gặp. Chỉ pilot train. Giữ B1 022, chuẩn 020, B3 016 và ngưỡng 047. Không mở pilot validation, confirmation hoặc test.

## SC-063 · Thiếu liên kết và chất lượng bản HTML

Theo [bàn giao 062](../../../next_turn/2026-12-23-062-link-bins.md) và [bài học 062](../../../rut_kinh_nghiem/2026-12-23-062-link-bins.md), kiểm tra vì sao 21,6/23,8 TP tăng ròng nằm ở trang không có đích hữu dụng. Phân biệt không có thẻ a, có a nhưng không có đích HTTP(S) hợp lệ, có đích, thiếu HTML. Thống kê theo nhãn gốc và dấu hiệu chất lượng trước khi so lỗi cùng cấu trúc. Không gán lại nhãn hay coi thiếu liên kết là lỗi thu thập. Không chạy JS, tải trang, thu thập thêm dữ liệu hoặc xuất định danh.

<a id="lộ-trình-063072"></a>

## Lộ trình 063–072 · ML truyền thống

[Chi tiết từng lượt](plan.md#lộ-trình-063072) · [Theo dõi](tasks.md#lộ-trình-063072). 063–073 thuộc Phase 5. Lượt 074 rà điều kiện vào Phase 6 và 004. Không tự động chuyển bước khi thiếu bằng chứng. Mỗi lượt cần đăng ký chi tiết trước khi chạy theo nhật ký mới nhất. Giữ test cuối đóng trong toàn bộ lộ trình, không dùng lại confirmation cũ để chọn mô hình, không thay điều kiện G2. B1 022, chuẩn URL 020, B3 016 và ngưỡng 047 là đối chứng cố định. W25, W50 là các tuyến nghiên cứu. PhoBERT, XLM-R và B4 tiếp tục theo bộ 004 sau khi đủ điều kiện.

## SC-064 · Phase 5 · Kiểm toán 327 hàng lỗi chung

Theo [bàn giao 063](../../../next_turn/2026-12-23-063-link-diagnosis.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-063-link-diagnosis.md), xác định lỗi do điểm gần ngưỡng, thiếu tín hiệu đang đo hay tín hiệu có mặt nhưng đóng góp không đủ. Kiểm giao với 723 trang thiếu đích ít dấu hiệu HTML thiếu trước khi áp dụng kết luận 063. Giữ chuẩn 020, baseline 022, B3 016, ngưỡng số 047 và ngưỡng B3 riêng 051. Chỉ pilot train. Không chọn mẫu fit từ lỗi, chỉnh nhãn, xuất định danh, thay ngưỡng hoặc mở pilot validation, confirmation và test. Không suy ra nguyên nhân nhân quả hay số mẫu cần PhoBERT từ HTML tĩnh.

## SC-065 · Phase 5 · HTML trùng, cấu trúc DOM và query

Theo [bàn giao 064](../../../next_turn/2026-12-23-064-miss-audit.md) và [bài học 064](../../../rut_kinh_nghiem/2026-12-23-064-miss-audit.md), kiểm tra 327 mẫu có tập trung ở mẫu trang lặp và chênh lệch điểm còn bao nhiêu khi đối chứng cũng không có query. Phân biệt trùng byte, dấu vân tay văn bản và khung DOM. Không suy ra giao diện hiển thị giống nhau từ HTML tĩnh. Giữ chuẩn 020, baseline 022, B3 016, ngưỡng số 047 và B3 riêng 051. Chỉ pilot train, không thay nhãn, không mở pilot validation, confirmation hoặc test. Không dùng lỗi để fit hay chọn ngưỡng.

## SC-066 · Phase 5 · Đánh giá khả năng chuyển nguồn

Theo [bàn giao 065](../../../next_turn/2026-12-23-065-template-audit.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-065-template-audit.md), đo khả năng chuyển nguồn đúng phạm vi dữ liệu. Phân biệt B1 022 đủ URL, đối chứng hostname hai chiều 040 và hệ thống B3/W25/W50 trên snapshot đủ điều kiện. Không suy giao thức, query hoặc HTML bị thiếu, không gán âm từ nguồn khác. Không coi các lần đo trên nguồn phát triển đã xem là nghiệm thu độc lập. Giữ chuẩn 020, baseline 022, B3 016 và ngưỡng số 047. Chỉ dùng nguồn phát triển, đóng pilot validation, confirmation và test. Không dùng nguồn dành cho 069.

## SC-067 · Phase 5 · Cân bằng dữ liệu

Theo [bàn giao](../../../next_turn/2026-12-23-066-cross-source.md) và [bài học 066](../../../rut_kinh_nghiem/2026-12-23-066-cross-source.md), đo lợi ích trọng số ngôn ngữ và cấu trúc URL trên cùng hàng, kiểm riêng ảnh hưởng quy mô. Giữ B1 022, chuẩn 020, B3 016, ngưỡng 047 theo seed/fold và B3 riêng 051. Đóng pilot validation, confirmation và test. [Lộ trình mới](plan.md#lộ-trình-063072) hoãn xác nhận đến khi đủ điều kiện Phase 6, giữ cách ly nguồn, yêu cầu G2 và điều kiện sang 004.

## SC-068 · Phase 5 · Bất đồng thương hiệu

Theo [bàn giao 067](../../../next_turn/2026-12-23-067-language-url.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-067-language-url.md), kiểm riêng ghép B1 pilot gốc với B3 cân bằng URL và giá trị tăng thêm của hai cờ thương hiệu HTML so với tên miền đăng ký. Không sửa schema sản phẩm, chuẩn 020, B1 022, B3 016, ngưỡng 047 và 051. Chỉ pilot train, không mở validation, xác nhận, nguồn dự phòng 072 hoặc test.

## SC-069 · Phase 5 · Học từ mẫu khó ngoài nhóm

Theo [bàn giao 068](../../../next_turn/2026-12-23-068-brand.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-068-brand.md), thử tăng trọng số B3 cho lỗi khó do W25 dự đoán ngoài nhóm bên trong learn. Giữ B1 pilot gốc để cô lập tác động, so W25 gốc và cờ tiêu đề riêng. Không thay chuẩn 020, B1 022, B3 016, ngưỡng 047/051. Đóng pilot validation, confirmation, nguồn dành cho 072 và test. Không dùng danh sách lỗi 068.

## SC-070 · Phase 5 · Đo ảnh hưởng quy mô B1

Sau [bàn giao](../../../next_turn/2026-12-23-069-hard-mining.md) và [bài học 069](../../../rut_kinh_nghiem/2026-12-23-069-hard-mining.md), ưu tiên kiểm giả thuyết thiếu dữ liệu trước khi tinh chỉnh tiếp. Hoãn ghép theo độ tin cậy. So các mốc lồng nhau trên cùng hàng chấm, giữ chuẩn 020, cấu hình B1 022, B3 gốc và ngưỡng tương ứng. Không dùng nguồn 072, pilot validation, confirmation hay test. Không thay điều kiện G2.

## SC-071 · Phase 5 · Quy mô HTML của B3

Theo [bàn giao](../../../next_turn/2026-12-23-070-learning-curve.md) và [bài học 070](../../../rut_kinh_nghiem/2026-12-23-070-learning-curve.md), khóa B1 ở đường B 77.243 hàng. Chỉ thay quy mô learn B3. Giữ CatBoost 180 vòng, 62 biến gốc, calibration Platt tự nhiên, chuẩn 020 của B1, baseline 022 và ngưỡng 047, 051. Không dùng cờ thương hiệu mới, trọng số, mining hoặc điều chỉnh ngưỡng. Không mở pilot validation, confirmation, nguồn 072 và test. Hoãn tối ưu hyperparameter.

## SC-072 · Lộ trình 072–074

Theo [bàn giao 071](../../../next_turn/2026-12-23-071-html-scale.md) và [bài học 071](../../../rut_kinh_nghiem/2026-12-23-071-html-scale.md), ưu tiên phân tích thiếu thông tin. Giữ đề xuất đảo thứ tự nhóm làm đối chứng dự phòng. Lộ trình này thay lịch xác nhận 072 cũ. T019 còn mở. Cách ly nguồn xác nhận, test cuối và pilot validation. Không nghiệm thu bằng dữ liệu phát triển.

- 072 tái lập W50 50.003 hàng, kiểm toán 438,4 FN HTTPS ngoài gốc trung bình mỗi seed. Phân biệt thiếu dữ liệu, thiếu tín hiệu trong 62 biến, bất đồng và lỗi chung. Không thay mô hình hoặc ngưỡng.
- 073 kiểm độ phủ và giá trị tăng thêm của nội dung, mục đích trang, ngữ cảnh yêu cầu dữ liệu nhạy cảm trên train. So từng tín hiệu với 62 biến và nhóm hợp lệ tương đồng. Kiểm riêng FPR HTTPS gốc, trùng mẫu, ngôn ngữ và sai lệch nguồn. Chưa fit encoder.
- 074 rà bằng chứng ML, T019, điều kiện xác nhận độc lập, G2 và XAI. Chỉ mở nghiên cứu PhoBERT, XLM-R và B4 theo [004](../004-text-fusion/spec.md) khi đủ điều kiện. Nếu chưa đủ, ghi phần thiếu và tiếp tục cách ly nguồn.

## SC-073 · Ngữ cảnh văn bản và điều hướng

Theo [bàn giao](../../../next_turn/2026-12-24-072-https-misses.md) và [bài học 072](../../../rut_kinh_nghiem/2026-12-24-072-https-misses.md), kiểm tra liệu văn bản, mục đích gợi ý, quan hệ giữa yêu cầu nhạy cảm và lời kêu gọi hành động hoặc điều hướng có bổ sung thông tin cho 62 biến hay không. Chỉ dùng HTML tĩnh train. Giữ B1 022, B3 016, ngưỡng 047, B3 riêng 051, không fit encoder và không mở test, xác nhận hoặc pilot validation. Tín hiệu từ khóa không xác lập ý định thực. Không lấy danh sách lỗi để học.

## SC-074 · Rà soát trước nghiệm thu

Theo [bàn giao 073](../../../next_turn/2026-12-24-073-content.md) và [bài học 073](../../../rut_kinh_nghiem/2026-12-24-073-content.md), rà bằng chứng đã công bố trong repo. Tách ba câu hỏi về giới hạn đặc trưng tĩnh, khả năng nghiệm thu ML và XAI, điều kiện mở [004](../004-text-fusion/spec.md). Không fit, chọn ngưỡng hoặc đọc dữ liệu cách ly. Giữ baseline 022, B3 016 và ngưỡng 047 cùng 051 của các phép đối chứng. Không tự thay tuyến bằng W50.

## SC-075 · Lộ trình 075–077

Theo [bàn giao 074](../../../next_turn/2026-12-24-074-readiness.md) và [bài học](../../../rut_kinh_nghiem/2026-12-24-074-readiness.md), tiếp tục Phase 5. Giữ B1 022, B3 016, ngưỡng nghiên cứu 047 và B3 riêng 051. Chưa mở xác nhận, test hoặc 004.

- 075 rà nguồn độc lập, ưu tiên Việt Nam hai lớp theo T019. Tách nguồn có nhãn hai lớp khỏi nguồn có đủ đầu vào và quyền xác nhận.
- 076B kiểm P1, E-ID, XAI và p95 trên fixture phát triển theo điều kiện đã đăng ký.
- 077B rà hiệu chuẩn, bằng chứng từng tuyến, khả năng khóa bundle và G2. Không tự động mở Phase 6. Đăng ký chi tiết 076B và 077B theo nhật ký ngay trước từng lượt.

## SC-075B · CompPhish v5

Theo [bàn giao 075](../../../next_turn/2026-12-26-075-sources.md) và [bài học](../../../rut_kinh_nghiem/2026-12-26-075-sources.md), kiểm chuyển nguồn quốc tế một lần theo yêu cầu mới. Chỉ mở CompPhish v5. Test dự án, nguồn khác cách ly và xác nhận 072 cũ tiếp tục đóng. B1 022 và B3 016 dùng artifact khóa. W50 đối chứng pilot 071 và W50 ghép 21 biến 073 giữ ngưỡng 047 theo seed/fold. Không học, hiệu chuẩn, chỉnh ngưỡng hoặc chọn ứng viên trên CompPhish. Nếu thiếu trọng số, chỉ tái tạo trên train cũ khi được duyệt, kiểm replay trước khi suy luận. Không coi là xác nhận Việt Nam hoặc tự duyệt G2.

## SC-076 · Báo nhầm khi chuyển nguồn

Theo [bàn giao 075B](../../../next_turn/2026-12-26-075b-compphish.md) và [bài học](../../../rut_kinh_nghiem/2026-12-26-075b-compphish.md), ưu tiên chẩn đoán Phase 5 trước kiểm vận hành 076B. Giữ 022, 016, 047 và test đóng. Không gắn dữ liệu hay đầu ra chấm CompPhish, không fit, chọn ngưỡng hoặc tối ưu theo nguồn đó. Chỉ dùng trọng số replay train cũ. Phân biệt bằng chứng trên dữ liệu phát triển với giả thuyết về 075B. Không nghiệm thu G2.

## SC-077 · Trọng số trang gốc và cờ HTTPS

Theo [bàn giao](../../../next_turn/2026-12-26-076-source-fpr.md) và [bài học 076](../../../rut_kinh_nghiem/2026-12-26-076-source-fpr.md), thử giảm báo nhầm trang gốc mà không mất Recall HTTPS ngoài gốc. Phase 5, đối chứng B1 pilot và W50, giữ B3 pilot theo fold. Không thay artifact 022, 016 hoặc ngưỡng 047. Không gắn CompPhish hay đầu ra chấm của nó, không lấy danh sách lỗi làm train. Test và xác nhận đóng. 076B và rà G2 ở 077B còn mở.

## Lộ trình 078–081

Theo [bàn giao 077](../../../next_turn/2026-12-26-077-root-https.md) và [bài học 077](../../../rut_kinh_nghiem/2026-12-26-077-root-https.md), giữ ROOT làm đối chứng nghiên cứu. Phase 5, giữ 022, 016, 047 và tách nhóm. Không học, chỉnh ngưỡng hoặc chọn mô hình từ CompPhish. Test và xác nhận cũ đóng. 076B và 077B vẫn mở.

- 078 giảm một phần ảnh hưởng trực tiếp của cờ HTTPS trong B1, đánh giá B1 và W50 với B3 pilot cố định.
- 079 đo đóng góp từng nhóm feature URL và HTML, kiểm tra dấu hiệu phụ thuộc nguồn.
- 080 kiểm độ ổn định trên nguồn phát triển, thời gian và ngôn ngữ, tách khác biệt độ phủ khỏi khác biệt mô hình.
- 081 kiểm toán rò rỉ, thiên lệch, học tắt và tái sử dụng validation.
- 081B chỉ xác nhận một lần khi có nguồn độc lập mới đủ điều kiện và bundle khóa. Không dùng test thay thế. Không tự mở Phase 6.

## SC-079 · Báo nhầm trên HTTPS gốc

Theo [bàn giao 078](../../../next_turn/2026-12-26-078-partial-https.md) và [bài học](../../../rut_kinh_nghiem/2026-12-26-078-partial-https.md), giữ ROOT không nhiễu. Mục tiêu chính là tìm nhóm đặc trưng mà khi bỏ và học lại thì W50 báo nhầm ít hơn trên 967 trang hợp lệ HTTPS có path /, kể cả có query. Đo cả lỗi mới và phishing bị mất. Phase 5, thí nghiệm phát triển, không thay 022, 016, 047, 051. Cách ly CompPhish, test và xác nhận. Không dùng danh sách lỗi làm dữ liệu học.

## SC-080 · Đối chiếu từ bộ nhớ đệm

Theo [bàn giao](../../../next_turn/2026-12-26-079-https-root.md) và [bài học 079](../../../rut_kinh_nghiem/2026-12-26-079-https-root.md), giữ ROOT, B3 pilot và ngưỡng 047. Kiểm khác biệt miền, query và path ở HTTPS gốc. Dùng artifact và đầu vào phát triển đã lưu trên Kaggle, không fit. Không thay 022, 016, 051. CompPhish, test và xác nhận đóng.

## SC-081 · Kiểm toán tính độc lập

Theo [bàn giao](../../../next_turn/2026-12-26-080-source-cache.md) và [bài học 080](../../../rut_kinh_nghiem/2026-12-26-080-source-cache.md), ưu tiên kiểm toán Phase 5. Khóa ROOT, 022, 016, 047, 051. Không fit, tối ưu, chọn ứng viên, thay ngưỡng hay thay nhãn. Không gắn CompPhish hoặc kết quả chấm nguồn đó. Test và xác nhận đóng. Phần nguồn mới chuyển sang 081B. Tách lỗi trực tiếp, tái sử dụng lịch sử và rủi ro chưa đo được.

## Lộ trình 082–085 · Phase 5

Theo [bàn giao 081](../../../next_turn/2026-12-26-081-audit.md), [bài học 081](../../../rut_kinh_nghiem/2026-12-26-081-audit.md) và [cảnh báo 065](../../../../reports/kaggle-065.md), tái lập tính độc lập của đánh giá trước khi tối ưu. Giữ ROOT, 022, 016, 051 và 047 làm đối chứng lịch sử. Không gắn CompPhish, không đọc test hay nguồn xác nhận. Không tự mở 081B, Phase 6, 004 hoặc duyệt G2.

- 082 kiểm toán 001–081 và 075B, khôi phục nhật ký thiếu từ Git, ghi sổ rủi ro và bắt buộc kiểm vai trò mẫu, nhóm, nguồn gốc ngưỡng.
- 083 đánh giá ROOT theo nhóm lồng nhau, tách learn, calibration, tune và held trong mỗi lần chia. Không dùng ngưỡng cũ cho số đo độc lập.
- 084 so cặp với đối chứng lịch sử và phân tích độ ổn định. Không gán mọi chênh lệch cho leakage.
- 085 kiểm thiên lệch và học tắt theo nguồn và cấu trúc URL. Chỉ đề xuất xác nhận mới sau khi khóa quy trình.

### SC-083 · ROOT với ngưỡng lồng nhau

Theo [082](../../../next_turn/2026-12-27-082-leakage-guard.md), [bài học](../../../rut_kinh_nghiem/2026-12-27-082-leakage-guard.md) và [sổ rủi ro](../../../rut_kinh_nghiem/TONG_HOP.md), đo lại ROOT nghiên cứu 077 trong Phase 5. Mục tiêu là đánh giá khi bộ chọn ngưỡng chỉ thấy tune thuộc đúng fold hiện tại. Không chọn lại mô hình, tỷ lệ ghép hoặc ngân sách. Cố định B1 022, B3 016, chuẩn 020 và các mốc 047/051 trong lịch sử. Dựng mới bản nghiên cứu theo cấu hình cũ, không ghi đè artifact. Không gắn nguồn chấm CompPhish, test, confirmation hay dùng validation cũ để fit, chọn hoặc chấm.

Chỉ báo số đo khi vượt đủ kiểm tra độc lập nội bộ trên 25 fold và truy vết được cả 75 ngưỡng. Chỉ tiêu phát triển Recall ≥80%, FPR <2%, kỳ vọng Recall ≥90%. Báo cả mức vi phạm từng fold và seed. Dù đạt, pilot đã dùng trong khám phá nhiều vòng nên không thay thế xác nhận độc lập, không xét G2, không thay bằng chứng B1 Việt Nam và không mở Phase 6.

### SC-084 · Đối chiếu ROOT 077 và 083

Theo [bàn giao 083](../../../next_turn/2026-12-27-083-root-nested.md), [bài học](../../../rut_kinh_nghiem/2026-12-27-083-root-nested.md) và [sổ rủi ro](../../../rut_kinh_nghiem/TONG_HOP.md), kiểm tra từng hàng trên cùng seed/fold để xác định chênh lệch đến từ điểm hay quyết định tại ngưỡng. Giải thích năm fold W50 có dự phòng vi phạm FPR của 083, so với 20 fold khác. Tách biến động khi lấy lại nhóm tune, thành phần held, nhóm URL và lỗi dai dẳng. Báo giới hạn khi các nguyên nhân cùng xuất hiện.

Phase 5, chỉ phát lại nghiên cứu. Không fit, chọn mô hình, tối ưu theo held hay thay artifact. B1 022, B3 016, chuẩn hóa 020, ROOT, 047 và 051 giữ nguyên. Các phép có ngưỡng 077/047 chỉ mô tả lịch sử vì giao tune đã biết. Không gắn CompPhish, test, xác nhận hoặc kết quả chấm ngoài. Không coi khác biệt với 077 là ước lượng nhân quả của leakage. Chưa xét G2, không chuyển sang Phase 6.

### SC-085 · Thiên lệch HTTPS, cấu trúc URL và giới hạn feature

Theo [bàn giao](../../../next_turn/2026-12-27-084-root-paired.md), [bài học 084](../../../rut_kinh_nghiem/2026-12-27-084-root-paired.md) và [sổ rủi ro](../../../rut_kinh_nghiem/TONG_HOP.md), phân biệt ba giả thuyết trên ROOT 083 đã khóa. (1) Phân phối lớp khác nhau theo nguồn và kiểu URL. (2) Mô hình dùng tín hiệu dễ học như HTTPS và cấu trúc URL, có thể đánh đổi Recall lấy FPR. (3) Trong cùng cấu trúc, đầu vào hiện có không tách đủ hai lớp, hoặc còn tín hiệu nhưng điểm chưa qua ngưỡng. Đo bằng chứng thuận và nghịch, nêu rõ những điều chưa định danh được.

Phase 5. Chỉ inference và thống kê. Giữ ROOT 083, 75 pin, baseline B1 022, B3 016, chuẩn 020, 047 và 051 lịch sử. Không chọn feature, thuật toán hay ngưỡng theo held hoặc nguồn ngoài. Chỉ dùng bảng tổng hợp đã công bố khi so bên ngoài. Không ghép các trang khác nhau thành cặp, không dùng nhãn bộ dữ liệu như dự đoán của một mô hình khác. Test cuối, xác nhận và CompPhish tiếp tục cách ly. Chưa mở 081B, Phase 6, 004 hoặc G2.

## SC-086 · Nhãn, HTML và tín hiệu còn thiếu trong 179 ca sai

Phase 5, theo [bàn giao 085](../../../next_turn/2026-12-27-085-root-bias.md), [bài học 085](../../../rut_kinh_nghiem/2026-12-27-085-root-bias.md) và [sổ rủi ro](../../../rut_kinh_nghiem/TONG_HOP.md). Tái hiện trên Kaggle đúng tập 179 phishing HTTPS ngoài gốc có HTML. Phân biệt sai lệch khi ghép nhãn, mâu thuẫn giữa các bản ghi, dấu hiệu trang lỗi hoặc thiếu nội dung và tín hiệu còn ngoài 62 cột của B3. So đối chứng cùng cấu trúc, thời gian và ngôn ngữ để tìm giới hạn của cách giải thích. Nêu rõ dấu hiệu nào có bằng chứng tĩnh, dấu hiệu nào cần thêm dữ liệu. Không quy nhãn sai vì điểm thấp hay ít dấu hiệu.

Chỉ kiểm toán trên PhreshPhish pilot train. Giữ ROOT 083, 75 ngưỡng, baseline 022, B3 016, chuẩn 020 và đối chứng lịch sử 047/051. Không học, đổi nhãn, chọn mô hình hoặc ngưỡng, truy cập trang thật, chạy JavaScript, ghép dự báo khác nguồn hay mở test, xác nhận hoặc CompPhish. G2, 081B và giai đoạn sau ML chưa mở để nghiệm thu.

## Lộ trình 087–092 · Tín hiệu có thể sử dụng xuyên nguồn

Phase 5. Theo [bàn giao](../../../next_turn/2026-12-27-086-root-misses.md), [bài học 086](../../../rut_kinh_nghiem/2026-12-27-086-root-misses.md) và [sổ rủi ro](../../../rut_kinh_nghiem/TONG_HOP.md). Giữ nguyên ROOT 083, baseline 022, B3 016, chuẩn 020 và đối chứng lịch sử 047/051. Thiết kế hướng đến Recall ≥ 90% và FPR < 2% với cả số liệu theo hàng và nhóm. Giữ test cuối đóng. CompPhish đã dùng để chẩn đoán, chỉ đọc định nghĩa công khai. Không lấy mẫu, thống kê từ mẫu, mô hình phụ, ngưỡng hay nhãn của nguồn đó để học hoặc chọn.

### SC-087 · Đối chiếu feature và khả năng ghép

Đối chiếu đủ F1–F70 trong từ điển CompPhish v5 với 62 cột B3, kiểm cả chiều ngược và lịch sử 001–086. Phân biệt trùng công thức khi cùng đầu vào, suy ra được, gần nghĩa, chưa có, phụ thuộc tài nguyên hoặc có nguy cơ rò nhãn. Tách đã train, đã kiểm toán và chưa thử. Cùng tên hoặc tương quan cao chưa chứng minh tương đương. Chỉ gắn biến dẫn xuất từ cùng bản chụp train bằng quy tắc sẵn có lúc suy luận. Bảng kiểm mở rộng để riêng, chưa đưa vào B3. Không đổi mô hình hay điểm số. Đối chiếu cả trường hợp thiếu HTML, phân bố theo nhóm và nguy cơ học theo đợt lấy mẫu. Không dùng kết quả 179 hàng để thêm trọng số hoặc làm tập xác nhận.

### SC-088 đến SC-092

| Lượt | Câu hỏi và sản phẩm | Điều kiện quyết định |
|---|---|---|
| 088 | So đối chứng B3 gốc với từng quan hệ giữa loại trường, form sở hữu và trạng thái đích gửi. Báo riêng đăng nhập hợp lệ, TP cứu/mất và FP thêm/sửa. | Tách các trạng thái vắng, trống, không giải được và có đích. Không lặp nguyên khối 060, không suy hành vi JavaScript. |
| 089 | Thử riêng vị trí tên thương hiệu trong URL và bất đồng giữa miền, header, footer, bản quyền, liên kết xã hội. | So với biến 068 và B3. Từ điển cố định trước fit, kiểm ngoài thương hiệu/miền đã biết, cấm dùng target. |
| 090 | Đo độ phủ và thử riêng chỉ báo liên kết tải tệp, rút gọn, nội dung ẩn và sự không nhất quán giữa trang và miền. | Xem đây là dấu hiệu tĩnh. Không gán nhãn miền bị chiếm quyền khi thiếu chứng cứ. Hoãn tín hiệu quá thưa, không tải tệp đích hoặc chạy trang. |
| 091 | Bỏ riêng từng khối và từng biến còn triển vọng, kiểm qua nhóm, thời gian, ngôn ngữ và giữ riêng từng nguồn. | Loại cải thiện chỉ do một website, nguồn, cách thu hoặc cờ thiếu. Nếu chỉ có một nguồn, ghi chưa kiểm được xuyên nguồn. |
| 092 | Đóng băng ứng viên, kiểm quyền, đủ hai lớp, đủ đầu vào, trùng lặp, độ độc lập và bằng chứng ngưỡng trước xác nhận ngoài. | Chỉ chấm một lần khi đủ điều kiện và có phạm vi duyệt. Nếu chưa đủ, báo thiếu và giữ G2 mở. Không mở test cuối hoặc dùng CompPhish lại. |

### SC-088 · Thử riêng trạng thái đích của form

Có giảm bỏ sót phishing mà không tăng báo nhầm đăng nhập hợp lệ khi biết trường nhạy cảm thuộc form nào và đích có giải được hay không? So sánh trên pilot 083 với đối chứng tái tạo. B3 giữ 62 cột, các bản thí nghiệm chỉ thêm một cột. Giữ khóa 022, ROOT 083, chuẩn 020 và ngân sách tune 1,5%. Không dùng ID lỗi 086, nhãn đích, CompPhish, test, confirmation hoặc dữ liệu mạng. Chưa có mẫu mới đạt quyền và độc lập, nên mọi so sánh 088–091 ở đây chỉ là thăm dò.

### SC-089 · Tín hiệu thương hiệu ở từng vùng

Phân biệt cờ thương hiệu khác trong từ điển và trường hợp thiếu tên miền trong vùng HTML. Giữ ROOT 083, B3 016 và baseline 022. Kiểm riêng nhóm không có thương hiệu nào được danh sách cố định nhận diện ở title, H1, logo và footer. Cột xung đột bằng 0 và cả bốn cờ trùng tên đều bằng 0. Nhóm này có thể gồm trang không nêu thương hiệu. Không suy kết quả cho thương hiệu mới từ nhóm này. Tách nhóm miền/DOM theo 083. Cách ly test, xác nhận và CompPhish.

### SC-090 · Đích tải tệp và dấu hiệu HTML tĩnh

Đối chiếu từng biến về đích có đuôi tệp rủi ro F57, dịch vụ rút gọn trong HTML F58, phần tử ẩn F59 và mẫu chuỗi JavaScript F61. Chỉ đọc bảng số 087, không truy cập trang thật, theo liên kết, tải tệp hoặc chạy mã từ website. Giữ toàn bộ khóa 083, 022, B3, ngưỡng đã lưu và test đóng. Không học từ CompPhish.

### SC-091 · Bỏ từng tín hiệu và kiểm theo thời gian

Kiểm lại từng cột, tổ hợp và ảnh hưởng của việc bỏ riêng. Đo FPR, Recall trên nhóm miền và template chưa gặp, theo ngôn ngữ và các đợt thu. Kiểm riêng B3 với hàng tương lai và cả nhóm liên quan được cách ly từ trước fit. Chỉ làm xuyên nguồn khi có từ hai nguồn được phép cho phát triển. Không đưa tập xác nhận vào vòng chọn mô hình, giữ ROOT 083, 022, B3 và test đóng.

### SC-092 · Xét G2 từng tuyến

Phân biệt kết quả pilot, kiểm tổng quát theo thời gian và xác nhận mới. Kiểm đầy đủ 088–091, FPR theo fold, giới hạn nguồn và điều kiện đóng băng. Chỉ mở một lần xác nhận khi có ứng viên cố định, bằng chứng hai lớp, giao thức gốc, bộ trích nhất quán, quyền dùng và phạm vi được duyệt, manifest, loại giao nhóm và nguồn chưa dùng lựa chọn. Không dùng CompPhish, validation đã dùng, test hay nguồn chưa đủ điều kiện. Xét riêng B1 quốc tế, B1 Việt Nam, B3 và W50. Nếu thiếu bất cứ điều kiện nào, ghi rõ trạng thái chặn thay vì ước lượng metric.

### SC-093 · Vì sao B3 hụt Recall theo thời gian?

Trên cùng 3.704 trang muộn của [091](../../../../reports/kaggle-091.md), kiểm riêng tác động của số hàng, đợt thu của dữ liệu học, hiệu chuẩn và chọn ngưỡng. Ưu tiên phép so cặp đổi một phần nhóm học cũ sang nhóm cùng đợt với đích, giữ chính xác số nhóm, cỡ nhóm, thứ tự nhãn và số trang mỗi lớp. Tách độ phân biệt khỏi thay đổi điểm cắt. Đánh giá nghiên cứu, chưa dùng để thay mô hình. Giữ khóa B3 016 (62 cột), baseline 022, chuẩn 020, ROOT 083 và ngưỡng cũ. Không mở validation, test, xác nhận độc lập, dữ liệu CompPhish hoặc dùng ID lỗi. Không train lại B1 hoặc W50.

Chỉ nhóm cũ dùng cho cả learn, cal và tune mới là đánh giá thuần theo thời gian. Các đối chứng dùng trang cùng đợt là phép chẩn đoán trên nhóm tách rời. Rà thêm metadata LNU-Phish và nguồn Việt Nam theo T019, không nhận mẫu, gửi yêu cầu truy cập hoặc gộp nguồn chưa đủ điều kiện.

### SC-094 · Cấu trúc URL và Recall B3

Vì sao thay nhóm học trong [093](../../../../reports/kaggle-093.md) tăng Recall B3? Trên cùng các vị trí ghép được, so lấy nhóm mới theo cỡ và nhãn với ba ràng buộc bổ sung gồm giao thức, có đường dẫn ngoài gốc, hoặc cả hai. Không thêm cột hay đổi thuật toán. Tách tác động lên quyết định khỏi biến động theo nhóm, điểm cắt và số lượng mẫu.

Báo B3 và W50 song song trên cùng trang và cùng fold. Tái tạo riêng B1 ROOT 083 theo công thức đã khóa, dùng chung giữa các phương án. Chuỗi thời gian của pool URL ngoài pilot chưa được chứng minh. Chỉ B3 dùng toàn bộ nhóm cũ là đối chứng thuần thời gian. Luôn đặt mốc W50 86,27% / 1,40% toàn pilot ở bảng riêng. Đánh giá nghiên cứu, chưa dùng để chọn mô hình triển khai hay duyệt G2.

Giữ 016, chuẩn 020, baseline 022, ROOT 083 và các ngưỡng lịch sử. Không dùng ID lỗi, CompPhish, validation, xác nhận hay test. Không fit tại máy cá nhân.

### SC-095 · Vì sao B3 tăng Recall nhưng W50 tăng ít?

Tái tạo hai cách học B3 của [094](../../../../reports/kaggle-094.md) trên Kaggle. OOO dùng các nhóm cũ. FREE thay một phần nhóm học bằng nhóm muộn cùng cỡ và nhãn. Trên cùng trang, xác định B1 đã nhận ra bao nhiêu ca B3 cứu thêm, bao nhiêu ca cả hai từng bỏ sót và quyết định W50 thực sự đổi ra sao. Đối chiếu tất cả ca mất, ca báo nhầm và ca không đổi quyết định B3. Tách biến động điểm khỏi biến động ngưỡng bằng biên điểm. Phân tích sau khóa, không chọn trọng số hay ngưỡng mới từ held.

Giữ nguyên B3 016, chuẩn 020, baseline 022, ROOT 083, W50 trung bình 50/50. Chỉ dùng PhreshPhish train, không dùng ID lỗi, CompPhish, validation, xác nhận hay test. Tách mốc W50 toàn pilot 86,27% / 1,40% khỏi kết quả 3.704 trang muộn. Chưa xác minh đủ ngày thu của pool B1, nên không coi W50 là phép dự báo thuần thời gian.
