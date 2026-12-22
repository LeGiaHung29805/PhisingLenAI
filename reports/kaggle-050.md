# 050 · Vì sao 57 nhóm hợp pháp bị báo nhầm cả năm lần?

**Có hai kiểu lỗi chính.** 42/57 nhóm của 25/75 cũng bị báo nhầm dai dẳng ở 50/50. Hai mô hình thường cùng cho điểm cao ở phần giao. Trong 15 nhóm còn lại, B3 cho điểm trung bình 0,914 so với 0,422 của B1. Trọng số 75% khiến điểm B3 có ảnh hưởng lớn ở nhóm này.

[Kaggle 154112245 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-persistent-fp-050/versions/1) · [Log](kaggle-050/kaggle-log.json) · [Cấu hình](kaggle-050/hyperparameters.json) · [Lịch sử fit và kiểm SHAP](kaggle-050/history.csv) · [SHA-256](kaggle-050/sha256.json)

## Từ nhóm đến điểm dự đoán

Ở 25/75, cả 57 nhóm đều có đúng một hàng âm bị sai cả 5 lần. Trong 285 lượt FP, một hàng thiếu HTML tạo 5 FP qua B1 dự phòng. 56 hàng có HTML tạo 280 FP. Ở 50/50 cũng có 53 hàng lặp trong 53 nhóm, gồm một hàng thiếu HTML. Giao 42 nhóm, riêng 25/75 có 15, riêng 50/50 có 11. Riêng ở đây nghĩa là chỉ một tỷ lệ sai đủ năm lần. Chưa xác định được URL gốc từ khóa hàng.

| Nhóm theo tỷ lệ | Lượt đủ HTML | Điểm B1 | Điểm B3 | Cả hai ≥ ngưỡng ghép | Chỉ B1 | Chỉ B3 |
|---|---:|---:|---:|---:|---:|---:|
| 25/75 toàn bộ | 280 | 0,718 | 0,895 | 163 | 11 | 106 |
| 25/75 phần giao | 205 | 0,827 | 0,888 | 154 | 11 | 40 |
| 25/75 riêng | 75 | 0,422 | 0,914 | 9 | 0 | 66 |
| 50/50 riêng | 55 | 0,895 | 0,705 | 32 | 23 | 0 |

So điểm từng thành phần với cùng ngưỡng ghép chỉ để giải thích quyết định. Riêng 0,75 × điểm B3 đã đủ vượt ngưỡng trong 143/280 lượt, gồm 44/75 lượt của 15 nhóm riêng. Chỉ 37/280 lượt có điểm ghép cách ngưỡng tối đa 0,05. Trung vị khoảng vượt là 0,164. Điều này phù hợp với việc đổi ngưỡng nhẹ ở 049 chưa xử lý được lỗi lặp.

[Nhóm và kiểm nhãn](kaggle-050/cohorts.csv) · [Phân rã điểm](kaggle-050/components.csv)

## Đặc trưng nào đẩy điểm CatBoost lên?

Ghép được 57/57 nhóm với nhóm chưa có FP ở cả hai tỷ lệ theo quy mô nhóm và độ phủ HTML. Phân tích B3 dưới đây dùng 56 nhóm đủ HTML. Mỗi nhóm đối chứng có trọng số bằng nhau trong tầng tương ứng. SHAP giải thích điểm thô trước Platt. Chênh lệch dương nghĩa là biến đẩy điểm về phía phishing nhiều hơn so với đối chứng. Không đọc các số này như xác suất.

| Đặc trưng B3 | Nhóm lỗi | Đối chứng | Chênh lệch SHAP trung bình |
|---|---:|---:|---:|
| Tỷ lệ liên kết ngoài | 22,0% | 15,0% | +1,094 |
| Độ dài path gốc | 7,45 | 30,11 | +0,966 |
| Có HTTPS | 69,6% | 99,5% | +0,644 |
| Số dấu / trong path | 1,07 | 2,37 | +0,455 |
| Dung lượng HTML trung bình | 147.578 byte | 270.554 byte | +0,326 |

- Đóng góp của tỷ lệ liên kết ngoài cao hơn đối chứng ở 53/56 nhóm. Chỉ 39,3% hàng lỗi có liên kết ngoài so với 88,1% đối chứng, dù trung bình tỷ lệ lại cao hơn. Bộ trích xuất trả 0 cả khi không có liên kết. Cần tách các trường hợp này trước khi diễn giải chiều tác động.
- Path ngắn hơn đối chứng ở 54/56 nhóm, ít dấu / hơn ở 55/56. Đóng góp chênh lệch của toàn khối URL là +3,005, HTML +2,670, nhất quán thương hiệu và tên miền +0,111. Riêng 15 nhóm chỉ sai dai dẳng ở 25/75, khối HTML đóng góp chênh lệch +3,191 và URL +2,389.
- Có biểu mẫu ở 26,8% so với 74,6%, ô mật khẩu 16,1% so với 16,5%, chuyển hướng JS 16,1% so với 19,1%, meta refresh 0% so với 0,7%. Chưa có bằng chứng các dấu hiệu này xuất hiện nhiều hơn ở nhóm lỗi.
- Không thấy nhóm lẫn nhãn hoặc hàng lỗi có vector trùng khớp hoàn toàn với hàng dương. Dữ liệu chỉ gồm đặc trưng và nhãn. Không đủ chứng cứ xác thực từng website hay sửa nhãn. SHAP phản ánh cách mô hình tính điểm trên tập được chọn theo lỗi. Các khác biệt có thể liên quan đến nguồn thu thập và tương quan giữa biến.

[Đặc trưng và SHAP](kaggle-050/profiles.csv) · [Cách trích xuất](../src/phisinglenai/features/web.py)

## Kiểm chứng

[Hash nhóm](kaggle-050/splits.csv), [ngưỡng, số đếm và chỉ số 25 fold](kaggle-050/folds.csv) khớp 048. Trên 5 lần chia lại pilot train, Recall/FPR trung bình B1 đối chứng 74,68%/1,465%, 25/75 84,22%/1,632%, 50/50 83,83%/1,620%. Không đo B1 Việt Nam. Giữ ngân sách chọn ngưỡng 1,5%, quy tắc 047, chuẩn 020, B1 022 và B3 016. Không mở pilot validation, confirmation hoặc test cuối. Chưa đủ G2.

Kaggle CPU riêng tư offline COMPLETE, script 98,06 giây. Log không có phí. Đăng ký 09aef94, mã 598de64. Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_050 DIR`. Mã tải ngược khớp SHA. Tổng SHAP gồm giá trị cơ sở khớp điểm thô sai số dưới 1e-6 và hệ số Platt dương ở mọi fold. Trung bình đặc trưng gốc dùng float32, chênh lệch theo cặp dùng float64.
