# 074 · Có nên chuyển sang PhoBERT, XLM-R và B4?

**Giữ Phase 5, chưa đạt G2, chưa mở Phase 6 hoặc Training 004.** Có lý do nghiên cứu ngữ nghĩa sau nghiệm thu. Hiện thiếu bằng chứng xác nhận độc lập, đặc biệt FPR Việt Nam, và kiểm định ML cùng XAI trên toàn dịch vụ. Thêm một lượt tối ưu trên pilot không giải quyết các thiếu hụt này.

Ngày 24/12/2026 · [Đăng ký 548e053](../docs/specs/training/003-b1-b3-lock/plan.md#sc-074) · [Bàn giao 073](../docs/next_turn/2026-12-24-073-content.md) · [Bài học 073](../docs/rut_kinh_nghiem/2026-12-24-073-content.md) · [Bảng tính lại](ml-readiness-074.csv). Đây là rà soát nội bộ dựa trên kết quả phát triển. Không train, không chạy job Kaggle mới, không đọc nguồn cách ly hay test. Giữ nguyên [B1 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3 016 và ngưỡng nghiên cứu 047, 051. Không cấp quyền triển khai.

## 1. ML truyền thống đã chạm trần chưa?

Chưa thể kết luận. Bằng chứng chỉ cho thấy lợi ích giảm dần với cách lấy nhóm, đặc trưng tĩnh và tập phát triển đã thử.

| Câu hỏi | Kết quả | Phạm vi kết luận |
|---|---|---|
| Thêm HTML có còn giúp? | [071](kaggle-071.md) W50 tăng từ 84,608% lên 85,446% Recall khi tăng từ 10.008 lên 50.003. Tới 70.831 còn 85,390%, FPR 1,283%. | Chỉ một thứ tự nhóm, tỷ lệ phishing thay đổi. Chưa chứng minh mốc tối ưu. |
| Lỗi có lặp lại? | [072](kaggle-072.md) 343 trang HTTPS ngoài gốc bị bỏ sót cả 5 lần. 337 vẫn sai cả 5 lần ở mốc đầy đủ. Cả B1 và B3 cùng bỏ sót liên tục 209 trang. | 438,4 là số lỗi mỗi seed. Không cộng qua seed để báo số trang. |
| Bổ sung 21 biến có giúp? | [073](kaggle-073.md) W50 cùng pilot từ 84,938% / 1,471% lên 85,492% / 1,374%. Điều hướng riêng 85,353% / 1,347%. | Lợi ích trên pilot. Không lấy 85,492 trừ 85,446 để đo giá trị feature vì nguồn học khác. |
| Đã giải quyết lỗi chung? | Trên 209 trang, từ 1,8 lên 2,6 TP mỗi seed. Trong 340 trang lỗi liên tục đủ HTML có 183 trang có trường nhạy cảm nhưng chỉ 15 có từ xác nhận gần trường. | Từ khóa chưa đủ. Có thể thiếu ngữ cảnh, chữ, ngôn ngữ được hỗ trợ hoặc trạng thái động. Chưa biết encoder có ích đến đâu. |

### Vì sao chưa chọn cấu hình ghép?

Trong [073](kaggle-073/content_metrics.csv), W50 ghép so với đối chứng pilot cùng seed tăng 23,8 TP và giảm 6,4 FP trung bình. Recall còn thiếu 4,508 điểm so với 90%. Có 4/25 fold FPR ≥2%, cao nhất 2,593%. Phân rã dưới đây cho thấy rủi ro bị che khuất khi chỉ nhìn tổng.

| Lát dữ liệu | ΔTP / seed | ΔFP / seed | Recall mới | FPR cũ → mới |
|---|---:|---:|---:|---:|
| Tiếng Anh | −3,0 | −11,0 | 81,533% | 1,415% → 1,220% |
| Ngoài tiếng Anh | +27,0 | +4,8 | 89,473% | 1,604% → 2,118% |
| Chưa rõ ngôn ngữ | −0,2 | −0,2 | 97,321% | 11,579% → 10,526% |
| HTTPS ngoài gốc | +17,2 | −4,8 | 72,101% | 0,539% → 0,452% |
| HTTPS gốc | +6,4 | −2,2 | 89,994% | 4,065% → 3,841% |

Ba dòng ngôn ngữ chia hết tập, hai dòng HTTPS chồng lấn với chúng. Chưa rõ ngôn ngữ chỉ có 19 âm. Cả 5 seed tăng TP và FP ngoài tiếng Anh. [Cờ trợ giúp](kaggle-073/coverage.csv) hiện diện ở 4.574/5.576 âm tiếng Anh đủ HTML so với 225/922 âm ngoài tiếng Anh. Nên tách liên kết thuần cấu trúc khỏi từ khóa trợ giúp nếu làm thêm ablation. Chưa xác định quan hệ nhân quả. Ngoài tiếng Anh không đại diện riêng cho Việt Nam.

## 2. Kiểm điều kiện nghiệm thu

[Training 003](../docs/specs/training/003-b1-b3-lock/spec.md) chọn B3 khi đủ 62 biến, dự phòng B1 khi thiếu HTML, ghi nhận không chấm được nếu B1 không hợp lệ. W50 ghép điểm chỉ là nghiên cứu. Ngân sách 1,5% của [047](kaggle-047.md) dùng chọn ngưỡng theo fold, không bảo đảm FPR thực. Mục tiêu nghiên cứu Recall ≥90% khác với mức cần kiểm Recall ≥80% và FPR <2% trên xác nhận mới. Đạt hai con số trên pilot chưa đủ G2.

| Tuyến và nguồn phát triển | TP / dương | FP / âm | Recall / FPR | Kết luận |
|---|---:|---:|---:|---|
| B1 022 validation 011 | 802/910 | 60/3.090 | 88,13% / 1,94% | Đã dùng chọn ngưỡng |
| B1 022 PhiUSIIL | 48.145/59.277 | 2.152/119.894 | 81,22% / 1,79% | Đã dùng phát triển, không xác nhận mới |
| B1 022 RMIT Việt Nam | 146/178 | N/A | 82,02% / N/A | Thiếu âm. Khoảng 95% Recall 76,27–87,50% |
| B3 016 pilot đủ HTML | 501/611 | 12/932 | 82,00% / 1,29% | Thiếu nguồn HTML độc lập |
| Toàn tuyến pilot 022 | 503/613 | 12/941 | 82,06% / 1,28% | Chỉ có 11 ca dự phòng |

Tính từ [CSV 022](kaggle-022/metrics.csv), đối chiếu [066](kaggle-066.md). Tỷ lệ dùng số đếm chưa làm tròn. Không gộp nguồn hoặc đưa hostname PhishVN thiếu giao thức vào B1 đầy đủ để tạo FPR. [038](kaggle-038.md) chỉ cho phép so hostname ở phạm vi đó.

| Điều kiện | Bằng chứng và phần còn thiếu |
|---|---|
| [T019](../docs/specs/training/001-ml-ablation-selection/tasks.md), L07e, V05, F6603 | Chưa xác minh nguồn Việt Nam hai lớp có giao thức gốc, quyền dùng, nhóm độc lập. Cần snapshot tương thích cho B3 và tuyến dự phòng, kiểm giao miền, URL chuẩn, hash và cụm nội dung. Xác nhận một lần sau khi khóa, báo riêng quốc tế, Việt Nam và tổng. |
| Chỉ tiêu v4.1 | Trên pilot 022, Macro-F1 B1 0,9095 và B3 0,9146 vượt 0,84 và 0,90. ROC-AUC B3 0,9851 vượt 0,95. Brier B1/B3 0,0674/0,0451 dưới 0,08. ECE B1 0,0554 vượt 0,05, B3 0,0321. FPR B1 1,594%, B3 1,288% và toàn tuyến 1,275% đều vượt mốc ≤1%. Cần kiểm lại trên nguồn đủ điều kiện. |
| F7104, L08, P05.6 | Có hash và phép replay nghiên cứu. Cần khóa đúng bundle toàn tuyến, schema, extractor, calibrator, ngưỡng, dự phòng, chi phí và kế hoạch đánh giá. Kiểm âm khó, thiếu HTML, độ phủ và xác suất. Không lấy ngưỡng từng fold làm một ngưỡng triển khai. |
| P1, XAI và p95 | [Ablation](p04-ablation.md) có kiểm vị trí và TreeSHAP. [017](kaggle-017.md) đo p95 mô hình trên feature sẵn của cặp 016. Còn thiếu nghiệm thu E-ID gắn URL/DOM đúng và sai, kiểm rò rỉ dữ liệu nhạy cảm, P1 lưu một lần và không đổi theo lịch sử hỏi đáp, p95 từ trích xuất tới kết quả theo ngân sách đã chốt. Không áp mốc B4 cho ML. |
| [Phase 6](../phisingml/KE_HOACH_TRAIN.md) | Chưa qua G2. Giữ test đóng. Chỉ sau khi khóa, duyệt riêng và kiểm replay mới đánh giá cuối một lần, báo CI theo nhóm, độ phủ, hiệu chuẩn, lỗi theo lát, độ trễ và XAI. |

## 3. Có nên chuyển sang mô hình ngôn ngữ?

**Đáng nghiên cứu sau nghiệm thu.** Câu hỏi phù hợp là văn bản có phân biệt yêu cầu cung cấp OTP với cảnh báo không cung cấp OTP trên cùng loại trang hay không. Chưa có so sánh PhoBERT với XLM-R trong 073.

| [Checklist 004](../docs/specs/training/004-text-fusion/tasks.md) | Quyết định 074 |
|---|---|
| N01 | Chưa đạt. Cần hoàn thành Phase 6, nghiệm thu ML và XAI, khóa B1/B3 và có tập độc lập mới. |
| N02 | Chưa kiểm quyền dùng văn bản và checkpoint cho thí nghiệm này. Cần lọc bí mật, thông tin cá nhân, nội dung ẩn, chia nhóm xuyên nguồn, đo thiếu và cắt chữ. Gói số 073 không có văn bản cho encoder. |
| N03 | Chưa chạy PhoBERT. Khi đủ điều kiện, dùng tách từ phù hợp, so với XLM-R trên cùng ID tiếng Việt, cùng fold và ngân sách. Khóa revision, tokenizer và cách chia đoạn. |
| N04 | Chưa chạy XLM-R. Đo đa ngôn ngữ riêng, có nhóm trộn ngôn ngữ và trang thiếu chữ. Không chọn mô hình thắng bằng hai tập khác nhau. |
| N05 | Chưa fit B4. Kết hợp muộn B3 với từng điểm ngữ nghĩa bằng logistic ngoài fold, kể cả hiệu chuẩn phải tránh nhóm đã thấy. Giữ B3 khi thiếu chữ, B1 khi thiếu HTML và B2 làm đối chứng. |
| N06 | Chưa thể đề xuất. Theo [spec](../docs/specs/training/004-text-fusion/spec.md) và [plan](../docs/specs/training/004-text-fusion/plan.md), so cặp B4 với B3, bootstrap 2.000 lần theo nhóm, cận dưới CI 95% của ΔMacro-F1 phải >0 trên validation. Kiểm Recall, FPR, mốc 1%, hiệu chuẩn, p95 gồm tokenizer ≤800 ms, dự phòng, chi phí và XAI. Cần xác nhận độc lập trước đề xuất. |

## 4. Bước ưu tiên và cách kiểm lại

Ưu tiên kiểm kê T019 và hồ sơ nguồn độc lập bằng metadata được phép, không đọc nhãn tập cách ly. Song song có thể kiểm P1, E-ID, p95 bằng fixture phát triển. Chỉ thử tách điều hướng nếu cần giải thích chênh lệch ngôn ngữ. Không dùng thêm vòng pilot thay xác nhận.

Đã kiểm SHA của 35 tệp trong manifest [071](kaggle-071/sha256.json), [072](kaggle-072/sha256.json), [073](kaggle-073/sha256.json). Ba bản splits.csv và folds.csv trùng từng byte. CSV 074 lọc route W50 trong content_metrics.csv, ghép theo subset và seed, lấy hiệu với pilot rồi trung bình 5 seed. tp_up và fp_down đếm seed cải thiện nghiêm ngặt. Tỷ lệ dạng 0–1, NA khi thiếu mẫu số. Các seed tái dùng trang, không phải năm bộ độc lập.
