# Lượt 019 · Vì sao B1 báo nhầm trên PhiUSIIL?

**B1 phụ thuộc mạnh vào việc URL gốc có dấu / sau tên miền hay không.** Train thiếu nghiêm trọng URL hợp lệ có path trống. Hai cách viết cùng host cho quyết định khác nhau khi chỉ đổi slash. ExtraTrees nhạy nhất trong các thành phần đã đo. Chưa chứng minh đây là nguyên nhân duy nhất hoặc biết quá trình thu nào tạo ra sai lệch.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-diagnosis-019) · [Chỉ số](kaggle-019/metrics.csv) · [Phân tầng](kaggle-019/strata.csv) · [Giao lỗi](kaggle-019/overlap.csv) · [Ngưỡng chéo](kaggle-019/cross.csv) · [Cặp](kaggle-019/pairs.csv) · [Tài nguyên](kaggle-019/audit.json)

## Phân phối đường dẫn

| Nguồn | Âm path trống | Dương path trống | Tổng âm |
|---|---:|---:|---:|
| PhreshPhish train |14|2.974|67.120|
| Validation 011 |1|111|3.090|
| PhiUSIIL đã lọc |119.894|36.773|119.894|

Lượt 018 gộp path rỗng và dấu / thành một nhóm. Trong 11.396 URL âm được tăng trọng số, 11.382 đã có /. Validation chỉ có một mẫu âm path trống nên ngưỡng đạt ngân sách trên đó ít phản ánh rủi ro này. Cả 119.894 mẫu âm PhiUSIIL đều dùng HTTPS, không query và có tín hiệu băm www. Cột băm có thể va chạm hoặc nằm giữa chuỗi. Thiếu nhóm đối chiếu để kết luận tác động riêng của www. FPR 018 theo độ dài host ≤ 12, 13–20 và > 20 lần lượt là 18,54%, 49,17% và 54,09%.

## Thành phần và ngưỡng

Chọn các ngưỡng riêng của SVM và ExtraTrees trên validation với trần 46 FP. Logistic dùng ngưỡng khóa. Các ngưỡng thành phần chỉ dùng so sánh, logistic ghép hai điểm liên tục.

| Trên PhiUSIIL | Recall 016 | FPR 016 | Recall 018 | FPR 018 |
|---|---:|---:|---:|---:|
| LinearSVC |85,20%|11,43%|86,12%|11,21%|
| ExtraTrees |82,19%|97,69%|84,46%|99,91%|
| B1 kết hợp |89,50%|42,29%|90,58%|49,20%|

Trong 58.989 FP của B1 018 có 45.541 trường hợp ExtraTrees vượt ngưỡng riêng còn SVM dưới ngưỡng. SVM riêng vẫn trượt mục tiêu. Trên 016, đóng góp n-gram trung bình của âm path trống trên PhiUSIIL là −1,067 so với −1,872 trên train, phần A là −0,067 so với +0,435. Train chỉ có 14 mẫu âm ở nhóm này.

Giữ ngưỡng 016 rồi thay điểm bằng bản 018 làm FP tăng từ 50.709 lên 56.434 (+5.725). Sau đó hạ ngưỡng từ 0,576821 xuống 0,554614 làm FP lên 58.989 (+2.555). Đổi thứ tự cho +2.676 do ngưỡng rồi +5.604 do điểm. Phần đổi điểm gồm cả hiệu chuẩn. Không diễn giải hai phép phân rã là tác động độc lập của trọng số.

## Kiểm tra trên cùng URL

Từ [PhiUSIIL của Prasad và Chandra, CC BY 4.0](https://archive.ics.uci.edu/dataset/967/phiusiil%2Bphishing%2Burl%2Bdataset), lấy ngẫu nhiên tối đa 10.000 URL HTTPS mỗi lớp, seed 42, chỉ root không query. [Manifest](pairs-019.json). Giữ bản gốc khớp SHA-256 của nhãn, 28 đặc trưng và hàng n-gram thưa với 017. Đây là khớp biểu diễn B1, không chứng minh định danh URL tuyệt đối. Biến thể chỉ thêm hoặc bỏ /, tính lại mọi feature, không truy cập trang.

| Mẫu | Hướng | Số cặp | Cảnh báo 016 trước → sau | Cảnh báo 018 trước → sau |
|---|---|---:|---:|---:|
| Hợp lệ | thêm / |8.894|3.756 → 120|4.363 → 99|
| Phishing | thêm / |396|357 → 182|373 → 172|
| Phishing | bỏ / |1.033|622 → 1.005|582 → 1.011|

Trên 8.894 mẫu âm, ExtraTrees 018 giảm 8.864 cảnh báo và SVM giảm 812. B1 kết hợp giảm FPR từ 49,06% xuống 1,11% trên mẫu cặp. Trên 396 mẫu dương cùng hướng, recall giảm từ 94,19% xuống 43,43%. Vì vậy không tự thêm / khi suy luận. Các cặp này chỉ kiểm độ nhạy, không dùng phê duyệt hay chọn ngưỡng.

## Phạm vi và quyết định

Kaggle 153638974 v1 CPU riêng tư ngoại tuyến. Spec 7e253ab, mã 5f97595. SHA-256 script tải lại trùng bản gửi d4617b65e0b55124867d2c3888aaec7d8cbbef9311adf9d045e55e37d7627897. 60,54 giây, đỉnh RAM 2.329,92 MiB, không mua quota. Đã kiểm SHA bundle và đầu vào cùng số đếm validation, PhiUSIIL, RMIT. Không fit hoặc chỉnh ngưỡng B1. Không mở test hay nhãn confirmation.

RMIT vẫn phát hiện 177/178 ở cả hai bản. [Rà nguồn Việt Nam](../docs/DATASETS.md) chưa có bộ đủ điều kiện đo FPR độc lập. Giữ 016 làm mốc, chưa đạt G2. Lượt sau đăng ký thử chuẩn hóa đối xứng ở train và suy luận trên dữ liệu phát triển với kiểm tra recall theo nhóm. Giữ B3 và test đóng.
