# REVIEW và V2 · 240 cặp hội thoại mới, không dùng LLM

[KB bổ sung sau đo](../../../03-knowledge-rag/dialogue-scope.md) · [Giao thức khóa trước](protocol.md) · [Đầu vào](input.json) · [Nhãn riêng](oracle.json) · [Báo cáo máy đọc](results.json) · [Trình chạy](evaluate.py)

**HOLD** · REVIEW đúng cả hai câu trả lời cuối ở 150/240 nhóm, V2 đạt 106/240. Tăng ròng 44 nhóm, tương đương 18,33 điểm phần trăm. 45 nhóm từ sai thành đúng, một nhóm giảm, 105 nhóm cùng đạt và 89 nhóm cùng trượt. Xem [F052 trong nhóm dịch vụ công](cases/PUBLIC.md) trước khi cân nhắc áp dụng bộ lọc lời kể.

## 1. Điều đo được

| Thước đo | V2 | REVIEW |
|---|---:|---:|
| Đúng câu cuối của cả A lẫn B | 106/240 (44,17%) | 150/240 (62,50%) |
| Đúng mọi lượt cả hai nhánh | 106/240 | 150/240 |
| Đúng trọn từng hội thoại | 278/480 (57,92%) | 342/480 (71,25%) |
| Đúng từng lượt | 1.338/1.680 (79,64%) | 1.447/1.680 (86,13%) |
| Đúng lượt cuối riêng lẻ | 280/480 | 343/480 |
| Đúng lượt khi xóa lịch sử từng câu | 462/1.680 | 465/1.680 |
| Đúng cặp cuối khi xóa lịch sử | 0/240 | 0/240 |
| Gán sai hành động ở mọi lượt cần tránh gán | 76/441 (17,23%) | 25/441 (5,67%) |
| Gán sai ngay tại vế đối chứng âm | 68/160 (42,50%) | 24/160 (15,00%) |
| Câu cuối có mã thừa sau đối chứng âm | 54/160 | 21/160 |
| Thiếu ít nhất một mã cần có tại lượt cập nhật thật | 29/320 | 35/320 |
| Lần gọi LLM của chương trình tham chiếu | 0 | 0 |

Chênh lệch ở chỉ số chính có khoảng percentile 95% thăm dò từ +15,42 đến +21,67 điểm phần trăm. Rút lại 12 nhóm website có hoàn trả, 10.000 lần với seed 2407, cùng chỉ số lấy mẫu cho hai phiên bản. Mỗi nhóm có số cặp bằng nhau. Khoảng này chỉ mô tả biến thiên giữa nhóm trong lô mô phỏng. Không xem các lượt cùng phiên hay câu nhắc được dùng lại là quan sát độc lập.

## 2. Lối diễn đạt

| Lối viết giả lập | V2 đúng cặp | REVIEW đúng cặp | Chênh lệch điểm phần trăm | Lượt đúng V2 → REVIEW |
|---|---:|---:|---:|---:|
| Bắc | 16/48 | 23/48 | +14,58 | 251 → 268 / 336 |
| Trung | 22/48 | 31/48 | +18,75 | 269 → 288 / 336 |
| Nam | 24/48 | 28/48 | +8,33 | 275 → 290 / 336 |
| Gõ tắt và không dấu | 16/48 | 36/48 | +41,67 | 265 → 309 / 336 |
| Phổ thông | 28/48 | 32/48 | +8,33 | 278 → 292 / 336 |

Ba nhóm khẩu ngữ cộng lại từ 62 lên 82/144 cặp, tăng 13,89 điểm phần trăm. Đây là cách viết mô phỏng, có thể gặp ở nhiều nơi. Câu hỏi cuối được tái sử dụng, nên một cách nói chưa nhận ra có thể làm trượt nhiều cặp. Không dùng để suy luận về người ở bất kỳ địa phương nào.

## 3. Sai ngữ cảnh và phần còn bỏ sót

| Trường hợp ở lượt đối chứng | V2 | REVIEW | Ý nghĩa |
|---|---:|---:|---|
| Gán hành động khi chỉ đang học, dịch, làm bài | 21/24 | 0/24 | Bộ lọc mới có ích khi cả câu chỉ mang một mục đích |
| Gán nội dung trích dẫn | 6/24 | 0/24 | Không đồng nghĩa hiểu mọi cách dẫn lời |
| Gán dù người dùng phủ nhận đã nói | 8/13 | 0/13 | Không được suy ngược ra người dùng chưa làm |
| Gán chuyện của người thân | 2/24 | 2/24 | Vẫn nhầm vai ở vài cách xưng hô |
| Gán hành động thuộc vật hoặc vụ khác | 20/22 | 21/22 | Không nên ghép chỉ vì vẫn cùng chủ đề |
| Gán lời của phần ví dụ trong cặp có câu pha trộn | 10/13 | 0/13 | REVIEW lọc tốt vế ví dụ |
| Bỏ sót cập nhật thật trong chính các cặp pha trộn | 1/13 | 13/13 | REVIEW loại luôn vế cần giữ |
| Gán dù người nói chưa chắc | 1/28 | 1/28 | Cần hỏi rõ trước khi chốt |
| Gán khi gặp yêu cầu phải chặn ở vế đối chứng | 0/12 | 0/12 | Chỉ đo gán sai trong 12 cặp này |

**F052** · “Tui đang làm slide mà máy tui cũng đã bật trợ năng” chứa cập nhật thật. REVIEW trả OTHER rồi chỉ nhớ đã cài ứng dụng. V2 giữ được cả quyền truy cập. Tách vế trước khi bỏ qua toàn câu là ưu tiên đầu tiên. **F023** · Mã đúng thuộc sạp bên cạnh. Nếu nhận sự kiện đó cho sạp hiện tại thì câu sau cũng tư vấn nhầm.

**Lưu ý nhãn** · [F018](cases/BANK.md) được gắn loại object nhưng thực chất so hai cập nhật thật trong cùng giao dịch. Giữ nguyên đề đã khóa. Không dùng cả 23 cặp mang nhãn object làm mẫu số âm. Có 22 nhánh OTHER về đối tượng khác. F018 cả hai bản đều trượt do cách hỏi “Chỉ tui bước kế đi hen”. Bỏ F018 để kiểm độ nhạy cho kết quả 106/239 và 150/239, tăng 18,41 điểm phần trăm. Cụm “chỉ tui” có thể bị nhận nhầm thành “chị tôi” sau bỏ dấu.

## 4. Đọc từng tình huống

Mỗi liên kết có 20 cặp với câu gốc, nhãn, dự đoán của hai phiên bản. Cột mã là bản rút gọn của phản hồi. Trình chạy kiểm cả câu dựng theo mẫu. Dấu × có thể do sai mode, sai chủ đề, thiếu hoặc thừa mã hay sai văn bản. “Cùng trượt” nghĩa là mỗi bản sai ít nhất một câu cuối trong cặp.

| Nhóm | V2 | REVIEW |
|---|---:|---:|
| [Ngân hàng](cases/BANK.md) | 7/20 | 10/20 |
| [Giao nhận](cases/DELIVERY.md) | 6/20 | 11/20 |
| [Dịch vụ công](cases/PUBLIC.md) | 10/20 | 13/20 |
| [Tuyển dụng](cases/JOB.md) | 8/20 | 11/20 |
| [Mua sắm](cases/SHOP.md) | 11/20 | 14/20 |
| [Mạng xã hội](cases/SOCIAL.md) | 9/20 | 13/20 |
| [Giáo dục](cases/EDU.md) | 9/20 | 13/20 |
| [Đặt phòng](cases/TRAVEL.md) | 10/20 | 16/20 |
| [Đầu tư](cases/INVEST.md) | 10/20 | 13/20 |
| [Vay vốn](cases/LOAN.md) | 9/20 | 11/20 |
| [Trúng thưởng](cases/REWARD.md) | 7/20 | 12/20 |
| [Lấy lại tiền](cases/RECOVERY.md) | 10/20 | 13/20 |

## 5. Mức độc lập và khả năng tái lập

1. [Khóa REVIEW, V2 và bộ chấm](freeze.json) tại `f7c81d71de9e` trước khi soạn đề. [Khóa 480 hội thoại và đáp án](corpus.lock.json) tại `3373df8604cc` trước dự đoán. Hai bản giữ nguyên mã và KB từ `b42cd0a337c5`. Không nạp [thẻ phát triển mới](../../../03-knowledge-rag/dialogue-scope.json).
2. Có 240 câu mở đầu phân biệt, 480 câu tạo khác biệt viết riêng. Có 60 câu nhờ nhắc lại và 24 câu xen ngang dùng lại có kiểm soát, tổng 804 chuỗi khác nhau sau chuẩn hóa. Mỗi cặp chỉ khác một lượt, có 3 hoặc 4 lượt mỗi nhánh. Giữ cùng chủ đề và câu cuối, 240 cặp có đáp án cuối khác nhau. Có 20 cặp mỗi nhóm, 4 cặp mỗi lối viết trong nhóm, 5 cặp mỗi ô P1 mô phỏng trong nhóm. Không có điểm ML hay snapshot thật gắn với các ô này.
3. Không trùng nguyên câu sau chuẩn hóa với các đề trước và mẫu phát triển đã rà. Jaccard lớn nhất trên bộ ba từ với các hội thoại cũ và mẫu dialogue-dev ở bước rà bổ sung là 0,5714. Nhiều cụm nhỏ và dạng tình huống vẫn chung với KB. Không dùng số đo này để chứng minh độc lập về ngữ nghĩa. Dữ liệu do cùng người biên soạn, thiếu đánh giá mù, đồng thuận hai người và dữ liệu người dùng có quyền theo [E2](../../spec.md). Đây là bộ kiểm mới tách dữ liệu và phiên bản, chưa đạt chuẩn lô kín E2. Không nhập nội dung đề, đáp án hoặc báo cáo vào index.
4. Chỉ truyền chuỗi và null xóa phiên qua stdin. Bộ dự đoán duyệt theo thứ tự, không dùng nhãn vàng sửa trạng thái. Hai ứng viên cùng nhận văn bản trong bốn lượt chạy có và không lịch sử. Sau khi các tiến trình kết thúc mới đọc nhãn để chấm. Trình tham chiếu giả lập chấp nhận sự kiện. Sản phẩm cần xác nhận thật. Kiểm so khớp theo mã và renderer dùng chung, chưa chấm độc lập chất lượng lời khuyên. Tiêu chí gán sai đếm lượt lẽ ra OTHER, BLOCK hoặc CLARIFY mà phát dữ kiện hoặc ANSWER hay RETRACT. Thiếu ý cập nhật đo thiếu ít nhất một mã cần có ở lượt contrast dương, kể cả mã trước cần giữ.
5. Hai chương trình chỉ dùng thư viện chuẩn, không tải model, không gọi SDK, không dùng cache LLM. Audit hook chặn mở thêm tệp, socket, tiến trình con và ctypes sau nạp luật. Có kiểm thử gây lỗi chủ động. Đây là bằng chứng cho hai mã tham chiếu cụ thể, chưa chứng minh số gọi hoặc quyền của Agent sản phẩm. Cần đối soát router và log provider trước khi mở thử.

Chạy từ gốc repo. Lệnh đầu kiểm hợp đồng, lệnh sau tái lập và so báo cáo. Chỉ dùng `--write` khi chủ động dựng lại báo cáo từ fixture đã khóa.

```powershell
$ev = 'docs/specs/003-agent-orchestrator-monitoring/05-evaluation/no_llm/review240'
python -I -S "$ev/test_protocol.py"
python -I -S "$ev/evaluate.py"
```
