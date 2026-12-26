# Kế hoạch Phase 5 · Sau khi khóa kiến trúc

[Spec](spec.md) · [Công việc](tasks.md) · [Đối chiếu 14 lượt](../../../../reports/ml-review-001-014.md)

## Lượt 015 · Kiểm chứng đầu vào chung và tuning B1

**Trạng thái**. Đã chạy 015, chọn trial 4. Kế hoạch này thay đề xuất tối ưu một SVM Việt Nam riêng trong nhật ký 014. Giữ B3 cố định trong lượt này. Thứ tự dưới đây tránh mở thêm vòng benchmark.

1. **Nguồn và dữ liệu**. Kiểm SHA của [manifest 011](../../../../reports/scale-011.json), [schema](features.json), ID nhóm, quyền sử dụng, mốc thu thập, nhãn và giao thức gốc. Chỉ dùng phần train hợp lệ để tuning. Cách ly miền, URL chuẩn hóa, hash và cụm nội dung xuyên nguồn trước khi gộp. Tách cả thành phần liên thông. Dùng chỉ mục chống trùng đã xác minh, không mở test. Cấm dùng lại confirmation 004, 010, 011, challenge PhishVN hoặc operating để chọn cấu hình.
2. **T019**. Ghi số mẫu mỗi lớp theo nguồn trước và sau lọc. B1 cần URL HTTP(S) gốc và đủ A. B3 cần thêm snapshot đủ B và C cùng thời điểm. Không tự gán scheme cho URL thiếu giao thức, điền HTML giả hoặc đổi schema xuống 27 biến. Chỉ gộp dữ liệu VN khi có cả hai lớp đủ điều kiện và đã dành riêng nhóm xác nhận mới. Nếu chưa đủ, công bố thiếu hụt, chỉ chạy phần phát triển quốc tế hợp lệ và để trống kết quả VN. Không tạo model VN riêng.
3. **Tái lập**. Đối chiếu trích xuất ở train và inference trên fixture ngoại tuyến, kiểm cột, thứ tự, n-gram, mặt nạ và hai đầu vào logistic. Chạy smoke test trong job. Khi dùng lại bundle 011, kiểm SHA theo [CSV 011](../../../../reports/kaggle-011.csv). Nếu tệp gộp, chỉ truyền chỉ mục train vào quy trình tuning. Dừng khi sai hash, giao nhóm, thiếu lớp, không hội tụ hoặc sai tái lập.
4. **Phạm vi tuning**. Kaggle riêng tư, CPU được phép cho LinearSVC và Extra Trees, không tự mua tài nguyên. Dự toán tối đa 3 giờ cho một job. Optuna GridSampler seed 42, 6 cấu hình gồm C của LinearSVC thuộc {0,25 · 1 · 4} và class_weight thuộc {None, balanced}. Mốc C=1, None. Các tham số khác giữ theo spec. Giữ đủ âm. Cố định năm fold theo nhóm trong train. Ở lần quay i, dùng 3 fold fit, fold i+1 theo modulo 5 fit logistic trên hai điểm, fold i chấm để sàng lọc. Học mọi phép biến đổi chỉ trên phần fit. Có thể dùng lại Extra Trees trong cùng fold và seed vì chỉ thay SVM.
5. **Chọn cấu hình**. Trên mỗi fold chấm, đo recall tối đa ở FPR < 1,5% từ các nhóm điểm đồng hạng. Đây là chỉ số sàng lọc. Xếp theo recall trung bình cao nhất, rồi FPR trung bình thấp nhất, ưu tiên mốc gốc nếu hòa. Nếu đủ hai nguồn, dùng recall trung bình của nguồn yếu hơn tại cùng ngưỡng thỏa ngân sách từng nguồn. Kiểm tra đủ hai lớp từng nguồn trong mỗi fold trước khi dùng tiêu chí này. Chạy lại mốc và cấu hình dẫn đầu trên cùng fold với seed mô hình 2026 và 2027. Không chọn seed thuận lợi. Thiếu trial hoặc hết giờ thì báo chưa hoàn tất.
6. **Đầu ra**. Ghi từng trial, số vòng SVM thực, mốc số cây, thời gian, CPU, RAM, thiết bị, log loss đánh giá, metric train và validation theo [quy định từ 013](https://github.com/LeGiaHung29805/PhisingLenAI/blob/422e413609162a1a5624ec817026ff47742c9e73/docs/specs/training/README.md). Xuất hyperparameters.json, training_history.csv, trials.csv, metrics.csv và learning_curve.png. Liên kết job theo phiên bản, báo cáo, hai nhật ký và checklist. Không dùng điểm sàng lọc để xét merge.

## Sau 015 · Điều kiện trước Phase 6

- Fit cấu hình đã chọn trên train, hiệu chuẩn trên calibration riêng không giao nhóm. B3 giữ CatBoost F07. Khóa hash bundle, phiên bản thư viện và kiểm quyết định sau nạp lại.
- Dùng validation phát triển tách biệt. Chọn ngưỡng B1 trước rồi B3 theo ngân sách còn lại sau các ca rơi về B1. Quy tắc p ≥ t, giữ nguyên nhóm đồng điểm, tối đa recall với FPR < 1,5% để có dư địa, hòa chọn FPR nhỏ hơn rồi ngưỡng cao hơn. Báo thêm mốc ≤ 1%. Nếu không có nghiệm, ghi chưa đạt.
- Giữ nguyên cặp ngưỡng khi xác nhận trên nhóm mới chưa dùng, báo theo SC-02, CI 95% bootstrap theo nhóm, Macro-F1, ROC-AUC, PR-AUC, ECE, Brier và tỷ lệ không chấm được. Phân biệt B1 chạy riêng, B3 riêng và toàn tuyến. Không dùng kết quả này để chỉnh rồi chấm lại cùng tập.
- Kiểm độ trễ API, lưu P1, hard negatives, hạ cấp B1 và E-ID. Không gán TreeSHAP của nhánh cây cho toàn bộ tổ hợp B1. Ghi rõ phần giải thích còn thiếu. Chỉ đề nghị mở test khi G2 đạt và có phê duyệt riêng.

## Lượt 016 · Giao thức chốt trước khi fit

1. Rà [T019](../001-ml-ablation-selection/tasks.md), nhóm quốc tế và thời điểm. PhreshPhish đã xét đủ 56 shard train. Không tái dùng 004, 010, 011 hoặc nhóm loại do trùng làm xác nhận. PhishVN train của 012 có 0 dương đủ giao thức, không dùng để fit hay xác nhận. Nếu thiếu nhóm độc lập, chỉ chạy phần phát triển quốc tế.
2. Kaggle CPU riêng tư, offline, giới hạn 1.800 giây. Không chạy Optuna vì [015 đã chọn Trial 4](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/reports/kaggle-015/summary.csv). Dùng feature có sẵn của 011, 006, 005. Kiểm hash, thứ tự hàng, miền, nguồn và split. Tập pilot validation đã được bảo vệ khi tạo 011 qua thành phần liên thông trong scale_freeze.isolate. Không tải nhãn confirmation 011, không đọc test.
3. Fit B1 theo hợp đồng trên đúng 89.827 mẫu của 011. Học mặt nạ, TF-IDF, scaler chỉ trong train. Kiểm hội tụ SVM và logistic, hiệu chuẩn bằng 3.000 hàng calibration. Đo ở 64, 200 và 400 cây, chỉ chốt tại 400. Ghi số vòng, tài nguyên, tham số, metric train, calibration, validation, biểu đồ và log loss. Chạy smoke test trước fit.
4. Chọn ngưỡng B1 trên 4.000 hàng validation 011 bằng quy tắc p ≥ t. Số FP tối đa là floor((3 × số âm − 1)/200), tương ứng 46/3.090. Quét cả nhóm đồng điểm, ưu tiên recall cao nhất, FPR thấp nhất rồi ngưỡng cao nhất. Chạy thêm phương án đối chiếu ≤ 1% với floor(số âm/100). Không chọn theo pilot.
5. Đóng gói CatBoost gốc dạng CBM và hệ số Platt đã fit, kiểm SHA joblib theo tuning-001. Tái hiện 485 TP, 9 FP, 923 TN, 126 FN tại ngưỡng cũ trên 1.543 mẫu đủ HTML. Đối chiếu Brier sai số dưới 0,000001. Dừng khi sai. Không train lại B3.
6. Trong 1.554 hàng validation pilot, chấm B1 riêng trên tất cả. Tuyến thực chỉ chuyển 11 hàng thiếu HTML sang B1. Trừ FP của chúng khỏi ngân sách 14/941 toàn tuyến (9/941 khi đối chiếu ≤ 1%). Chọn ngưỡng B3 trên 1.543 hàng còn lại với cùng thứ tự ưu tiên và đồng thời giữ ngân sách FPR riêng B3. Dừng nếu không có nghiệm. Báo số lỗi mỗi phần và tổng, precision, Macro-F1, PR-AUC, ROC-AUC, ECE, Brier, độ phủ và số không chấm được. Báo AUC toàn tuyến trên xác suất ghép, quyết định dùng đúng ngưỡng từng tuyến.
7. Đóng băng cặp chính dưới 1,5%, lưu bundle nghiên cứu trên Kaggle và nạp lại. Kiểm toàn bộ điểm, số đếm và hash. Chỉ nhận CSV, JSON, PNG và log tổng hợp về máy. Ghi bằng chứng, hai nhật ký và các điều kiện L07, L08 còn thiếu. Không coi thời gian fit là độ trễ dịch vụ.

## Lượt 017 · Chốt trước khi đo

1. Đọc manifest và chỉ mục định danh đã khóa, không truy vấn nhãn/mẫu test. Kiểm lại tổng 56 shard train, khóa chống trùng sẵn có, các thành phần bị cách ly trong 011, pilot, 004 và 010. Đọc thống kê PhishVN 012 và metadata của Content Study. Không dùng lại nhóm từng xem để xác nhận, không mặc định dữ liệu hạn chế truy cập là đủ điều kiện.
2. Kiểm nguồn RMIT Vietnam E-Commerce 2022–2024, loại nguồn một lớp khỏi xác nhận. Với PhiUSIIL của UCI, xác minh quyền, số lớp (0 là phishing), giao thức HTTP(S) gốc. Từ chối dòng lỗi, loại miền đã có trong chỉ mục PhreshPhish, URL trùng và mâu thuẫn. Không truy cập website mẫu. Nếu thiếu chỉ mục độc lập VN hoặc thiếu HTML và thời điểm, chỉ dùng để kiểm tra độ chuyển nguồn B1. Giữ mọi mẫu đủ điều kiện, không cân bằng. Ghi SHA, số lượng và khóa trước khi đo. Chỉ gửi ma trận dẫn xuất vào Kaggle riêng tư. Không xuất URL hay HTML thô.
3. Job CPU offline tối đa 1.800 giây. Nạp output kernel 016 sau kiểm SHA joblib và CBM, kiểm extractor và ngưỡng chính. Chạy lại pilot phát triển 005/006 với B1 ≥ 0,5768211260464604 và B3 ≥ 0,8097757217068369. Dừng khi sai TP/FP/TN/FN B1 490/9/932/123, B3 501/12/920/110, dự phòng 2/0/9/0 hoặc ghép 503/12/929/110. Không nạp bất kỳ holdout nào để so.
4. Chỉ sau khi phát lại đạt, chấm một lần nguồn mới đủ điều kiện. Ghi TP/FP/TN/FN, recall, FPR, precision, Macro-F1, PR-AUC, ROC-AUC, ECE, Brier và CI 95% theo miền với 2.000 lần lấy lại, seed 42. Đánh giá mục tiêu theo số đếm, không chỉnh ngưỡng. Báo riêng độ phủ. Không suy rộng dữ liệu quốc tế thành VN.
5. Kiểm TreeSHAP cộng lại raw margin CatBoost sai số dưới 0,001 trên tối đa 100 hàng pilot đủ HTML. Đo p50/p95 batch 1 trên 100 hàng sau warm-up từng tuyến từ feature đã tính, phân biệt với API. Kiểm khả năng lưu P1 và E-ID bằng fixture nếu có triển khai. Nêu phần chưa kiểm chứng. Xuất JSON, CSV, cập nhật nhật ký và kết luận từng điều kiện. Không có epoch hoặc đường học vì không train.

**Bổ sung trước khi chấm 017**. RMIT dùng [.] để vô hiệu hóa liên kết. Đổi dấu này trong bộ nhớ, không truy cập mạng hay thêm giao thức. Chỉ giữ URL HTTP(S) rõ ràng, loại trùng và miền đã biết. Chỉ báo tỷ lệ phát hiện trên mẫu dương, không suy ra FPR. Loại miền RMIT khỏi UCI. Hai phép đo đều mang tính thăm dò.

## Lượt 018 · Đăng ký trước khi fit

1. Kaggle riêng tư CPU theo quyền đã cấp cho sklearn, Internet tắt, seed 42, tối đa 1.800 giây, không mua quota. Kiểm SHA đầu vào, nhóm tách biệt, so mã chuẩn hóa và thứ tự A, n-gram cùng phép biến đổi 016. Phát lại B1 016 trên validation 011 và pilot. Kiểm phân bố train và lỗi validation theo HTTPS × path_length ≤ 1, đếm nhóm. Chạy smoke test.
2. Một thử nghiệm cố định. Trên 89.827 hàng train, gán trọng số 6 cho âm có path_length ≤ 1 và 1 cho phần còn lại, chuẩn hóa trung bình 1 để giữ tổng trọng số. Dùng cùng trọng số cho LinearSVC C=4 và ExtraTrees 400 cây, leaf=2, sqrt. Giữ TF-IDF min_df=2, sublinear, A chuẩn hóa clip ±5 nhân 0,12. Hồi quy logistic C=10000 trên 3.000 calibration không trọng số. Log tham số, số vòng, tài nguyên, loss và metric tại 64/200/400 cây. Giữ 400 cây.
3. Chọn ngưỡng trên 4.000 validation 011 theo choose của 016, tối đa recall với FPR < 1,5%, ưu tiên ít FP khi hòa. Khóa rồi kiểm nạp lại trước khi đo pilot và hai nguồn 017. B3 giữ ngưỡng 016. Báo riêng B1, B3, dự phòng, toàn tuyến. So TP/FP/TN/FN, recall, FPR, precision, Macro-F1, AUC, ECE, Brier. RMIT chỉ báo recall. Không quay lại tuning theo nguồn ngoài.
4. Tìm nguồn Việt Nam khác, kiểm quyền, thời gian, hai lớp cùng quy trình, URL thật có giao thức, HTML cùng snapshot, khả năng loại trùng theo miền và nội dung trước khi cách ly. Không dùng test để bù thiếu. Ghi bằng chứng, cập nhật hai nhật ký, giữ bản 016 nếu không đạt.

## Lượt 019 · Đăng ký trước chẩn đoán

1. Kaggle CPU riêng tư, Internet tắt, seed 42, timeout 1.800 giây. Kiểm hash ma trận và hai bundle trước khi nạp, split theo nhóm, phiên bản sklearn, ngưỡng và số đếm đối chứng. Chỉ phân tích train và validation 011 cùng hai nguồn chẩn đoán 017. Giữ nguyên holdout. Không có epoch do không fit.
2. Chấm biên LinearSVC, xác suất ExtraTrees và logistic kết hợp. Trên 4.000 validation chọn riêng ngưỡng thành phần theo choose với cùng ngân sách tối đa 46 FP, khóa trước khi đo ngoài nguồn. Báo TP/FP/TN/FN, recall, FPR, giao lỗi. Không diễn giải margin thô là xác suất. RMIT chỉ đo phát hiện. Tách chênh lệch FP theo thứ tự đổi điểm trước rồi đổi ngưỡng, đối chiếu thứ tự ngược. Không lấy ngưỡng chéo để triển khai.
3. Tách train, validation và nguồn ngoài theo path trống, /, khác, query, HTTPS, host ≤ 12, 13–20, > 20 ký tự và dấu hiệu www. từ cột băm (có thể va chạm hoặc xuất hiện giữa chuỗi). Ghi số miền và lỗi từng nhóm. Kiểm thêm phần đóng góp tuyến tính của n-gram và A trong SVM.
4. Phép thử cặp trên URL HTTPS gốc, không query, path rỗng hoặc /. Trích tĩnh từ bản PhiUSIIL đúng SHA, lấy mẫu ngẫu nhiên cố định theo lớp, chỉ tính cặp khớp feature gốc trên nguồn 017. So trước và sau đổi duy nhất slash với cả hai bundle. Kiểm fixture tổng hợp trong unit test. Không truy cập trang, không đưa URL thô vào Git hay log. Báo kích thước mẫu, hướng đảo và ảnh hưởng đến mẫu dương. Không coi là xác nhận mới.
5. Tìm thêm nguồn Việt Nam công khai đáp ứng SC-017b. Kiểm dữ liệu có thật, nhãn, giao thức, thời gian, giấy phép và khả năng loại giao nhóm trước khi cách ly. Xuất CSV tổng hợp và hai nhật ký. Không merge nếu thiếu bằng chứng.

## Lượt 020 · Đăng ký trước fit

1. Khóa revision, SHA, split 011 và pilot. Dùng khóa nhóm đã có để chỉ lấy URL từ shard train thuộc nhóm phát triển, kiểm url_hash theo hàng. Chỉ cần dựng lại hàng path trống. Với nguồn ngoài, đối chiếu biểu diễn gốc với ma trận 017 trước khi dùng. Đóng gói ma trận dẫn xuất riêng tư, không tải trang. Không mở test, không lấy nhãn confirmation.
2. Dùng một hàm B1 cho dữ liệu và suy luận. Khớp fingerprint của 28 số và n-gram thưa trước thay, dừng khi thiếu hoặc xung đột. Kiểm hai dạng root, query, IDNA, port và path khác bằng fixture, kiểm điểm nạp lại. Không sửa đặc trưng B3 khi B1 dùng cùng URL.
3. Kaggle CPU riêng tư offline, seed 42, tối đa 1.800 giây, không mua quota. Kiểm SHA, nhóm, số đếm 016, smoke test. Fit 89.827 train theo 016, C=4 LinearSVC, min_df=2 TF-IDF sublinear, A chuẩn hóa clip ±5 nhân 0,12, ExtraTrees sqrt 400 cây leaf=2. Logistic C=10000 trên 3.000 calibration. Log tham số, loss, metric ở 64/200/400 cây. Giữ 400 cây, khóa ngưỡng tối đa recall dưới 1,5% FPR trên 4.000 validation. So SVM và cây ở trần 46 FP như 019.
4. Kiểm pilot 1.554 hàng, B3 nguyên bản 016 và tuyến ghép. Sau khóa đo PhiUSIIL, RMIT riêng, kiểm cặp 019. Báo TP/FP/TN/FN, recall, FPR, precision, F1, AUC, ECE, Brier, theo path gốc và thành phần. RMIT thiếu âm. Không dùng nguồn ngoài để chỉnh ngưỡng. Cập nhật CSV, nhật ký, điều kiện còn mở.

## Lượt 021 · Đăng ký trước fit

1. Kaggle CPU riêng tư offline, sklearn, seed 42, timeout 1.800 giây, không mua quota. Kiểm SHA đầu vào, bundle 020, mã chuẩn hóa và B3, tách nhóm. Phát lại B1 020 trên validation 4.000 hàng và pilot 1.554 hàng. Đo lỗi trên train và validation theo path gốc, HTTPS, độ dài host ≤ 12, 13–20, trên 20, nhóm miền, theo SVM, cây và điểm ghép.
2. Fit ba cấu hình cố định trên 89.827 hàng train. A dùng cấu hình 020 làm đối chứng. B tăng trọng số gấp 3 cho dương có path chuẩn hóa khác /. C tăng gấp 3 cho dương dùng HTTPS và đặt C của LinearSVC bằng 1 thay vì 4. Nhóm còn lại trọng số 1. Chuẩn hóa trung bình trọng số 1 và dùng cho cả SVM lẫn cây. Không thêm feature, không dùng path trước chuẩn hóa để fit. Giữ TF-IDF min_df=2, sublinear, A chuẩn hóa clip ±5 nhân 0,12, ExtraTrees 400 cây leaf=2 sqrt. Ghi cấu hình, loss, chỉ số và tài nguyên tại 64, 200, 400 cây. Fit logistic C=10000 không trọng số trên 3.000 calibration cho từng mốc.
3. Chỉ xét 400 cây. Dùng choose trên validation, tối đa recall với trần 55 FP trên 3.090 âm (dưới 1,8% để có khoảng dự phòng). Ghi cả trần cũ 46 và giới hạn chặt dưới 2% là 61 FP để đối chiếu, không dùng hai mốc phụ chọn ứng viên. Xếp theo TP giảm, FP tăng, Brier tăng rồi thứ tự A/B/C. Kiểm tái lập A so 020 ở trần cũ. Khóa một ứng viên trước khi chấm các nguồn khác, không chuyển ngưỡng giữa model.
4. Nạp lại, kiểm điểm và 10.323 cặp 019. Báo validation, pilot B1, B3, dự phòng, ghép, PhiUSIIL và RMIT. Kiểm B3 giữ TP/FP/TN/FN 501/12/920/110. Báo recall, FPR, precision, Macro-F1, AUC, Brier, ECE, FN theo nhóm và CI theo miền. RMIT chỉ báo phát hiện. So 016 và 020, tách tác động ngân sách FP. Lưu CSV, biểu đồ, cập nhật hai nhật ký. V05, N05 và G2 cần bằng chứng riêng.

## Lượt 022 · Đăng ký trước khi fit tầng kết hợp

1. Kaggle CPU riêng tư offline seed 42, timeout 1.800 giây. Kiểm phiên bản, SHA bundle 021, B3, ma trận, split, nhóm và chuẩn hóa. Tái lập 799 TP/54 FP trên validation và 493 TP/13 FP trên pilot trước khi fit. Giữ ngưỡng thành phần 021 để đếm bốn nhóm quyết định SVM/cây trên train, calibration và validation. Kiểm riêng 111 FN HTTPS, đếm nhóm miền và so recall trung bình theo nhóm dương.
2. Fit duy nhất trên 3.000 calibration tách nhóm, đầu vào theo thứ tự margin SVM và xác suất cây. Đối chứng logistic gốc C=10000. So bảy mô hình logistic mới gồm chuẩn hóa hai điểm với C=0,1 hoặc 10, đa thức bậc 2 hoặc 3 rồi chuẩn hóa với C=1, spline bậc 2 có 5 hoặc 9 nút đều với C=10, và kết hợp spline 5 nút với tương tác hai điểm C=10. Mỗi cấu hình có intercept, không trọng số, lbfgs tối đa 2.000 vòng. Kiểm hội tụ, ghi tham số, thời gian, vòng, loss, Brier, ECE và metric. Không fit lại cây hay SVM.
3. Tính ngưỡng riêng trên 4.000 validation theo choose với trần 55 và 61 FP. Chỉ xếp hạng ở trần 61, lần lượt theo TP giảm, FP tăng, Brier tăng rồi tên. Gồm cả đối chứng. Khóa một ứng viên, báo chênh lệch do đổi ngưỡng và do ghép điểm ở cùng ngân sách. Không chọn lại theo pilot, RMIT, PhiUSIIL. Nếu không đạt, báo số thiếu. Đo độ ổn định theo nhóm bằng bootstrap 2.000 lần seed 42 ở ngưỡng cố định.
4. Lưu bundle nghiên cứu, kiểm SHA, nạp lại và đối chiếu điểm. Kiểm 10.323 cặp 019 và B3 giữ 501/12/920/110. Báo B1 validation, pilot, dự phòng, B3, toàn tuyến, PhiUSIIL và RMIT. Ghi TP/FP/TN/FN, recall, FPR, precision, Macro-F1, AUC, Brier, ECE. RMIT chỉ đo phát hiện. Cập nhật hai nhật ký và bằng chứng V05.

## Lượt 023 · Đăng ký trước khi tìm mẫu khó

1. Kaggle CPU riêng tư offline, seed 42, timeout 1.800 giây. Kiểm SHA nguồn, split, chuẩn hóa, bundle 022, 021 và B3. Tái lập validation trần 61 FP của 021 (802/61) và 022 (802/60), pilot B1 022 (498/15). Kiểm nhóm 97 FN chung chỉ để báo cáo. Không chọn theo pilot, PhiUSIIL, RMIT.
2. Chỉ trên 89.827 train, chia GroupKFold 3 phần theo group_id. Mỗi hàng nhận đúng một dự đoán ngoài fold. Từng fold học lại mặt nạ min_df=2, TF-IDF sublinear, scaler clip ±5 nhân 0,12, LinearSVC C=4 và ExtraTrees 400 cây sqrt leaf=2. Giữ trọng số 021 B gấp 3 cho dương ngoài root. Với mỗi thành phần chọn ngưỡng theo điểm âm ngoài fold trong chính fold đó, cho phép tối đa 1,8% FP và loại cả cụm đồng điểm vượt trần. Chỉ đánh dấu dương dưới cả hai ngưỡng là khó. Ghi tách nhóm, phân bố HTTPS, path gốc, độ dài host, số nhóm miền và số lỗi. Dừng khi thiếu điểm hoặc giao nhóm.
3. Ba ứng viên nhân thêm trên trọng số 021 rồi chuẩn hóa trung bình 1. H2 nhân 2 dương khó, H4 nhân 4 dương khó, H2N nhân 2 dương khó và nhân 2 âm bị ít nhất một thành phần báo nhầm ngoài fold. Fit lại hai thành phần trên toàn train. Giữ cách ghép interaction của 022, học lại trên 3.000 calibration. Báo tham số, vòng, tài nguyên, log loss và chỉ số tại 64/200/400 cây. Không dùng dữ liệu ngoài train để định trọng số.
4. Chỉ xếp hạng ứng viên 400 cây, theo TP giảm, FP tăng, Brier tăng rồi tên tại ngưỡng choose trên 4.000 validation với trần 61 FP như 022. Ghi trần 55 làm tham chiếu. Khóa ứng viên tốt nhất kể cả khi kém baseline để đánh giá nghiên cứu. Ghi số cứu được trong 97 FN, lỗi mới, chênh lệch so 022 và CI theo nhóm với 2.000 bootstrap seed 42. Kiểm nạp lại và 10.323 cặp URL. B3 phải giữ TP/FP/TN/FN 501/12/920/110.
5. Báo riêng B1, B3, dự phòng và tuyến ghép trên pilot, PhiUSIIL B1, RMIT B1 (không FPR). Ghi TP/FP/TN/FN, recall, FPR, precision, Macro-F1, AUC, Brier, ECE, tài nguyên, CSV, đường học và hai nhật ký. Giữ 022 làm mốc.

## Lượt 024 · Đăng ký trước fit

1. Khóa SHA nguồn, split, baseline 022, B3 và quy tắc 020. Đọc cột tĩnh từ shard train PhreshPhish đúng revision, chỉ chọn nhóm train 011 và pilot train thuộc nhóm đó bằng chỉ mục đã khóa. Kiểm URL theo hash và nhãn gốc phish=1, benign=0. Đối chiếu trên Kaggle bằng nhóm và fingerprint biểu diễn B1. Không tải trang. Chỉ đưa khóa dẫn xuất và nhãn lên Kaggle riêng tư, xóa tạm. Tách không khớp, mâu thuẫn, khớp duy nhất và khớp nhiều bản cùng nhãn.
2. Kaggle CPU riêng tư offline, seed 42, tối đa 1.800 giây. Tái tạo 2.762 dương khó thuộc 2.225 nhóm qua ba fold 023 chỉ trên 89.827 train. Kiểm nhóm lẫn nhãn, trùng 28 số, trùng n-gram, trùng toàn bộ giữa hai lớp. Không coi chung nhóm hoặc cùng biểu diễn là bằng chứng nhãn sai. Giữ toàn bộ mẫu nếu chỉ có dấu hiệu nghi ngờ, dừng khi xác định ánh xạ nhãn sai. Báo thống kê tổng hợp.
3. Tách ảnh hưởng feature bằng ba ứng viên. S thêm tỷ lệ độ dài host, path, query, phần host ngoài miền đăng ký, chiều dài trung bình theo độ sâu, tham số trên độ dài query, chênh entropy và tương tác HTTPS với root. L thêm thống kê n-gram gồm tổng, số ô khác 0, tỷ lệ khác biệt, tỷ lệ ô đơn, tần suất tối đa tương đối, độ tập trung, trung bình và độ lệch chuẩn log tần suất. SL ghép cả hai. Chỉ tính trên từng URL, không dùng nhãn, nguồn hay tần suất toàn bộ dataset. Dùng cùng hàm cho fit và suy luận. Giữ trọng số B 021 và cấu hình 022, không nhân trọng số 023. LinearSVC C=4, ExtraTrees sqrt leaf=2, 400 cây, interaction C=10 trên 3.000 calibration riêng. Ghi log 64/200/400 cây, tham số, vòng, loss và tài nguyên.
4. Phát lại 022 trên validation (802/60) và pilot (498/15). So 55 và 61 FP. Chỉ chọn trong S/L/SL ở 400 cây, trần 61 trên 4.000 validation, theo TP giảm, FP tăng, Brier tăng rồi tên. Khóa trước khi đo pilot ứng viên và nguồn ngoài. Đếm cứu được trong 97 FN chung cũ, TP mất, FP thay đổi. Nạp lại, kiểm 10.323 cặp 019, B3 giữ 501/12/920/110. Ghi CI theo nhóm 2.000 lần. Báo B1, B3, dự phòng, toàn tuyến, PhiUSIIL, RMIT chỉ recall. Không chọn theo nguồn ngoài. Cập nhật CSV và hai nhật ký.

## Lượt 025 · Đăng ký trước khi train

1. Kaggle CPU riêng tư offline, seed 42, giới hạn 1.800 giây. Kiểm SHA, revision, split, schema, bản sklearn và CatBoost. Smoke test. Phát lại B1 022 trên validation 802/60, pilot 498/15. Dùng đúng tám thống kê L của 024 trên từng URL sau chuẩn hóa 020. Không thêm mẫu, đổi nhãn hoặc tăng trọng số mẫu khó.
2. Chẩn đoán riêng trên 89.827 train bằng ba fold GroupKFold như 023. Với mỗi fold, học lại từ phần fit cả phiên bản 28 biến và 36 biến của từng thành phần, giữ trọng số B 021. Trên phần giữ lại, đặt ngưỡng riêng từng thành phần với trần 1,8% âm như 023. Ghi TP, FP, FN, TN, số nhóm, số mẫu cứu và mất theo fold và host ≤12, 13–20, >20. Đây là so sánh ghép cặp nội bộ train. Không dùng các ngưỡng này để vận hành hay chọn ứng viên.
3. Fit toàn train với LinearSVC C=4, TF-IDF min_df=2 và số chuẩn hóa nhân 0,12. ExtraTrees sqrt leaf=2. LS dùng 36/28 biến số, LT dùng 28/36 theo thứ tự LinearSVC/ExtraTrees. Kiểm điểm thành phần giữ nguyên khớp 022 ở 400 cây. Học lại logistic interaction C=10 trên 3.000 calibration. Ghi tham số, số vòng, loss, thời gian và bộ nhớ cùng chỉ số train/calibration/validation ở 64, 200, 400 cây.
4. So 55 và 61 FP trên 4.000 validation. Chọn theo trần 61 ở 400 cây, ưu tiên TP cao, FP thấp, Brier thấp rồi tên. Khóa model và ngưỡng trước khi đo pilot ứng viên, RMIT và PhiUSIIL. Kiểm nạp lại, 10.323 cặp không lật, B3 pilot TP/FP/TN/FN 501/12/920/110. Báo số cứu trong 97 FN chung, TP mất và FP thay đổi. Bootstrap nhóm 2.000 lần trên validation và nguồn ngoài, RMIT chỉ recall. Giữ 022 và test đóng, lưu bằng chứng và hai nhật ký.

## Lượt 026 · Đăng ký trước khi train

1. Kiểm hash split 011 và manifest pilot, lấy cột URL 50 shard train theo revision đã khóa. Chỉ xử lý nhóm phát triển 011 và pilot train/validation như 020. Kiểm hash URL, nguồn RMIT và PhiUSIIL theo 017. Ghép qua fingerprint chuẩn hóa 020 với ma trận đã khóa trên Kaggle. Dừng nếu thiếu hoặc một khóa dẫn tới nhiều biểu diễn mới. Không tải trang, không đảo ma trận hash. Chỉ đưa ma trận dẫn xuất và hash lên dataset riêng tư, xóa file dữ liệu tạm.
2. Giữ tổng 2²¹ ô hash. Tách 2²⁰ ô đầu hostname và 2²⁰ ô sau path, ký tự 2–5, bỏ query như 022. Không tạo n-gram bắc qua hai phần. Fit min_df=2, TF-IDF sublinear trên train, nhân tỷ lệ host/path rồi chuẩn hóa L2 lại. Thử HP (1/1), H (2/1), P (1/2). Giữ scaler số, clip ±5, hệ số 0,12, LinearSVC C=4, trọng số B 021. Dùng chung mã cho fit và inference.
3. Kaggle CPU offline riêng tư, seed 42, giới hạn 1.800 giây. Smoke test và phát lại 022 ở validation 802/60 và pilot 498/15. Trong ba fold GroupKFold trên 89.827 train, fit riêng baseline và các SVM mới, fit một ExtraTrees theo 022 chỉ trên phần fit mỗi fold để tránh rò rỉ rồi dùng chung. Đặt trần FP 1,8% âm từng thành phần trên phần giữ lại như 023. Báo FN chung, cứu/mất, FP và FPR theo fold, nhóm độ dài hostname ≤12, 13–20, >20. Không chọn ngưỡng triển khai từ các fold.
4. Fit toàn train, tái sử dụng nguyên ExtraTrees của 022 và kiểm điểm khớp. Học lại logistic interaction C=10 trên 3.000 calibration. Báo vòng lặp, tham số, loss, thời gian, bộ nhớ và train/calibration/validation cho từng cấu hình với 400 cây cố định. So trần 55 và 61 FP trên 4.000 validation. Chọn ở trần 61 theo TP giảm, FP tăng, Brier tăng rồi tên. Khóa trước đánh giá pilot ứng viên, RMIT và PhiUSIIL.
5. Kiểm nạp lại, 10.323 cặp URL 019, B3 pilot 501/12/920/110. Đo số cứu trong 97 FN chung, TP mất và FP thay đổi. Bootstrap nhóm 2.000 lần, RMIT chỉ recall. Lưu log, kernel ID, SHA-256, CSV, báo cáo và nhật ký. Giữ 022, không dùng tập ngoài làm xác nhận mới.

## Lượt 027 · Đăng ký trước khi train

1. Kaggle CPU riêng tư offline, seed 42, tối đa 1.800 giây. Xác minh SHA và phiên bản 022, 026 P, B3, khóa 011, 020, ma trận 026 và nguồn ngoài. Phát lại 022 ở 802/60 validation và 498/15 pilot, P ở 800/61 validation. Kiểm điểm ExtraTrees trùng nhau. Không đọc nhãn confirmation hay mở test.
2. Trước fit kết hợp, dùng ba fold GroupKFold trên 89.827 train. Fit lại hai SVM và một ExtraTrees dùng chung chỉ trong phần fit theo 026. Đặt ngưỡng chẩn đoán từng thành phần theo trần 1,8% âm trên phần giữ lại. Ghi tám tổ hợp quyết định theo thứ tự SVM 022, SVM P, ExtraTrees cho từng fold, đếm dương, âm và nhóm. Tách hai hướng bất đồng, đếm P cứu và FP mới khi cây im lặng. Kiểm tái lập 2.762 FN chung 022, 326 cứu và 397 mất. Không dùng ngưỡng chẩn đoán để vận hành.
3. Đánh giá chính dùng nguyên ba thành phần đã khóa. Học lại spline 5 nút bậc 2, tương tác đôi và logistic C=10 như 022 trên 3.000 calibration riêng. Bốn đầu vào gồm AVG (trung bình hai margin và cây), MIX (75% margin 022 cộng 25% P và cây), TRI (hai margin riêng và cây), GAP (như TRI thêm trị tuyệt đối chênh hai margin). Giữ điểm cây ở dạng 022. Ghi số vòng, tham số, loss, chi phí và chỉ số train, calibration, validation cho từng cấu hình.
4. So trần 55 và 61 FP. Chọn ở 61 theo TP giảm, FP tăng, Brier tăng rồi tên. Khóa model và ngưỡng trước khi đo pilot ứng viên, RMIT và PhiUSIIL. Báo 97 FN chung cũ, TP cứu/mất, FP thêm/bớt. Bootstrap theo nhóm 2.000 lần. Kiểm nạp lại, 10.323 cặp URL 019, B3 pilot 501/12/920/110. Báo riêng dự phòng và toàn tuyến, RMIT chỉ recall. Lưu log gốc, SHA-256, timeline, CSV, báo cáo và cả hai nhật ký.

## Lượt 028 · Đăng ký trước khi train

1. Kaggle CPU riêng tư offline, seed 42, giới hạn 1.800 giây. Kiểm SHA 011, 020, 022, 026, 027, B3 và phiên bản thư viện. Smoke test. Chỉ phát lại trên validation 022 và AVG (802/60 và 810/61), pilot B1 (498/15 và 496/16), B3 (501/12/920/110). Không đưa điểm các bản đã fit toàn train vào đánh giá ngoài fold. Không chấm lại nguồn ngoài.
2. GroupKFold 5 phần trên 89.827 train, 72.208 nhóm. Trong mỗi phần còn lại, xáo danh sách nhóm duy nhất đã sắp xếp bằng seed 42 cộng chỉ số fold từ 0. Lấy 5% nhóm đầu làm calibration, 5% tiếp theo chọn ngưỡng (làm tròn xuống từng phần), còn lại fit. Kiểm bốn phần đủ hai lớp, không giao nhóm, không mất hàng. Lưu số lượng, hash chỉ mục, không xuất mẫu.
3. Học lại min_df, TF-IDF, scaler, hai LinearSVC C=4 (ghép 022 và tách P 026), ExtraTrees 400 cây dùng chung, trọng số B 021 chỉ trên fit. Huấn luyện mới hai bộ spline 5 nút bậc 2, tương tác và logistic C=10 trên calibration riêng, đầu vào là cây và margin 022 hoặc trung bình 50/50 hai margin. Ghi số vòng, loss, Brier, ECE, tham số, thời gian và bộ nhớ.
4. Tối đa recall trên phần chọn ngưỡng riêng từng quy trình, quy tắc choose như 022. Mức chính cho phép tối đa (2 × số âm − 1) chia nguyên cho 100 FP, mức phụ cho phép 1,8% âm làm tròn xuống. Khóa cả hai ngưỡng trước dự đoán ngoài fold, không đổi theo kết quả. Ghi TP/FP/TN/FN, recall, FPR từng fold và gộp, TP cứu/mất, FP thêm/bớt. Báo số fold đạt, khoảng dao động, bootstrap ghép cặp 2.000 lần theo nhóm seed 42 cho recall, FPR và chênh lệch AVG trừ 022. Khoảng này điều kiện trên dự đoán đã có, không bao gồm sai số fit lại.
5. Không tạo ứng viên triển khai. So số đếm chưa làm tròn. Lưu log gốc, timeline, kernel ID, SHA-256, CSV, biểu đồ, cập nhật checklist và hai nhật ký. Xác minh kết quả tải lại, kiểm thử và CI.

## Lượt 029 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, seed 42, 1.800 giây. Chạy lại mã 028, giữ nguyên 5 fold, fit, calibration, chọn ngưỡng và hai ngân sách. Kiểm 20 hash chia nhóm, số đếm từng fold, ngưỡng và thay đổi ghép cặp với CSV 028. Phát lại B3. Dừng nếu không tái lập. Không chọn model hay chấm lại nguồn ngoài.
2. Phân tích mức chính theo fold và gộp. Đếm FN từng bản, FN chung, số nhóm liên thông có FN chung, âm và FP theo độ dài host ≤12, 13–20, >20, path gốc/khác, query, subdomain, HTTPS, kích thước nhóm và giao host với path. Nhóm liên thông có thể gồm nhiều miền. Báo tỷ lệ FN chung trên dương, tỷ trọng lỗi, đối chiếu các fold. Không xuất URL hay khóa từng hàng.
3. Đo khoảng ngưỡng trừ xác suất của từng mô hình theo các dải ≤0,05, (0,05–0,15], (0,15–0,30], >0,30 cho hàng dưới ngưỡng. So FN có thể thu lại với âm đi kèm. Đếm tổ hợp cảnh báo hai SVM và cây theo ngưỡng chẩn đoán riêng chọn trên phần chọn ngưỡng nội bộ, cùng trần chính. Kiểm bao phủ n-gram SVM 022 theo tỷ lệ ô còn lại sau min_df, chia <80%, 80–<95%, ≥95%. Tách dấu hiệu khỏi kết luận nhân quả.
4. Đối chiếu số TP và FP với mục tiêu trên 22.707 dương, 67.120 âm. Lưu log, SHA, CSV và hai nhật ký. Chỉ đề xuất thí nghiệm sau, không xuất model mới.

## Lượt 030 · Đăng ký trước fit

1. Dùng cột URL shard train đã khóa, kiểm hash, chỉ lấy nhóm train 011 như 024. Tạo cặp tĩnh sau chuẩn hóa 020, đổi duy nhất http ↔ https, giữ host, cổng, path, query. Kiểm chỉ bốn cột 0,15,17,21 có thể đổi. Chuyển hash và bốn giá trị dẫn xuất vào Kaggle riêng tư, không truy cập trang, không xuất URL, xóa dữ liệu tạm.
2. Kaggle CPU offline, seed 42, tối đa 1.800 giây. Tái lập 028 với năm fold tách nhóm, calibration và chọn ngưỡng riêng, kiểm hash và số đếm cùng B3. Đối chứng FULL. Học lại hai quy trình 022 và AVG khi cố định cờ HTTPS bằng 0 (MASK) và khi quy mọi URL về biểu diễn HTTP, tính lại cả độ dài, tỷ lệ chữ số, entropy (NEUTRAL). Giữ chiều, cấu hình, trọng số, hai ngân sách 028. Không áp dụng thay đổi cho B3. So TP cứu/mất, FP thêm/bớt, từng fold và gộp ở mức chính theo giao thức, gốc, subdomain, host 13–20 ngoài gốc và query.
3. Trước mọi thay đổi ngưỡng, đo từng cặp cùng URL với model và ngưỡng chính đã khóa trong fold, tách hướng theo giao thức gốc. So lật riêng cờ với đổi giao thức đầy đủ và kiểm NEUTRAL bất biến. Đếm trong 2.995 FN chung 029. Đây là can thiệp vào đầu vào mô hình, không gán nhãn thật cho URL giả lập.
4. Với FULL ngoài fold, hoán vị riêng từng cột trong 28 biến số một lần theo seed 42 + fold, dùng cùng thứ tự cho các cột. Hoán vị trong từng giao thức, riêng cờ HTTPS hoán vị toàn fold. Giữ n-gram, trọng số và ngưỡng, ghi biến động log loss, TP và FP theo fold. Đối chiếu trong từng giao thức để phát hiện tín hiệu phụ thuộc phân bố. Hoán vị có thể phá quan hệ giữa biến, không coi đó là bằng chứng nhân quả hay xếp hạng phổ quát. Không chỉnh hoặc loại feature dựa trên phần giữ lại.
5. Báo chỉ số, chi phí, timeline, SHA và giới hạn. Chưa xác nhận nguồn mới V05. Chỉ đề xuất bước sau khi xem lỗi, không xuất bản model.

## Lượt 031 · Đăng ký trước khi train

1. Kaggle riêng tư CPU offline, seed 42, tối đa 1.800 giây. Dùng lại 028, kiểm SHA, 20 hash chia nhóm, tái lập FULL và phát lại B3. Không chấm lại nguồn ngoài.
2. FULL nguyên bản, NO_LEN đặt cột 3 bằng 0, NO_DEPTH đặt cột 5 bằng 0, NEITHER đặt cả hai bằng 0 trước fit và suy luận. Độ dài theo ký tự và độ sâu theo số dấu / trong path sau chuẩn hóa. Giữ chiều ma trận và tính trọng số B 021 từ bản gốc ở mọi cấu hình, kiểm hash trọng số. Không bỏ tín hiệu liên quan trong n-gram hoặc biến khác. Đo riêng khả năng suy ra độ dài path từ tổng độ dài trừ phần giao thức, host, query và dấu phân cách và từ số n-gram path 2–5.
3. Trong từng fold của năm fold tách nhóm, học lại toàn bộ TF-IDF, scaler, hai LinearSVC, ExtraTrees, calibration và ngưỡng nội bộ cho quy trình 022 và AVG. Giữ hai ngân sách 028, đánh giá chính ở mức primary. Ghi số vòng, loss, thời gian, RAM, TP cứu/mất, FP thêm/bớt, thay đổi so FULL và khoảng 95% bootstrap ghép cặp theo nhóm 2.000 lần.
4. So từng fold và gộp theo giao thức, gốc, độ dài path 1, 2–10, 11–30, >30, query và subdomain, kể cả giao với giao thức. Kiểm thay đổi log loss, so tác động từng biến khi còn hoặc mất biến kia. Không suy rộng phép thử thành giá trị của toàn bộ đường dẫn. Báo cáo log, hash, CSV và hai nhật ký, chưa chọn mô hình mới.

## Lượt 032 · Đăng ký trước khi train

1. Kaggle riêng tư CPU offline, seed 42. Phát lại artifact khóa, kiểm SHA, năm fold nhóm và 20 hash như 028. FULL tái lập 031 với trọng số B 021, UNIFORM mọi mẫu bằng 1.
2. Với FULL, nhân 3 riêng nhãn dương có độ dài hoặc độ sâu path khác 1, chia trung bình trên fit. Ghi phân bố và hash mỗi fold. Chỉ thay sample_weight hai LinearSVC và ExtraTrees, giữ class_weight và mọi tham số khác. Học lại TF-IDF, scaler, mô hình, calibration và ngưỡng riêng trên phần nội bộ như 028. Không dùng nhãn held để chọn ngưỡng. Ngân sách chính <2%, phụ ≤1,8%.
3. So UNIFORM trừ FULL, TP cứu/mất và FP thêm/bớt theo gốc, ngoài gốc, độ dài 2–10, 11–30, >30, query, subdomain và giao với HTTP/HTTPS. Báo log loss, độ ổn định theo fold, CI 95% bootstrap ghép cặp 2.000 lần theo nhóm. Không suy rộng lát ít mẫu hay thay đổi baseline theo OOF.

## Lượt 033 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, seed 42. Học lại FULL x3 với 28 biến trên 5 fold nhóm, kiểm SHA, 20 phần chia, trọng số, calibration, hai ngân sách và replay như 032. Chỉ dùng ngưỡng primary đã khóa để phân tích AVG, giữ 022 làm đối chứng.
2. Với HTTPS ngoài gốc và HTTP gốc, so tỷ lệ hai lớp ở fit và held, số nhóm có lỗi, nhóm nhiều lỗi nhất, tỷ lệ theo path 2–10, 11–30, >30, query, subdomain và độ dài host ≤12, 13–20, >20. Đếm lỗi trong khoảng 0,05 điểm xác suất quanh ngưỡng.
3. Ghép cặp theo 030, thay giao thức và tính lại cả bốn biến phụ thuộc. Đưa lần lượt điểm SVM mới, điểm cây mới hoặc cả hai vào cùng tầng hiệu chuẩn. Đếm lỗi sửa, lỗi phát sinh và lỗi còn lại trên cả hai lớp từng fold. Kiểm thêm riêng cờ HTTPS để đo độ nhạy trực tiếp. Đây là phép thử mô hình, không chứng minh nguyên nhân thực địa hoặc cách triển khai. Chỉ xuất tổng hợp.

## Lượt 034 · Đăng ký trước khi train

1. Kaggle CPU riêng tư offline, seed 42. FULL tái lập 033. SVM_MASK đặt riêng cột 21 bằng 0 trước scaler của hai LinearSVC 022 và P từ fit tới suy luận. Giữ n-gram và 27 cột còn lại, kể cả biến gián tiếp. ExtraTrees luôn nhận đủ 28 biến gốc. Kiểm số điểm cây trùng trên calibration, threshold và held với sai số tối đa 1e-10.
2. Giữ cùng 20 hash phần chia, 5 hash trọng số x3 từ dữ liệu gốc. Mỗi fold học lại TF-IDF, scaler, hai LinearSVC, ExtraTrees 400 cây, calibration và ngưỡng riêng như 032. Đánh giá AVG chính và quy trình 022 đối chứng, ngân sách chính <2%, phụ ≤1,8%. Không chỉnh theo held.
3. Báo delta SVM_MASK trừ FULL, CI 95% bootstrap ghép cặp 2.000 lần theo nhóm, log loss, TP cứu/mất và FP thêm/bớt theo giao thức, gốc, query, subdomain và độ dài path. Đánh giá độ ổn định giữa fold. Không suy ra đã loại toàn bộ thông tin giao thức.

## Lượt 035 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, seed 42. Học lại FULL như 034, kiểm 20 hash phần chia, 5 hash x3, calibration và ngưỡng nội bộ. Đối chiếu 022, AVG, replay B3. Dùng AVG primary cho phân tích.
2. Chia trước 32 ô giao thức × path (1, 2–10, 11–30, >30) × query có/không × subdomain có/không, kể cả ô trống. Đếm hàng và nhóm miền riêng từng lớp ở fit và held. Ghi TP, FP, FN, TN, nhóm lỗi. Phân loại theo số nhóm fit ít hơn giữa hai lớp (0, 1–9, 10–49, ≥50), thêm đối chiếu theo độ phủ riêng mỗi lớp. Đây là dải mô tả, chưa phải tiêu chuẩn đủ dữ liệu.
3. Đo từng biến số trong 28 biến (nhị phân 0/1, còn lại dùng tứ phân vị fit và tách giá trị ngoài miền fit). Đo tỷ lệ số lần xuất hiện n-gram còn lại sau lọc min_df ở từng kênh theo các dải trống, <50%, 50–<90%, ≥90%. Không dùng thông tin held để xây từ điển hoặc biên phân vị.
4. Chỉ cộng số đếm held trong cùng một phân hoạch. Báo khoảng fit theo fold, không gộp tứ phân vị khác biên thành cùng giá trị. Không suy diễn nhân quả. Lưu CSV, log, tham số, SHA, hai nhật ký và kiến nghị kiểm chứng trên nguồn độc lập.

## Lượt 036 · Đăng ký trước khi chạy

1. Kaggle riêng tư CPU offline, seed 42. Tái lập FULL 035 trên 5 fold, kiểm SHA 011 và 024, 20 phần chia, 5 hash x3, calibration, ngưỡng, replay 022 và B3. Chỉ dùng train cho phân tích AVG primary.
2. Dùng pilot ≥0 trong split011 để phân biệt đợt pilot và fresh. So số nhóm, tỷ lệ dương, TP/FP/TN/FN, giao thức × gốc, query, subdomain và risky_tld. Đo tỷ lệ từng feature theo đợt trong từng lớp. Không gán feed hay shard cho từng hàng nếu thiếu khóa.
3. Đo khả năng đoán pilot từ 28 biến số, riêng từng nhãn bằng ExtraTrees 100 cây, min_samples_leaf=5, class_weight=balanced, random_state=42. Chỉ fit trên phần fit nội bộ, tính ROC AUC trên held và báo theo fold. So AUC từng biến thô với pilot là 1. Không dùng điểm này trong B1. Đo liên hệ đơn biến với nhãn ở cả hai đợt.
4. Kiểm nhãn gốc 024 theo nhóm và dấu vân tay đặc trưng. Đếm lặp, trộn nhãn và giao giữa nhóm theo biểu diễn số, n-gram và kết hợp. Phân biệt trùng biểu diễn với trùng URL. Chỉ xuất thống kê, không thay nhãn, chọn feature hoặc tối ưu ngưỡng. Ghi giới hạn và nguồn cần bổ sung tách khỏi xác nhận Việt Nam.

## Lượt 037 · Đăng ký trước khi tìm nguồn

1. Tra danh mục Kaggle bằng từ khóa Việt Nam, phishing, URL hợp pháp, website. Ghi truy vấn, mã nguồn, phiên bản, giấy phép, tệp, quy trình gán nhãn và thời gian nếu có. Loại tin nhắn, feature thiếu URL, nhãn độc hại gộp, bản sao và nguồn không rõ quyền khỏi diện sẵn sàng.
2. Gán vai trò theo nguồn. Ứng viên xác nhận chỉ xem metadata và schema, không nạp nhãn hoặc hàng dữ liệu. Cách ly nguồn có khả năng chung feed tới khi kiểm chứng. Không dùng tập test có sẵn để phát triển.
3. Chạy Kaggle riêng tư CPU offline trên nguồn train dự kiến. Chỉ đọc tệp tĩnh, không truy cập URL. Kiểm SHA, schema, nhãn, thiếu, lặp, xung đột, nhóm miền, dấu hiệu .vn, HTTP gốc, query, risky_tld và HTTPS ngoài gốc. Không xuất URL. Đối chiếu giao nguồn khi có khóa tương thích, nếu thiếu giữ cách ly.
4. Đóng băng danh mục train và xác nhận riêng. Chỉ duyệt khi xác minh được quyền, thời điểm, nguồn, nhãn và khóa chống trùng với dữ liệu cũ và giữa hai phần. B3 cần HTML cùng mẫu. Thiếu nguồn đủ điều kiện thì ghi rõ V05 còn mở, không ép chỉ tiêu.

## Lượt 038 · Đăng ký trước khi chạy

1. Kiểm metadata, phiên bản, quyền truy cập và các gói phát triển có sẵn. Không nạp bản sao không xác minh, test hay dữ liệu dự phòng 037. Nếu nguồn hạn chế truy cập, chỉ đối chiếu mô tả công khai và ghi trạng thái chưa xác minh.
2. Trên Kaggle riêng tư CPU offline kiểm SHA, schema, split và nhóm. Thống kê thiếu, hữu hạn, biến hằng, độ phủ HTML và n-gram của phần phát triển theo từng nguồn. Phân biệt pilot và train quy mô 011, phân biệt số lịch sử 017 với dữ liệu đo lại.
3. Đối chiếu thứ tự và công thức 28 URL, 24 HTML, 10 liên kết URL–HTML cùng biểu diễn ký tự. Kiểm ảnh hưởng giao thức, path rỗng, nhóm tham số và n-gram. Ghi các điểm cần tái tạo từ URL gốc. Không suy tương thích từ số cột.
4. Chỉ đề xuất thử trên train đủ quyền và cùng schema sau loại trùng URL, miền, nội dung và kiểm nhãn. Giữ val, test, nguồn xác nhận riêng. Báo cáo, CSV và hai nhật ký, không cấp quyền ghép hoặc thay mô hình.

## Lượt 039 · Đăng ký trước khi chạy

1. PhreshPhish chỉ dùng 89.827 hàng train 011 với bản vá 020 và kênh host 026 đã kiểm SHA. PhishVN tái lập thứ tự gói 005, gold/silver không LLM, đối chiếu vector và n-gram 006. Chỉ tạo đầu vào cho split train 7.452 hàng. Không suy giao thức thực từ tiền tố dùng để parse.
2. Cùng normalize của web.py, hostname chữ thường, IDNA, bỏ dấu chấm cuối, không cổng, userinfo, path hay query. Dùng cùng quy tắc miền ngoại tuyến. Chọn chỉ số gốc 1, 2, 6, 9, 14, 18, 20, 25, 27. Băm ký tự 2–5, 2^20 cột, không dấu âm, không chuẩn hóa, không học TF-IDF hoặc scaler ngoài fit.
3. Dùng chỉ mục loại trừ không nhãn có sẵn của PhreshPhish để kiểm miền PhishVN. Loại toàn nhóm giao ở phía Việt Nam trước khi tạo tập ứng viên. Tách khóa nhóm theo nguồn. Kiểm lặp và nhãn mâu thuẫn ở biểu diễn host, giữ riêng nguồn và đánh dấu nhóm cần cách ly. Không gộp nhãn hay suy URL trùng từ hash n-gram.
4. Kaggle riêng tư CPU offline, so SHA và schema, xuất ma trận đặc trưng, chỉ số hàng, nhóm và thống kê theo nguồn. Không commit dữ liệu hàng hoặc URL. Báo riêng giới hạn về miền, snapshot và các nguồn được bảo vệ. Chưa cho phép ghép vào baseline.

## Lượt 040 · Đăng ký trước khi fit

1. CPU Kaggle riêng tư offline, seed 42, dự toán 5–20 phút, timeout 1.800 giây. So SHA 4 NPZ 039 và đối chiếu từng hàng, nhóm, ma trận với 005/011/020/026. Dùng thành phần 011 gồm miền, URL, nội dung, cluster và snapshot, nối nhóm VN theo chỉ mục miền và nối chữ ký host chung. Chia cả thành phần vào một trong 5 fold cố định bằng hash. Kiểm không giao nhóm, chữ ký, mỗi hàng đúng một dự đoán ngoài fold mỗi phương án.
2. Chấm fold i trên toàn train gốc từng nguồn, kể cả nhóm khó. Chỉ dùng hàng ứng viên 039 của nguồn được phép trong ba fold fit và fold (i+1) mod 5 để hiệu chuẩn và khóa ngưỡng. Không lọc nhãn khi đánh giá. PH chỉ học PhreshPhish, VN chỉ học PhishVN, BOTH dùng hai nguồn theo số hàng tự nhiên. Mỗi hàng trọng số 1. Kiểm nhạy bằng trọng số đánh giá nghịch tần suất chữ ký trong từng nguồn.
3. LinearSVC C=4 trên TF-IDF ký tự và 9 số chuẩn hóa cắt ±5 nhân 0,12. ExtraTrees 400 cây lá tối thiểu 2 trên 9 số. Học biến đổi trong fit. Ghép margin và xác suất bằng spline bậc 2, tương tác và logistic C=10 trên fold hiệu chuẩn. Chọn ngưỡng thấp nhất ngay trên điểm âm biên sao cho FPR <2% cho từng nguồn hiệu chuẩn có mặt, BOTH lấy max. Không dùng nhãn nguồn đích khi chạy đơn nguồn khác. Không chỉnh sau đo.
4. Log cấu hình, vòng lặp, cây, thời gian, checksum, bảng theo fold và gộp từng nguồn, kiểm lặp và nhóm cách ly. Mục tiêu Recall ≥80%, hướng 90%, FPR <2% theo số đếm. Không thay G2, không tự chọn mô hình triển khai.

## Lượt 041 · Đăng ký trước khi fit

1. CPU Kaggle riêng tư offline seed 42, dự toán 3–10 phút, timeout 1.800 giây. Tái dùng kiểm SHA và nhóm 040, kiểm đúng split_hash trước fit. Tái lập số TP, FP, TN, FN của BOTH 040 theo từng fold và nguồn trước khi diễn giải. Dùng VN riêng 040 làm mốc tham chiếu.
2. Hai phương án dùng đúng train ứng viên, TF-IDF, scaler, LinearSVC C=4, ExtraTrees 400 cây, ba fold fit, fold hiệu chuẩn kế tiếp và fold chấm như 040. Natural mỗi hàng 1. Balanced đặt w_s=N/(2 n_s) cho mỗi hàng nguồn s với N và n_s chỉ tính trên fit hiện tại. Hai nguồn đều có tổng N/2, tổng N. Chỉ truyền sample_weight cho SVM và cây. Không nhân bản, không cân bằng nhãn.
3. Cùng quy trình hiệu chuẩn spline, tương tác và logistic không trọng số. Học lại hệ số và ngưỡng trên fold hiệu chuẩn, lấy max hai ngưỡng FPR <2% như 040. Không chỉnh từ điểm ngoài fold. Giữ cả nhóm cách ly khi chấm.
4. Ghi cấu hình, vòng lặp, tổng trọng số, AP và phân vị điểm theo nhãn từng nguồn, fold cho margin SVM, xác suất cây và điểm sau hiệu chuẩn. So hàng đổi quyết định, tổng ngoài fold, trọng số giảm lặp và nhóm khó. Mục tiêu Recall ≥80% hướng 90%, FPR <2% theo từng nguồn, chưa thay G2.

## Lượt 042 · Đăng ký trước khi fit

1. CPU Kaggle riêng tư offline, seed 42, dự toán 2–8 phút, timeout 1.800 giây. Kiểm SHA ma trận 039 và hash chia nhóm như 041. Đối chiếu TP/FP/TN/FN từng fold và nguồn của calibration tự nhiên với nhánh balanced 041 trước khi diễn giải.
2. Giữ 9 số hostname, n-gram 2–5, TF-IDF, scaler và trọng số tổng mỗi nguồn N_fit/2 cho LinearSVC C=4 và ExtraTrees 400 cây. Một lần fit cặp nền mỗi fold trên ba fold ứng viên. Dùng chung điểm thô, kiểm SHA điểm trên calibration (i+1 mod 5) và đánh giá (i). Không lọc mẫu khó trên fold đánh giá.
3. Giữ spline và tương tác. Chỉ logistic C=10 nhận trọng số, tự nhiên mỗi hàng 1 hoặc M/(2 m_s) với M và m_s chỉ đếm hàng calibration tổng và theo nguồn s. Chọn lại ngưỡng bằng số đếm âm không trọng số trên calibration, lấy max hai ngưỡng đảm bảo FPR <2% như 041. Không tối ưu trên dự đoán ngoài fold.
4. So AP, Brier, ECE 10 khoảng, Recall, FPR, số chuyển quyết định, ngưỡng và phân vị điểm theo nguồn. Kiểm ảnh hưởng bản lặp và nhóm cách ly. Mục tiêu Recall ≥80% hướng 90%, FPR <2% trên từng nguồn. Chưa đủ đối chiếu nội dung, kết quả phát triển không thay xác nhận G2.

## Lượt 043 · Đăng ký trước khi chạy

1. So các cấu hình trên cùng hàng, fold và ngân sách chính FPR <2%. Báo riêng Recall cao nhất và phương án ít báo nhầm. Chẩn đoán cặp đã khóa 022 và AVG FULL x3 để đối chiếu 029–036. Không xếp hạng chung validation, pilot, ngoài fold, nguồn ngoài hay hostname.
2. Kaggle CPU riêng tư offline seed 42, dự toán 4–12 phút, timeout 1.800 giây. Phát lại 032 FULL trên 89.827 hàng train 011. Tách 5 fold nhóm, fit, calibration, chọn ngưỡng và held. Kiểm 20 hash, trọng số, số đếm và phát lại B3 pilot đóng băng. Không học trên validation hay pilot đánh giá.
3. Học ngưỡng chẩn đoán riêng cho SVM 022, SVM 026 P và ExtraTrees trên phần chọn ngưỡng cùng ngân sách. Đếm theo nhãn, tổ hợp tín hiệu, quyết định 022/AVG, giao thức, path gốc, nhóm, lặp và xung đột biểu diễn. Kiểm 2.995 FN chung và 2.307 dưới cả ba ngưỡng như 029.
4. Trong từng fold ghép tầng FN chung với TP chung cùng HTTPS, path (gốc, 2–10, 11–30, >30), độ dài host (≤12, 13–20, >20), có query và có subdomain. Tính chênh trung bình theo phân bố FN có đối chứng. Tách chính xác margin SVM 022 theo n-gram và 28 biến, SVM 026 theo host, path và 28 biến. Kiểm tái tạo gồm intercept. So thêm điểm cây. Báo độ phủ, tính nhất quán giữa fold và giới hạn tương quan. Không suy nhân quả hay chỉnh ngưỡng từ held.

## Lượt 044 · Đăng ký trước khi chạy

1. CPU Kaggle riêng tư offline seed 42, dự toán 4–15 phút, timeout 1.800 giây. Tái lập 043 FULL, kiểm 20 hash chia nhóm, 5 hash trọng số và quyết định. Khôi phục riêng URL từ shard train khóa revision, chỉ chọn nhóm train 011 bằng chỉ mục có sẵn không nhãn. Đối chiếu SHA URL và biểu diễn 020. Gắn ma trận đếm dẫn xuất riêng tư, không lưu URL hay tên miền trong Git.
2. Chỉ số hỗ trợ là số nhóm fit khác nhau chứa ô hash host 026. Phân lớp 0, 1, 2–5, 6–49 và ≥50 nhóm. Đo đóng góp margin có dấu theo nhãn và trị tuyệt đối trên fit và held, tách FN/TP chung cùng tầng 043. Ô hash có thể va chạm. Tín hiệu nghi học thuộc nếu ô 1–5 nhóm giúp rõ trên fit nhưng suy giảm hoặc đảo chiều trên held. Kiểm độ nhạy AVG khi bỏ riêng các ô host 1–5 của 026, giữ 022 nguyên.
3. Đuôi miền là dấu chấm cuối và nhãn cuối hostname chuẩn, bỏ qua IP và host không có đuôi. Cùng định nghĩa cờ rủi ro 25, không suy public suffix nhiều cấp. Loại số đếm n-gram chạm đuôi, kể cả chuỗi qua ranh giới, ở cả SVM 022 và 026 trước TF-IDF. Đối chứng riêng tắt cờ 25, bỏ n-gram đuôi và cả hai, giữ nguyên 27 số khác. Kiểm ảnh hưởng bỏ toàn bộ kênh host 026 để tham chiếu. Không sửa URL thực, không học ngưỡng mới.
4. So TP, FP, TN, FN, Recall, FPR và chuyển quyết định theo từng fold, từng nhóm giao thức/path, cờ rủi ro và mức xuất hiện đuôi trong fit. Phân biệt ngưỡng chính với kiểm độ nhạy. Không kết luận nhân quả từ can thiệp đầu vào hoặc dùng số liệu ngoài fold làm xác nhận G2.

## Lượt 045 · Đăng ký trước khi chấm

1. Kaggle CPU riêng tư offline, dự toán 1–4 phút, timeout 900 giây. Kiểm revision, SHA bundle và CBM, schema, split, thứ tự hàng, coverage, nhóm pilot và không giao hàng 011. Dùng nhãn pilot validation 005 đã có, cách ly theo 011. Chỉ vá 020 cho B1, giữ 62 biến gốc cho B3. Tái lập số TP/FP/TN/FN 043 trên 1.554 hàng B1 và 1.543 hàng B3 trước diễn giải.
2. Trên cùng 1.543 hàng đủ HTML, đếm theo nhãn và bốn tổ hợp quyết định. So B1, B3, OR (ít nhất một báo), AND (cả hai báo). Trên 1.554 hàng so B1, ưu tiên B3, OR và AND, ba tuyến sau dùng B1 cho 11 hàng thiếu HTML. Báo riêng phần thiếu. Không gán xác suất giả cho phép ghép quyết định.
3. Báo cả số B3 cứu, số mất, FP mới, FP sửa, FN/FP chung, khoảng 95% và chênh so B1 bằng bootstrap ghép cặp 2.000 lần theo nhóm, seed 42. Phân tích lỗi theo HTTPS, path gốc, cờ đuôi miền, form, mật khẩu, form khác miền và chuyển hướng. Đếm nhóm và lỗi sát ngưỡng (cách không quá 0,05). Không cộng các lát chồng lấn.
4. So Recall ≥80%, hướng ≥90%, FPR <2% bằng số đếm. Pilot đã dùng nhiều lần nên không thay xác nhận độc lập G2, không suy kết quả VN hoặc ngoại suy sang 2.995 lỗi ngoài fold 043. Chỉ lưu bằng chứng tổng hợp.

## Lượt 046 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline seed 42, dự toán 2–12 phút, timeout 1.800 giây. Kiểm revision, SHA, nhóm và thứ tự pilot train 005/006 PhreshPhish. Chỉ dùng 10.889 hàng train, 9.169 nhóm, 10.787 hàng đủ HTML. Nhóm chưa gặp được chấm đúng một lần bằng GroupKFold 5 phần. Trong phần còn lại dùng GroupKFold 8 phần, dành phần 0 hiệu chuẩn, phần 1 chọn ngưỡng, sáu phần kia học.
2. Chia tiếp khối học theo 3 fold nhóm. Học cặp nền trên hai phần, hiệu chuẩn bằng khối hiệu chuẩn riêng rồi lấy điểm phần còn lại. Logistic ghép điểm C=1, L2, intercept trên hai xác suất ngoài fold đủ HTML, không dùng nguồn hoặc ID. Học lại cặp nền trên toàn khối học, hiệu chuẩn lại trên cùng khối hiệu chuẩn. Tách nhóm của cả hai tầng khỏi phần chọn ngưỡng và chấm. Ghi hash và kiểm không giao.
3. Bản đối chứng B1 dùng chuẩn 020, 28 số, TF-IDF n-gram, LinearSVC C=4, ExtraTrees 400, x3 phishing ngoài gốc, hiệu chuẩn tương tác 022. B3 dùng 62 biến gốc, CatBoost F07 180 cây sâu 6 tốc độ 0,08 và Platt C=10000. Thiếu HTML luôn dùng B1. So B1, ưu tiên B3, OR, AND, ba trọng số B1/B3 cố định 25/75, 50/50, 75/25 và Logistic. Không chọn trọng số bằng điểm chấm.
4. Trên phần chọn ngưỡng riêng, tối đa Recall với 50 × FP < số âm, hòa ưu tiên ngưỡng cao. Chốt B1 trước, trừ số FP dự phòng thiếu HTML khỏi ngân sách chung cho mỗi tuyến điểm đủ HTML. OR và AND dùng quyết định hai tuyến đơn đã chốt. Không tối ưu sau chấm.
5. Ghi số đếm, xác suất, mức thay đổi lỗi so B1 và B3 dự phòng, độ ổn định từng fold, khoảng 95% bootstrap ghép cặp theo nhóm 2.000 lần seed 42. Tách nhóm đủ và thiếu HTML. Kiểm Recall ≥80%, hướng 90% và FPR <2%. Không ngoại suy sang 045, VN hoặc xác nhận độc lập G2.

## Lượt 047 · Đăng ký trước khi chạy

1. CPU Kaggle riêng tư offline như 046 cho sklearn, dự toán 2–10 phút, timeout 1.800 giây. Giữ hash, phiên bản, seed mô hình 42, 10.889 hàng PhreshPhish pilot train thuộc 9.169 nhóm. Giữ riêng 102 hàng thiếu HTML để báo cáo trong tổng, dùng B1 dự phòng.
2. Tái hiện 5 fold 046 không xáo trộn và đối chiếu ngưỡng cùng số đếm 2%. Báo riêng. Thử 5 lần GroupKFold 5 phần xáo nhóm với seed 47, 147, 247, 347, 447. Trong mỗi khối còn lại dùng GroupKFold 8 phần xáo với seed ngoài + số fold (1–5), phần 0 hiệu chuẩn, 1 chọn ngưỡng, còn lại học. Kiểm hash và không giao nhóm, mỗi hàng chấm đúng một lần mỗi lượt chia. Các lần lặp có chung dữ liệu.
3. Mỗi fold học một cặp theo cấu hình 046, tổng 30 cặp. Trọng số cố định nên bỏ bước học Logistic ghép điểm. Dùng chung xác suất cho mọi phương án. Với N âm và b bằng 15 hoặc 20, số FP tối đa là (b × N − 1) chia nguyên cho 1000. Chốt ngưỡng B1 trước, trừ FP thiếu HTML trước khi chọn ngưỡng ghép trên hàng đủ HTML. Tối đa Recall, hòa lấy ngưỡng cao nhất. Chỉ chọn trên khối chọn ngưỡng.
4. Báo từng fold và từng lần chia, trung bình và khoảng min–max theo 5 seed mới. Đếm số fold và lần chia có FPR ≥2%, số đạt đồng thời Recall ≥80% và FPR <2%, hướng 90%. So thay đổi TP, FP, Recall giữa hai ngân sách cùng seed, nêu FP thiếu HTML. Không gộp thành mẫu độc lập, không chỉnh theo kết quả chấm hay xét G2 bằng OOF.

## Lượt 048 · Đăng ký trước khi chạy

1. Tái hiện 25 fold của năm seed mới 047, bỏ đối chứng seed 0. CPU Kaggle riêng tư offline, dự toán 2–10 phút, giới hạn 1.800 giây. Kiểm nguồn, tách nhóm, hash chỉ mục, ngưỡng và ma trận nhầm lẫn với 047. Mỗi fold học lại cặp đối chứng một lần theo 047, cố định mô hình, hiệu chuẩn và xác suất trong suốt phân tích.
2. Cho mỗi fold lấy mẫu có hoàn lại 1.000 lần theo group_id, giữ nguyên mọi hàng cùng nhóm. Hai luồng độc lập từ seed [48, seed chia, fold], dùng chung cho hai tỷ lệ. A lấy lại nhóm chọn ngưỡng, tính lại ngưỡng B1 và ghép với ngân sách nghiêm ngặt 1,5% kể cả FP dự phòng, chấm trên fold gốc. B giữ ngưỡng gốc và lấy lại nhóm chấm. Không dùng hàng chấm để học hoặc đặt ngưỡng.
3. Ghi phân vị 2,5/50/97,5%, độ lệch chuẩn FPR, Recall, ngưỡng và tỷ lệ FPR ≥2% cho từng phép. So độ lệch chuẩn theo cặp trong tất cả fold và riêng fold vi phạm gốc. Dùng số đếm chưa làm tròn. Đây là độ nhạy cục bộ, không cộng hai phương sai hay suy ra tỷ lệ nhân quả.
4. Ở ngưỡng gốc đếm nhóm âm có FP, số FP lớn nhất một nhóm, tỷ trọng top 5, FPR nếu bỏ nhóm nhiều FP nhất (tính lại mẫu số, hòa chọn nhóm ít âm nhất), số nhóm có FP trong 1–5 lần chia. Chỉ dùng làm chẩn đoán, không loại hàng khỏi kết quả. Không xuất ID, URL hoặc model. Không xem lại pilot là xác nhận G2.

## Lượt 049 · Đăng ký trước khi chạy

1. Kaggle riêng tư CPU offline như 048, dự toán 2–10 phút, timeout 1.800 giây. Tái hiện 25 fold từ seed 47, 147, 247, 347, 447. Mỗi fold học lại một cặp đối chứng, cố định xác suất và hiệu chuẩn cho hai phương pháp. Kiểm nguồn, tách nhóm, hash chỉ mục và số đếm 048.
2. Chỉ trên khối chọn ngưỡng lấy lại nhóm có hoàn lại 1.000 lần theo luồng A của 048. Mỗi mẫu áp dụng 047 cho B1 rồi từng tỷ lệ, trừ FP dự phòng. Lấy trung vị riêng cho ba dãy ngưỡng. Đối chiếu trung vị thô với 048. Không dùng ID làm feature hoặc đưa nhãn chấm vào chọn ngưỡng.
3. Trên khối chọn ngưỡng gốc có N âm, tối đa (15 × N − 1) chia nguyên cho 1000 FP. Nếu trung vị B1 vượt mức, tăng đến số float64 liền trên điểm âm cao thứ (mức + 1). Đếm FP B1 ở hàng thiếu HTML, trừ khỏi mức trước khi áp dụng cùng quy tắc cho trung vị ghép trên hàng đủ HTML. Giữ nguyên trung vị hợp lệ, không hạ ngưỡng để dùng hết ngân sách. Ghi cả ngưỡng thô và sau kiểm.
4. So theo cặp trên cùng phần chấm. Ưu tiên giảm số fold FPR ≥2%, kiểm thêm độ lệch chuẩn FPR giữa 25 fold, FPR xấu nhất, Recall và số lần chia đạt 80% / dưới 2%. Báo nhóm có FP cả 5 seed. Dữ liệu lặp, chỉ mô tả trên pilot, không suy ra G2 hay đổi ngưỡng triển khai.

## Lượt 050 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, dự toán 3–12 phút, timeout 1.800 giây. Học lại 25 cặp đối chứng theo 047, đối chiếu hash chia nhóm, ngưỡng và số đếm 048. Giữ ngưỡng gốc từng fold, không chọn lại bằng hàng chấm. Xác minh giao hai tập nhóm, đếm nhóm có cùng hàng âm bị sai cả năm lần. Mã hàng không chứng minh cùng URL.
2. Với từng tỷ lệ, phân loại các lượt FP dai dẳng theo điểm B1 và B3 so với cùng ngưỡng ghép, kể cả thiếu HTML dùng B1. Đếm trường hợp từng thành phần có trọng số tự đủ vượt ngưỡng, đo khoảng cách đến ngưỡng. Đây là phân rã điểm, không dùng ngưỡng ghép để công bố hiệu năng mô hình đơn.
3. So đặc trưng của hàng âm bị FP nhiều lần nhất mỗi nhóm (hòa lấy trung bình) với nhóm không FP ở cả hai tỷ lệ. Ghép theo số hàng nhóm 1, 2, 3–5, 6+ và cùng tình trạng đủ HTML của hàng. Trung bình đều theo nhóm đối chứng trong từng tầng rồi theo nhóm lỗi. Báo độ phủ ghép và nhóm không ghép được. Xem URL, hostname, path, HTTPS, form, mật khẩu, chuyển hướng, kích thước, cấu trúc HTML và các biến còn lại trong schema. So thêm nhóm chung và nhóm riêng từng tỷ lệ nếu có.
4. Kiểm SHAP CatBoost trên điểm thô ngoài fold bằng tổng đóng góp và hệ số Platt. Báo đóng góp theo biến và khối URL, HTML, tương tác, cùng điểm B1/B3. Kiểm nhóm lẫn nhãn và vector đặc trưng trùng khác nhãn. Không kết luận nhãn sai từ dự đoán, không xuất định danh, URL, HTML, điểm từng hàng hoặc model. Phân tích mô tả sau chọn lỗi, không suy ra nhân quả hay G2.

## Lượt 051–057 · Lộ trình điều chỉnh

- 051 chạy cùng 052 trên Kaggle CPU offline riêng tư, dự toán 2–10 phút, timeout 1.800 giây. Tái hiện 25 fold 050. B1 dùng ngưỡng riêng 047, B3 chọn ngưỡng riêng trên hàng đủ HTML trong khối chọn ngưỡng, tối đa Recall với 1000 × FP < 15 × số âm, hòa lấy ngưỡng cao. Chỉ tính FN chung khi đủ HTML và cả hai điểm dưới ngưỡng riêng. Báo thêm FN của từng tỷ lệ và phần giao với FN chung. Tách hàng thiếu HTML. So nhóm có FN chung cả năm seed với nhóm phishing luôn được cả hai bắt trên các hàng đủ HTML, theo quy mô nhóm như 050. Dùng SHAP B3 ngoài fold, đối chiếu path, HTTPS, liên kết ngoài với 050. Không suy ra nhân quả.
- 052 kiểm riêng 62 cột gốc trên hàng đủ HTML về hữu hạn, độ phủ, hằng, trùng và tương quan, phân bố theo lớp. Kiểm quy tắc trích xuất bằng fixture. Phân biệt kiểm giá trị đã lưu với xác minh lại bằng HTML nguồn.
- 053 thiết kế biến theo kết quả 051–052, rà tín hiệu trùng lặp với schema và khả năng dùng khi suy luận. Tách biến cần DOM gốc khỏi tương tác tính được từ vector.
- 054 trích xuất, kiểm điều kiện áp dụng, độ phủ và rò rỉ trước fit. Không giả định các trường nhập cùng form nếu chỉ có số đếm toàn trang.
- 055 đối chứng từng nhóm với B3 gốc, cùng fold, thuật toán và ngân sách. 056 kết hợp nhóm đủ điều kiện. 057 đánh giá ổn định trên các seed tách riêng, kiểm bias theo nhóm cấu trúc, không coi chia lại pilot là xác nhận độc lập. Đăng ký tiêu chí trước chạy.

## Khóa thiết kế 053–057 trước fit

- 053. Ba nhóm nhị phân độc lập từ 62 cột gốc. A gồm đồng hiện mật khẩu và trường OTP/PIN/thẻ, thông tin nhạy cảm và form đi khác miền, thông tin nhạy cảm và từ thúc giục. B gồm thông tin nhạy cảm kèm xung đột thương hiệu, kèm thiếu link liên hệ/chính sách, kèm từ nhạy cảm trên URL. C gồm thông tin nhạy cảm kèm chuyển hướng, kèm tỷ lệ liên kết ngoài bằng 0, kèm form POST nhưng không thấy action nội miền. Nhạy cảm nghĩa là có ô mật khẩu hoặc trường OTP/PIN/thẻ. Không suy ra cùng form hay đích nhận thực tế. Không xem tỷ lệ 0 là thiếu điều hướng.
- 054. Kiểm đủ 62 cột hữu hạn, nhị phân, số hàng dương theo biến, cột hằng/trùng, hash split. Kiểm fixture và dùng chung hàm với suy luận thử. Không học từ dữ liệu ngoài hay từ kết quả chấm. Ghi riêng các biến cần DOM chưa tái tạo được.
- 055. Kaggle CPU riêng tư offline 3–15 phút, timeout 1.800 giây. Seed chia nhóm 47, 5 fold 047. Dùng chung B1, học lại bản nghiên cứu CatBoost 180 cây, Platt như 046 cho từng nhóm so với gốc. Từng cấu hình dùng quy tắc 047 trên cùng phần chọn ngưỡng, ngân sách <1,5%, không dùng ngưỡng số của mô hình khác. Tuyến chính 25/75, đối chiếu 50/50.
- 056. Chọn nhóm tăng TP so với gốc trên seed 47, FPR gộp <2% và không tăng số fold vi phạm 2% ở 25/75. Nếu có từ hai nhóm đạt, thử ghép đúng các nhóm đó. Luôn đo thêm A+B+C như đối chứng tương tác đăng ký trước, không tự động đề cử.
- 057. Đánh giá tất cả cấu hình cố định trên bốn seed 147, 247, 347, 447, tách kết quả khỏi sàng lọc. Đo số fold vi phạm, Recall, FP, FN theo HTTPS và path gốc so với ngoài gốc. Ưu tiên ứng viên vượt sàng lọc, tăng Recall trung bình, đạt 80% / <2% cả bốn lần và không tăng số fold vượt FPR. Cùng hàng chia lại, không phải kiểm định độc lập. Không đổi model đã khóa.

## Lượt 058 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, dự toán 3–12 phút, timeout 1.800 giây. Tái hiện 25 fold 047 (seed 47, 147, 247, 347, 447), kiểm SHA và nhóm. Nạp trực tiếp ngưỡng B1, 25/75 và 50/50 từ folds.csv 047 hàng tune ngân sách 15 phần nghìn, kiểm hash. Không chọn lại. Chung điểm B3 và cùng quy tắc B1 dự phòng. Đối chiếu toàn bộ số đếm gốc. Báo cả vi phạm 1,5% trên tune khi thay trọng số.
2. Bản gốc B1 học trọng số 047. Bản thử nhân thêm căn bậc hai của P(ô)/P(ô | nhãn) từ hàng học, chặn hệ số trong [0,5, 4], chuẩn hóa lại để giữ tổng trọng số cũ mỗi lớp. Ô là HTTPS × path gốc (độ dài sau chuẩn hóa bằng 1) hoặc ngoài gốc. Không tạo mẫu, không thay calibration set. Học lại LinearSVC, ExtraTrees và hiệu chuẩn tương tác riêng. Không thay CatBoost hoặc Platt giữa hai nhánh.
3. Báo ma trận lỗi, Recall, FPR từng seed và bốn ô, kích thước nhóm, số fold vi phạm, thay đổi ghép cặp. Đối chiếu HTTP và HTTPS theo nhãn sau khi ghép tầng theo độ dài path (1, 2–10, 11–30, >30), độ sâu (0–1, 2, ≥3), độ dài host (≤12, 13–20, >20), có query, subdomain và HTML. Đối chiếu gốc và ngoài gốc theo nhãn, giao thức, host, query, subdomain và HTML. Chỉ lấy tầng có cả hai phía, trọng số bằng số hàng phía nhỏ hơn. Báo độ phủ. Không suy luận nhân quả hay tính năm lần chia là năm bộ dữ liệu độc lập.
4. Xét 25/75 chính, 50/50 và B1 đối chứng. Chỉ đề xuất nghiên cứu tiếp trọng số nếu giảm cả hai lỗi ưu tiên, không giảm Recall tổng, không tăng số fold vượt 2%, không vượt ngân sách tune, cả 5 seed gộp đạt Recall ≥80% / FPR <2%. Không dùng kết quả để xét G2.

Kiểm tái lập bổ sung 058 v2 sau v1. Các quyết định chấm gốc v1 khớp 047, 40/75 dòng tune thiếu một TP. Đo chênh lệch ngưỡng nếu phát lại quy tắc 047 trong bộ nhớ. Chỉ dùng để chẩn đoán số học, giữ nguyên hằng số CSV cho cả hai cấu hình. Đối chiếu kết quả chấm v1 và v2.

## Lượt 059 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư, dự toán 3–20 phút nếu đọc được nguồn trực tiếp, timeout 3.600 giây. Chỉ lấy sáu shard train PhreshPhish đã khóa, SHA-256 từng tệp, chỉ mục pilot train đã xác minh 10.889 hàng. Chỉ xử lý URL và HTML tại vị trí train. Nếu mạng Kaggle bị giới hạn, chuyển dữ liệu dẫn xuất từ shard xác minh qua dataset riêng và kiểm trên Kaggle. Không dùng tệp thiếu byte. Dọn tệp thô tạm. Nêu rõ hàng thiếu và không suy rộng từ mẫu thiếu.
2. Phân nhóm như 058 theo HTTPS × path gốc sau chuẩn 020 (độ dài 1), không dùng nhãn để trích xuất. Đếm riêng hàng train, hàng đủ HTML theo schema 62 cột, hàng khớp nguồn và xử lý được. Không điền 0 cho HTML thiếu. So hash nhóm, nhãn train và số đếm từng ô với 058.
3. Tách không có anchor, anchor không có đích HTTP(S) hữu dụng, chỉ nội miền và có đích ngoài miền. Đo số liên kết, tỷ lệ nội miền, form có mật khẩu, OTP, thẻ, cùng form mật khẩu và OTP, input nhạy cảm không có form, action thiếu/rỗng, không xác định, khác miền và hạ xuống HTTP. Tôn trọng base href, form owner và kiểm riêng formaction. Phân biệt đích tĩnh và hành vi thực. Không ghi URL, HTML, định danh hay mức điểm từng hàng vào báo cáo.
4. Báo độ phủ theo bốn nhóm và nhãn, tỷ lệ kích hoạt với mẫu số rõ ràng, hằng/trùng, kiểm lại trường hợp external_link_ratio=0, so tín hiệu khác miền toàn trang với cùng form. Kiểm fixture, chỉ đề xuất biến để ablation sau. Không suy luận hiệu năng mới hoặc G2.

## Lượt 060 · Đăng ký trước khi chạy

1. Kaggle CPU riêng tư offline, dự toán 4–15 phút, timeout 1.800 giây. Kiểm SHA và chữ ký hàng 059. Dùng 10.787 hàng đủ HTML cho B3, 102 hàng còn lại dùng B1 dự phòng khi kết hợp. Không điền thiếu bằng 0.
2. B3 gốc 62 cột. Navigation thêm ba cờ thiếu anchor, thiếu đích và chỉ nội miền (tham chiếu có đích ngoài), số link hữu dụng và tỷ lệ nội miền. Form lấy từ password_form đến sensitive_override_downgrade trừ sensitive_form tổng hợp. Combined lấy cả hai khối. Lọc hằng và trùng chính xác với cột đã có trên learn đủ HTML từng fold. Giữ cờ toàn trang cũ để đo phần tăng thêm từ quan hệ cùng form.
3. Năm seed 047 × năm fold tách nhóm, học CatBoost 180 vòng, Platt trên cal riêng. Giữ ngưỡng số theo seed và fold của B1, W25, W50 từ 047 ngân sách 1,5%. B3 riêng dùng ngưỡng 051 vì 047 không có ngưỡng B3 riêng. Chỉ đo lại tune và held. Ghi cấu hình, loss, hash split, confusion, Recall, FPR, precision, macro F1, AP, AUC, Brier, ECE.
4. Ghép cặp dự đoán held theo HTTPS × path gốc, báo cứu/mất TP và sửa/thêm FP. Tái hiện lỗi chung B1 và B3 độc lập trên phishing đủ HTML từng seed và 327 hàng bỏ sót cả năm seed. Đếm phát hiện ít nhất một, ba và cả năm lần, tách phần tuyến gốc đã cứu. Không coi seed là mẫu độc lập.
5. W25 chính, W50 phụ. Chỉ đề xuất bước xác nhận nếu Recall trung bình tăng, mỗi seed đạt ≥80% và FPR <2%, mọi tune <1,5%, số fold held ≥2%, tổng FP HTTP gốc và FN HTTPS ngoài gốc đều không tăng so với gốc. Không điều chỉnh ngưỡng theo kết quả, không xét G2.

## Lượt 061 · Đăng ký trước khi fit

1. Kaggle CPU riêng tư offline, dự kiến 6–18 phút, timeout 1.800 giây. Tái lập 060 bằng ma trận 059 khóa SHA và thứ tự. Dùng năm seed × năm fold tách nhóm learn, cal, tune, held. 10.787 hàng đủ HTML, 102 hàng dự phòng B1. CatBoost 180 vòng và Platt trên cal riêng. Ngưỡng số 047 ngân sách 1,5% cho B1, W25, W50. B3 riêng giữ ngưỡng 051. Không tối ưu lại.
2. Hai đối chứng B3 gốc và Navigation đủ. Mỗi biến no_anchor, no_usable_target, internal_only, usable_links, internal_ratio có một lần thêm riêng và một lần bỏ riêng. Tổng 12 cấu hình × 25 fold. Kiểm hằng và trùng trên learn. So chênh lệch thêm riêng trừ gốc và đủ trừ bỏ riêng. Không cộng dồn đóng góp vì các biến phụ thuộc nhau.
3. W25 chính, B3 và W50 bổ trợ. Ghi lịch sử, metrics như 060, thay đổi FP tune ở biên ±0,02 quanh ngưỡng gốc, số fold vi phạm, lỗi theo bốn nhóm URL và 327 hàng 051. So thay đổi TP/FP ngoài fold theo nhóm website và trạng thái điều hướng, gồm trang có đích hữu dụng và hàng thiếu HTML. Không dùng lỗi hay định danh làm feature. Thiếu anchor chỉ là dấu hiệu có thể liên quan cách thu thập. Không suy ra khả năng chuyển nguồn.
4. Dấu hiệu đóng góp nhất quán nếu cả hai phép so tăng TP W25 ít nhất 4/5 seed, FP tổng không tăng ở cả hai. Báo riêng chênh lệch trên trang có đích hữu dụng và nhóm tách biệt. Giữ tiêu chí đề xuất xác nhận 060 (Recall trung bình tăng, mỗi seed ≥80% và FPR <2%, mọi tune <1,5%, không tăng số held ≥2%, FP HTTP gốc và FN HTTPS ngoài gốc). Không xét G2 trên pilot.

## Lượt 062 · Đăng ký trước khi fit

1. Kaggle CPU offline riêng tư, 5–15 phút, timeout 1.800 giây. Tái hiện 061, khóa ma trận 059 và chữ ký hàng, năm seed × năm fold tách nhóm learn, cal, tune, held. B3 CatBoost 180 vòng và Platt trên cal, 10.787 hàng đủ HTML. 102 hàng thiếu dùng B1 khi kết hợp. Ngưỡng số 047 ở ngân sách 1,5% cho B1, W25, W50 và ngưỡng 051 cho B3 riêng. Không chọn lại ngưỡng.
2. Chín cấu hình gồm gốc 62 cột, Navigation đủ, usable_links riêng, cờ có đích, số đếm phân khoảng, cặp số đếm + internal_ratio gốc, cặp số đếm + tỷ lệ tách thiếu, cặp phân khoảng + tỷ lệ gốc và cặp phân khoảng + tỷ lệ tách thiếu. Mã thứ tự cố định 0, 1, 2–5, 6–20, 21–100, ≥101 liên kết. Tỷ lệ tách thiếu dùng −1 nếu không có đích, 0 nếu toàn bộ đích ngoài miền. Hàng thiếu HTML vẫn để NaN. Kiểm hằng và trùng trên learn.
3. W25 chính. Đối chiếu cặp phân khoảng tách thiếu với cặp đếm tách thiếu và với gốc. Đo thay đổi TP/FP theo nhóm website, bốn nhóm URL, 327 mẫu 051, tune gần biên ±0,02, hàng có và không có đích, từng khoảng. HTML nhỏ nếu dưới 4096 byte hoặc dưới 20 thẻ, chỉ là dấu hiệu gián tiếp. Đánh dấu số đếm dương chưa xuất hiện trong learn đủ HTML của chính fold. Kiểm mẫu số từng lớp. Không dùng các lát chẩn đoán làm feature.
4. Tín hiệu ít lệ thuộc thiếu đích nếu tăng TP so gốc trên trang có đích và HTML không nhỏ ở ≥4/5 seed, tổng FP lát đó không tăng. So các số đếm chưa gặp để tìm dấu hiệu phụ thuộc giá trị cụ thể, không suy rộng khi ít mẫu. Giữ điều kiện 060 cho W25 (Recall trung bình tăng, mỗi seed ≥80% và FPR <2%, mọi tune <1,5%, không tăng số held ≥2%, FP HTTP gốc và FN HTTPS ngoài gốc). Chưa xét G2 hoặc đổi baseline.

<a id="lộ-trình-063070"></a>

## Lộ trình 063–072

| Lượt | Câu hỏi và phép kiểm | Đầu ra và điều kiện |
|---|---|---|
| 063 | Tách thiếu liên kết khỏi dấu hiệu bản HTML thiếu, đối chứng có ghép tầng theo kế hoạch dưới đây. | Độ phủ, mức chênh sau ghép, phần chưa xác định. |
| 064 | Kiểm toán 327 mẫu khó 051 thuộc 206 nhóm, ghép với phishing bắt đúng và trang hợp pháp cùng cấu trúc. So thiếu đích, form, thông tin thương hiệu và khoảng cách đến ngưỡng. | Bảng lỗi có đối chứng, không dùng chính nhóm lỗi để fit hoặc tự sửa nhãn. |
| 065 | Đo trùng HTML, văn bản chuẩn hóa và mẫu cấu trúc qua các nhóm, so kết quả theo hàng và theo cụm. | Báo giao cụm, thử tách lại trên train nếu cần. Không đồng nhất trùng giao diện với trùng nhãn. |
| 066 | Kiểm tra xuyên nguồn trên dữ liệu phát triển đủ quyền và tương thích. Tách B1 quốc tế, Việt Nam, B3 và tuyến kết hợp theo độ phủ, thời gian, giao miền và nội dung. | Ma trận nguồn × tuyến, số mẫu từng lớp, khoảng tin cậy theo nhóm. Ghi thiếu thay vì ghép nhãn giả hoặc tiêu hao nguồn dành cho 069. |
| 067 | Cân bằng ngôn ngữ và HTTPS × gốc/ngoài gốc trên learn. | So từng yếu tố, kết hợp và đối chứng ghép nhóm với 066. |
| 068 | Kiểm sự bất đồng thương hiệu giữa hostname và HTML. | Kiểm trùng feature sẵn có, ablation từng biến và bỏ qua thương hiệu chưa biết. Không dùng danh sách từ held. |
| 069 | Hard example mining bằng dự đoán ngoài nhóm trong learn. | Giới hạn trọng số, kiểm nhãn nhiễu, tách lỗi chung, không dùng lỗi held, calibration hay xác nhận làm đầu vào. |
| 070 | Đường học theo quy mô PhreshPhish. | Đo B1 và tác động lên W25/W50 khi giữ B3. Hoãn ghép theo độ tin cậy. |
| 071 | Đường học HTML cho B3, cố định B1 mở rộng 070. | Kiểm giao DOM, so B3 và hai tuyến ở ngưỡng khóa. Hoãn tối ưu, khóa pipeline trước xác nhận. |
| 072 | [Kiểm toán FN HTTPS](#sc-072) | Phân tích 5 seed ở W50 50.003. |
| 073 | Kiểm thông tin nội dung | Độ phủ, ablation và FPR theo nhóm. |
| 074 | Rà điều kiện chuyển phase | Đối chiếu 004 và phần còn thiếu. |
| Phase 6 | Kiểm T019 và xác nhận độc lập một lần khi đủ điều kiện Phase 6. | Báo G2 từng tuyến, B1 Việt Nam và quốc tế riêng, XAI, hiệu chuẩn, độ trễ, P1 và tái lập. Thiếu nguồn mới hai lớp, sạch giao và đủ snapshot thì để mở. Không dùng test thay thế. |

## Lượt 063 · Đăng ký trước khi chạy

1. Kaggle riêng tư, CPU offline, 3–12 phút, timeout 1.800 giây. Chỉ pilot train. Xác minh SHA, chữ ký 059, 10.787 hàng đủ HTML và 102 hàng B1 dự phòng. Phát lại gốc, số đếm riêng và phân khoảng + tỷ lệ tách thiếu 062 trên 5 seed × 5 fold tách nhóm, CatBoost 180 vòng, Platt trên cal. Giữ ngưỡng số 047 cho B1/W25/W50, B3 riêng 051. Không học quy tắc mới. So khớp 062, giữ validation, confirmation và test đóng.
2. Tách no_anchor, no_usable_target và usable theo 059. Báo theo nhãn, bốn nhóm URL, form nhạy cảm, script ngoài, chuyển hướng, độ đầy đủ DOM, lượng chữ, kích thước. Dấu hiệu cần kiểm tra là HTML <4096 byte, <20 thẻ, điểm đầy đủ <1 hoặc tỷ lệ chữ <1%. Lặp phân tích trên phần không vướng dấu hiệu. Không đủ log HTTP, DOM sau render hay snapshot đối chiếu để xác nhận lỗi tải. Script ngoài bằng 0 không loại trừ JavaScript.
3. So từng nhóm thiếu đích với có đích. Ghép tầng theo HTTPS × path gốc, khoảng byte (4096,16384,65536,262144), số thẻ (20,100,500), có form và tỷ lệ script ngoài dương. Chỉ giữ tầng có cả hai phía, trọng số bằng số hàng phía nhỏ hơn. Báo phần đối chiếu được và chênh tỷ lệ phishing. Theo từng nhãn so thay đổi quyết định W25 với gốc trên cùng tầng. Đo thêm khi mỗi nhóm website có tổng trọng số bằng nhau trong từng phía. Không coi các seed lặp là mẫu độc lập.
4. Đếm cứu/mất TP, sửa/thêm FP theo trạng thái và chất lượng, mức tập trung theo nhóm, kiểm độ nhạy khi chỉ giữ nhóm một hàng đủ HTML. Chênh lệch sau ghép chỉ là liên hệ trong vùng có đối chứng. Báo mẫu số nhỏ hoặc không có đối chứng. Không thay baseline, không xét G2.

## Lượt 064 · Đăng ký trước khi chạy

1. Kaggle CPU offline riêng tư, dự kiến 3–12 phút, timeout 1.800 giây. Phát lại 063, kiểm SHA và thứ tự DOM 059, 25 fold tách nhóm, giữ learn, cal, tune, held riêng. W25 chính, W50 phụ, số đếm và cặp phân khoảng tách thiếu đối chứng. Chỉ phân tích dự đoán held. Khớp 523, 483, 526, 499, 496 lỗi chung từng seed rồi lấy giao đúng 327 hàng đủ HTML thuộc 206 nhóm, cả B1 và B3 riêng bỏ sót 5/5. Phân biệt lỗi riêng với lỗi ghép.
2. Đối chứng dương là phishing cả hai bắt đúng 5/5, đối chứng âm là tất cả hàng hợp pháp đủ HTML. Loại nhóm có ca lỗi khỏi hai đối chứng. Ghép ba phía theo HTTPS × path gốc, khoảng byte và số thẻ 063. Giữ tầng có cả ba phía, báo độ phủ. Chuẩn hóa theo cơ cấu hàng lỗi, lặp với mỗi nhóm mỗi phía có khối lượng một. Không ghép theo biến cần giải thích. Không suy rộng ra hàng thiếu đối chứng.
3. Báo số hàng và nhóm theo bốn nhóm URL, trạng thái liên kết, chất lượng 063, chuyển hướng meta và JS, form nhạy cảm, action khác miền, xung đột thương hiệu, từ khóa URL và mức khẩn cấp. Đếm giao các tín hiệu. Không có cờ chỉ nói về độ phủ bộ đo hiện tại. Kiểm số phát hiện lại bởi W25 và W50, ở ≥1, ≥3 và 5 seed, độ tập trung nhóm.
4. Đo khoảng cách điểm đã hiệu chuẩn đến ngưỡng đúng seed và fold. Sát nếu cách ≤0,05 ít nhất một lần, xa nếu cả hai cách >0,05 mọi lần. Lưu chênh SVM, ExtraTrees và đóng góp SHAP B3 ngoài fold theo khối và cột, kiểm tổng bằng raw margin. So với hai nhóm ghép. Ghi rõ thiên lệch do chọn theo đầu ra. Không tune hoặc suy hiệu năng từ nhóm 327. Chuyển kiểm giao cụm HTML sang 065, không xét G2.

## Điều chỉnh 065 theo [bằng chứng 064](../../../../reports/kaggle-064.md)

Lượt 065 giữ kiểm toán trùng HTML và giao diện. Ghép lại ba phía chỉ trên URL không query, so với phép ghép 064. Kiểm độ phủ, số hàng bị loại, chênh lệch SHAP từng khối và cờ khẩn cấp khi mỗi cụm có trọng số bằng nhau. Tách ảnh hưởng của mười nhóm lớn nhất (103/327 hàng). Không dùng chính 327 hàng để chọn ngưỡng hoặc fit. Cần dấu vân tay nội dung từ nguồn train đã xác minh, không coi trùng 62 cột là trùng HTML.

## Lượt 065 · Đăng ký trước khi chạy

1. Dùng sáu shard train đã xác minh tại 059, chỉ trích các hàng pilot train, kiểm SHA, URL, nội dung, chữ ký và thứ tự. Cục bộ tạo mã cụm không nhãn, không xuất nội dung, miền, URL hay hash từng trang. Kaggle CPU riêng tư offline, dự kiến 4–15 phút, timeout 1.800 giây. 102 hàng thiếu HTML chỉ dùng B1 dự phòng. Phát lại 25 fold và ba cấu hình 064, 180 vòng CatBoost, Platt riêng.
2. So hash HTML nguyên văn, văn bản chuẩn hóa của pipeline (văn bản ngắn dùng hash HTML), cấu trúc DOM theo thứ tự thẻ và quan hệ cha con, bỏ chữ và thuộc tính. Báo riêng cây dưới 20 thẻ, không gộp các cây nhỏ theo cấu trúc trong phân tích chính. Đếm hàng trùng trong 327, trùng với toàn train và xuyên nhóm, giao learn–held qua 25 fold, nhãn khác nhau. Không coi cùng cấu trúc là cùng thương hiệu hoặc cùng nhãn.
3. Tái hiện 327 hàng / 206 nhóm, 22 tầng của 064. Lặp ghép ba phía chỉ với URL không query, giữ cùng thước đo theo hàng và cân bằng theo nhóm, văn bản và khung DOM. Loại mười nhóm lỗi lớn nhất (hòa theo mã nhóm tăng dần), báo số hàng còn lại. Đối chiếu biên SVM, ExtraTrees, SHAP các khối, query_length và cờ khẩn cấp. Đánh giá độ phủ, chỉ so chênh theo cùng vùng có đối chứng. Không sửa URL hay quy hiệu ứng nhân quả cho query.
4. Nếu có giao khung DOM ≥20 thẻ giữa các nhóm, nối bắc cầu với nhóm gốc trên train, phát lại bản gốc trên 5 seed × 5 fold với nhóm mới. Kiểm không giao, ghi hash và so Recall/FPR W25, W50, B1, B3 và số mẫu lỗi cũ còn bỏ sót. Giữ giá trị ngưỡng theo seed/fold 047 và B3 riêng 051 để kiểm độ nhạy. Các ngưỡng cũ không độc lập với cách chia mới, phép so đổi cả thành phần fold. Không dùng làm nghiệm thu hay tối ưu.
5. Ghi bằng chứng tổng hợp, giới hạn, điều kiện 066 và hai nhật ký. Không xuất model hoặc mã cụm vào Git.

## Điều chỉnh 066 theo [bằng chứng 065](../../../../reports/kaggle-065.md)

Lượt 066 theo lộ trình, kiểm khả năng chuyển nguồn trên dữ liệu phát triển đủ quyền. Báo B1 quốc tế, Việt Nam, B3 và tuyến kết hợp riêng. Kiểm URL gốc, query, miền, thời gian, nội dung và khung DOM giao nhau nếu có HTML. Ưu tiên đối chứng URL không query và kiểm độ ổn định của tỷ lệ liên kết ngoài, đuôi miền và subdomain. Không coi thiếu query do schema là bằng chứng URL thực sự không có query. Giữ riêng nguồn dự phòng cho 069. Không mở test hay confirmation, không suy FPR từ nguồn chỉ có phishing.

## Lượt 066 · Đăng ký trước khi chạy

1. Hai job Kaggle riêng tư CPU offline, mỗi job dự kiến 2–12 phút, timeout 1.800 giây. Kiểm SHA, nhóm, schema, số đếm, quyền và giới hạn theo 017, 038–040, 065. Không quét nhãn test. Không fit ngưỡng mới.
2. B1 đầy đủ dùng đúng artifact và ngưỡng 022 trên hai gói ngoài đã loại miền giao 017. PhiUSIIL đủ hai lớp, RMIT Việt Nam chỉ có dương. Kiểm lại Recall, FPR có mẫu số, phần không query, TLD rủi ro, subdomain, HTTPS và path. Không gộp RMIT với âm khác. Không áp ngưỡng 047 của bản fit pilot cho artifact 022.
3. PhishVN v4 thiếu giao thức và path. Đóng băng ngưỡng theo fold 040 và replay đối chứng chín biến hostname + n-gram giữa PhreshPhish và PhishVN theo cả hai chiều. Kiểm nhóm liên thông, báo riêng hàng đủ điều kiện 039, so khớp toàn tập với 040. Không gọi đây là B1 022 hay nghiệm thu phishing Việt Nam. Báo khoảng 95% theo nhóm bằng bootstrap 1.000 lần cho kết quả chính của hai phép đo URL.
4. Không có nguồn ngoài được duyệt với HTML cùng snapshot và đủ schema 62 cột. Ghi thiếu cho B3 và W25/W50 xuyên nguồn. Đo bổ sung trong PhreshPhish train bằng hai thử nghiệm riêng. Dùng cùng fold nhóm DOM 065, đối chứng gốc và loại khỏi learn, cal mọi nhóm có thời điểm từ 01/06/2025 trong phép thử thời gian, hoặc có ngôn ngữ khác en trong phép thử ngôn ngữ. Chỉ chấm hàng ở phía đích trên held tương ứng. Mốc tháng 6 là lúc cả hai lớp xuất hiện lại sau giai đoạn thiếu âm theo kiểm kê train. Không coi khác ngôn ngữ là Việt Nam hay khác nguồn. Không dùng thời gian và ngôn ngữ làm feature.
5. Năm seed × năm fold. Giữ ngưỡng 047 đúng seed/fold cho B1 pilot, W25 và W50, ngưỡng 051 cho B3 riêng. Dùng B1 dự phòng nếu thiếu HTML. Đối chiếu trên cùng hàng, báo độ phủ, chênh Recall và FPR qua seed, nhóm không query, tỷ lệ link ngoài, subdomain và TLD. Kiểm không giao nhóm gốc, văn bản và khung DOM ≥20 thẻ. Đã dùng pilot khi chọn ngưỡng cũ nên chỉ diễn giải độ nhạy, kể cả tác động giảm quy mô học. Chưa xét G2.
6. Trước job HTML, phát hiện 228 hàng thiếu ngôn ngữ. Loại cả nhóm chứa hàng thiếu khỏi learn và cal của phép thử ngôn ngữ. Chỉ chấm 2.662 hàng có mã khác en, không rỗng. Phép thử thời gian độc lập với cờ ngôn ngữ.

### Điều chỉnh 067 sau 066

Trước quyết định khóa pipeline, đối chiếu trên cùng đích và nhóm DOM 065. So học đa ngôn ngữ với chỉ tiếng Anh khi ghép quy mô học, calibration và tỷ lệ lớp theo nhóm, báo phần không ghép được. So tiếp với toàn bộ dữ liệu học. Kiểm riêng biến động thời gian, link ngoài bằng 0 và đích thiếu query. Không dùng nhãn held để ghép, đổi ngưỡng hoặc chọn feature. Giữ mục tiêu đo chi phí, độ trễ, đồng nhất inference và phương án dự phòng. F6603 chỉ đóng khi có nguồn ngoài đủ quyền, cùng snapshot URL và HTML, đúng schema và sạch giao nhóm. Không lấy nguồn 069 bù vào.

## SC-067 · Đăng ký trước khi fit

1. Lộ trình mới thay phần 067–070 cũ. Mọi tham chiếu lịch sử tới nguồn dự phòng 069 nay là nguồn cách ly cho Phase 6. Kaggle riêng tư CPU offline, timeout 1.800 giây. Dùng duy nhất pilot train, chữ ký 066 và nhóm DOM 065. Năm seed × năm fold, giữ learn, cal, tune và held như 066. Không chọn lại ngưỡng. Kiểm khớp đối chứng 066.
2. Bốn nhánh đủ dữ liệu cùng hàng và calibration tự nhiên. Gốc, ngôn ngữ (en / ngoài en có mã), URL (HTTP/HTTPS × root/path) và giao hai chiều. Chỉ learn, trong mỗi lớp nhân trọng số theo căn bậc hai tỷ lệ số hàng trung bình mỗi ô có mặt trên số hàng ô đó, giới hạn hệ số thô 0,5–2, chuẩn hóa giữ tổng trọng số từng lớp. Bảo toàn nền x3 của B1, B3 tính riêng trên hàng đủ HTML. Mã thiếu trung tính trên trục ngôn ngữ, báo riêng. Không thêm feature ngôn ngữ. Không suy ra từng tiếng hoặc Việt Nam.
3. Đối chứng phụ chỉ tiếng Anh 066 và đa ngôn ngữ ghép ngẫu nhiên trong từng vai trò learn và cal theo nhóm DOM nguyên vẹn có cùng số âm/dương × có/thiếu HTML. Báo số nhóm thay được và số còn lại, giữ đúng số hàng và nhãn, không lấy nhãn held để ghép. Đánh giá cùng đích ngoài en. Không tách được ảnh hưởng của từng ngôn ngữ.
4. W25 kết hợp hai trục là phép so chính với W25 gốc. Báo B1 pilot, B3, W25, W50, Recall, FPR, TP, FP, FN, thay đổi từng seed, fold vượt trần và lát thời gian, ngôn ngữ, cấu trúc URL, link ngoài, query. Thời gian là lát held, không phải forward split. Mục tiêu phát triển Recall ≥90%, FPR <2%. Chỉ cân nhắc nếu tăng Recall, FPR gộp <2% và số fold ≥2% không tăng. Giữ baseline, chưa xét G2.

### Sau 067

068 giữ đối chứng W25 gốc và tách riêng phép ghép B1 pilot gốc với B3 cân bằng URL ở ngưỡng 047. Đo tác động từng feature thương hiệu so với gốc không cân bằng, tránh thay hai yếu tố cùng lúc. Báo riêng HTTPS gốc và ngoài gốc.

## SC-068 · Đăng ký trước khi train

1. Kiểm SHA sáu shard train 059, URL và HTML theo chỉ mục pilot train. Trích hai cờ không nhãn, xóa bản tạm và chỉ chuyển mảng cờ lên Kaggle riêng tư. Dùng BRANDS cố định của extractor. So token nguyên sau chuẩn hóa Unicode và chữ thường với nhãn chính của eTLD+1. Không xem thương hiệu chưa biết là bất đồng. Không suy ra quan hệ sở hữu từ tên.
2. Cờ heading khi title hoặc h1 nêu thương hiệu khác nhãn chính. Cờ repeated khi cùng thương hiệu khác xuất hiện ở ít nhất hai vùng trong title, h1, logo alt/title và footer. Đếm vùng, không đếm số lần lặp trong một vùng. Kiểm độ phủ, giao với brand_claim_conflict_score, cờ khớp và trùng cột. Loại cột hằng hoặc trùng theo learn trước fit. Báo nhóm bị tác động, không coi nhắc tên là giả mạo.
3. Kaggle CPU offline 1.800 giây. Năm seed × năm fold theo 067, gộp nhóm DOM 065. Dùng lại điểm B1 gốc mỗi fold, B3 gốc, B3 cân bằng URL riêng theo 067, B3 gốc thêm riêng từng cờ và cả hai. Không ghép cân bằng với feature mới. Platt trên cal, giữ ngưỡng 047 và B3 riêng 051, thiếu HTML dùng B1. Đối chiếu B1, B3, W25, W50 gốc và B3 cân bằng URL với 067.
4. Hai phép so chính W25 ghép B3 cân bằng URL và W25 thêm cả hai cờ so với W25 gốc. Báo riêng B3, W50, HTTPS gốc/ngoài gốc, TP/FN/FP thay đổi, Recall, FPR và fold ≥2%. Ưu tiên Recall ≥90% và FPR <2%. Chỉ cân nhắc tiếp khi Recall tăng, FPR gộp dưới 2%, số fold vượt/chạm trần không tăng. Kiểm lợi ích trên hàng có cờ và rủi ro trên hàng không có cờ. Không chọn ngưỡng hay xét G2.

## SC-069 · Đăng ký trước khi chạy

1. Kaggle riêng tư, CPU offline, timeout 1.800 giây. Pilot train và 8.590 nhóm DOM của 065–068. Năm seed × năm fold. Giữ nguyên learn, cal, tune, held ngoài và kiểm SHA với 068. Chỉ dùng ngưỡng số 047 và B3 riêng 051 khi chấm ngoài. Không đưa ngưỡng từng chọn trên pilot vào mining.
2. Trong mỗi learn, chia GroupKFold ba phần theo nhóm DOM. Mỗi lượt lấy một phần để chấm, tách một phần năm nhóm còn lại làm cal nội bộ. Fit lại tiền xử lý, B1 và B3 gốc trên phần học nội bộ. Cal nội bộ không dùng hàng chấm. Kiểm phân hoạch, xuất SHA, mỗi hàng learn nhận đúng một điểm ngoài nhóm. Không đọc nhãn cal ngoài, tune hay held để chọn hoặc tăng trọng số.
3. Trên hàng đủ HTML, lấy p = 0,25 B1 + 0,75 B3 sau hiệu chuẩn nội bộ. Dùng xác suất gán cho nhãn đúng q = p nếu dương, 1−p nếu âm. Khó khi 0,05 ≤ q < 0,50. Đây là quy tắc chọn mẫu học, không phải ngưỡng vận hành. Đếm riêng lỗi cả hai thành phần và bất đồng. Không tăng trọng số q < 0,05 hoặc nhóm có cả hai nhãn trong learn, không sửa nhãn. Đây chỉ là bộ lọc thận trọng, không xác định chắc chắn nhiễu nhãn.
4. Chỉ thay trọng số CatBoost trong learn đủ HTML. Mỗi nhóm được cộng tổng cộng tối đa 1, chia đều cho các hàng khó được chọn, chuẩn hóa giữ tổng trọng số từng lớp. So gốc, cờ tiêu đề 068 riêng, chỉ dương khó, chỉ âm khó, cả hai lớp và đối chứng hoán vị trọng số của cả hai trong từng lớp trên hàng đủ điều kiện. Giữ phân bố trọng số cho đối chứng hoán vị, không áp lại trần nhóm sau hoán vị. Cùng B1, cùng cal ngoài tự nhiên, B1 dự phòng khi thiếu HTML. Không trộn thêm cờ tiêu đề vào mining.
5. Chính là W25 cả hai lớp so với gốc và hoán vị. Báo B1 pilot, B3, W25, W50, tỷ lệ mẫu khó, số TP cứu/mất và FP sửa/thêm, HTTPS gốc/ngoài gốc, ngoài tiếng Anh và fold FPR ≥2%. Mục tiêu Recall ≥90%, FPR <2%. Chỉ cân nhắc nếu tăng Recall so với cả hai đối chứng, FPR gộp <2% và số fold chạm/vượt trần không tăng so với gốc. Không xét G2 hoặc tự điều chỉnh từ kết quả held.

## SC-070 · Đăng ký trước khi train

1. Kiểm kê 56 shard train bằng metadata và khóa định danh, đối chiếu manifest 011. Không tái tạo split bằng test. Kaggle riêng tư offline CPU tối đa 1.800 giây. Dùng nhóm nguyên vẹn theo thứ tự 011 seed 42, lấy đến khi đủ 10k, 30k, 50k, 100k và toàn bộ. Mốc vượt trần ghi thiếu. Không nhân bản mẫu. Báo thay đổi tỷ lệ lớp, số nhóm, SHA và thời gian.
2. Đường A dùng B1 022 (x3 phishing ngoài gốc, LinearSVC C4, ExtraTrees 400, interaction). Fit lại tiền xử lý từng mốc. Cùng calibration 011 3.000 hàng và validation phát triển 011 4.000 hàng đã dùng ở 022. Áp ngưỡng 022, kiểm mốc cuối 802 TP, 60 FP. Không dùng ngưỡng mới.
3. Đường B loại khỏi train 011 toàn bộ thành phần liên thông chạm pilot train qua miền, URL, nội dung, cụm và snapshot. Chỉ B1 tăng quy mô. Gộp thêm liên kết qua 56 shard vào nhóm DOM 065 trong pilot. Giữ B3 theo fold và điểm B1 dự phòng theo từng mốc. Năm seed × năm fold, hiệu chuẩn B1 trên cal pilot cùng fold, chấm cùng held pilot train bằng ngưỡng 047 theo seed/fold và B3 riêng 051. So W25, W50, B1 và B3 với đối chứng học từ pilot cùng nhóm. Không coi chuyển từ pilot sang nguồn học 011 là chỉ đổi số lượng. Không suy hiệu quả mở rộng B3 từ gói chỉ có URL.
4. So mốc nhỏ, lớn và mức tăng cuối bằng Recall, FPR, TP/FP, FN, AP, fold vượt trần và biểu đồ. Mục tiêu 90% / dưới 2%. Một thứ tự lấy nhóm và ngưỡng khóa cũ không đủ chứng minh bão hòa hoặc giới hạn bản chất. Không tối ưu trên tập chấm.

Sau job chính, kiểm riêng sai lệch 801 TP so 802 TP. Nạp artifact 022 đúng SHA, so với fit lại calibration, cây 400 một lần và 64/200/400 theo 021. Chỉ đo sai lệch, không thay đường học hay ngưỡng.

## SC-071 · Đăng ký trước khi fit

1. Chỉ lấy nhóm train 011 thuộc 77.243 hàng không giao pilot ở 070. Kiểm SHA các shard train theo revision đã duyệt, khóa miền, URL, HTML, cụm và snapshot. Không dùng nhãn khác ngoài train. Tái tạo thứ tự trong nhóm bằng thứ tự shard và hàng, loại nhóm không khớp số lượng an toàn. Kiểm nhãn khớp train 011 trước fit. Chỉ giữ hàng có đủ 62 biến gốc và HTML trong giới hạn 2 MiB. Đánh dấu khung DOM theo 065 từ 20 thẻ. Loại cả nhóm giao khung pilot và gộp nhóm ngoài nếu chung khung. Không thêm hash, ngôn ngữ hay ngày làm feature. Xóa tệp thô tạm. Chỉ chuyển gói số riêng tư. Job thăm dò Internet Kaggle không truy cập được nguồn nên đóng gói cục bộ, fit trên Kaggle CPU offline.
2. Tách phép đo số lượng khỏi thay đổi phân bố. Học B3 chỉ trên nhóm mở rộng theo thứ tự nhóm 011, lồng nhau đến 10k, 30k, 50k và tối đa, mốc thiếu ghi rõ. Không cắt nhóm. Fit một CatBoost mỗi mốc, Platt riêng trên cal pilot từng fold, held và 8.321 nhóm cùng 070. So thêm đối chứng B3 học từ pilot trong fold đúng lượt 070. Không diễn giải chuyển từ đối chứng sang nguồn học khác là chỉ tăng số hàng.
3. Cùng B1 mốc 77.243, năm seed × năm fold. Kiểm SHA split và tái lập số đếm 070. Giữ ngưỡng số 047 đúng seed/fold và B3 riêng 051. Báo B3, W25, W50, B1 dự phòng cho 102 hàng, TP/FN/FP thay đổi, HTTPS gốc/ngoài gốc, FPR từng fold. Không chọn lại ngưỡng. Giới hạn 1.800 giây cho job huấn luyện. Mục tiêu Recall ≥90%, FPR <2%. Không suy kết quả độc lập hoặc nghiệm thu G2 từ pilot.

4. Trước job mở rộng, kiểm tra trên Kaggle bằng 25%, 50% và 100% số nhóm learn pilot lồng nhau, hoán vị theo seed × 100 + fold. Giữ nguyên cal và held. Kiểm 100% khớp 070 với B1 77.243. Không tính đây là mở rộng ngoài pilot, không thay thiết kế theo kết quả.

## SC-072

1. Đóng băng script 071 bằng SHA. Kaggle CPU riêng tư offline. Giữ bốn mốc replay để kiểm toàn bộ split, ngưỡng, TP/FP/TN/FN và cấu hình. B1 022 học 77.243 hàng theo 070, CatBoost 180 vòng 62 biến, Platt cùng fold. W50 tại 50.003, ngưỡng 047, B3 riêng 051. Không dùng 059/068 để fit. Chỉ phân tích phần held của pilot train, 5 seed × 5 fold, 8.321 nhóm.
2. HTTPS và path_length > 1 theo 071. Kiểm 1.585 phishing, 2.192 lần FN W50. Báo phân bố số lần bỏ sót 0–5, số trang và nhóm phân biệt, lỗi chung B1/B3, bất đồng, dự phòng thiếu HTML và khoảng cách ngưỡng W50 ≤ 0,05. So cùng mẫu với 70.831. Không coi 5 lần chấm là độc lập.
3. So FN 5/5 có HTML với TP 5/5 và trang hợp lệ HTTPS ngoài gốc, loại nhóm chạm FN khỏi hai đối chứng. Ghép theo path_length (16/48), path_depth (2), có query, kích thước HTML (4/64 KiB). Báo phần có hỗ trợ chung, tỷ lệ thô, chuẩn hóa theo tầng và trọng số đều theo nhóm. Xem cả 62 biến, cờ HTML thiếu, biểu mẫu, liên kết 059, thương hiệu 068 và khả năng kết hợp. So thêm FN 5/5 cả hai mô hình nếu đủ hỗ trợ.
4. Báo tín hiệu có thể phân biệt FN với trang hợp lệ, nguy cơ nhầm, phần chưa quan sát được. Không suy diễn nhân quả, lợi ích tăng thêm hoặc nội dung văn bản từ biến đại diện. Chỉ xuất tổng hợp. Không tối ưu hay thay baseline. Đăng ký chi tiết 073 và 074 theo nhật ký mới trước khi chạy.

## SC-073

1. Replay 072 theo SHA trên Kaggle CPU riêng tư offline, đối chiếu splits, ngưỡng và số đếm, kiểm lại 343 FN W50 liên tục, 209 lỗi chung, 99 trang ít dấu hiệu và 102 hàng dự phòng. Mốc 50.003 chỉ dùng xác định nhóm phân tích vì gói ngoài pilot không có văn bản.
2. Xác minh SHA sáu shard PhreshPhish pilot, URL và nội dung theo từng hàng train. Không tương tác website. Chỉ đưa ma trận số không nhãn lên Kaggle riêng tư, không giữ văn bản, URL hay giá trị người dùng. Xóa tệp tải tạm. Đo phủ theo ngôn ngữ 066, query, URL, nhóm lỗi và đăng nhập hợp lệ theo dấu hiệu. Không dùng ngôn ngữ làm biến học.
3. Đóng băng từ điển Anh/Việt và quy tắc trước fit. Tách bốn khối. Text đo từ ngữ thúc giục, xác nhận, cảnh báo và phần chữ. Purpose đo dấu hiệu đăng nhập, thanh toán, khôi phục và mục đích thông tin ở title, h1 và nút. Context đo nhãn trường, lời nhắc và nút gần trường mật khẩu, OTP hoặc thẻ trong form hoặc vùng lân cận. Navigation dùng liên kết hợp lệ, nội bộ, hỗ trợ và tương tác với yêu cầu nhạy cảm. Thử từng khối và cả bốn cùng nhau so với 62 biến gốc trên pilot.
4. Cố định B1 77.243, nhóm 071, 5 seed × 5 fold, 180 vòng CatBoost, chỉ fit trên learn pilot đủ HTML, hiệu chuẩn Platt cùng cal. Đo B3, W25 và W50 với dự phòng B1. Chính là W50 so pilot cùng hàng. Báo TP/FP thay đổi, Recall HTTPS ngoài gốc, FPR HTTPS gốc, fold ≥2%, độ nhạy theo nhóm, ngôn ngữ và query. Phân tích 343/209/99 sau khi fit chỉ mang tính mô tả. Không chọn ngưỡng. Mục tiêu 90% và FPR <2%, không nghiệm thu trên pilot.

## SC-074

1. Chỉ đọc báo cáo phát triển và CSV tổng hợp. Kiểm SHA, đối chiếu split và số đếm 071–073. Tách so quy mô, lỗi lặp và ablation cùng pilot. Đo mức thay đổi theo seed, FPR theo nhóm, độ phủ từ khóa. Phân biệt dấu hiệu bão hòa cục bộ với giới hạn của cả họ mô hình.
2. Rà B1 quốc tế, B1 Việt Nam, B3 và toàn tuyến riêng. Đối chiếu T019, L07e, V05, F6603, F7104, L08, P05.6, Phase 6. Ghi loại dữ liệu, giới hạn độc lập, điều kiện chưa có bằng chứng, gồm P1, XAI, độ trễ, hiệu chuẩn và tái lập. Tách mục tiêu 90%, điều kiện 80% / dưới 2% và các chỉ tiêu v4.1.
3. Kiểm từng mục N01–N06 của 004. Ghi điều kiện mở nghiên cứu và điều kiện đề xuất B4 riêng. Đề xuất phép thử tiếp theo dựa trên khoảng trống có thể đo. Không mở xác nhận hoặc test, không dùng số liệu pilot để duyệt tích hợp.

## Lộ trình 075–077

### SC-075

1. Chỉ dùng hồ sơ nguồn, tài liệu tác giả, metadata công khai và báo cáo có sẵn. Không tải mẫu, duyệt URL trong corpus, gắn nguồn dự phòng, xem nhãn từng hàng hay chấm mô hình. Tìm cả nguồn mới và phiên bản mới, ưu tiên công bố gốc. Không gửi liên hệ ra ngoài.
2. Lập bảng nguồn và phiên bản, phạm vi Việt Nam, định nghĩa nhãn và hai lớp, giao thức HTTP(S) gốc, quyền truy cập và xử lý, thời gian, khả năng nhóm và trùng với dữ liệu phát triển. Với B3 cần snapshot đủ 62 biến cùng thời điểm. Phân biệt phishing với scam, Việt Nam với ngoài tiếng Anh và miền phổ biến với âm đã xác minh.
3. Rà riêng B1 Việt Nam, quốc tế, B3 và tuyến có dự phòng. Chỉ công nhận nguồn khi đủ bằng chứng về quyền, tính mới, đầu vào và độc lập. Thiếu bằng chứng thì giữ mở T019, V05 và F6603. Ghi cách kiểm tiếp trước khi mở xác nhận, gồm manifest, loại giao xuyên nguồn và khóa quyết định.

### SC-076B

Dùng fixture phát triển đủ TP, FP, TN, FN, trang hợp lệ yêu cầu OTP, thiếu HTML và lỗi đầu vào. Kiểm train/inference, P1 lưu một lần, replay qua lịch sử khác nhau, dấu và vị trí E-ID trên URL hoặc DOM, che dữ liệu nhạy cảm. Đăng ký phần cứng, batch, warm-up, số lần đo và ngân sách trước đo p95 toàn dịch vụ. Tách phần chưa triển khai khỏi phần đo được.

### SC-077B

Đối chiếu 075–077 với L07e, L08, P05.6 và N01. Rà ECE, Brier, Macro-F1, ROC-AUC, độ phủ, ngưỡng, SHA và khả năng replay. Nếu cần hiệu chuẩn lại, đăng ký trên phần phát triển trước, giữ nguyên đối chứng. Tách mục tiêu 90%, điều kiện Recall ≥80% và FPR <2%, chỉ tiêu v4.1. Chỉ đề xuất xác nhận một lần khi đủ điều kiện, không mở test.

## SC-075B

1. Kiểm DOI 10.17632/fmbs4kp9wz.5, manifest v5 và SHA từng tệp. Đối chiếu mã số, nhãn 1 phishing, 0 hợp lệ, thời gian và giao thức gốc. Xử lý ngoại tuyến, không chạy mã tác giả hay truy cập URL mẫu. Chỉ chuyển đặc trưng số lên Kaggle riêng tư. Ghi số bị loại và giới hạn quyền.
2. Loại URL thiếu giao thức hoặc sai, nhóm giao dữ liệu dự án bằng miền đăng ký, URL chuẩn kể cả root 020, hash HTML, cụm ẩn văn bản theo extractor và khung DOM 065 khi đủ cơ sở. Gộp liên thông, loại bản lặp và nhãn xung đột. Báo phạm vi chưa xác minh. Không đọc test. Khóa manifest trước chấm.
3. So cặp trên cùng tập đủ HTML, báo thêm B1 và B3 dự phòng B1 trên toàn bộ hàng đủ URL. W50 pilot 62 biến và 073 combined 83 biến dùng đúng từng model, calibrator và ngưỡng của 25 fold. Nếu phải dựng lại, kiểm số đếm held khớp 073. Trung bình 25 phép đo ngoài nguồn, không cộng thành 25 tập. Báo TP/FP/TN/FN, Recall, FPR, Precision, F1 lớp dương, Macro-F1, ROC-AUC. Lưu nguồn, cấu hình và số đo. Không dùng kết quả để điều chỉnh trong lượt. Nếu dùng cho phát triển sau này thì không tái dùng làm xác nhận.

### SC-076

1. Khóa đầu vào bằng SHA. Chạy Kaggle CPU ngoại tuyến. So B1 022 validation PhreshPhish với UCI 017 đã dùng ở 066. Kiểm lại TP/FP 022 và 066, chuẩn hóa 020. Đảo duy nhất cờ số HTTPS, giữ nguyên đặc trưng khác, đo thay đổi FP và TP trên cùng trang. Chỉ là phép thử độ nhạy.
2. Trên pilot train 073, dùng trọng số của job tái tạo train cũ. Xác minh 25 tập held theo SHA và số đếm 073. Mỗi seed chấm một lần mỗi hàng ngoài fold. Tách B1 fold, B3 pilot, W50 và W50 + 073 trên cùng hàng đủ HTML. So trước/sau 01/06/2025 và tiếng Anh/khác đã biết theo 066. Đây là lát cắt trong nguồn, chưa có nguồn HTML thứ hai đủ điều kiện. Đếm báo nhầm chung và riêng, chuyển sai/đúng của 073, độ lặp qua seed, độ vượt ngưỡng đến 0,10 và xa hơn. Không thử ngưỡng thay thế.
3. Chia theo HTTPS × ngoài gốc, bổ sung query × miền con khi đủ mẫu. Tách chênh lệch FPR do tỷ trọng nhóm và do tỷ lệ lỗi trong nhóm bằng công thức đối xứng trên phần giao có ít nhất 20 âm mỗi bên mỗi ô. Báo độ phủ và bỏ kết luận toàn tập nếu dưới 80% ở một bên. Báo FPR theo hàng và trung bình đều theo nhóm, Recall, số đếm và giới hạn. Chọn hướng kiểm chứng tiếp theo từ phát triển, không thay mô hình.

### SC-077

1. Kaggle CPU ngoại tuyến. Dùng đúng 77.243 hàng học B1 tách nhóm khỏi pilot theo 070–073. Kiểm SHA pool, trọng số B3 pilot của replay train cũ, bốn phần chia của 25 fold và số đếm đối chứng. Giữ chuẩn hóa 020, LinearSVC, ExtraTrees, interaction logistic chỉ fit trên cal, không dùng tune/held để điều chỉnh. Chỉ đọc đầu vào phát triển.
2. Đối chứng 2 × 2. BASE giữ x3 cho phishing ngoài gốc theo 032. ROOT thêm x2 cho hợp lệ path / kể cả có query, chuẩn hóa trọng số trung bình 1. MASK đặt cờ số HTTPS cột 21 về 0 cho cả hai bộ học B1 và lúc dự đoán, khác 034 chỉ ẩn ở SVM. BOTH kết hợp hai thay đổi. Không đổi n-gram, HTML, ngưỡng hoặc trọng số phối hợp. Thử độ nhạy khi đảo riêng cờ B1 trước bước mask. Không suy ra loại bỏ hoàn toàn tín hiệu giao thức.
3. Báo theo seed và fold, ghép ngoài fold trên 10.787 trang đủ HTML, bổ sung toàn pilot với fallback B1. Chia bốn kiểu URL, ngôn ngữ và mốc 01/06/2025. Đếm FP sửa được và phát sinh, TP mất và tăng, tỷ lệ đổi quyết định khi đảo cờ. So W50 với BASE theo trung bình 5 seed. Chỉ coi là tiến bộ nếu giảm FPR gốc, không giảm Recall chung và HTTPS ngoài gốc, FPR chung dưới 2% và không tăng, Recall ít nhất 80%. Mục tiêu 90%. Không dùng pilot để nghiệm thu. Lưu SHA, model, calibrator, siêu tham số và số vòng thực tế.

## Lộ trình 078–081

### SC-078

1. Kaggle CPU riêng tư tắt mạng. Dựng lại ROOT 077 trên pool B1 77.243 mẫu tách nhóm khỏi pilot. Giữ x2 hợp lệ gốc và x3 phishing ngoài gốc, chuẩn hóa trung bình 1. Kiểm SHA pool, bốn phần chia của 25 fold, trọng số B3 pilot từ replay train cũ, số đếm và ngưỡng đối chứng 077. Không gắn CompPhish hay notebook chấm độc lập.
2. ROOT, P05 và P15 cùng LinearSVC và ExtraTrees, seed mô hình 42. Dùng một hoán vị NumPy default_rng(78) độc lập nhãn, lấy lần lượt 0%, 5%, 15% đầu làm tròn gần nhất. Chỉ đảo cột 21 trong bản sao ma trận học B1 trước chuẩn hóa. Hai tập nhiễu lồng nhau. Giữ nguyên URL 020, n-gram, nhãn và trọng số. Dùng cờ thật ở cal và held, interaction logistic chỉ học trên cal. Không chỉnh ngưỡng 047. Đảo riêng cờ B1 lúc đo độ nhạy trên held, không dùng điểm đảo cho dự đoán chính.
3. Báo theo 5 seed × 5 fold, ghép held từng seed. So W50 trên 10.787 trang đủ HTML với ROOT, báo B1 riêng và dự phòng toàn pilot. Ghi Recall, FPR, tỷ lệ đổi quyết định khi đảo cờ, thay đổi xác suất tuyệt đối trung bình, TP/FP thêm và mất, bốn kiểu URL, thời gian và ngôn ngữ. Lưu số vòng, hash, calibrator và mô hình. Chỉ coi là tiến bộ nếu cả hai chỉ số nhạy giảm, Recall chung và HTTPS ngoài gốc không giảm, FPR chung và HTTPS gốc không tăng, Recall ≥80% và FPR <2%. Mục tiêu 90%. Không nghiệm thu từ pilot.

### SC-079

Khóa đối chứng theo hồ sơ phát triển 078 trước khi chạy. Tách nhóm tín hiệu giao thức, hình dạng URL, n-gram hostname/path, cấu trúc HTML và điều hướng. Bỏ từng nhóm khi học và suy luận, giữ các nhóm khác và ngưỡng cố định. Báo lỗi chuyển giữa HTTP và HTTPS, trang gốc và ngoài gốc, độ phủ và độ ổn định theo seed. Không kết luận nhân quả từ tương quan.

### SC-080

Khóa cấu hình trước đối chiếu. Rà giao nhóm và schema từng nguồn phát triển, phân tầng kiểu URL, thời gian và ngôn ngữ. Tách B1 URL đầy đủ, đối chứng hostname, B1 Việt Nam và W50 đủ HTML. Chỉ so FPR khi có âm thật, ghi mẫu số và khoảng tin cậy theo nhóm. Nếu thiếu nguồn HTML thứ hai, ghi thiếu bằng chứng chuyển nguồn.

### SC-081B

Rà quyền, nhãn hai lớp, giao thức gốc, cùng lần thu HTML, loại trùng liên thông và nguồn Việt Nam mới. Đăng ký nguồn, điều kiện dừng, SHA bundle và ngưỡng trước khi chấm. Nếu thiếu thì chỉ lập biên bản thiếu hụt. Nếu đủ, đánh giá độc lập một lần, báo riêng từng tuyến, khoảng tin cậy và G2. Không quay lại tối ưu trên nguồn xác nhận.

### SC-079 · Thiết kế chi tiết

1. Kaggle CPU riêng tư tắt mạng. Tái lập ROOT 078 không nhiễu, B1 học trên 77.243 hàng ngoài pilot, x2 hợp lệ gốc và x3 phishing ngoài gốc. B3 pilot đối chứng dùng trọng số tái tạo từ train cũ, mỗi thử nghiệm B3 học lại CatBoost 180 vòng trên learn đủ HTML, Platt trên cal. B1 hiệu chuẩn interaction trên cal. Xác minh SHA pool, 100 phần chia và số đếm ROOT. Chỉ đo trên held, không tối ưu ngưỡng. Giữ nguyên nhóm, trọng số và ngưỡng từng fold kể cả khi bỏ biến.
2. Chỉ số cột từ 0. URL chia thành HTTPS [21], cấu trúc và ký tự URL [0,3,4,5,7,10,11,12,13,15,16,17], hostname [1,2,6,8,9,14,18,19,20], rủi ro và từ khóa [22–27]. Bỏ từng nhóm riêng ở B1, riêng ở B3 và đồng thời ở cả hai. B1 thêm đối chứng bỏ khối n-gram chung hostname/path do ma trận băm 020 không tách được hai nguồn. B3 chia phần còn lại thành DOM và mức đầy đủ [28,29,44,45,46,49,50,51], form [30–35], điều hướng và tài nguyên [36–43,47], từ khẩn cấp và đối chiếu danh tính [48,52–61]. Đưa cột bị bỏ về hằng 0 khi học, hiệu chuẩn và dự đoán. Không thay dữ liệu phân nhóm. Không gộp điểm của các thử nghiệm để chọn tổ hợp mới.
3. So 17 biến thể W50 với ROOT trên cùng 10.787 trang đủ HTML, báo B1 và B3 riêng. Ghép held trong từng seed rồi lấy trung bình 5 seed. Tách 4 kiểu URL, ngôn ngữ, thời gian. Ghi FP sửa và phát sinh, TP tăng và mất, Recall, FPR, số seed và fold cải thiện, SHA và siêu tham số. Đánh dấu tín hiệu nhất quán khi giảm FP HTTPS gốc trung bình và ít nhất 4/5 seed. Chỉ đề xuất nghiên cứu thay đổi khi thêm điều kiện Recall chung, HTTPS gốc và HTTPS ngoài gốc không giảm, FPR chung không tăng và dưới 2%, Recall chung ≥80%. Mục tiêu 90%. Các seed dùng lại mẫu, không suy ra nhân quả, ý nghĩa thống kê hoặc đạt G2.

### SC-080 · Thiết kế chi tiết

1. Phát lại B1 022 trên validation 011 và PhiUSIIL 017, kiểm TP/FP 076. Dùng bằng chứng RMIT và đối chứng hostname loại giao nhóm của 066 theo SHA. Không suy FPR B1 Việt Nam từ dữ liệu chỉ dương hoặc tuyến hostname.
2. Phát lại ROOT 079 ngoài fold trên pilot đủ HTML bằng URL ROOT và B3 pilot replay, kiểm SHA và số đếm từng seed. Đếm chênh lệch path, query, miền con, giao thức giữa hai đầu vào. So path rỗng được B1 chuẩn hóa và dấu / có sẵn. Chỉ mô tả liên hệ vì các nhóm không ngẫu nhiên.
3. Chia HTTPS gốc theo query × miền con. Báo số dương và âm, Recall, FPR và khoảng 95% bằng bootstrap 1.000 lần theo nhóm seed 80, giữ cố định mô hình, trung bình quyết định 5 seed trên cùng trang. Chỉ so nguồn ở ô có ≥20 mẫu mỗi bên cho lớp tương ứng, báo độ phủ. Giữ lát thời gian, ngôn ngữ trên pilot. Không có HTML nguồn thứ hai thì không kết luận chuyển nguồn W50.

### SC-081 · Kế hoạch đăng ký trước

1. Kaggle CPU riêng tư ngoại tuyến, dùng cache 079 và trọng số B3 pilot từ job replay train cũ. Xác minh SHA 100 phần chia 047 và 100 phần chia ROOT, ngưỡng B1 và W50 ngân sách 15‰ từng fold. Đối chiếu group gốc, bridge, DOM, HTML, cụm văn bản giữa learn/cal/tune/held, pool B1 và pilot. Kiểm dấu vân tay ma trận URL chuẩn giữa pool và pilot, kiểm các thống kê TF-IDF và scaler độc lập trên pool. Không suy ra đồng nhất URL thô từ feature.
2. Đếm giao hàng và nhóm của held ROOT với learn/cal/tune/held lịch sử 047 cùng seed/fold. Nếu giao với tune, coi tỷ lệ tại ngưỡng là bằng chứng phát triển có phụ thuộc lịch sử. Báo riêng giao held–held để chẩn đoán, không coi là tập độc lập. Không sửa 047.
3. Đo thiên lệch bằng số lượng hai lớp, nhóm, tỷ lệ phishing và lỗi theo 4 kiểu URL, query, miền con, thời gian và ngôn ngữ. Kiểm học tắt qua độ nhạy dự đoán khi đảo riêng cờ HTTPS và trạng thái có miền con ở B1, B3 và W50. Chỉ thay bản sao tại chấm, không ghi đè feature hay học từ phép thử. Các tổ hợp giả định có thể không tồn tại trong thực tế.
4. Kiểm quá khớp validation qua lịch sử dùng lại pilot 077–080, chênh lệch tune/held gốc 047 và độ ổn định thứ tự 18 cấu hình W50 079 khi lần lượt bỏ một seed. Đo chênh FPR HTTPS gốc giữa 4 seed và seed còn lại cho cấu hình đứng đầu theo FPR (hòa thì tên tăng dần). Không chọn mô hình. Các seed lặp trang, không định lượng được độ lạc quan trên nguồn mới. Không dùng pilot để duyệt G2.

## Lộ trình 082–085

### SC-082

1. Kiểm kê từng cặp nhật ký 001–081 kể cả 075B, hai chỉ mục, Git cho lượt thiếu và báo cáo sẵn có. Lưu dấu vết từng lượt, tách rõ kiểm tài liệu, xác minh SHA và đo trực tiếp. Kiểm tệp trong manifest báo cáo, phân biệt chuyển CRLF sang LF với sai nội dung. Không đọc dữ liệu thô test hoặc dùng chỉ số CompPhish cho lựa chọn.
2. Trên Kaggle CPU ngoại tuyến dựng lại 25 fold của 047, 065 gộp DOM và 070–073 gộp thêm bridge bằng train cũ. Kiểm SHA bốn phần, giao trong fold trước khi fit, đếm held từng thuộc tune 047 hoặc liên kết theo nhóm mới. Đối chiếu 081. Sai hash hoặc giao trực tiếp hiện tại phải dừng. Đây là kiểm toán lịch sử không cấp quyền tái dùng ngưỡng.
3. Tạo kiểm tra tự động chống thiếu vai trò, trùng hàng, giao nhóm, thiếu nguồn gốc, sai split hoặc sai bundle/ngưỡng. Chứng minh 047 không qua kiểm tra với cách chia mới dù seed/fold trùng. Thêm kiểm thử CI và ghi các hạn chế chưa khắc phục. Không train hay mở test.

### SC-083

[Đăng ký Phase 5](spec.md#sc-083--root-với-ngưỡng-lồng-nhau) · experiment/ml-root-nested-083 → develop. Chỉ một cấu hình. Kaggle script riêng tư, CPU như 077 cho sklearn và CatBoost, không Internet, hai luồng, timeout 1.800 giây, dự trù 2–10 phút tính toán, không mua tài nguyên. Kiểm tra phiên trùng và quyền trước push. Chạy thử trên fixture và phần learn trước chấm. Không chạy fit trên máy cá nhân.

1. Rà 83 cặp nhật ký 001–082 gồm 075B, hai chỉ mục và sổ rủi ro. Áp dụng chuẩn hóa 020, tách calibration 028, ngân sách và dự phòng 045–049, kiểm DOM 065, bridge 070, ROOT 077 và cảnh báo 081–082. Không dùng danh sách lỗi 050/051/072, nhãn held, nguồn ngoài hay điểm CompPhish để học. Kiểm history_082 trước và sau. Chỉ lấy dữ liệu phát triển train PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split pilot `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Xác minh checksum đầu vào, scikit-learn 1.6.1, CatBoost 1.2.10.
2. Giữ 10.889 mẫu, 10.787 đủ HTML. Gộp miền, DOM ≥20 thẻ và bridge thành 8.321 nhóm. GroupKFold 5 phần, shuffle với seed 47/147/247/347/447. Trong phần còn lại GroupKFold 8 khối, seed ngoài cộng số fold từ 1. Khối thứ nhất cal, thứ hai tune, sáu khối còn lại learn. Kiểm đủ hai lớp, giao ID và nhóm cuối bằng check_split, kiểm chéo miền/bridge/HTML/văn bản/DOM. Khớp 100 SHA 073 và 25 proof bridge 082 trước fit. Đếm held đúng một lần/mẫu/seed. Dừng khi thiếu hoặc sai. Không dùng ID nhóm làm feature.
3. Như 077, B1 có tập learn riêng cố định cho mọi fold, 77.243 hàng train 011 đã loại toàn bộ nhóm bridge pilot. Khớp hash pool, không trùng dấu vân tay URL số + n-gram với pilot. Không thêm pilot learn vào B1. Học một lần TF-IDF sublinear (df ≥2), chuẩn hóa 28 cột (clip ±5, nhân 0,12 cho SVM), LinearSVC C=4 và ExtraTrees 400 cây, min_samples_leaf=2, seed 42. ROOT x2 âm gốc kể cả query, x3 dương ngoài gốc, chuẩn hóa trung bình 1. Kiểm lại từ vựng, IDF và scaler. Mỗi fold dùng cal riêng học logistic interaction C=10 với spline 5 nút bậc hai và tương tác. B3 pilot giữ nguyên 62 cột và cấu hình 073, dựng lại mỗi fold trên learn đủ HTML, CatBoost 180 cây, depth 6, learning rate 0,08, seed 42, không early stopping. Platt C=10000 chỉ trên cal đủ HTML. Không nhập bundle hay ngưỡng lịch sử.
4. Chỉ trên tune, trần FP cho N âm là (15×N−1) div 1000, tức FPR <1,5%. Dự đoán dương nếu điểm ≥ ngưỡng. Lấy điểm dương nhỏ nhất cao hơn âm thứ trần+1 từ trên xuống. Nếu không có, dùng số float kế tiếp trên điểm lớn nhất. B1 dùng mọi hàng. B3 chỉ hàng đủ HTML với trần riêng. W50 trung bình hai xác suất khi đủ HTML, trừ FP B1 của phần thiếu HTML khỏi trần toàn tune rồi chọn ngưỡng cho phần đủ. Khi thiếu HTML dùng cả điểm và ngưỡng B1 cùng fold. Kiểm cả ba trần, không dùng lại giá trị số 047/051.
5. Ghi SHA của file thực cho model và hiệu chuẩn. W50 liên kết cả hai và pin dự phòng B1. Gọi bind_cut và lưu pin độc lập trước held. Dựng lại proof từ vai trò thực, đối chiếu file và verify_cut rồi mới suy luận held một lần. Lưu cuts.json, folds.csv và pin, SHA vai trò, log hyperparameter, số vòng lặp thật, loss theo iteration, thời gian, bộ nhớ và hash artifact. Giữ trọng số và điểm từng hàng riêng tư trên Kaggle cho đối chiếu 084. Chỉ xuất tổng hợp, không URL/HTML.
6. Chính là W50 toàn pilot có dự phòng. Báo thêm W50 đủ HTML để đối chiếu lịch sử 077, B1 tất cả và B3 đủ HTML. Ghép held theo seed rồi lấy trung bình 5 seed. Ghi TP/FP/TN/FN, Recall, FPR, Precision, Macro-F1, AP, ROC-AUC, Brier, ECE 10 khoảng, số vi phạm theo fold/seed, nhóm HTTP/HTTPS gốc/ngoài gốc, thiếu HTML. Kiểm trên số đếm gốc. Không điều chỉnh sau chấm. 084 so cặp, 085 kiểm thiên lệch. Vẫn còn rủi ro chọn thích nghi trên pilot, template ngoài pool và dịch chuyển nguồn.

### SC-084

Khóa các cấu hình và mã đối chiếu trước khi đọc kết quả. Đối chiếu theo từng hàng và nhóm trên cùng seed, cùng mẫu, tách hiệu ứng đổi ngưỡng khỏi đổi điểm. Bảng 047 chỉ mang nhãn lịch sử. Báo TP/FP/TN/FN, Recall, FPR, Precision, Macro-F1, PR-AUC, ROC-AUC, Brier, ECE, khoảng theo nhóm, độ phủ và vi phạm theo fold. Không trộn seed thành mẫu mới hoặc chọn cấu hình từ held.

[Đăng ký trước](spec.md#sc-084--đối-chiếu-root-077-và-083) · experiment/ml-root-paired-084 → develop. Kaggle script CPU riêng tư ngoại tuyến, hai luồng, timeout 1.800 giây, dự trù 2–10 phút, không mua tài nguyên. Rà 84 cặp nhật ký và sổ rủi ro. Kế thừa kiểm sai số và ID 001, 020, 070, 077, bốn vai trò 028, 081–083, điều kiện dự phòng và độ nhạy 045–050, phân tầng 057–058, 071, 080, gộp DOM và bridge 065/070. Chạy history_082 và report_083 trước và sau.

1. Chỉ pilot PhreshPhish train, revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Giữ 10.889 hàng, 10.787 đủ HTML và 8.321 nhóm. Xác thực thứ tự, SHA tệp, sklearn 1.6.1, CatBoost 1.2.10, 100 vai trò, check_split và proof 082 cho 5 fold mỗi seed 47/147/247/347/447. Mỗi hàng ghép một lần mỗi seed. Chặn mismatch trước kết luận.
2. Phát lại ROOT077.joblib v2 và B3 pilot từ folds075.joblib của job replay train cũ, không dùng job chấm bên ngoài. Kiểm SHA trước nạp, dùng đúng ngưỡng 077 theo seed/fold và đếm khớp từng fold B1, W50 và B3 pilot lịch sử 073. Xác minh paired083.npz, cuts.json, pins.jsonl, file trọng số và hiệu chuẩn 083. verify_cut trước khi dựng lại điểm. Khớp quyết định held đã lưu, số đếm tune/held và điểm 083 trong sai số tuyệt đối 1e−10. Ghi sai số, dừng nếu lệch quyết định trên held. Không sửa ngưỡng để ép khớp.
3. W50 toàn pilot là chính, báo B1, B3 đủ HTML, W50 đủ và thiếu HTML. Dùng điểm cũ/mới × ngưỡng cũ/mới đúng hàng, dùng cả điểm và ngưỡng B1 nếu thiếu HTML. Đếm đổi quyết định khi chỉ thay một yếu tố theo cả hai thứ tự, TP tăng/mất, FP sửa/thêm, TP/FP chung, số hàng và nhóm duy nhất. Báo số đếm, Precision, Recall, FPR, Macro-F1, AP, ROC-AUC, Brier, ECE 10 khoảng theo seed sau ghép held. Tách 4 nhóm HTTP/HTTPS gốc/ngoài gốc đủ HTML và thiếu HTML. Bootstrap cặp 2.000 lần, seed 84, lấy lại nhóm cuối có hoàn lại, giữ trọn các hàng và năm dự báo của nhóm qua seed. Báo khoảng percentile 95% Recall, FPR và chênh lệch theo điểm phần trăm, không coi seed là mẫu mới.
4. Khóa 5 fold vi phạm W50 083 theo số đếm 50×FP ≥ số âm gồm 47/1, 147/4, 247/4, 247/5 và 347/4. Đo đồng nhất cả 25 fold. Đếm FP phải giảm để dưới 2%, FP cũ, mới và lặp qua 5 seed, nhóm đóng góp nhiều nhất, số vi phạm vẫn còn khi giả định bỏ riêng nhóm này cùng mẫu số, lỗi gần ngưỡng (≤0,05 trên ngưỡng) và dự phòng. Không loại nhóm thật hoặc dùng nhãn để sửa dữ liệu.
5. Tách chênh FPR held trừ tune của chính 083 theo 4 nhóm giao thức × path (gồm cả dự phòng). Hiệu ứng cơ cấu là tổng chênh tỷ trọng âm nhân FPR tune mỗi nhóm. Phần còn lại là chênh FPR nội nhóm theo tỷ trọng âm held. Khi thiếu âm ở một phía dùng tỷ lệ phía còn lại làm tham chiếu và đánh dấu thiếu hỗ trợ. Ghi riêng số đếm, tỷ trọng, đóng góp FP. Không quy kết theo ID hoặc suy rộng ô nhỏ.
6. Như 048–049, dùng hai luồng ngẫu nhiên độc lập SeedSequence([84,seed,fold]). Mỗi fold 1.000 lần lấy lại nhóm tune để chạy lại đúng quy tắc 083 (ngân sách <1,5% có dự phòng) trên điểm cố định rồi đo trên cùng held. Riêng 1.000 lần lấy lại nhóm held, giữ nguyên ngưỡng đã khóa. Báo độ lệch chuẩn FPR, phân vị, Recall và tỷ lệ vượt ngưỡng. So độ lệch chuẩn theo cặp, không cộng hai nguồn biến động. Các ngưỡng mô phỏng chỉ phục vụ đo độ nhạy, không chọn ngưỡng, không xuất thành artifact. Không coi bootstrap là dữ liệu ngoài nguồn.
7. Chỉ nhận CSV, log, JSON tổng hợp và SHA. Không tải trọng số, ID hàng, URL, HTML hoặc điểm từng mẫu về máy. Đối soát độc lập bằng số đếm đã lưu. Cập nhật hai nhật ký, sổ rủi ro, tasks và giới hạn. 085 giữ riêng việc kiểm thiên lệch và học tắt.

**Bổ sung kiểm tra tái lập trước v2.** V1 dừng vì lệch số đếm B1 tune seed 147 fold 5. Giữ toàn bộ thiết kế, điểm, ngưỡng và mã phân tích. Theo bài học 070 và 077, ghi TP, FP thực và chênh ngưỡng mỗi tuyến. Chỉ cho phép thiếu TP trên tune khi đúng số dương ở ngay dưới biên với khoảng cách ≤1e−12, ngưỡng tái lập bằng thuật toán 083 lệch ≤1e−12 và không lệch một FP nào. Ghi rõ mọi chênh lệch thô. Không sửa điểm, nhãn, quyết định hay ngưỡng đã khóa. Nếu vi phạm điều kiện này hoặc bất kỳ số đếm held hay quyết định held 083 nào khác, phải dừng. Mô phỏng dùng điểm thực tái lập. Không đưa kết quả dở dang v1 vào ước lượng.

### SC-085

Đăng ký trước đối chứng ROOT, phân tầng nguồn, ngôn ngữ, thời gian, giao thức, trang gốc, query và miền con. Đo độ nhạy riêng B1, B3 và W50. Báo độ phủ nhóm và số lớp, không suy FPR từ nguồn chỉ dương hoặc lấy hostname thay URL. Kiểm lại thay đổi qua chia nhóm lồng nhau, ưu tiên FPR HTTPS gốc và Recall HTTPS ngoài gốc. Chưa có xác nhận mới thì để G2 mở. 081B chỉ chấm khi đủ điều kiện đã đăng ký.
