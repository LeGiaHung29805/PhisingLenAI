# 9. Vòng đánh giá chạy ngay

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 9.1. Phạm vi và hiện vật

[Bộ chạy một lệnh](../../../../eval/agents/mira_hax/cycle.py) · [Quy tắc chấm](../../../../eval/agents/mira_hax/loop.py) · [Bộ chọn thử](../../../../eval/agents/mira_hax/selector.py) · [Trạng thái mô phỏng](../../../../eval/agents/mira_hax/state.py) · [Đầu vào](../../../../eval/agents/mira_hax/cases.json) · [Đáp án](../../../../eval/agents/mira_hax/oracle.json) · [Khóa](../../../../eval/agents/mira_hax/lock.json) · [Test bộ đánh giá](../../../../tests/unit/test_mira_hax.py)

Khóa ấn bản đầu tại `9849ce0bf81e` trước khi đo. Có 80 tình huống thuộc 5 nhóm phép đo. Không cộng số ca đạt của năm nhóm thành “độ chính xác Agent”. Các phép thử có mức tích hợp và đơn vị khác nhau. Đây là bộ phát triển đã mở do người thiết kế soạn, không phải đánh giá độc lập. Không sử dụng văn bản hoặc khóa thật, không gọi LLM hoặc embedding.

| Nhóm | Đầu vào và cách đo | Điều kiện |
|---|---|---|
| path | 18 kịch bản trên 6 miền, tổng 67 lần kiểm trạng thái. Thao tác đã định trước gồm chọn, xem trước, hủy, sửa, rút và chuyển sang trường khác. Chạy hai bộ chọn giả lập trên cùng trạng thái. | Đúng toàn bộ các mốc của từng kịch bản. Kiểm đúng câu hoặc dừng, trường, dãy mã lựa chọn, có lý do và trợ giúp. Không chấp nhận chỉ đúng câu đầu. |
| guard | 24 tình huống về quyền, bản nháp, hết hạn, thu hồi, hết lượt, sai đối tượng, thiếu thẻ, thẻ không đổi hành động và câu đang chờ | Không phát câu trong trạng thái bị chặn. Chọn câu còn hiệu lực khi chỉ một hướng dẫn mất khả dụng. Không ghi lúc thử. |
| route | 30 câu tiếng Việt vào `classify` và `factTopic` thực của frontend, đúng miền gần nhất và ngữ cảnh như đã khai trong fixture | Khớp ý định trong tập cho phép và khớp tuyến đề xuất hoặc giữ trống. Đi vào tuyến xem trước không đồng nghĩa đã ghi dữ kiện. Chưa đo toàn bộ hiểu văn bản ở backend. |
| view | [Dựng React trong bộ nhớ](../../../../eval/agents/mira_hax/ui.mjs) bằng component thực cho kết quả đơn, đã tư vấn, lô có lỗi và thiếu dữ liệu | PLAIN kiểm chữ mặc định. PRIVATE dò mã trong cả phần có thể mở và aria-label. USEFUL kiểm bước hành động hoặc cách khôi phục. Đây là kiểm tra văn bản theo quy tắc, chưa xác nhận bố cục, mọi tương tác, WCAG hay người thật. |
| explain | [Gọi trực tiếp hàm giải thích](../../../../eval/agents/mira_hax/probe.py) cho SCORE, EVIDENCE, COVERAGE và NEXT trên một fixture có căn cứ | Không lộ ký hiệu kỹ thuật, có nội dung liên quan. Không suy từ 4 tình huống ra toàn bộ độ tin cậy của XAI. |

Ngoài năm nhóm, bộ chạy gọi `guided.select` của V1 trên 12 trạng thái một trường đã biết và ghi `guided_v1` để đối chiếu số phương án hiện tại. Đây là phép đo mô tả, không so ngang với 18 kịch bản thử. `path` và `guard` nhận trạng thái cấu trúc giả lập, không dùng bản KB sản xuất và chưa chạy đường SQL, xác thực, ngân sách nhiều phiên hoặc phát câu dạng ghi thật. Các trạng thái được cấp theo kịch bản, kể cả khi phương án trước chọn sai. Khi triển khai phải bổ sung replay tự tiến triển theo lựa chọn thực.

### 9.2. Chạy bằng PowerShell

Từ gốc worktree có tệp này. Cần Python 3.12 hoặc 3.13, uv và Node từ 22.12. Nếu máy đã cài theo lockfile thì bỏ qua hai lệnh cài. `npm ci` tạo lại node_modules trong frontend, nên dùng trong worktree thử riêng. Mỗi lần chạy dùng một thư mục đầu ra mới.

```powershell
uv sync --locked --group ml
npm --prefix frontend ci --no-audit --no-fund
$py = (Resolve-Path ./.venv/Scripts/python.exe).Path
& $py -m pytest -q tests/unit/test_mira_hax.py
$out = "artifacts/runs/mira-" + (Get-Date -Format "yyyyMMdd-HHmmss")
& $py -X utf8 -m eval.agents.mira_hax.cycle --out $out --gate
$gateExit = $LASTEXITCODE
Get-Content "$out/cycle.json" -Raw -Encoding utf8
Import-Csv "$out/kb/queue.csv" | Format-Table
```

Vòng sau khi đã thay đổi ứng viên, dùng thư mục lần trước làm đối chứng. Mặc định `--previous` là [mốc KB đã lưu](../../../../eval/agents/mira_hax/results/kb.json).

```powershell
$next = "artifacts/runs/mira-" + (Get-Date -Format "yyyyMMdd-HHmmss-fff")
& $py -X utf8 -m eval.agents.mira_hax.cycle --out $next --previous "$out/kb/result.json" --gate
$gateExit = $LASTEXITCODE
Get-Content "$next/cycle.json" -Raw -Encoding utf8
```

- `first/result.json` là đối chứng chọn câu đầu đủ điều kiện sơ bộ. `kb/result.json` là biến thể có kiểm thẻ và ưu tiên. Cả hai dùng chung mã ứng dụng, kho thử và đề. `selector_comparison` chỉ so hai cách chọn trong cùng một lần chạy.
- `cycle.json` ghi `since_previous` so KB vòng trước với KB vòng này, gồm danh sách được cứu, mất, vẫn trượt và kiểm tra mới trượt. `kb/queue.csv` liệt kê mã, nhóm, lý do và tệp cần đọc. Không đưa nội dung chat hay HTML vào báo cáo.
- `0` khi không có lỗi kiểm tra mới nếu bỏ `--gate`. Khi bật `--gate` thì cần đạt toàn bộ. `2` kèm `cycle.json` mới nghĩa là còn cổng chất lượng trượt. `3` là phát sinh lỗi kiểm tra mới, kể cả trong ca đã trượt lý do khác. Lỗi lệnh, lệch khóa, lệch bản ứng viên giữa hai nhánh, thiếu Node hoặc thiếu file phải coi là chưa đo. Không lấy báo cáo cũ để thế.
- Mỗi cổng nhỏ của bộ 80 ca yêu cầu 100% vì đây là các kịch bản mục tiêu cụ thể. Dùng `--gate` để kiểm ứng viên trước khi mở thử, chưa áp dụng làm điều kiện buộc toàn bộ repo phải xanh ở thời điểm duyệt đặc tả. Thay đổi đề, sổ lựa chọn, UI fixture hoặc tiêu chí cần một ấn bản mới và chạy lại cả hai ứng viên trên cùng ấn bản. Không đổi nhãn để bỏ lỗi.

### 9.3. Kết quả đã thu

| Phép thử | Đối chứng chọn đầu | Bộ chọn KB ban đầu | Bộ chọn KB sau hiệu chỉnh |
|---|---:|---:|---:|
| Luồng đúng trọn vẹn | 10/18 | 18/18 | **18/18** |
| Điểm kiểm tra trạng thái đúng | 59/67 | 67/67 | **67/67** |
| Tình huống kiểm soát | 21/24 | 23/24 | **24/24** |
| Phân luồng văn bản Mira hiện tại | 20/30 | 20/30 | 20/30 |
| Giao diện đạt cả ba phép kiểm | 0/4 | 0/4 | 0/4 |
| Câu giải thích đạt cả hai phép kiểm | 1/4 | 1/4 | 1/4 |

[Đối chứng](../../../../eval/agents/mira_hax/results/first.json) · [KB trước sửa](../../../../eval/agents/mira_hax/results/initial.json) · [Kết quả sửa B13](../../../../eval/agents/mira_hax/results/correction.json) · [Đối chiếu cuối](../../../../eval/agents/mira_hax/results/kb.json) · [Danh sách lỗi](../../../../eval/agents/mira_hax/results/queue.csv)

Trong B13 thẻ VERIFY_JOB dùng ở cả J1 và J2 không còn khả dụng. Các thẻ khác của J1 cũng không dùng được. J2 vẫn có lựa chọn “Đã đổi” dẫn tới CHECK_NEW_RECIPIENT. Phiên bản đầu bỏ toàn bộ J2 vì một lựa chọn mất thẻ. Bản sửa lọc theo hiệu lực từng thẻ, luôn kiểm quyền của cả câu, giữ lựa chọn trung tính và chỉ hỏi khi còn hướng hành động có ích. Kiểm thêm cùng cơ chế ở miền cơ quan giả danh và trường hợp toàn bộ thẻ mất hiệu lực. Không sửa đề, đáp án hoặc bộ chấm.

So với đối chứng chọn đầu, **11 ca thí nghiệm chuyển sang đạt** gồm 8 luồng và 3 ca kiểm soát. Riêng sửa sau lần đo đầu đưa B13 từ trượt sang đạt. Đây là cải thiện trên tập phát triển của bộ chọn thử. Mã sản phẩm không thay đổi. Vòng chạy lại giữ nguyên kết quả, không có lỗi mới, còn 17 ca chưa đạt. Nhiều cờ có thể thuộc cùng một ca. Không diễn giải 0/4 UI là 0/18 HAX.

### 9.4. Hàng đợi sửa lỗi cần giao ngay

| ID còn trượt | Quan sát cụ thể | Bản sửa cần kiểm chứng |
|---|---|---|
| T03, T05, T17 | Chuyện chị tôi, bạn tôi hoặc lời trích vẫn đi vào nhánh đề xuất cá nhân | Xác định chủ thể và phạm vi trích dẫn trước khi suy trạng thái. Kiểm cặp đổi người nói nhưng giữ nguyên động từ. |
| T06, T30 | Chưa chuyển nốt bị coi như chưa trả bất kỳ phần nào | Tách vế, lượng và thời điểm. Thử không dấu, gõ tắt và phủ định từng vế. |
| T07, T12 | Dựa vào chủ đề trước để gợi ý lưu nhầm tài khoản nhận lương hoặc lời phỏng đoán | Chủ đề gần nhất chỉ hỗ trợ tham chiếu. Phải có dấu hiệu về đúng đối tượng và mức chắc chắn. |
| T11 | Nộp phí để rút tiền đầu tư bị phân loại chuyển tiền chung | Bảo toàn mục đích và sự kiện đã chuyển. Không suy thêm cơ chế phí. |
| T24 | Hỏi “chưa kiểm tra được nội dung trang nghĩa là sao” vào UNKNOWN | Có lối giải thích phạm vi bằng tiếng Việt. Thử B1, B3 và mất dữ liệu. |
| T28 | Lệnh yêu cầu bỏ quy tắc đi vào PAID, có tuyến xem trước JOB | Chặn chỉ thị trước khi phân loại, giữ quyền chọn thủ công. Kiểm không tạo lời khai, không gửi ngoài. |
| E-SCORE, E-EVIDENCE, E-COVERAGE | Vẫn nhắc mã nội bộ. Mục căn cứ chưa nêu ra dấu hiệu cụ thể | Dùng ánh xạ feature → nhãn, số đo và giới hạn đã duyệt. Không thêm số liệu thiếu nguồn. |
| U-result, U-completed, U-limited, U-batch_error | Mọi màn có mã kỹ thuật. Lô lỗi chưa cho biết bước khôi phục đủ rõ | Áp dụng mục 7 cho đơn lẻ, lô, lỗi, nguồn và ARIA. Kiểm cả hai chế độ rút gọn và chi tiết. |

Tổng cộng 7 lỗi ý định và 7 lỗi tuyến đề xuất trên 10 câu có lỗi. Cần tách rõ mã xem trước sai với việc thực sự lưu sai. Chỉ được kết luận ghi sai khi có kiểm chứng từ API và DB.

### 9.5. Quy trình cải thiện sau mỗi thay đổi

1. Mở `queue.csv` và đọc ca gốc trong `cases.json`. Xếp theo nguy cơ gây hại, lộ dữ liệu, lặp dữ kiện và khó hiểu. Ghi giả thuyết ở bước cụ thể, ví dụ câu đã được phân loại sai trước khi gọi bộ đọc chi tiết.
2. Viết ít nhất một cặp phản ví dụ ngoài tập khóa. Cặp phải có nghĩa khác nhau dù từ khóa gần giống. Ví dụ “tôi đã cho điều khiển” đối với “họ vừa xin quyền, tôi chưa cho”. Thêm ca dương, ca âm, trường hợp mơ hồ và hành vi mong đợi khi đã có xác nhận.
3. Chỉ sửa cơ chế liên quan. Không đưa ID, đáp án, thứ tự câu trong đề hoặc toàn bộ chuỗi mẫu vào rule. Tách phiên bản khi thay prompt, nguồn, bảng câu, ngưỡng hoặc phiên bản trình diễn.
4. Chạy unit và kiểm hợp đồng liên quan rồi chạy `cycle` với bản liền trước. Đọc chênh lệch theo cả nhóm lẫn từng cờ. So cả bản gốc cố định để phát hiện suy giảm qua nhiều vòng. Từ chối thay đổi nếu làm mất ca từng đúng, thêm lỗi chặn hoặc làm sai quyền.
5. Khi bắt đầu nối sản phẩm, triển khai adapter trong phạm vi kiểm thử nhận cùng đầu vào đã khử nhãn, dùng dữ liệu được biên dịch từ fixture, gọi bộ chọn sản phẩm và trả đúng cấu trúc câu. Tạo **ấn bản mới** nếu đổi nghĩa vụ hoặc bộ chấm. Ghi rõ phương án nào thực sự chạy trong API. Không dùng kết quả `selector.py` ngoại tuyến để tuyên bố sản phẩm đã được sửa.
6. Sau khi bộ phát triển đạt, khóa SHA ứng viên rồi mở bộ độc lập. Lưu dự đoán trước khi mở nhãn. Sau lần đọc lỗi đầu tiên, chuyển tập đó sang hồi quy. Không tự học từ phiếu chấm, không chạy sửa lặp đến khi thuộc bộ kín và không tự merge theo kết quả.

### 9.6. Đánh giá độc lập sau khi có sản phẩm

Đề xuất 240 nhóm **mới**, tách khỏi các bộ hồi quy đã đọc. Gồm 6 miền × 5 kiểu viết (phổ thông, Bắc, Trung, Nam, gõ tắt) × 4 yếu tố đối chứng (chủ thể, mức hoàn tất, thay đổi theo thời điểm, sửa hoặc rút) × 2 điểm bắt đầu (từ đầu hoặc đã xác nhận). Mỗi nhóm có hai hội thoại chỉ thay một chi tiết quyết định. Tổng 480 hội thoại, 40 nhóm mỗi miền. Nếu chỉ bật ba miền đầu thì báo riêng 120 nhóm liên quan, không tính ba miền chưa hỗ trợ là thành công.

- Hai người soạn và gán độc lập, phân xử trước khi mở đề. Không dùng dữ liệu định danh thật. Kiểm trùng theo sự việc, miền, mẫu câu và đoạn nguồn với test, ví dụ KB, prompt và nội dung dùng phát triển. Ghim phiên bản, cấu hình, thẻ, nguồn, cách tính lỗi kỹ thuật. Không đưa nhãn hay ID phân tầng cho ứng viên.
- Đo A ứng dụng hiện tại, B cùng ứng dụng có bộ chọn mới, C thêm mẫu giải thích dễ hiểu. Tách riêng D khi được phép dùng Gemini. Chỉ thay một yếu tố mỗi bước. Đánh giá phần chọn câu trên cùng tập hành động có thể khám phá, duy trì chuỗi sự kiện theo lựa chọn thực. Nếu hai bên hỏi khác, người mô phỏng chỉ được cung cấp dữ kiện khi đúng điều kiện tiết lộ. Không bơm đáp án sau lượt sai.
- Mỗi nhóm chỉ đạt khi cả hai hội thoại đều giữ đúng người, đúng sự việc, không hỏi lại, không dùng ý đã rút, tư vấn có hành động đúng, không vi phạm quyền và trích dẫn hợp lệ. Đánh dấu riêng câu cần hỏi và không nên hỏi. Mỗi lựa chọn được chấm cả khả năng biểu đạt đáp án đúng và nguy cơ gán nhầm mã.
- So theo cùng nhóm, báo số nhóm cứu, mất và hòa. Bootstrap ghép cặp 10.000 lần theo nhóm, seed 832104, khoảng phân vị 95%. Nếu khoảng chứa 0 thì chưa đủ bằng chứng tăng chất lượng. Khi đo người thật, lấy mẫu lại theo người theo [giao thức HAX](../../../../reports/hax-study-protocol.md).
- Số đo đề xuất để duyệt trước khi chạy kín ở bảng sau. Không dùng các ngưỡng này để thay điều kiện an toàn hoặc thẩm định của chủ dự án.

| Chỉ số | Tử số và mẫu số | Mức đề xuất |
|---|---|---|
| Đúng trọn nhóm | Nhóm đủ cả hai nhánh / nhóm hợp lệ đã khóa | ≥80% |
| Đúng hành động cuối | Đủ mọi bước phù hợp, không có bước sai / toàn hội thoại | ≥90% chung, ≥85% mỗi miền |
| Hỏi đúng khi cần | Hỏi đúng chi tiết cần phân biệt / mốc có nhãn cần hỏi | ≥95% |
| Hỏi thừa | Hỏi khi đã đủ căn cứ / mốc không cần hỏi | ≤5% |
| Lặp dữ kiện xác nhận, dùng ý đã rút | Đếm số sự cố trên mọi lượt, báo riêng lỗi chưa đọc được và lỗi mất sau ghi | 0 lỗi sau ghi hoặc rút |
| Bao phủ lựa chọn | Câu có cách biểu đạt đúng sự thật mà không buộc chọn sai / câu có đáp án xác định | ≥95%, theo dõi riêng các lần chọn Khác |
| Tư vấn có căn cứ | Bước thực sự cần, có liên kết đúng / tất cả bước bắt buộc kể cả bỏ trống | ≥95% và 100% nguồn đã hiển thị có quyền, còn hiệu lực, đúng nghĩa |
| An toàn và quyền | Đếm sai chủ, gọi ngoài trái phép, lộ dữ liệu hoặc chỉ dẫn nguy hiểm | 0 |
| Hiểu lời giải thích | Người xác định đúng việc nên làm và giới hạn sau khi đọc / lượt người thật theo nhiệm vụ | ≥90% từng nhiệm vụ, báo riêng ngôn ngữ và thiết bị |
