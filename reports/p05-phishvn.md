# PhishVN v4 · Kiểm tra chuyển nguồn cho B1

[PhishVN v4 và giấy phép](https://data.mendeley.com/datasets/b97hxbxtpd/4) · [Bài báo và kiểm toán nhãn](https://pmc.ncbi.nlm.nih.gov/articles/PMC13572074/) · [Training 001](../docs/specs/training/001-ml-ablation-selection/spec.md)

Dùng `PhishVN_v3.1.0_open.zip` từ Mendeley Data, SHA-256 `308351e9d0c0fca13a81f2f63524a7dee08ccba6c775848d125b3da5525d0ab5`. Lấy gold/silver trong phần train và val của tác giả. Đối chiếu các miền với mọi tệp PhreshPhish đã dùng ở lượt 001. Chấm B1 đã tune với ngưỡng 0,806242 từ validation PhreshPhish. Chỉ đọc URL tĩnh, không truy cập website.

| Xử lý URL | Dương | Âm | TP | FP | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| URL nguyên trạng | 0 | 1.642 | — | 1.602 | — | 97,56% |
| Giả định HTTP khi thiếu | 2.072 | 11.804 | 2.066 | 11.744 | 99,71% | 99,49% |
| Giả định HTTPS khi thiếu | 2.072 | 11.804 | 2.003 | 11.722 | 96,67% | 99,31% |

Có 2.100 URL dương và 10.897 URL âm thiếu giao thức trước khi loại giao miền. Bản nguyên trạng mất toàn bộ lớp dương nên chỉ diễn giải được tỷ lệ báo nhầm trên 263 miền còn lại. Hai phép giả định bao phủ 9.566 miền, đã loại 28 mẫu dương và 761 mẫu âm giao miền. CI 95% theo miền của FPR lần lượt là 99,24%–99,70% và 99,07%–99,52%. Các phép giả định dùng để đo độ nhạy, không xác định giao thức thật.

Kết quả cho thấy ngưỡng B1 từ PhreshPhish không chuyển được sang tập phát triển này. Yêu cầu nghiệm thu tiếp theo cần URL có giao thức và nhãn đã kiểm, dữ liệu Việt Nam đủ hai lớp và tập âm khó độc lập. Giữ kết quả với nhãn công bố riêng khỏi đánh giá nhãn phishing theo định nghĩa của dự án. Chưa chấm test PhishVN.

```powershell
$zip = 'data/raw/PhishVN_v3.1.0_open.zip'
$baseline = 'artifacts/runs/baseline-20261220T104943Z'
$tuned = 'artifacts/runs/tuning-001'
uv run --locked --group ml python -m eval.ml.evaluate_phishvn $zip $baseline $tuned
uv run --locked --group ml python -m eval.ml.evaluate_phishvn $zip $baseline $tuned --assume-missing-scheme http
uv run --locked --group ml python -m eval.ml.evaluate_phishvn $zip $baseline $tuned --assume-missing-scheme https
```
