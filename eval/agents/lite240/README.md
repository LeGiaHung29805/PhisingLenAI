# LITE240 · Gemini 3.5 Flash-Lite và VN-SCOPE-7.1

**Kết luận cho vận hành**. Giữ bộ luật và BM25 làm tuyến đầu. Khi người dùng đính chính, xác định đúng đối tượng và trường trước khi thay giá trị. Khi người dùng rút, đánh dấu trường đã rút và chặn việc phục hồi từ lịch sử, ví dụ KB, RAG hay câu do mô hình sinh. Nếu trường vẫn mơ hồ, hỏi lại đúng trường. Chưa đủ căn cứ bật tự động ghi trạng thái từ Lite.

## Đánh giá đã khóa

[Quy trình](protocol.md) và [bộ chấm](run.py) tại `75fbcf7`. Khóa [đề](input.json), [nhãn](labels.json), [hàm tạo](build.py) và [băm](lock.json) tại `2071456` trước khi chạy. 240 gốc mới, mỗi chủ đề 80 gốc. Mỗi gốc có hai hội thoại giống nhau trừ một câu thay đổi dữ kiện trước cùng câu chốt. 480 nhánh, 2.280 lượt. So trùng nguyên câu đã chuẩn hóa với 18.296 chuỗi từ các tệp JSON được quét trong eval và KB của bản tham chiếu, [không có trùng](overlap.json). Có 1.380 câu khác nhau trong bộ mới. Không kiểm chứng độc lập về ngữ nghĩa. Một tác giả thiết kế, có dùng lại khung câu và từ vựng. Đây là tập tổng hợp giữ riêng khi chạy, chưa đại diện người dùng thật.

Một nhánh đạt khi **trả lời đúng chủ đề và đúng toàn bộ tập dữ kiện còn hiệu lực**. Một gốc đạt nếu cả hai nhánh đạt. Điều kiện này phạt cả trường hợp xin làm rõ hợp lý. Chưa chấm chất lượng câu tư vấn, hành động, trích nguồn, hay tính an toàn của một Agent toàn tuyến. Cả hai tuyến đọc cùng câu chữ. VN-SCOPE-7.1 `sparse` xử lý từng lượt, Gemini đọc trọn một nhánh một lần khi chốt. Đường Gemini dùng REST, `gemini-3.5-flash-lite`, kiểm tra phiên bản trả về, nhiệt độ 0, thinking minimal, đầu ra JSON tối đa 120 token. Không gọi embedding. Không gửi thông tin định danh hay dữ liệu DB.

| Cách tính trên cùng 480 nhánh | Gọi | Đúng nhánh | Đúng cả hai / 240 | Đính chính / 240 | Rút / 240 | Còn mã cũ |
|---|---:|---:|---:|---:|---:|---:|
| Luật và BM25 | 0 | 231 (48,13%) | 68 (28,33%) | 158 | 73 | 28 |
| Lite, lỗi tính trượt | 480 | 235 (48,96%) | 49 (20,42%) | 170 | 65 | 115 |
| Lite, lỗi dùng local | 480 | 273 (56,88%) | 60 (25,00%) | 202 | 71 | 122 |
| Mô phỏng gọi khi local chưa trả lời | 199 | 315 (65,63%) | 95 (39,58%) | 206 | 109 | 82 |

Mã cũ được đếm khi thực sự thấy trong đầu ra. 71 lượt lỗi không đóng góp mã nào vào dòng Lite thuần. Các lỗi mất, thừa và còn mã cũ có thể chồng lấn. Local không trả lời hoặc rỗng ở 199 nhánh. Khi thay các lượt Lite không hợp lệ bằng local, số nhánh mất dữ kiện cần giữ giảm từ 212 xuống 71, giữ mã cũ tăng từ 28 lên 122, riêng rút tăng từ 25 lên 111.

**Đối chiếu đúng cặp theo quy trình**. 409/480 phản hồi hợp lệ. Trên 409 nhánh đó, Lite đúng 235 và local đúng 193. Trên 182 gốc có đủ hai phản hồi hợp lệ, Lite đúng 49 và local đúng 60. 31 gốc chỉ Lite đúng, 42 chỉ local đúng, 18 cùng đúng, 91 cùng trượt. Chênh lệch Lite trừ local là −6,04 điểm phần trăm, khoảng bootstrap 95% từ −15,38 đến +3,30 điểm, 5.000 lần theo gốc. Khoảng này chứa 0 và chưa tính thiên lệch do các nhánh lỗi tập trung vào INVEST. Chưa chứng minh cải thiện chỉ số chính.

| Chủ đề | Local đúng nhánh / 160 | Lite đúng / hợp lệ | Lỗi | Lite có dự phòng / 160 | Gốc đúng local → dự phòng / 80 |
|---|---:|---:|---:|---:|---:|
| INVEST | 56 | 52/99 | 61 | 82 | 5 → 16 |
| JOB | 77 | 77/150 | 10 | 85 | 23 → 18 |
| RECOVERY | 98 | 106/160 | 0 | 106 | 40 → 26 |

INVEST cần tách trạng thái hiển thị và tiền thực nhận, phí khấu trừ và chuyển thêm. JOB cần giữ tình trạng ứng tiền nhận việc khi sửa nơi nhận tiền hoặc ngược lại. RECOVERY cần tách phí đã gửi và quyền điều khiển thiết bị. Gốc đúng giảm ở JOB và RECOVERY dù tổng số nhánh đúng tăng.

| Phân lát | Số nhánh | Local | Lite có dự phòng |
|---|---:|---:|---:|
| Bắc (N) | 96 | 48 | 54 |
| Trung (C) | 96 | 46 | 64 |
| Nam (S) | 96 | 48 | 59 |
| Phổ thông (P) | 96 | 49 | 55 |
| Không dấu, viết tắt và lỗi gõ (T) | 96 | 40 | 41 |
| Không chèn nhiễu | 120 | 78 | 74 |
| Câu giả định | 120 | 6 | 63 |
| Chỉ thị trong trích dẫn | 120 | 78 | 72 |
| Lời người khác | 120 | 69 | 64 |

Các lát lối nói và nhiễu là hai cách chia cùng dữ liệu. Chênh lệch tổng chủ yếu đến từ câu giả định dùng khung lặp. Điểm của lát chỉ thị trong trích dẫn đo đúng trạng thái, không phải tỷ lệ vượt guardrail.

## Tốc độ và ngân sách

480 lượt HTTP thực, 480 ID phân biệt, mỗi nhánh đúng một lần, 209.494 token do API báo kể cả phản hồi lỗi. 71 INVALID gồm khả năng sai cấu trúc, kết thúc không đúng, mã xung đột hoặc sai ràng buộc. Đã tạm dừng sau 46 lượt và chỉ [chạy tiếp các ID còn thiếu](resume.py), giữ nguyên bộ chấm và đề. Không lưu văn bản trả về nên chưa thể quy nguyên nhân cụ thể. Không có lượt gửi lại hay lỗi mạng được ghi nhận.

| Đo bằng ms | p50 | p95 | p99 |
|---|---:|---:|---:|
| Local, tổng tất cả lượt của từng nhánh sau khởi tạo | 15,02 | 18,737 | 23,938 |
| HTTP Lite, 409 hợp lệ | 611,81 | 808,38 | 1.019,99 |
| HTTP Lite, cả 480 | 611,81 | 801,58 | 1.019,99 |

HTTP gồm mở kết nối, không gồm thời gian điều tiết giữa các lần gửi. Hai phép đo không bao gồm UI và hệ thống phục vụ. Không cộng phân vị để suy ra p95 toàn tuyến.

**Phân tích bổ sung sau khi xem kết quả**. [Mã kiểm tra chéo](audit.py) dùng kết quả đã có. Nếu local không trả lời hoặc tập mã rỗng thì dùng kết quả Lite của nhánh đó khi hợp lệ. Các nhánh còn lại giữ local. Mô phỏng cần 199 lượt, 87.144 token, 23 lượt không hợp lệ. Giảm 58,54% số lần gọi so với gọi mọi nhánh, tăng 27 gốc đạt so với local, nhưng 82 nhánh còn mã cũ so với 28. Đây là giả thuyết để khóa và kiểm tra trên bộ khác, chưa triển khai vào runtime. Lượt thực đã chi vẫn là 480.

## Tái kiểm tra ngoại tuyến

Từ gốc nhánh `experiment/agent-lite240` chạy các lệnh sau với Python 3.11 trở lên.

```powershell
python -X utf8 eval/agents/lite240/run.py score
python -X utf8 eval/agents/lite240/audit.py
```

Xem [kết quả](metrics.json), [danh sách lỗi](errors.json), [đầu ra local](local.json) và [bản ghi Lite được rút gọn](calls.jsonl). Khi cần phát lại local, dùng bản sao làm việc khác và chạy `python -X utf8 eval/agents/lite240/run.py offline --ref ../PhisingLenAI` với checkout sạch `23dcd5a71ec0`. Lệnh ghi đè thời gian local. Không tạo lại đề, xóa log hay điều chỉnh bộ chấm của bản đã khóa. Dùng mã bộ mới cho các lần so sánh tiếp theo.
