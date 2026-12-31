# Chạy V1 trên máy Windows

[Bản INVEST, RECOVERY và trace](../p0-financial-report.md) · [Bản JOB và B1](../p0-job-report.md) · [Cụm cổng 19443](#hồi-quy-job-và-phép-thử-tải-từng-người) · [Đặc tả kết nối](../spec.md) · [Báo cáo P0 trước](../p0-guided-report.md) · [Kết quả hệ thống](../p0-guided-evidence.json) · [Kết quả HTTPS](../p0-guided-live.json)

## Mira trong quy trình kiểm chứng

[Mở giao diện tích hợp](open-mira-chat.cmd) dùng hồ sơ riêng trên cổng 20443. Xem [các bước kiểm thử và cách quản lý dữ liệu](../mira-flow.md). Cụm này có tài khoản, dữ liệu tổng hợp và sổ gửi riêng.

## Mira trên V1 đã cài

Dùng [Mở Mira](open-mira.cmd) trong bản đã lắp để khởi động dịch vụ và đăng nhập Chromium với tài khoản thử `member`. Cần có môi trường Python, frontend, Chromium, tài khoản và mô hình replay đã cài. Cổng 15178 chỉ chạy Workbench minh họa. [Kết quả kiểm tra Mira](../mira-e2e.md).

Để cập nhật, dùng cây mã có cả giao diện Mira và bản sửa độ phủ HTML B3. Dừng bản cũ trước khi đổi mã API hoặc đường dẫn kho nguồn. Lắp lại theo [hướng dẫn V1](../README.md). Lệnh `start` giữ lại các tiến trình đã chạy. Với V1 đã khởi tạo, chỉ cần cài kho nguồn một lần. Đặt `$archive` trỏ tới thư mục riêng chứa 29 tệp HTML nén đã ghim.

```powershell
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry install-review --archive $archive
& $py $entry build
& $py $entry start
& $py $entry status
& $py $entry e2e
node v1/runtime/mira-check.mjs open
```

`install-review` kiểm 29 tệp, 12 mục và 24 bước trước khi đưa bản sao vào `%LOCALAPPDATA%\PhisingLenAI\v1-stack\review-sources`. Kho có sẵn được kiểm lại và giữ nguyên. Nếu chưa cài, V1 tìm trong `data/raw/agent-vn/v1-sources` của worktree. Khi `ui_matches` sai sau khi thay giao diện riêng, dùng `build` để đồng bộ lại trang vào và bản ghép.

Chạy `e2e` khi mọi mục trong `status` đã đạt và Gemini đã tắt. Lệnh tạo lịch sử tổng hợp, kiểm thử quyền và kho nguồn, cấp phiếu đọc trace 5 phút rồi thu hồi, gửi và duyệt một góp ý thử, xóa phần xác minh và lượt thử tương ứng. Một số lượt phân tích khác vẫn còn trong lịch sử. Lệnh `open` của Mira giữ cửa sổ Chromium cho đến khi đóng thẻ. Dùng lệnh `open` của stack bên dưới để đăng nhập thủ công.

## Mở bản đã cài

Chạy từ gốc bản V1 đã lắp. Bản trên máy này dùng `%LOCALAPPDATA%\PhisingLenAI\v1-stack`. Chỉ dùng dữ liệu tổng hợp. Hai mô hình B1, B3 chỉ được phép chạy replay. Không nhập thông tin cá nhân, khóa, mật khẩu thật hoặc HTML của người dùng.

```powershell
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry status
& $py $entry open
```

- Nếu máy vừa khởi động lại, dùng `& $py $entry start` rồi kiểm tra `status`. Muốn mở quản trị, dùng `& $py $entry admin`. Hai lệnh mở trình duyệt kết thúc khi đóng cửa sổ.
- Tài khoản thử được tạo riêng trên từng máy. Xem `logins.json` trong thư mục riêng nói trên. `member` và `second` có quyền người dùng. `support` xem giám sát. `audit` xem kiểm toán. `editor`, `review`, `release` đảm nhiệm ba bước quản lý KB. Cùng chủ máy quản lý các tài khoản thử này, nên chưa có phê duyệt độc lập của con người.
- Dùng `open` hoặc `admin` để Chromium tin đúng khóa chứng thư của máy thử trong một hồ sơ tạm. Không cài CA vào Windows. Trình duyệt thông thường có thể báo chứng thư tự ký khi truy cập trực tiếp. Thời hạn chứng thư là 60 ngày.
- Dừng bằng `& $py $entry stop`. Lệnh dừng các tiến trình đã lưu đúng PID và thời điểm tạo, sau đó đóng cụm PostgreSQL riêng. Dữ liệu và tài khoản vẫn ở trên đĩa. Không đưa thư mục riêng, log, tệp sao lưu hoặc ảnh phiên thật vào Git.
- Thử giao diện theo đường `probe` trong [bài HTTPS](probe.mjs). Mở một URL trong `models/reference.json` có tuyến VERIFY. Chọn **Bắt đầu xác minh**, **Bổ sung hoặc rút dữ kiện**, **Tuyển dụng**. Thử “Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.”, “Đính chính, tôi chưa chuyển tiền cọc.”, “Xin xóa phần tiền đặt cọc đã chuyển.”. Xem kỹ mã và xác nhận từng lượt. Quyền xem trace chi tiết cần phiếu từ bàn cấp quyền riêng. `probe` tự cấp phiếu thử ngắn hạn và thu hồi khi kết thúc.

## Cài mới trên máy thử trống

Đọc [bản ghim và cách tạo ứng dụng](../README.md) để lắp mã nguồn, cài Python, frontend và đúng Chromium trước. Cần PostgreSQL 15 trong `%ProgramFiles%\PostgreSQL\15\bin`, Node 22.19 và Python 3.12. Dùng `$models` trỏ đến thư mục replay 016 có đủ hai gói nghiên cứu cùng `calibration.json`, `reference.json`. Không chạy `init` vào thư mục đã có dữ liệu.

```powershell
Push-Location -LiteralPath v1/runtime
npm ci --ignore-scripts
Pop-Location
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry init --models $models
& $py $entry install-review --archive $archive
uv pip install --target artifacts/runs/p0/compiler ziglang==0.13.0
& $py $entry compile
& $py $entry bootstrap
& $py $entry status
```

Hai dòng cài Zig và biên dịch là tùy chọn. Nếu chưa biên dịch, đường NumPy được giữ nguyên. Khi đã bật, bản chạy kiểm SHA-256 của tệp C và thư viện. Dừng trước khi biên dịch lại. `bootstrap` dùng trình duyệt đăng nhập qua OIDC, tạo bản KB thử khi môi trường chưa có phiên bản hiện hành và làm nóng cả hai tiến trình API. Khi chạy lại, yêu cầu khớp bản đã cấp. Nếu đã có một bản khác, công cụ dừng. Không thay đổi con trỏ phát hành hiện hữu. Khi thay mã, dừng, lắp lại, chạy `build` rồi `start`.

| Cổng trên 127.0.0.1 | Vai trò | Cách kiểm |
|---|---|---|
| 18443 | React đã build, TLS, proxy cùng nguồn, luân phiên hai API | `open`, `admin` và `probe` |
| 18444 | Issuer OIDC nội bộ, code và PKCE, ký RS256, lưu phiên trong SQLite | Đăng nhập qua trang của issuer, kiểm issuer, audience, client và API từ chối sai quyền |
| 18445, 18446 và tùy chọn 18448–18451 | Hai đến sáu tiến trình Uvicorn, HTTP nội bộ, cùng DB và kho snapshot | `status` đọc readiness riêng, `probe` đọc lại từ gateway |
| 18447 | PostgreSQL riêng, SCRAM, schema 0012 | Kiểm thư mục dữ liệu, revision và heartbeat |

`webapp` phục vụ HTTP. `observer` thu số liệu mỗi 30 giây. `cleaner` xử lý hết hạn, xóa lịch sử và hàng đợi. `archiver` chỉ có quyền trên các cột cần cho việc dọn snapshot. `editorial` chạy tạo đề xuất thẻ và kiểm lịch nguồn. Vòng bảo trì chạy khi khởi động và mỗi 15 phút, thử lại sau 60 giây nếu lỗi. Danh sách cho phép thu thập công khai đang rỗng. `status` kiểm phiên bản build, trạng thái API, issuer, DB, heartbeat dưới 90 giây và kết quả bảo trì gần nhất. Khi lập cụm mới, cần chờ vòng bảo trì đầu hoàn thành.

## Kiểm thử vận hành

```powershell
& $py $entry probe
& $py $entry capacity
& $py $entry restore
```

1. `probe` tạo dữ liệu kiểm thử mới qua HTTPS. Có kiểm quyền chéo, xem trước, ghi lại, nguồn khớp mã, tình huống không chắc, trace, audit, thu hồi phiếu và kiểm dấu thử trong bốn bảng. Tệp `probe.json` chỉ chứa số đếm và mã.
2. `capacity` ghi kết quả theo số tiến trình vào `capacity-N.json`. Khi chạy cục bộ, lệnh `& $py $entry scale --workers 4` chuyển cụm đang chạy sang bốn tiến trình. Có thể chọn 2, 4, 6 trên cùng máy. Gateway tạm dừng trong lúc đổi số tiến trình. Tránh đổi khi đang có phiên thao tác. Phép đo dùng tài khoản thử, mỗi mô hình làm nóng 12 lượt, sau đó chạy lần lượt 60 yêu cầu ở mức 1, 10 và 30 đồng thời. Đo từ client tới hết phản hồi qua HTTPS. Mỗi yêu cầu có khóa mới. Kiểm đủ 60 assessment khác nhau và sai số P1 tối đa 0,000001 ở từng mức. Ghi thêm thời gian của 192 trace B1 tính cả khởi động. Không dùng lúc người khác đang thử nghiệm trên cùng máy.
3. `restore` chạy bảo trì, dùng `pg_dump` và `pg_restore` trên database tạm có tên ngẫu nhiên cùng cụm. Chạy lúc không có người thao tác. So hai DB, đọc lại từng đối tượng qua hàm kiểm digest, nạp hai bundle, kiểm nguồn KB và số dòng trace, audit, ngữ cảnh, tư vấn. Kiểm lại tệp nghiên cứu và digest sổ giữ chỗ, sổ nhận kết quả Gemini. Sau khi so khớp, bản sao nhận hai tín hiệu P0 trùng, kiểm còn một incident. Thêm sai lệch trong bản sao và yêu cầu cổng phục hồi chặn. Kết thúc sẽ xóa riêng DB cùng thư mục tạm của lần thử. Không có bản sao dự phòng lưu ngoài máy. SQLite của issuer, khóa ký và bí mật không nằm trong bài phục hồi.
4. `maintain` chạy ngay một vòng bảo trì theo chính sách thời hạn. `work.json` ghi số bản đã áp dụng, sự kiện cũ bị bỏ qua, lỗi và số chờ. Xem `observer.log` trong thư mục riêng để chẩn đoán. Khi thiếu mẫu hoặc không có chi phí thực, giữ trạng thái `INSUFFICIENT`.

Các lệnh trên chỉ dành cho cụm thử được tạo bởi [stack.py](stack.py). Lệnh `start` từ trạng thái đã dừng chạy cục bộ. Lệnh `start-gemini` đọc khóa nhà cung cấp. Hồ sơ Mira còn hỗ trợ `start-mira` để dùng khóa của worktree khi khởi động nguội. Cần cấu hình môi trường đích riêng, quy trình duyệt nguồn và mô hình phù hợp trước khi triển khai bên ngoài máy.

## Lưu bằng chứng

Dùng [trình tổng hợp kiểm thử](../receipts.py) với bốn thư mục `api` PG16, `api` PG18, `browser` và `xai`, thêm `--out v1/p0-evidence.json` để giữ bằng chứng cũ. [Trình tổng hợp hạ tầng](proof.py) đọc các kết quả `probe`, `restore`, `capacity` của ba cấu hình trong hồ sơ máy. Chạy thêm `v1/verify.py burst` với cùng các tham số như `api` ở [hướng dẫn ghép](../README.md). Thu lần lượt ba thư mục của đường NumPy PG18, native PG18, native PG16, rồi truyền theo đúng thứ tự cho `v1/runtime/proof.py`. Mỗi lượt phải có `suite.json` báo đạt và đủ sáu tải phân tích cộng một tải SUPPORT.

Để bật thử native cho `verify.py`, đặt `PLA_REPLAY_TREES` thành đường dẫn tuyệt đối tới `trees.dll` đã biên dịch trong hồ sơ máy, `PLA_REPLAY_SHA256` bằng trường `module` của `native.json` cùng hồ sơ. Chỉ dùng thư viện do chính máy biên dịch từ [trees.c](trees.c). Mở PowerShell mới không có hai biến này khi đo đường NumPy. `stack.py` đọc hai giá trị từ cấu hình riêng, không cần đặt biến thủ công khi mở ứng dụng.

## Kiểm tra Gemini và nguồn RAG

### Đầu vào riêng của V1

- Worktree thử nghiệm này đã có `data/raw/agent-vn/v1-sources/`, gồm các tệp `<mã nguồn>.html.gz`. Đây là dữ liệu máy cục bộ được Git bỏ qua. Khi tái lập trên máy được phép sử dụng bản lưu, chép đúng 16 tệp A01–A16 từ kho vn5-sources, 6 tệp VN81 từ vn81-sources và 7 tệp theo [manifest bổ sung](../overlay/src/phisinglenai/agents/v1_review.json). Không tự thay bằng trang tải lại. Nội dung thay đổi cần bản mới được kiểm tra. Bản sao của kho chỉ được dùng để đối chiếu. Không đặt trong thư mục web.
- Cần có hai đối tượng Git `32b8faa59da048ebacffa666d399790c35f1a0cf` và `23dcd5a71ec0c7dac19531d7ca630dfa03164b1b` để kiểm bộ hồi quy lịch sử. [Trình đo ba truy vấn](measure.py) dùng bản ghim LATENCY của trình lắp.
- `status` nay kiểm cả `queue.json`. Sau khi mở cụm lần đầu cần chờ heartbeat đầu của worker hàng đợi và bảo trì. `queue.log` chứa số lượng đã áp dụng, revision cũ, số lỗi và số còn chờ.

### Chạy phiên có nhà cung cấp

Cụm đang phục vụ không đổi cấu hình khi gõ `start` lần nữa. Để đổi chế độ, dừng cụm thử rồi bật lại trong khoảng không có người thao tác. `start-gemini` nhận `GEMINI_API_KEY` từ môi trường tiến trình, sau đó xét `.env` ở gốc worktree nếu dùng hồ sơ Mira, cuối cùng mới hỏi bằng ô nhập ẩn. Không đưa khóa vào dòng lệnh, tệp trong repo, trình duyệt hay tin nhắn. Chỉ các API nhận biến nhà cung cấp. `api-profile.json` lưu cờ bật tắt, không lưu khóa. Đổi số tiến trình ở chế độ Gemini bằng `stop` rồi `start-gemini --workers 2`, 4 hoặc 6 để giữ cùng cấu hình. Sau khi dừng, `start` khởi động lại ở chế độ cục bộ.

```powershell
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry stop
& $py $entry start-gemini --workers 2
& $py $entry status
& $py $entry open
```

Trong **Tùy chọn**, bật **Cho phép diễn giải bên ngoài**. Trong **Kiểm tra liên kết**, nhập URL tổng hợp có tuyến VERIFY kèm chứng cứ và đánh dấu **Yêu cầu diễn giải ngoài cho lượt này**. Bắt đầu xác minh, trả lời và xác nhận. Khi không có mẫu và đủ điều kiện, mục **Diễn giải theo dữ kiện** hiện hướng dẫn kèm mã E-ID. Tắt đồng ý sau khi thử. Với tài khoản quản trị phù hợp, mở **Nguồn dữ liệu → Đối chiếu nguồn RAG → Kiểm tra bản lưu**.

### Đo và đối soát

`gemini-probe` thực hiện một lần gửi có thể tính phí với mẫu tổng hợp. Dùng tài khoản thử `member` có đồng ý đang tắt, không chạy hai phép thử đồng thời. Nếu đã có lần gửi, đọc ledger trước khi bắt đầu một phép thử mới. Lệnh `probe` kiểm tra đường cục bộ và chênh lệch sổ gửi. Mọi phép đo sau đây chạy từ gốc worktree sau khi đã lắp và khởi động.

```powershell
& $py $entry gemini-probe
& $py v1/runtime/rag_check.py
& $py v1/runtime/rag_replay.py
& $py v1/runtime/measure.py
& $py $entry capacity
& $py $entry probe
& $py $entry restore
& $py $entry status
```

Để đối chiếu bản cũ ở commit `6e3eadf59965`, dùng [receipts.py](../receipts.py) với `--out v1/p0-app-evidence.json` trước khi chạy [application_proof.py](application_proof.py). Truyền hai thư mục burst đã đạt của PG18 theo thứ tự bản trước và hiện tại. Có thể thêm `--additional` rồi danh sách bản sao `capacity-2.json` của các lượt đo bổ sung. Chỉ tổng hợp trên cụm thử biệt lập đã đối chiếu đủ số lần gửi và nhận. Kết quả được ghi vào `v1/p0-live-evidence.json`. [proof.py](proof.py) dành cho so sánh ba cấu hình 2, 4 và 6 worker, không dùng để thay số đo của lần này.

## Bản có câu hỏi theo dữ kiện

[Hợp đồng](../spec.md) · [Biên bản](../p0-guided-report.md) · [Bộ thử HTTPS](probe.mjs) · [Tổng hợp tải](latency_summary.py)

Luôn lắp trước bằng `python v1/assemble.py` từ gốc nhánh. Dịch vụ đang chạy không tự nạp Python mới. Chỉ trên cụm replay riêng, dùng `stop` rồi `bootstrap` khi cần nạp KB thử. Lệnh này chỉ cho tạo mới trên cấu hình rỗng hoặc chuyển từ đúng hash của KB thử cũ với con trỏ có epoch. Nó sử dụng các tài khoản thử khác vai trò. Không dùng lệnh này trên cụm dùng chung. Với bản đã cài chỉ cần `status` hoặc `start`. Khi đổi cấu hình Gemini cần dừng toàn cụm riêng rồi `start-gemini --workers 6` và nhập khóa ẩn. Cụm hiện dùng tám kết nối mỗi API và khởi tạo trước khi sẵn sàng.

### Kiểm tải

Chạy từng phép thử riêng, không để bộ khác dùng cùng tài khoản, đẩy thêm tư vấn hoặc làm thay đổi sổ gọi trong lúc đo. Lưu tệp kết quả bên ngoài Git ngay sau từng lượt vì lần sau có thể ghi đè. `probe` và `capacity` không được tăng sổ gửi. Các lệnh `gemini-*` gọi thật và có thể phát sinh phí. Chỉ dùng với sự cho phép và ngân sách phù hợp. Tệp `gemini-load.json` có kết quả từng đợt. `capacity-6.json` ghi một lượt HTTPS trên sáu API. Không đưa tệp đăng nhập, khóa, log thô hoặc dữ liệu phiên vào Git.

```powershell
& $py $entry probe
& $py $entry capacity
& $py v1/runtime/guided_eval.py
& $py v1/runtime/live_waits.py
& $py $entry gemini-load
& $py $entry gemini-load --parallel 10
& $py $entry gemini-probe
& $py $entry gemini-load --parallel 30
& $py v1/runtime/rag_check.py
& $py v1/runtime/rag_replay.py
& $py $entry restore
```

Đợt mặc định dùng 1, 1, 2, 2, 4, 4 phiên. Hai mức tùy chọn mỗi mức chỉ tạo một đợt. Không cộng lượt hủy trước gửi vào chi phí hoặc kết quả thành công của nhà cung cấp. Theo dõi riêng số yêu cầu được giải thích, số hướng dẫn chung và thời gian chờ theo loại. Mức 30 cố ý vượt số chỗ đồng thời của sáu API. Chạy trên tài khoản thử đang tắt giải thích. Sau lỗi phải kiểm tùy chọn đã tắt và đối chiếu sổ trước khi thử lại.

Để đo thống kê truy vấn riêng, lưu kết quả `waits-6.json` lần đầu, chạy [plan_stats.py](plan_stats.py) rồi chạy lại `live_waits.py`. Bước này chỉ chạy ANALYZE trên bảng cục bộ chưa có thống kê. Tệp `plan-statistics.json` ghi cặp trước/sau khi có cập nhật. Có thể truyền `--initial-waits` kèm bản lưu lần đầu khi tổng hợp.

Bài `capacity --warm-sockets` mở trước số kết nối tương ứng bằng GET health. Ghi riêng kết quả này, không dùng thay bài mặc định. Với cùng tài khoản thử, giữ trong hạn mức 1.200 yêu cầu mỗi phút và tách thời gian chạy giữa các đợt nếu cần. Trước mỗi bài tải, chương trình kiểm hạn mức tài khoản thử bằng đồng hồ DB. Nếu thiếu chỗ cho cả bài thì chờ một cửa sổ mới, không tăng hạn mức, không thử lại POST đã gửi. Không tính phần chờ trước bài vào p95. Đối chiếu `fresh` và `reused` theo số yêu cầu, thời gian từ trước khi gửi đến khi ghi xong và từ lúc ghi xong đến khi nhận header. Không cộng p95 của từng đoạn để tính p95 toàn tuyến. Mỗi kết quả vẫn tính tới lúc đọc hết JSON.

[Kiểm thời gian phía server](latency_summary.py) ghép từng lượt tải HTTPS với một đoạn 192 trace B1 có đủ các mốc và khớp thời gian trung bình. Chạy tổng hợp khi dữ liệu còn trong 5.000 lượt B1 gần nhất. [Lấy mẫu chờ ở PG15](live_waits.py) dùng một bài B1 riêng, ghi số lần quan sát, nhóm lệnh và tuổi trạng thái, không xuất nội dung câu lệnh. Ghi riêng bài này để chi phí đo không lẫn vào các lượt mặc định.

### PostgreSQL dùng một lần

Đặt `PLA_TEST_WORKERS=6`, `PLA_TEST_POOL=8`, `PLA_PREFILL=1` và `PLA_DISTINCT_USERS=1` trong tiến trình PowerShell chạy `v1/verify.py api` hoặc `burst` cùng tham số `--pg-bin` và `--replay` trong hướng dẫn lắp. Dùng đúng mô-đun đã biên dịch và hash trong `native.json` theo hướng dẫn ở trên. Mỗi lượt chấm 30 danh tính thử phân bố trong 60 yêu cầu. Không mặc định rằng mọi danh tính đều hoạt động cùng một thời điểm.

Bật thêm `PLA_PROFILE_B1=1` cho lượt riêng để thu các khoảng thời gian lồng nhau trong từng API và lấy mẫu trạng thái PostgreSQL. Thu thập có chi phí. Không cộng tổng các khoảng hoặc dùng nhóm này để chứng nhận SLO. Tắt đo chi tiết khi kiểm lại tải. Bộ kiểm thử giới hạn số luồng BLAS cho mỗi tiến trình giống cấu hình cụm. Cần đủ bộ nhớ cho trình duyệt, sáu API, cơ sở dữ liệu và các tiến trình thử tạm thời.

Dùng `v1/receipts.py` với bốn thư mục kết quả PG16, PG18, browser và XAI cùng `--out v1/p0-guided-evidence.json`. Sau đó dùng `v1/runtime/application_proof.py` với hai thư mục burst PG18, `--guided`, `--profile` kèm các thư mục đo chi tiết, `--loads` kèm hai bản lưu tải mặc định và tải 10, `--additional` kèm các tệp HTTPS bổ sung. Tải 30 và lượt HTTPS cuối được đọc từ thư mục riêng của dịch vụ. Bộ tổng hợp kiểm đối chiếu bản lắp, sổ gửi, kết quả giao diện, quyền truy cập và bản phục hồi rồi ghi `v1/p0-guided-live.json`.

## Hồi quy JOB và phép thử tải từng người

Xem [đặc tả](../spec.md) và [kết quả](../p0-job-report.md). Đợt kiểm này sử dụng cụm riêng để không thay đổi cụm đang chạy trên 18443. Đặt `$env:PLA_V1_JOB_STACK = '1'` trước mọi lệnh `stack.py`, kiểm RAG và tổng hợp. Địa chỉ riêng là [https://127.0.0.1:19443](https://127.0.0.1:19443), DB ở 19447, dữ liệu trong `%LOCALAPPDATA%/PhisingLenAI/v1-job`. Bỏ biến để trở về cụm mặc định. Không chép khóa, tài khoản, phiên đăng nhập hoặc tệp dữ liệu PostgreSQL giữa hai cụm. Dùng `init --models` và bản mô hình đã kiểm hash nếu chưa có cụm riêng. Dùng `compile` hoặc mô-đun native đã đối chiếu cả nguồn và tệp nhị phân. Chỉ `bootstrap` với cơ sở dữ liệu tạm mới hoặc bản KB thử được phép cập nhật. Sau đó chạy `scale --workers 6`. Khi hết nhu cầu, dùng `stop` trong chính môi trường có biến trên.

Dùng thư mục gốc của worktree V1. Giữ đúng mô-đun native, replay và biến môi trường của mục trên. Chọn vị trí lưu bằng `--evidence-dir` nếu muốn tách tệp đo khỏi ổ mã nguồn. Dữ liệu của mỗi lượt nằm trong thư mục con độc lập. Không ghi đường dẫn bí mật, câu bổ sung hoặc danh tính vào báo cáo.

```powershell
$py = 'artifacts/runs/app/.venv/Scripts/python.exe'
$env:PYTHONPATH = (Resolve-Path 'artifacts/runs/app/src').Path
$env:PLA_PREFILL = '1'
$env:PLA_DISTINCT_USERS = '1'
$env:PLA_TEST_WORKERS = '6'
$env:PLA_TEST_POOL = '8'
$env:PLA_REPLAY_POOL = '1'
$env:PLA_V1_JOB_STACK = '1'
$checks = Join-Path $env:LOCALAPPDATA 'PhisingLenAI/v1-job/job-checks'
& $py v1/runtime/guided_eval.py
& $py v1/runtime/job_eval.py
& $py v1/runtime/job_replay.py
& $py v1/runtime/test_job_proof.py
$env:PLA_STEADY_GENERIC = '0'
$env:PLA_STEADY_TLS = '0'
& $py v1/verify.py steady --pg-bin $pg18 --replay $replay --evidence-dir $checks
if ($LASTEXITCODE) { throw 'Kiểm tra lại thư mục Evidence của lượt HTTP' }
$env:PLA_STEADY_TLS = '1'
& $py v1/verify.py steady --pg-bin $pg18 --replay $replay --evidence-dir $checks
if ($LASTEXITCODE) { throw 'Kiểm tra lại thư mục Evidence của lượt HTTPS' }
$env:PLA_STEADY_TLS = '0'
```

- `$pg18` là thư mục bin chứa PostgreSQL 18. `$replay` là thư mục cha của `reference.json` và hai bộ mô hình. Chạy `api` lần lượt trên PG16 và 18, `browser` trên PG16, `xai` và `burst` trên PG18 như phần trước. Dùng `PLA_PROFILE_B1=1` cho lượt chẩn đoán riêng. Phép đo `steady` khởi động từng tiến trình và chỉ bắt đầu sau khi đủ sáu API. Mỗi người dùng một kết nối và có tối đa một yêu cầu đang xử lý. Đo cả lượt đầu, không thử lại POST. Lượt HTTP dùng PG tạm với `-F`. Lượt `PLA_STEADY_TLS=1` khởi động [gateway](edge.mjs) và DB riêng có `fsync`, `synchronous_commit` bật. Chứng chỉ cục bộ chỉ tồn tại trong lúc đo. Dùng danh tính từ fixture đã xác thực. Không tính thời gian đăng nhập trong p95. Kết quả HTTPS cùng tài khoản trên PG15 lưu riêng.
- Chẩn đoán tùy chọn cho `steady` trên cụm tạm gồm `PLA_STEADY_GENERIC=1` để thử kế hoạch SQL chung hoặc `PLA_TEST_WORKERS=10` với `PLA_TEST_POOL=4` để thử cách chia tài nguyên. Mỗi thay đổi đo một lượt riêng, sau đó trả lại mặc định. Bộ chấm không cho dùng hai cấu hình này thay các lượt sáu API. Khi lỗi DB, kiểm tệp `db-errors-*.jsonl` bên cạnh `steady.json`. Mỗi dòng chỉ có nhóm bảng, SQLSTATE hoặc `unknown` và cờ mất kết nối.
- Với `PLA_REPLAY_POOL=1` và host chính xác `127.0.0.1`, luôn kiểm tra trạng thái đóng và lỗi ở driver. Chỉ gửi ping khi kết nối được mượn sau ít nhất 250 ms từ lúc kết nối hoặc ping trước. Nếu socket hỏng trong khoảng này, thao tác đầu tiên có thể báo lỗi. Để khôi phục ping mỗi lượt mượn, bỏ biến này khỏi môi trường chạy thử và khỏi tham số `service` của launcher, khởi động lại API. Không áp dụng cho máy đích mặc định.
- Mở cụm bằng `stack.py start` cho đợt không gọi Gemini. Chạy lần lượt `probe`, `rag_check.py`, `rag_replay.py`, `capacity`, sao chép riêng mỗi `capacity-6.json` rồi chạy `restore` khi không còn ghi dữ liệu. So sánh cùng bản lắp, mỗi đợt cách nhau hơn hai giây để tách 192 trace B1. Giữ thư mục có lượt đo PG18 HTTPS trước khi sửa và bản tái hiện sự cố. Lượt burst trước lấy từ hồ sơ đã khóa của đợt JOB.
- Dùng `v1/receipts.py` với bốn thư mục API PG16, PG18, trình duyệt và XAI theo thứ tự, thêm `--out v1/p0-financial-evidence.json`. [Bộ tổng hợp](job_proof.py) luôn nhận burst PG18 mới từ kết quả tích hợp. Truyền thư mục đo `steady` HTTPS của bản JOB ngay trước thay đổi, `--old-faults` cho thư mục tái hiện lỗi ghi trace trên bản cũ, `--after` nếu có lượt bổ sung, `--profile` cho chẩn đoán, `--steady` cho kết nối riêng và `--https` cho các tệp tải PG15. Chạy khi dịch vụ và bộ quan sát còn hoạt động. Tệp kết quả là `v1/p0-financial-live.json`.
- Với `--steady` truyền ít nhất hai thư mục có `suite.json` đạt, gồm HTTP thường và HTTPS bền vững của PG18. Ghi rõ thứ tự các lượt trong báo cáo. Thêm `--incomplete-steady` nếu có thư mục bài cũ dừng trước khi lưu mức bị thiếu trace, có `test.log` ghi so sánh số trace. Đợt mới luôn lưu số đếm trước khi dừng. Không dùng lượt thiếu thay lượt đầy đủ. Đọc `b1_latency` và `incomplete_steady`. Dùng `--require-slo` khi xét phát hành. Mã thoát 2 cho biết p95 có mức ≥ 150 ms hoặc còn lượt thiếu trace. Mã 0 khi bỏ cờ chỉ xác nhận đã tổng hợp được bằng chứng.

## V1 · Kiểm lại 33 lượt INVEST và RECOVERY, B1 và trace

[Đặc tả](../spec.md) · [Báo cáo](../p0-financial-report.md) · [Bảy tình huống lỗi](../overlay/tests/integration/test_v1_trace.py) · [Kiểm tra trình duyệt qua HTTPS](financial_replay.mjs)

Dùng cấu hình ở mục trên. Chọn đúng `PLA_V1_JOB_STACK=1` trong từng cửa sổ PowerShell. Không đưa khóa Gemini vào môi trường thử. `PLA_REPLAY_POOL=1` với PostgreSQL trên 127.0.0.1 bật nhóm lệnh ghi trong replay khi driver hỗ trợ. Đặt `PLA_WIRE_BATCH=0` trước khi chạy máy chủ đo để đối chứng riêng với lệnh tuần tự. Launcher không kế thừa biến tùy ý của shell. Khi cần đổi cấu hình cụm đang phục vụ, truyền biến đó tường minh ở `service` và khởi động lại. Không thay đổi độ bền hoặc hạn chờ của DB.

Cấu hình đo mặc định gồm `PLA_V1_JOB_STACK=1`, `PLA_REPLAY_POOL=1`, `PLA_PREFILL=1`, `PLA_TEST_WORKERS=6`, `PLA_TEST_POOL=8` và `PLA_DISTINCT_USERS=1`. Bật mô-đun native như hướng dẫn phía trên. Cả sáu API replay đều nhận tối đa hai lượt xử lý `POST /analyze` cùng lúc trong mỗi tiến trình. Bắt đầu tính thời gian trace trước khi xếp hàng. Không chiếm lượt xử lý khi chờ tải thân yêu cầu. Sau khi lắp bản mới, chạy `stop` rồi `start` trên cụm thử riêng nếu còn tiến trình của bản cũ. Chỉ khởi động lại đúng cụm thử này. Giữ nguyên bộ kiểm soát truy cập, hạn mức và cơ chế tính thời gian từ client.

Dùng `verify.py api` riêng cho PG16 và PG18, `browser` trên PG16 và `xai` trên PG18. Lệnh `receipts.py` so SHA-256 trong bốn tệp `build.json` với bản đã lắp. Kết quả cũ không có tệp phiên bản được lưu để đọc đối chiếu, không truyền lẫn cho bộ tổng hợp mới. `job_proof.py` kiểm thêm phiên bản khi khởi động API, probe, ca tài chính và tải PG15. Nếu mã thay đổi, cần đo lại.

`verify.py trace` chỉ chạy trên DB mới dùng một lần. Phép thử có tạo trigger tạm, khóa bảng và mô phỏng lỗi sau commit. Không gọi trực tiếp tệp kiểm thử với DSN thật. Cả hai lượt `api` cũng chạy bảy ca này. `--old-faults` cần thư mục kết quả lỗi đo trước sửa. `--steady` cần thư mục từ cả HTTP và HTTPS của cùng bản. `--https` chỉ nhận các tệp PG15 đo trong đợt này. Cờ `--profile` dành cho các lần phân tích tùy chọn. Giữ kết quả trước và sau ở thư mục khác nhau để so sánh.

`financial_cases.py` dùng 33 lượt mà bộ đọc tại `e60e5109eb3e` không đề xuất. Chỉ đưa hai mã ban đầu vào phiên tổng hợp. Câu sửa được xử lý tại worker trên trình duyệt qua pipe cục bộ. Sau khi đọc lại mã từ DB, đối chiếu với nhãn ở tiến trình chấm. Mỗi xác nhận cuối được gửi lặp có chủ đích với cùng request_id để kiểm tính lặp an toàn. Không bật hoặc gửi yêu cầu tới nhà cung cấp. Đợi hạn mức tài khoản thử làm mới nếu vừa chạy nhiều lượt. Không chạy các bài tải hoặc khôi phục song song với bài này.

```powershell
$env:PLA_V1_JOB_STACK = '1'
$env:PYTHONPATH = (Resolve-Path 'artifacts/runs/app/src').Path
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry status
& $py $entry probe
& $py v1/runtime/financial_cases.py
& $py v1/runtime/guided_eval.py
& $py v1/runtime/job_eval.py
& $py v1/runtime/job_replay.py
& $py v1/runtime/rag_check.py
& $py v1/runtime/rag_replay.py
```

Sau mỗi lệnh chỉ tiếp tục nếu lệnh thành công. Mở lại bằng `start` và kiểm `status` nếu máy vừa khởi động. Đợi heartbeat đầu của observer và maintenance. Để tổng hợp, đặt các biến đường dẫn theo thư mục Evidence của từng lần đo. `$before` chỉ lượt HTTPS 30 danh tính trước thay đổi. `$faults` là bài tái hiện lỗi trước thay đổi. `$capacity` là đường dẫn bản sao tệp tải PG15 sau `capacity`. Dùng `restore` sau khi đo và không còn lưu lượng.

```powershell
& $py v1/receipts.py $api16 $api18 $browser $xai --out v1/p0-financial-evidence.json
& $py v1/runtime/job_proof.py $before --old-faults $faults --steady $http $tls --https $capacity --require-slo
```

Bộ chấm giữ `p0-job-evidence.json` và `p0-job-live.json` làm mốc cũ. `--require-slo` trả mã 2 khi có mức p95 chưa đạt hoặc bài thiếu trace được truyền vào. Không dựa vào mã thoát của bài kiểm chức năng để quyết định phát hành.

Để đo tách phần chờ khi chạy `verify.py steady` trên PG18 với HTTPS, đặt `PLA_DIAG_QUEUE=1` cho riêng tiến trình đo. [Bộ đo](../queue_probe.py) bọc hai lần chờ semaphore, kiểm số lần lấy lượt khớp từng cửa sổ rồi xuất `admission.json` trong thư mục Evidence. Sử dụng thời gian trung bình của từng bước. Tệp `resources.json` bổ sung thời gian CPU của sáu API và trạng thái chờ của các phiên PostgreSQL trong DB thử. Một phiên có thể xuất hiện trong nhiều mẫu, không suy ra tỷ lệ thời gian từ số lượt quan sát. Các hàm lồng nhau có thời gian chồng lấp. Tách các tệp tạm theo tiến trình, không đưa chúng vào Git. Bỏ biến này khi đo chính thức. Không truyền lượt chẩn đoán cho `job_proof.py --steady`. [Kết quả đối chứng](../p0-financial-study.json) tách bản thử bên ngoài ứng dụng và phép đo trên bản tích hợp.

## Hàng đợi B1 và nhật ký trace của V1

[Đặc tả](../spec.md) · [Báo cáo](../p0-queue-report.md) · [Bằng chứng](../p0-queue-live.json)

Cụm kiểm thử dùng `PLA_V1_JOB_STACK=1` và thư mục riêng `v1-job`. Sau khi lắp bản mới, khởi động lại bằng launcher để sáu API cùng nhận đường dẫn `PLA_TRACE_SPOOL` trong cụm. Đặt trên đĩa cục bộ, giới hạn quyền truy cập cho tài khoản dịch vụ. Không dùng chung giữa các cụm. Không xóa hoặc ghi đè tệp trong khi khởi động lại. Khi chuyển DB, kiểm tra hết mục chờ trước.

```powershell
$env:PLA_V1_JOB_STACK = '1'
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry status
& $py $entry journal
```

Nếu còn mục chờ, kiểm tra khả năng ghi DB, dung lượng đĩa và quyền thư mục. Theo dõi số mục, tuổi và số lần thử. Cảnh báo khi có mục cách ly, không đọc được tệp hoặc còn tồn từ 90 giây. Kiểm tra các mã `TRACE_JOURNAL_RETRY`, `TRACE_JOURNAL_BLOCKED` và `TRACE_JOURNAL_EXPIRED` trong log vận hành. Đối soát với DB bằng công cụ quản trị được cấp quyền. Không đưa nội dung tệp vào ticket, không sửa bản ghi cách ly bằng tay, không phát lại POST của người dùng. Chỉ xác nhận đã phục hồi khi hàng đợi hết và đã kiểm tra các mốc gốc.

### Diễn tập, đo tải và chấm

Dùng cùng thư mục replay, DLL, mã kiểm và biến môi trường như bài kiểm tích hợp ở trên. Biến `$runner` là Python chạy bộ lắp, `$pg16` và `$pg18` là đường dẫn thư mục bin, `$replay` là bộ tham chiếu và `$evidence` là thư mục riêng ngoài repo. Bài `restart` chỉ dừng cưỡng bức tiến trình con của chính nó trong môi trường thử tạm. Không thực hiện trên DB đang phục vụ.

```powershell
$env:PLA_TEST_POOL = '8'
$env:PLA_TEST_WORKERS = '6'
$env:PLA_REPLAY_POOL = '1'
$env:PLA_DISTINCT_USERS = '1'
$env:PLA_PREFILL = '1'
foreach ($db in $pg16, $pg18) {
    & $runner v1/verify.py restart --pg-bin $db --replay $replay --evidence-dir $evidence
    if ($LASTEXITCODE) { throw 'restart' }
}
$env:PLA_STEADY_TLS = '1'
$env:PLA_DIAG_QUEUE = '1'
& $runner v1/verify.py steady --pg-bin $pg18 --replay $replay --evidence-dir $evidence
Remove-Item Env:PLA_DIAG_QUEUE
if ($LASTEXITCODE) { throw 'diagnostic' }
foreach ($tls in '0', '1', '1', '1') {
    $env:PLA_STEADY_TLS = $tls
    & $runner v1/verify.py steady --pg-bin $pg18 --replay $replay --evidence-dir $evidence
    if ($LASTEXITCODE) { throw 'steady' }
}
```

Chạy tuần tự. Mỗi lượt HTTPS dùng 10/20/30 tài khoản độc lập. Ghi lại đường dẫn Evidence của từng lệnh. Không khởi động cùng lúc hai nhóm worker của bài M12 trên một máy thiếu tài nguyên. Khi một worker chưa sẵn sàng sau 40 giây, lưu kết quả và chạy lại nguyên bộ với cùng timeout. Không thay một lần đo chậm đã hoàn thành bằng lượt đo lại. Với cụm PG15, chạy lại `probe`, các bộ Agent và RAG ở trên, sau đó `capacity` hai lần. Sao chép `capacity-6.json` ra hai tệp riêng sau từng lần. Cuối cùng chạy `restore` và `status`. Chấm ngay khi dữ liệu đo còn trong DB. Các biến dưới đây trỏ tới từng thư mục Evidence hoặc tệp đo tương ứng. Giữ mẫu trước sửa, bao gồm hai bài khởi động lại đã tái hiện được lỗi. Giữ mọi lần đo tải chính thức của cùng cấu hình trong `--steady`.

```powershell
& $py v1/receipts.py $api16 $api18 $browser $xai --out v1/p0-queue-evidence.json
if ($LASTEXITCODE) { throw 'receipts' }
& $py v1/runtime/queue_proof.py $before --old-faults $faults `
    --old-restart $oldCrash --restart $restart16 $restart18 `
    --waits $oldDiag $newDiag --steady $http $tls1 $tls2 $tls3 `
    --https $capacity1 $capacity2
```

Mã 0 cần đủ bằng chứng và mọi mức tải yêu cầu đều dưới 150 ms. Mã 2 ghi kết quả có mức chưa đạt. Lỗi kiểm tra dữ liệu cần điều tra trước khi kết luận. Không lấy kết quả lần trước nếu lệnh hiện tại dừng sớm.

Nếu cần đối chứng PG15, lưu bản sao của cả hai tệp đo bình thường trước. Chạy `& $py v1/runtime/live_waits.py` cho B1 rồi lưu `waits-6.json`. Chạy `& $py $entry capacity --warm-sockets` hai lần, mỗi lần lưu một bản sao `capacity-6.json`. Chừa ít nhất bốn giây giữa các lần đo và để script chờ hạn mức nếu cần. Chạy lại `restore` và `status`. Bổ sung `--pg-waits $waits --warmed $warm1 $warm2` cho `queue_proof.py`. Hai tùy chọn đi cùng nhau. Phép chấm không lấy các mẫu chẩn đoán vào tập đo chính thức.

## B1 qua HTTPS với một tài khoản

[Đặc tả](../spec.md#p0-v1--30-người-dùng-chung-một-tài-khoản-qua-https) · [Báo cáo](../p0-shared-report.md) · [Mã đo](../account_study.py) · [Mã tổng hợp](../account_summary.py)

Giữ các biến ở mục hàng đợi và nhật ký. Dùng `$pg15` trỏ tới thư mục `bin` của PostgreSQL 15. Chỉ dùng cụm thử riêng với `PLA_V1_JOB_STACK=1`. Không chạy hai bài tải cùng lúc. Lưu bản sao `capacity-6.json` sau mỗi lượt đầy đủ trước và sau thay đổi. Đặt `$base1`, `$base2`, `$base3` trỏ đến ba bản lưu ban đầu. Dùng `$capacity1` đến `$capacity4` cho bốn bản sau thay đổi. Đặt `$extra18` cho lần `verify.py burst` chạy riêng trên PG18. Đặt `$pgWait` và `$warm1`, `$warm2` cho phép đo DB và hai lượt mở trước kết nối như ở mục trên. Bỏ đúng các đối số tùy chọn này nếu không thực hiện các thử nghiệm phụ. Tắt mọi chế độ mở kết nối trước khi chấm.

Chạy lệnh sau một lần trên bản đối chứng rồi một lần trên bản đã sửa. Ghi lại hai thư mục Evidence thành `$accountsBefore` và `$accountsAfter`. Không sửa thư mục ứng dụng sinh tự động. Cùng mã đo có thể chạy ở cây làm việc riêng ghim bản trước bằng cách đưa các tệp `account_*`, `steady_service.py` và `verify.py` của đợt này vào cây đó, giữ nguyên bước tối ưu bản trước. Kiểm tra mã băm ở `build.json`. Hai lần dùng cùng gateway và phiên bản PostgreSQL.

```powershell
& $runner v1/verify.py account --pg-bin $pg15 --replay $replay --evidence-dir $evidence
if ($LASTEXITCODE) { throw 'account' }
```

Lệnh tạo cụm tạm với `fsync`, `synchronous_commit` và `track_wal_io_timing`. Danh tính thử và chứng chỉ cục bộ truyền qua đầu vào chuẩn cho client. Không đưa dữ liệu thô của phép đo vào Git. Bảng `account.json` chỉ có thống kê thời gian, tải CPU và bộ đếm WAL. `means` là trung bình 60 lượt tại mức 30, `slowest_six` là trung bình 6 lượt lâu nhất. `fresh_means` và `reused_means` chia cùng 60 lượt theo kết nối. `sql_other` chỉ bao gồm thời gian giữa các sự kiện SQLAlchemy. Truy vấn trực tiếp qua driver được tính trong công đoạn bao ngoài. Không dùng số câu lệnh của SQLAlchemy làm số lần đồng bộ mạng.

Chạy các bài tích hợp, kiểm tra phục hồi, chẩn đoán, tải kéo dài và cụm PG15 theo các mục trước. Truyền đầy đủ các thư mục tải kéo dài không gắn bộ đếm vào `--steady`. Thay tên biến theo số lượt đã chạy. Giữ nguyên mốc lịch sử của bài phục hồi sau sự cố. Chạy `restore` trước khi tổng hợp.

`PLA_COMPARE_WIRE` chỉ áp dụng cho cụm tạm của `verify.py account`. Không có cờ chuyển giao thức trong HTTP. Một biến chia sẻ giữa các tiến trình thử được cập nhật giữa các đợt khi client trước đã thoát. Chế độ `separate` dùng các lệnh tách riêng, `writes` chỉ gộp lệnh ghi và kiểm phiên bản, `combined` gộp thêm mở giao dịch với lần đọc đầu. Mỗi chế độ được đo bốn lần xen kẽ trên cùng 6 API. Giữ tất cả 12 đợt, bao gồm số lần bắt tay TLS thực tế. Các số này chỉ dùng phân tích.

`PLA_PIN_DETAILS` đo thêm thời gian tường ở giao dịch P1. Cờ này chạy riêng với `PLA_COMPARE_WIRE`. Chỉ lưu giá trị tổng hợp. Bộ chấm kiểm thứ tự các mốc và đối chiếu tổng sáu khoảng với thời gian lưu P1 trong sai số làm tròn. `driver_commit` tính từ khi vào đến khi ra lời gọi DBAPI. `checks_and_sync` gồm xếp các truy vấn khóa, đồng bộ, nhận kết quả. Không suy ra thời gian ghi đĩa từ các khoảng này.

```powershell
$env:PLA_COMPARE_WIRE = '1'
try {
    & $runner v1/verify.py account --pg-bin $pg15 --replay $replay --evidence-dir $evidence
    if ($LASTEXITCODE) { throw 'protocol' }
} finally {
    Remove-Item Env:PLA_COMPARE_WIRE
}
# Đặt $protocol trỏ đến thư mục Evidence vừa tạo.
$env:PLA_PIN_DETAILS = '1'
try {
    & $runner v1/verify.py account --pg-bin $pg15 --replay $replay --evidence-dir $evidence
    if ($LASTEXITCODE) { throw 'transaction detail' }
} finally {
    Remove-Item Env:PLA_PIN_DETAILS
}
# Đặt $detail trỏ đến thư mục vừa tạo có detail.json.
& $py v1/account_summary.py $accountsBefore $accountsAfter --protocol $protocol `
    --detail $detail --baseline $base1 $base2 $base3
if ($LASTEXITCODE) { throw 'account summary' }
& $py v1/receipts.py $api16 $api18 $browser $xai --out v1/p0-shared-evidence.json
if ($LASTEXITCODE) { throw 'receipts' }
& $py v1/runtime/queue_proof.py $before --shared --old-faults $faults `
    --old-restart $oldCrash --restart $restart16 $restart18 `
    --waits $oldDiag $newDiag --steady $http $tls1 $tls2 `
    --extra-burst $extra18 --pg-waits $pgWait --warmed $warm1 $warm2 `
    --https $capacity1 $capacity2 $capacity3 $capacity4
```

`--shared` ghi riêng `p0-shared-live.json`. Trong `latency_gates`, `https_30_ms` là các lượt đo kéo dài PG18, `pg15_same_account_30_ms` là các đợt 60 POST trên cụm dùng một tài khoản. Xác minh `$faults` là đợt lịch sử có đủ bốn lỗi trước khi sửa trace, gồm khóa tạm, câu lệnh chậm, khóa kéo dài và vi phạm ràng buộc. Không dùng đợt một lỗi của thí nghiệm khác. Cần có ít nhất hai đợt khác nhau, đúng một tài khoản, mỗi đợt có 20 lần mở mới và 40 lượt dùng lại kết nối ở mức 30. Bản tổng hợp kiểm tra mã băm ứng dụng và gateway. Giữ nguyên cách hiểu mã trả về 0 và 2 ở mục trước.
