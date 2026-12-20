# Bản đồ thư mục PhisingLenAI

Tài liệu này giải thích các thư mục hiện có và giúp người mới biết phải đọc hoặc sửa ở đâu. Các đường dẫn đều tính từ thư mục gốc dự án, nơi có `README.md` và file này.

**Lưu ý:** nhiều thư mục hiện mới có khung và hướng dẫn. Có tên thư mục chưa có nghĩa chức năng đã được xây xong. Phần xử lý hiện mới có chức năng kiểm tra trạng thái chạy; Workbench là bản thử dùng dữ liệu giả.

## 1. Nhìn nhanh toàn bộ dự án

```text
PhisingLenAI/
├── README.md                        # Giới thiệu dự án và cách bắt đầu
├── TREE.md                          # Bản đồ thư mục bạn đang đọc
├── CONTRIBUTING.md                  # Cách tham gia và tiếp tục phát triển
├── pyproject.toml                   # Khai báo ứng dụng Python và thư viện cần dùng
├── uv.lock                          # Ghi lại phiên bản thư viện Python đã chốt
├── .env.example                     # Cấu hình mẫu để chia sẻ trong nhóm
├── .gitignore                       # Danh sách file không đưa lên Git
├── .gitattributes                   # Quy tắc lưu file, giữ ổn định các bản có mã kiểm tra
│
├── docs/                            # Tài liệu sản phẩm, đặc tả và bộ bàn giao
│   ├── CONFIGURATION.md             # Cách cấu hình trên máy
│   ├── DATASETS.md                  # Nguồn dữ liệu và cách sử dụng cho nghiên cứu
│   ├── DEVELOPMENT.md               # Trách nhiệm từng phần mã nguồn
│   ├── prd/                         # Tài liệu mục tiêu và kế hoạch khởi tạo sản phẩm
│   ├── specs/                       # Nơi duy nhất chứa đặc tả chính của dự án
│   │   ├── README.md                # Mục lục các bộ đặc tả
│   │   ├── workspace/               # Môi trường, công cụ chung
│   │   ├── frontend/                # Giao diện và tương tác
│   │   ├── backend/                 # API, lưu trữ và tích hợp
│   │   ├── training/                # Dữ liệu, mô hình và thí nghiệm
│   │   ├── agent/                   # Xác minh và tư vấn
│   │   ├── rag/                     # Tri thức và truy xuất
│   │   ├── operations/              # Giám sát và nghiệm thu
│   │   ├── 001-phishing-assessment/  # Yêu cầu và kế hoạch nền tảng ban đầu
│   │   ├── 002-hax-postgresql-handover/
│   │   │                            # HAX, bàn giao, phần xử lý và PostgreSQL
│   │   └── v4.1/                    # Thiết kế gốc, prototype và tài liệu chuyên sâu
│   └── BAN_GIAO_PHISINGLENAI_2026-12-17/
│                                    # Gói đã gom để gửi cho người kế nhiệm
│
├── frontend/                        # Giao diện người dùng nhìn thấy trên trình duyệt
│   ├── src/
│   │   ├── app/                     # Trang khởi động và bố cục chung
│   │   ├── features/                # Các phần giao diện theo chức năng
│   │   │   ├── assessment/          # Nhập website, xem kết quả và căn cứ
│   │   │   ├── verification/        # Trả lời thêm, sửa câu và xem hướng dẫn
│   │   │   └── admin/               # Các màn hình dành cho quản trị viên
│   │   ├── services/                # Gửi yêu cầu từ giao diện đến phần xử lý
│   │   └── styles/                  # Màu sắc, chữ và cách bố trí giao diện
│   ├── package.json                 # Thư viện và lệnh chạy giao diện
│   ├── package-lock.json            # Phiên bản thư viện giao diện đã chốt
│   └── vite.config.ts               # Cách chạy, đóng gói và kết nối khi phát triển
│
├── src/
│   └── phisinglenai/                # Phần xử lý phía sau giao diện; xem mục 3
│
├── phisingml/                       # Mã chuẩn bị dữ liệu và huấn luyện cách đánh giá
│   ├── datasets/                    # Mã đọc nguồn, làm sạch, gán nhãn và chia dữ liệu
│   ├── training/                    # Mã huấn luyện và kiểm tra cách đánh giá
│   └── experiments/                 # Cấu hình các lần thử để có thể chạy lại
│
├── data/                            # Dữ liệu nghiên cứu lưu trên máy
│   ├── raw/                         # Dữ liệu nguồn vừa nhận, trước xử lý
│   ├── processed/                   # Dữ liệu đã làm sạch và chuẩn hóa
│   └── splits/                      # Danh sách chia mẫu để học và kiểm tra riêng
│
├── artifacts/                       # Sản phẩm tạo ra sau các lần huấn luyện
│   ├── models/                      # Các gói công cụ đánh giá đã tạo
│   └── runs/                        # Thông tin, cấu hình và kết quả từng lần chạy
│
├── eval/                            # Đánh giá chất lượng của kết quả
│   ├── ml/                          # Có phát hiện đúng, báo nhầm hoặc bỏ sót không?
│   ├── xai/                         # Lời giải thích có đúng căn cứ không?
│   └── agents/                      # Câu hỏi và lời khuyên có phù hợp không?
│
├── tests/                           # Kiểm tra mã chương trình có hoạt động đúng không
│   ├── unit/                        # Kiểm từng phép xử lý nhỏ
│   ├── integration/                 # Kiểm nhiều phần làm việc cùng nhau
│   └── api/                         # Kiểm phần nhận yêu cầu và trả kết quả
│
├── reports/                         # Báo cáo đã rà soát để đọc hoặc chia sẻ
├── scripts/                         # Công cụ chạy các việc lặp lại; xem mục 5
│
├── .agents/skills/                  # Hướng dẫn cho trợ lý khi làm việc trong dự án
├── .specify/                        # Mẫu, nguyên tắc và công cụ quản lý đặc tả
├── .github/                         # Cấu hình phục vụ công việc trên GitHub
│   ├── workflows/                   # Tự kiểm mã và đóng gói giao diện khi có thay đổi
│   └── modernize/                   # File phụ của công cụ hỗ trợ phát triển
│
├── .git/                            # Lịch sử Git và thông tin các nhánh
├── .venv/                           # Thư viện Python được cài riêng trên máy
└── .pytest_cache/                   # Dữ liệu tạm do công cụ kiểm tra tạo ra
```

Các thư mục như `node_modules/`, `dist/` hoặc `__pycache__/` cũng có thể xuất hiện sau khi chạy chương trình. Chúng được giải thích ở mục 6; không cần thêm vào bản đồ mỗi khi công cụ tạo lại.

## 2. Đọc tài liệu và sửa bản nào?

| Nơi lưu | Mục đích | Khi có thay đổi thì làm gì? |
|---|---|---|
| [docs/specs/](docs/specs/README.md) | Đặc tả chính đang được phát triển | Sửa yêu cầu, quy tắc và kế hoạch ở đây trước |
| [Bộ 001](docs/specs/001-phishing-assessment/spec.md) | Giải thích nền tảng và phạm vi ban đầu | Đọc để hiểu xuất phát điểm của dự án |
| [Bộ 002](docs/specs/002-hax-postgresql-handover/HANDOVER.md) | Chi tiết đợt rà HAX, chức năng, backend và PostgreSQL | Làm theo thiết kế bổ sung này khi tiếp tục đợt bàn giao hiện tại |
| [docs/specs/v4.1/](docs/specs/v4.1/README.md) | Bản thử và bộ thiết kế gốc | Sửa Workbench gốc khi cần thay đổi cách hoạt động của bản thử |
| [Bộ bàn giao](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md) | Bản chép được gom để người khác mở riêng vẫn đọc và thử được | Tạo lại sau khi sửa bản nguồn; tránh sửa riêng bản chép rồi quên cập nhật nguồn |

Mỗi mảng có mục lục riêng tại `docs/specs/<mảng>/README.md`. Mốc mới đánh số từ 001 trong từng mảng. Hai bộ dùng chung 001 và 002 giữ nguyên đường dẫn.

Trong bộ 001 và 002, các tên file thường có nghĩa như sau:

| File hoặc thư mục | Ý nghĩa |
|---|---|
| `spec.md` | Cần làm chức năng gì và kết quả mong đợi là gì |
| `plan.md` | Dự định xây bằng cách nào và các phần kết nối ra sao |
| `tasks.md` | Danh sách việc cần làm, kèm nơi viết mã |
| `research.md` | Những lựa chọn thiết kế và lý do chọn |
| `data-model.md` | Dữ liệu cần lưu, mối liên hệ và giới hạn phải giữ |
| `contracts/` | Quy định dữ liệu gửi và nhận giữa các phần |
| `checklists/` | Danh sách đối chiếu chất lượng tài liệu |
| `quickstart.md` | Cách chạy và các bước kiểm tra |
| `database/` trong bộ 002 | File tạo bảng PostgreSQL, dữ liệu mẫu và các phép kiểm |

Bộ bàn giao chia thành các phần dễ đọc:

```text
docs/BAN_GIAO_PHISINGLENAI_2026-12-17/
├── 00_DOC_DAU_TIEN.md       # Người kế nhiệm bắt đầu ở đây
├── 01_THU_TU_LAM_P1_P2.md  # Thứ tự làm trước/sau và điều kiện hoàn thành
├── 01_PROTOTYPE/            # Các bản thử có thể mở bằng trình duyệt
├── 02_CHUC_NANG/            # Chức năng người dùng và quản trị viết riêng
├── 03_BACKEND/              # Hướng dẫn xây phần xử lý phía sau
├── 04_POSTGRESQL/           # Hướng dẫn, cấu trúc bảng và dữ liệu mẫu
├── 05_CACH_CHAY/            # Cách chạy từ chính bộ bàn giao
├── 06_KIEM_TRA/             # Kết quả đã thử và các chương trình kiểm tra
└── 07_TAI_LIEU_THAM_CHIEU/ # Tài liệu gốc được chép kèm để tra cứu
```

`THIET_KE_GOC/` bên trong phần tham chiếu chỉ chứa bản chép tài liệu, không phải nơi tạo đặc tả mới. Gói bàn giao cũng không chứa toàn bộ mã nguồn ứng dụng; người kế nhiệm vẫn cần repository gốc để viết sản phẩm thật.

## 3. Từng phần xử lý phía sau làm gì?

Tất cả các thư mục dưới đây nằm trong `src/phisinglenai/`. Đây là cách phân công trách nhiệm; phần lớn chức năng vẫn cần xây theo đặc tả.

| Thư mục | Trách nhiệm dự kiến |
|---|---|
| `api/` | Nhận yêu cầu từ giao diện, kiểm dữ liệu đầu vào và trả kết quả; hiện có phần kiểm tra trạng thái chạy |
| `orchestrator/` | Sắp xếp thứ tự xử lý và kết nối các phần, tránh tạo kết quả trùng |
| `snapshots/` | Đọc địa chỉ và bản sao trang, ghi phần đọc được hoặc còn thiếu |
| `features/` | Chuyển dữ liệu đã đọc thành những dấu hiệu để đánh giá; dùng chung khi học và khi chạy thật |
| `inference/` | Nạp công cụ đánh giá đã được duyệt và tính kết quả cho dữ liệu mới |
| `assessment/` | Tổng hợp kết quả và lưu đánh giá ban đầu |
| `evidence/` | Gắn từng nhận xét với đúng đoạn chữ hoặc vị trí trong bản sao trang |
| `verification/` | Chọn câu hỏi, ghi câu trả lời đã xác nhận, cho sửa hoặc bỏ qua |
| `agents/` | Chọn hoặc soạn lời khuyên dựa trên căn cứ và câu trả lời được phép dùng |
| `knowledge/` | Quản lý nguồn hướng dẫn, bản nháp, duyệt, phát hành và thu hồi |
| `feedback/` | Nhận góp ý và đưa vào hàng chờ kiểm tra |
| `observability/` | Ghi các bước xử lý và lỗi để quản trị viên tìm nguyên nhân |

Phần kết nối PostgreSQL và thay đổi cấu trúc bảng được đề xuất trong tài liệu, nhưng các thư mục dự kiến như `persistence/`, `migrations/` chưa có trong mã nguồn hiện tại.

## 4. Phân biệt các nơi liên quan đến dữ liệu

| Nơi lưu | Chứa gì? |
|---|---|
| `phisingml/datasets/` | **Mã xử lý dữ liệu**, không phải nơi chứa toàn bộ dữ liệu nguồn |
| `data/` | **Dữ liệu thực tế trên máy**: nguồn, bản làm sạch và danh sách chia tập |
| `phisingml/training/` | **Mã huấn luyện**, tức cách tạo ra công cụ đánh giá |
| `artifacts/models/` | **Kết quả sau huấn luyện**, tức các gói đánh giá đã tạo |
| `artifacts/runs/` | **Thông tin mỗi lần chạy** để biết đã dùng dữ liệu, cấu hình và phiên bản nào |
| `eval/` | **Mã đánh giá chất lượng** của công cụ, lời giải thích và hỏi đáp |
| `reports/` | **Báo cáo đã rà soát** để người khác đọc |
| `docs/specs/002-hax-postgresql-handover/database/` | **Cấu trúc PostgreSQL và dữ liệu giả để kiểm thử**, chưa phải tập nghiên cứu đã thu thập |

Hiện các thư mục dữ liệu và kết quả huấn luyện chủ yếu là chỗ chuẩn bị. File `.gitkeep` chỉ giúp Git giữ một thư mục trống, không phải một mẫu dữ liệu hay một mô hình đã chạy.

`tests/` trả lời câu hỏi **“chương trình có xử lý đúng quy tắc không?”**. `eval/` trả lời câu hỏi **“kết quả đánh giá và lời khuyên có tốt không?”**. Cả hai đều cần, nhưng có mục đích khác nhau.

## 5. Các công cụ trong scripts/

Chạy từ gốc dự án, trừ khi hướng dẫn riêng nói khác.

| File | Công dụng |
|---|---|
| `setup_env.py` | Tạo cấu hình cá nhân từ file mẫu, giữ nguyên cấu hình đã có |
| `create_workbench_demo.cjs` | Tạo bản thử có câu chữ dễ đọc từ Workbench gốc |
| `check_workbench.cjs` | Tự kiểm các luồng mẫu và những giới hạn quan trọng của Workbench |
| `check_workbench_demo.cjs` | Kiểm phần đổi câu chữ không làm sai bộ lọc hoặc đoạn trích |
| `sync_workbench_dataset.cjs` | Kiểm dữ liệu mẫu SQL có khớp Workbench không; thêm `--write` khi chủ động đồng bộ lại |
| `build_handover_package.py` | Tạo lại bộ bàn giao từ tài liệu và prototype nguồn; kiểm việc sửa riêng bản chép trước khi ghi đè |

Các công cụ trong `.specify/` phục vụ việc viết và quản lý đặc tả. Các hướng dẫn trong `.agents/skills/` giúp trợ lý dùng những công cụ đó đúng quy trình. Hai thư mục này phục vụ phát triển dự án, không phải chức năng trên giao diện người dùng.

## 6. Các thư mục và file không nên sửa để thêm chức năng

| Tên | Vì sao có trên máy? | Cách sử dụng |
|---|---|---|
| `.git/` | Giữ lịch sử, nhánh và các lần lưu thay đổi | Dùng lệnh Git để quản lý, không sửa file bên trong bằng tay |
| `.venv/` | Giữ thư viện Python đã cài | Khai báo thư viện ở `pyproject.toml`, không viết chức năng tại đây |
| `frontend/node_modules/` | Giữ thư viện giao diện sau khi cài | Sửa mã trong `frontend/src/`, không sửa thư viện đã tải |
| `frontend/dist/` | Bản giao diện được tạo sau lệnh build | Sửa mã nguồn rồi tạo lại, không dùng làm bản nguồn |
| `__pycache__/`, `.pytest_cache/` | Dữ liệu tạm giúp công cụ chạy nhanh hơn | Không chứa mã nghiệp vụ cần bàn giao |
| `.env`, `frontend/.env` | Cấu hình riêng của máy, có thể chứa thông tin bí mật | Không đẩy lên GitHub; chia sẻ cấu hình mẫu qua `.env.example` |

Các thư mục trên có thể không xuất hiện ở một bản clone mới. Chúng được tạo khi cài thư viện hoặc chạy chương trình.

## 7. Muốn làm một việc thì bắt đầu ở đâu?

| Việc muốn làm | Nơi bắt đầu |
|---|---|
| Hiểu tổng quan dự án | [README.md](README.md) |
| Tiếp nhận công việc từ người trước | [Đọc đầu tiên của bộ bàn giao](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md) |
| Biết việc nào làm trước, việc nào làm sau | [Thứ tự P1/P2](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/01_THU_TU_LAM_P1_P2.md) |
| Xem hoặc sửa hành vi prototype | `docs/specs/v4.1/ENG02_Workbench_v4.1.html`, sau đó tạo lại bản demo bằng công cụ đi kèm |
| Xây giao diện thật | `frontend/src/features/` và `frontend/src/services/` |
| Xây phần xử lý thật | [Hướng dẫn backend](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/03_BACKEND/00_HUONG_DAN_BACKEND.md) và `src/phisinglenai/` |
| Tạo thử các bảng PostgreSQL | [Hướng dẫn PostgreSQL](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/04_POSTGRESQL/00_HUONG_DAN_POSTGRESQL.md) |
| Chuẩn bị dữ liệu, huấn luyện | [Danh mục dữ liệu](docs/DATASETS.md), `phisingml/` và `data/` |
| Thêm công việc hoặc yêu cầu mới | [Mục lục đặc tả](docs/specs/README.md) và bộ đặc tả liên quan |

P1/P2 trong lộ trình là thứ tự ưu tiên công việc. Điểm đánh giá P1/P2 được nhắc trong tài liệu kỹ thuật là khái niệm khác; không dùng tên điểm để quyết định thứ tự làm việc.
