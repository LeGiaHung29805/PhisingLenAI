> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Rà soát Workbench và bàn giao P1/P2

Ngày 17/12/2026 · Lần rà thứ hai · Prototype chính: `docs/specs/v4.1/ENG02_Workbench_v4.1.html`.

## Kết quả và lỗi đã sửa

| Mã | Vấn đề đã xác định | Thay đổi trực tiếp | HAX / task backend |
|---|---|---|---|
| R01 | Ghi nhớ trình bày gộp với đóng góp mẫu, khác model preference | Hai checkbox độc lập `remember` / `contribute`, mặc định false | G13/G16/G17; T018/T022/T034 |
| R02 | Commit chưa tự kiểm tra ended/stage/value, có thể ghi sau kết thúc qua hàm | Chặn commit/revise/free-text khi phiên đã kết thúc; xác nhận hoàn tất chỉ khi đủ câu | G8/G9/G14; T015/T021 |
| R03 | Hai nhánh answer/commit kết thúc khác nhau ở giới hạn | Mọi câu đi qua commit; luôn tới màn xem lại, sửa câu cuối trước khi xác nhận; cắt q theo limit | G3/G9; T015/T021 |
| R04 | Chế độ admin nói áp dụng lượt mới nhưng sync đọc global mode | Ghim `explainMode` khi tạo lượt, global allow_explain vẫn chặn ngay | G14/G16; T017/T018 |
| R05 | Có E-ID trong góp ý nhưng một số căn cứ bị lọc/cắt khỏi user | Hiện đủ danh sách căn cứ đã trích, tên nguồn dễ hiểu/fallback, vẫn escape text | G11/G15; T012/T014/T020 |
| R06 | Có thể gửi góp ý lặp hoặc target không thuộc lượt qua hàm | Chặn lần thứ hai, kiểm kind/target, chỉ nhận sau khi kết thúc | G15/G16; T020 |
| R07 | Duyệt/xuất bản/thu hồi context card một click, không lý do/vai | Dialog lý do bắt buộc, chặn stale state, vai reviewer/releaser tách biệt; audit vai/lý do | G14/G16; T023/T024/T026/T032 |
| R08 | K03 draft có thể gọi transition sai thứ tự/vai qua hàm | Chặn sai state/vai; toolbar đổi vai tri thức mô phỏng editor/reviewer/releaser | G14/G16; T023/T026 |
| R09 | Kết quả đã fallback vì revoked nhưng admin vẫn ghi MATCH | Refresh citation khi render/mở history; hiện REVOKED và fallback | G11/G14/G18; T023/T025 |
| R10 | T02 có trong mẫu OTP dù chưa chứng minh quan hệ thương hiệu/miền | Bỏ T02 khỏi labels mẫu; giữ T01, không kết luận mạo danh từ form khác miền | G2/G6/G11; T011/T012/T029 |
| R11 | Seed URL/HTML khác Workbench, UNKNOWN vẫn có locator giả | Đồng bộ đúng 6 snapshot; UNKNOWN evidence=[]; guide/T05/T07 dùng p[1] đúng mẫu; cập nhật hash/manifest | G11; T027/T029/T039 |
| R12 | Dialog tên chung, đóng settings không cập nhật màn sau; step không có aria-current | aria-labelledby theo tiêu đề, focus nút đóng/trả main; render lại khi đóng; aria-current cho bước hiện tại | G7/G8/G17; T021/T022/T039 |

## Đối chiếu chức năng user với prototype

P1/P2 ở đây là **ưu tiên implementation**, không phải tên điểm. Các ID U/A giữ nguyên HANDOVER.

| ID | Ưu tiên | Hàm/màn Workbench | Trạng thái thực tế và phần còn lại |
|---|---|---|---|
| U01 | P1 | entry/start | Nhập/validate URL, HTML; chưa snapshot_ref, PSL chuẩn, parser production |
| U02 | P1 | start/review | Điểm cố định 6 mẫu; tự nhập p=null; chưa inference/idempotency/network loading thật |
| U03 | P1 | reasons/technical | E-ID và excerpt đọc được; locator/hash/SHAP thật còn T012 |
| U04 | P1 | review/move/stop | Mời/skip, giới hạn mẫu; không có backend xác minh quyền |
| U05 | P1 | promptBox/confirmText/commit/revise | Chips/free-text-confirm/sửa; khóa khi done; chưa CAS/lưu bền/expiry |
| U06 | P1 | outcome/sync | Template + một EXPLAIN mô phỏng; chưa provider/nguồn thật/đủ facts production |
| U07 | P1 | historyPage/openCase/deleteRecords | Tiếp tục/xóa trong tab; tải lại mất; chưa ownership, TTL, backup/deletion job |
| U08 | P1 | settingsDialog | Invite/explain/remember/contribute/concise độc lập trong tab; chưa preference API |
| U09 | P1 | outcome/sendFeedback | Kind+target, một lần/lượt; admin tiếp nhận; chưa thẩm định/đóng hồ sơ thật |
| U10 | P2 | notifyKB/outcome/refreshCitation | Thông báo KB mới, giữ pin, revoked card fallback; chưa expiry/thu hồi item KB thật |
| U11 | P2 | sendFeedback/simpler | Nhớ concise khi remember=true; không cần contribute; không tự train |

## Đối chiếu chức năng admin với prototype

Chọn “Vai tri thức” là **mô phỏng quy trình**, không phải đăng nhập/phân quyền an toàn. Các menu admin còn lại không có access control thật; T005/T024 phải hoàn thành trước khi mở service.

| ID | Ưu tiên | Hàm/màn Workbench | Trạng thái thực tế và phần còn lại |
|---|---|---|---|
| A01 | P1 | homeAdmin/controls | Có lọc/KPI/as_of, trộn dữ liệu seed và lượt trong tab có nhãn; production phải lọc môi trường riêng |
| A02 | P1 | adminBody area=1/openUser | Danh sách/liên kết lượt; chưa khóa tài khoản/grant role/OIDC |
| A03 | P1 | listPage/engines/showTrace | Lọc/trace/mẫu lỗi 503; chưa telemetry thật/lỗi đa worker |
| A04 | P1 | sourceDialog/srcChange | Duyệt/trả lại nguồn mẫu S07; chưa nhập nguồn/license/hash/allowlist/expiry thật |
| A05 | P1 | knowledge/updateKB/moderationDialog/moderate | Draft/review/publish/rollback KB; card có revoke/lý do/vai; chưa hash phê duyệt/transaction/auth/expiry KB thật |
| A06 | P1 | adminBody area=5/receive | Xem loại/target, tiếp nhận; chưa phân xử hoặc giải quyết phản hồi |
| A07 | P1 | registry | Gate ML/DL chỉ tick xác nhận mô phỏng; chưa promote bundle/rollback model thật |
| A08 | P1 | agentView/ops5/contextTrace | Budget/truy xuất/dữ kiện mô phỏng, actual provider=0; chưa metrics/provider tokens/cost thật |
| A09 | P2 | reviewPanel/sync | Card opt-in từ một ca để minh họa; production >=5 + privacy review, không lấy số lượt retry làm support |
| A10 | P2 | feed5/collect5/toggle5 | Lịch 30 giây nguồn S03 trong tab; chưa scheduler/crawl/lease thật |
| A11 | P2 | mlView/registry | Hiển thị baseline/gate, không có metric huấn luyện thật |
| A12 | P2 | hax/ops5 | Có bảng tự đối chiếu/đếm mô phỏng; chưa export/report/V0–V3/user study |

## Kiểm đủ 18 HAX

| HAX | Điểm đối chiếu trong lần rà này | Kết luận có thể đưa ra |
|---|---|---|
| G1 | entry/footer/CONTEXT_ONLY | Có mô tả khả năng mô phỏng |
| G2 | null khác điểm thấp; bỏ T02 suy diễn | Có giới hạn; chưa có độ chính xác mô hình thật |
| G3 | biên policy, q<=limit, review trước hoàn tất | Có kiểm luồng mẫu và biên route |
| G4 | whyQ/story/câu hỏi theo mẫu | Có nội dung theo tình huống; production selector chưa code |
| G5 | ngôn ngữ không đổ lỗi | Rà nội dung, chưa đánh giá với người tham gia |
| G6 | không đồng nhất người lạ/mạo danh với phishing | Giảm suy diễn; chưa đủ dữ liệu để kết luận không thiên lệch |
| G7 | nhập/mẫu/làm rõ tự chọn | Có đường gọi chủ động |
| G8 | skip/global off/dialog close | Có từ chối/dừng ở luồng mô phỏng |
| G9 | sửa câu cuối, xác nhận lại, khóa done | Có regression chạy đủ 6 mẫu |
| G10 | URL_ONLY/null, cảnh báo phần thiếu | Có thu hẹp, chưa kiểm parser/inference thật |
| G11 | mọi E-ID user xem được; seed đúng source; revoked fallback | Có đối chiếu nguồn mô phỏng; thiếu locator/hash backend thật |
| G12 | history/resume trong tab | Chỉ đáp ứng phạm vi tab, không lưu qua reload |
| G13 | remember độc lập contribute | Có thích nghi cách trình bày có quyền; không tự học model |
| G14 | pin mode/KB, state guards, vai tri thức, revoked | Có ràng buộc mô phỏng; không chứng minh concurrent transaction |
| G15 | feedback kind/target/dedupe | Có phản hồi cụ thể |
| G16 | reason/confirm/state-change explanation | Có nêu tác động; không có audit bất biến production |
| G17 | 5 tùy chọn độc lập + xóa history | Có điều khiển toàn tab |
| G18 | notifyKB + REVOKED/fallback | Có thông báo thay đổi; chưa có version notification service |

**Kết luận:** đủ ánh xạ 18 hướng dẫn ở mức thiết kế và đã sửa các lỗi luồng nêu trên. Chưa được gọi là “đạt 18/18” cho sản phẩm thực. Cần kiểm giao diện trực quan/accessibility, nghiên cứu người dùng và backend theo các task P1/P2.

## Bằng chứng và cách tái kiểm

- `node scripts/check_workbench.cjs`: chạy JavaScript Workbench thật trong VM; stub DOMParser chỉ dùng cho điều hướng/hỏi đáp, **không kiểm chất lượng parser DOM**. Kiểm đủ sáu mẫu, sửa câu cuối/khóa done, mode ghim, vai/lý do, phản hồi, opt-out, MATCH/revoked.
- `node scripts/sync_workbench_dataset.cjs`: mặc định chỉ kiểm; `--write` đồng bộ 6 snapshot/locator/hash/SQL nhúng rồi phải review diff.
- Build Vite/TypeScript và pytest health kiểm repository hiện tại, không thay được nghiệp vụ backend.
- Công cụ browser đã từ chối file:// theo chính sách giao thức. Không chuyển đường truy cập để vượt chặn; không thực hiện browser click/screenshot trong lần rà này. Đây không phải lỗi prototype đã được quan sát trên màn hình.

## Bản trình bày và lần kiểm trên web

Đã thêm [bản demo mới](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html) cùng thư mục prototype cũ. Các ghi chú chưa kiểm browser ở trên thuộc lần rà trước. Đợt tiếp theo đã mở Vite trên trình duyệt và bấm các luồng chính; xem [kết quả](KET_QUA_KIEM_TRA_BAN_MOI.md). Không nâng kết luận HAX thành đạt 18/18 chỉ từ kiểm thử chức năng.
