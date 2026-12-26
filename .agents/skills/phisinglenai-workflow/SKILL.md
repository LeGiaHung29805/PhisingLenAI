---
name: phisinglenai-workflow
description: Quản lý thay đổi trong repo PhisingLenAI cho frontend, backend, train model, agent, RAG và tài liệu. Dùng khi lập nhánh, triển khai, kiểm thử, báo cáo hoặc xét merge vào develop và main.
---

# Quy trình PhisingLenAI

Chỉ áp dụng trong PhisingLenAI. Đường dẫn tính từ gốc repo. Với câu hỏi thuần túy, chỉ trả lời. Với kế hoạch chưa triển khai, phân biệt nhánh dự kiến và nhánh đã tạo. Đọc `AGENTS.md`, `CONTRIBUTING.md`, `docs/DEVELOPMENT.md` và đặc tả liên quan. Khi làm ML, theo `phisingml/KE_HOACH_TRAIN.md`, ghi phase và mã thí nghiệm đang xử lý.

## 1. Công bố nhánh trước khi sửa

Với ML, kể cả lượt chỉ phân tích, thực hiện đủ các bước sau.

1. Đọc cả hai README và toàn bộ bản ghi trong `docs/next_turn/`, `docs/rut_kinh_nghiem/`, gồm TONG_HOP.md và các lượt phụ. Đối chiếu theo mã lượt, tra Git khi thiếu. Đọc kế hoạch sáu phase, DATASETS, hướng dẫn training và spec, plan, tasks hiện hành. Ghi trong plan các bài học liên quan, quyết định giữ hoặc thay đổi và cách phát hiện lỗi cũ.
2. Chạy `python -m phisingml.training.history_082 --check` từ gốc repo trước và sau lượt. Khóa revision, tập mẫu, cách gộp nhóm, vai trò, ngân sách và tiêu chí trước chạy. Cách ly test, xác nhận và CompPhish. Không dùng danh sách lỗi held để học.
3. Theo `phisingml/training/README.md`, chạy check_split trước fit. Chỉ học trên learn, hiệu chuẩn trên cal, chọn ngưỡng trên tune, kiểm verify_cut trước khi chấm held. Nếu đổi mẫu, nhóm, model hay calibration thì tính lại phần phụ thuộc trong fold. Trùng seed và fold chưa chứng minh cùng split. Dừng nếu thiếu chứng cứ hoặc giao nhóm. 047 chỉ dùng đối chiếu lịch sử.
4. Cập nhật hai nhật ký liên kết qua lại, chỉ mục, sổ rủi ro và tasks. Ghi ID/version, bằng chứng, kết quả, giới hạn, lỗi còn mở và bước sau. Phân biệt thí nghiệm, kiểm toán và xác nhận độc lập. Không dùng số liệu bị giao hay lựa chọn trên validation để duyệt G2.

- Kiểm tra `git status --short --branch`, `git branch -avv`, `git worktree list` và diff đã/chưa stage. Bảo toàn thay đổi của người dùng. Xác minh ref từ xa nếu có origin, cập nhật ref cần dùng trước khi phân nhánh. Tránh tự reset nhánh có commit riêng.
- Dùng `develop` làm gốc. Nếu chỉ có `origin/develop`, tạo nhánh theo dõi. Nếu chưa có cả hai, xác minh tình trạng `main` rồi tạo `develop` cục bộ từ bản main đã xác minh, báo rõ nguồn. Không suy ra nhánh chưa tồn tại khi không truy cập được remote.
- Ghi cho người dùng từng phần, tên nhánh đầy đủ, nhánh đích và phạm vi. Dùng tên ngắn không dấu, chữ thường, phân tách bằng gạch ngang. Tái sử dụng nhánh đang làm nếu đúng phạm vi. Chỉ tạo nhánh cho việc thực hiện lần này. Không sửa trực tiếp trên `main` hoặc `develop`.
- Tách các phần có thể kiểm tra và merge độc lập. Với thay đổi bắt buộc đi cùng nhau, liệt kê từng phần trên cùng nhánh và nêu lý do. Nếu nhánh sau phụ thuộc nhánh trước, báo thứ tự tích hợp và kiểm tra lại trên develop mới.

### Quy ước đặt tên nhánh

Dùng `<type>/<scope>-<description>` cho mọi nhánh công việc. Bắt đầu ngay bằng loại thay đổi, bỏ tiền tố mặc định của công cụ và tên người thực hiện. Chọn phạm vi như `frontend`, `backend`, `ml`, `agent`, `rag`, `db` hoặc `ci`. Kiểm tra tên bằng `git check-ref-format --branch <tên-nhánh>`.

- `feature` cho chức năng mới, `experiment` cho thí nghiệm mô hình, đặc trưng và thuật toán.
- `fix` cho sửa lỗi, `hotfix` cho lỗi khẩn cấp trên bản phát hành. Vẫn tuân thủ quy trình duyệt qua `develop`.
- `refactor` cho tái cấu trúc, `test` cho kiểm thử, `docs` cho tài liệu và hướng dẫn.
- `chore` cho cấu hình, môi trường và phụ thuộc, `release` cho chuẩn bị phát hành.

| Phần | Ví dụ tên nhánh | Phạm vi điển hình |
|---|---|---|
| Frontend | `feature/frontend-assessment-result` | `frontend/` |
| Backend | `feature/backend-snapshot-api` | API, orchestrator, snapshot, inference |
| Train model | `experiment/ml-model-benchmark` | `phisingml/`, features, eval ML và XAI |
| Agent | `feature/agent-explain-fallback` | `src/phisinglenai/agents/`, verification, `eval/agents/` |
| RAG | `fix/rag-revoke-cache` | `src/phisinglenai/knowledge/`, chỉ mục, truy xuất, cache |
| Tài liệu và quy trình | `docs/ml-training-plan-and-workflow` | Kế hoạch, hướng dẫn, skill |

## 2. Kiểm tra theo phạm vi

Chạy từ gốc repo, kiểm tra lệnh hiện hành trong `.github/workflows/`, `pyproject.toml` và `frontend/package.json`. Chạy kiểm tra cho mọi phần bị ảnh hưởng. Bổ sung test còn thiếu cho hành vi thay đổi. Dùng fixture ngoại tuyến khi phù hợp.

| Phần | Việc cần kiểm tra |
|---|---|
| Frontend | `npm --prefix frontend run typecheck` và `npm --prefix frontend run build`. Thử luồng sửa trên trình duyệt, gồm trạng thái lỗi, chưa có kết quả và màn hình nhỏ. |
| Backend | `uv run --locked pytest`. Kiểm tra hợp đồng API, lỗi đầu vào, phân quyền và tính lặp an toàn nếu liên quan. Mỗi assessment chỉ ghi P1 một lần. |
| Train model | Chạy test Python, kiểm giao nhóm và hash, tính đồng nhất train/inference, chạy thử nhỏ rồi đánh giá theo phase. Báo run_id, dataset revision, split_hash, chỉ số và giới hạn. Không mở test để duyệt từng nhánh. |
| Agent | Chạy test Python và replay trên fixture. Kiểm P1 bất biến, E-ID, cách ly phiên, giới hạn gọi LLM, timeout và phản hồi dự phòng. |
| RAG | Chạy test Python và ca truy xuất có đáp án chuẩn tách khỏi chỉ mục. Kiểm nguồn PUBLISHED còn hiệu lực, trích dẫn đúng, thu hồi cả cache, không có kết quả và cách ly dữ liệu riêng tư. |
| Tài liệu và skill | Kiểm đường dẫn, lệnh, cấu trúc, ví dụ nhánh. Với skill, chạy `quick_validate.py` từ skill-creator khi có. |

Rà diff theo file, gồm file mới và nội dung stage. Kiểm `git diff --check` và `git diff --cached --check`. Loại bí mật, dữ liệu gốc, weights và artifact nặng khỏi phần giao. Phân biệt rõ đã chạy, chưa chạy, bị chặn và thất bại. Test health không đủ chứng minh tính năng khác hoạt động. Sửa lỗi trong phạm vi rồi chạy lại trước khi đề nghị merge.

## 3. Duyệt từng lần tích hợp

1. Báo từng nhánh theo mẫu bên dưới. Kiểm tra diff với đích cập nhật, xung đột, trạng thái test và CI nếu có. Nếu thiếu kiểm tra cần thiết, nêu phần còn thiếu và giữ nguyên nhánh.
2. Người dùng đã duyệt trước cho các nhánh train ML. Sau mỗi lượt, ghi CSV và hai nhật ký, kiểm thử, rà bí mật và push lên chính nhánh train cả khi chưa đạt. Tự merge vào `develop` khi đạt điều kiện ở bước 1 và mô hình mục tiêu đã đạt recall ≥ 80% và FPR < 2% trên tập xác nhận tách nhóm với ngưỡng khóa theo spec. Xét số đếm chưa làm tròn. Báo riêng B1, B1 Việt Nam và tuyến kết hợp. Không dùng kết quả chọn ngưỡng hoặc tuyến khác để thay bằng chứng còn thiếu. Rà cả các commit phụ thuộc trước khi tích hợp. Quyền này không mở test cuối, không triển khai model và không áp dụng cho `main`.

   Với các nhánh khác, khi đạt, hỏi trực tiếp “Bạn có đồng ý merge `<nhánh>@<SHA>` vào `develop` không?” và **chờ xác nhận rõ ràng**. Chỉ merge đúng phần đã được duyệt. Không coi im lặng, test xanh hay yêu cầu triển khai là đồng ý. Nếu nội dung thay đổi sau duyệt, kiểm thử và xin duyệt lại phần thay đổi. Nếu đích đổi, rà lại tích hợp và chạy lại kiểm tra bị ảnh hưởng.
3. Chỉ push, mở PR hoặc thao tác remote khi được phép. Tôn trọng branch protection, review và CI bắt buộc. Sau merge, xác minh SHA và trạng thái local/remote tương ứng, báo kết quả. Không tự xóa nhánh.
4. Trên **đúng SHA của develop sau tích hợp**, chạy lại `uv run --locked pytest` và `npm --prefix frontend run build` với dependency theo lockfile. Kiểm thử tích hợp các phần thay đổi cùng nhau, kiểm tra lỗi hồi quy, CI và các vấn đề còn mở. Nếu lỗi, giữ main nguyên trạng và sửa trên nhánh riêng qua cùng quy trình.
5. Chỉ đề xuất `develop → main` khi bộ kiểm tra trên đạt, không còn lỗi chặn phát hành và đã rà toàn bộ diff với main. Báo SHA, danh sách thay đổi, kiểm thử, giới hạn và cách quay lui. Xin xác nhận riêng trước khi merge vào main. Quyền merge vào develop chỉ áp dụng cho develop. Không merge nhánh công việc thẳng vào main. Sau phát hành, kiểm tra lại SHA và smoke test trên main.

### Mẫu báo cáo cho người dùng

| Phần | Nhánh nguồn @ SHA | Đích | Thay đổi | Lệnh và kết quả | Còn thiếu | Trạng thái duyệt |
|---|---|---|---|---|---|---|
| Mỗi phần một dòng | Tên thật hoặc ghi rõ dự kiến | develop hoặc main | File và hành vi | Số test, chỉ số hoặc lỗi | CI, rủi ro | Chưa đề nghị, chờ duyệt hoặc đã duyệt |

Nếu chưa commit, ghi rõ trạng thái và không dùng SHA của nhánh gốc để đại diện cho thay đổi chưa commit.
