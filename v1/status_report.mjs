// Regenerate the user-facing catalogue directly from the V1 display labels.
import { readFileSync, writeFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { vi } from './overlay/frontend/src/services/statusVi.ts'

const categories = {
  state: 'Trạng thái và kết quả',
  reason: 'Lý do và quy tắc cảnh báo',
  term: 'Thuật ngữ, tác vụ và vai trò',
}
const groups = {
  incident: ['state', 'Xử lý sự cố'],
  severity: ['state', 'Mức ưu tiên của sự cố'],
  signal: ['state', 'Theo dõi ngưỡng cảnh báo'],
  freshness: ['state', 'Độ đầy đủ và cập nhật của dữ liệu'],
  trace: ['state', 'Kết quả xử lý yêu cầu'],
  event: ['state', 'Diễn biến từng bước xử lý'],
  claim: ['state', 'Kiểm tra yêu cầu trùng'],
  route: ['term', 'Hướng xử lý sau đánh giá'],
  mode: ['term', 'Kiểu phân tích'],
  lookup: ['state', 'Tra cứu kho tri thức'],
  advice: ['term', 'Hình thức trả lời của trợ lý'],
  citation: ['state', 'Kiểm tra trích dẫn'],
  fallback: ['reason', 'Lý do sử dụng hướng dẫn dự phòng'],
  delivery: ['state', 'Xác nhận từ nhà cung cấp mô hình'],
  call: ['state', 'Gọi mô hình diễn giải'],
  audit: ['state', 'Kết quả trong nhật ký truy cập'],
  account: ['state', 'Tài khoản'],
  role: ['term', 'Vai trò và quyền hạn'],
  environment: ['term', 'Môi trường vận hành'],
  target: ['term', 'Nội dung góp ý'],
  source: ['state', 'Nguồn dữ liệu'],
  release: ['state', 'Phiên bản kho tri thức'],
  card: ['state', 'Mẫu ngữ cảnh'],
  job: ['state', 'Lịch thu thập dữ liệu'],
  level: ['state', 'Mức độ hỗ trợ của nguồn tham khảo'],
  context: ['term', 'Dữ kiện đối chiếu của người dùng'],
  model: ['state', 'Gói mô hình'],
  outcome: ['state', 'Kết quả kiểm tra nguồn định kỳ'],
  prediction: ['state', 'Dấu hiệu rủi ro của từng nhãn'],
  evidence: ['reason', 'Đối chiếu bằng chứng'],
  reason: ['reason', 'Nguyên nhân và kết quả trong truy vết'],
  rule: ['reason', 'Quy tắc kích hoạt cảnh báo'],
  component: ['term', 'Chức năng được quản lý'],
  auditReason: ['reason', 'Lý do ghi nhật ký quản trị'],
  action: ['term', 'Thao tác trong nhật ký quản trị'],
  operation: ['term', 'Tác vụ được theo dõi'],
  stage: ['term', 'Bước xử lý trong biểu đồ giám sát'],
  change: ['reason', 'Lý do trong nhật ký thay đổi'],
  purpose: ['term', 'Mục đích truy cập trong nhật ký'],
  coverage: ['reason', 'Tình trạng đầu vào trong chi tiết đánh giá'],
  control: ['state', 'Quyền sử dụng chức năng'],
  menu: ['term', 'Menu vận hành và thẻ chức năng'],
  feedback: ['state', 'Xét duyệt góp ý trong nhật ký'],
  privacy: ['state', 'Dữ liệu nhật ký đã ẩn'],
  availability: ['state', 'Kết nối dịch vụ đánh giá'],
}

// The old display at the affected surface was the wire code unless noted here.
// Already translated labels shared with another screen can remain unchanged there.
const previous = {
  'incident.OPEN': 'Mới mở',
  'incident.ACKNOWLEDGED': 'Đang điều tra',
  'incident.MITIGATED': 'Đã khắc phục',
  'incident.RESOLVED': 'Đã đóng',
  'signal.NORMAL': 'Trong ngưỡng',
  'signal.FIRING': 'Cảnh báo',
  'signal.INSUFFICIENT': 'Thiếu mẫu',
  'freshness.STALE': 'STALE · Chậm dữ liệu',
  'freshness.PARTIAL': 'PARTIAL · Thiếu dữ liệu',
  'freshness.LOW_VOLUME': 'Ít mẫu',
  'trace.OK': 'Thành công',
  'trace.ERROR': 'Lỗi',
  'trace.PARTIAL': 'Thiếu dữ liệu',
  'trace.DEGRADED': 'Hạ cấp',
  'trace.DENIED': 'Bị từ chối',
  'account.ACTIVE': 'Hoạt động',
  'account.DISABLED': 'Đã vô hiệu',
  'level.DIRECT_DRAFT': 'Trực tiếp · bản nháp',
  'level.SYNTHESIS': 'Suy luận tổng hợp',
  'level.CONDITIONAL': 'Có điều kiện',
  'level.REVIEW_ONLY': 'Bản nghiên cứu chỉ dành cho thẩm định.',
  'prediction.SUSPECTED': 'Nghi vấn',
  'prediction.BELOW_THRESHOLD': 'Dưới ngưỡng',
  'prediction.ABSTAIN': 'Chưa đủ căn cứ',
  'rule.HTTP_5XX': 'Lỗi máy chủ trên 1%',
  'rule.P95_B1': 'B1 quá 150 ms',
  'rule.P95_B3': 'B3 quá 500 ms',
  'rule.P95_B4': 'B4 quá 800 ms',
  'rule.DEGRADED_INCREASE': 'Tăng hạ cấp so với tuần trước',
  'rule.LLM_TIMEOUT': 'Hết giờ diễn giải trên 5%',
  'rule.LOOKUP_ERROR': 'Lỗi tra cứu trên 2%',
  'rule.TRACE_GAPS': 'Thiếu mốc truy vết',
  'rule.COLLECTOR_STALE': 'Chậm thu thập',
  'rule.OUTBOX_AGE': 'Hàng đợi quá 5 phút',
  'rule.PURGE_EXHAUSTED': 'Không xóa được dữ liệu',
  'rule.COST_UNKNOWN': 'Thiếu giá trên 5%',
  'rule.DAILY_BUDGET': 'Đạt 80% hạn mức ngày',
  'rule.PRIVACY_BREACH': 'Lộ dữ liệu',
  'rule.ACCESS_BREACH': 'Truy cập sai quyền',
  'rule.P1_CHANGED': 'Điểm P1 bị thay đổi',
  'rule.DUPLICATE_DISPATCH': 'Gửi lặp',
  'rule.EVIDENCE_MISMATCH': 'Sai bằng chứng',
  'rule.REVOKED_SOURCE_USED': 'Dùng nguồn đã thu hồi',
  'rule.MISSING_AUDIT': 'Thiếu nhật ký quản trị',
  'rule.INVALID_TELEMETRY': 'Dữ liệu giám sát không hợp lệ',
  'control.enabled': 'Cho phép',
  'control.disabled': 'Đã cô lập',
  'menu.agent': 'AgentOps',
  'menu.rag': 'Agent & RAG',
  'menu.llm': 'LLMOps',
  'availability.checking': 'Đang kiểm tra kết nối',
  'availability.connected': 'Sẵn sàng phân tích',
  'availability.starting': 'Phân tích chưa sẵn sàng',
  'availability.offline': 'Chưa kết nối API',
}

assert.deepEqual(Object.keys(groups).sort(), Object.keys(vi).sort())
for (const key of Object.keys(previous)) {
  const [group, code] = key.split('.')
  assert(Object.hasOwn(vi[group], code), key)
}
const rows = []
for (const [kind, category] of Object.entries(categories)) {
  for (const [group, [type, area]] of Object.entries(groups)) {
    if (type !== kind) continue
    for (const [code, text] of Object.entries(vi[group])) {
      const old = previous[group + '.' + code] ?? code
      if (old !== text) rows.push({ category, area, group, code, old, text })
    }
  }
}
const distinct = (items, key) => new Set(items.map(row => row[key])).size
const quote = s => '"' + s.replaceAll('"', '""') + '"'
const headers = ['Loại', 'Phạm vi', 'Nhóm', 'Mã gốc', 'Trước', 'Hiển thị mới']
const csv = '\uFEFF' + [headers, ...rows.map(row => Object.values(row))]
  .map(fields => fields.map(quote).join(',')).join('\n') + '\n'
const stats = (name, items) =>
  `| ${name} | ${distinct(items, 'group')} | ${items.length} | ${distinct(items, 'code')} |`
const sections = Object.values(categories).map(name => {
  const data = rows.filter(r => r.category === name)
  return {
    name, count: data.length, line: stats(name, data),
    tables: [...new Set(data.map(r => r.group))].map(group => {
      const local = data.filter(r => r.group === group)
      const body = local.map(r => '| `' + r.code + '` | ' + r.old + ' | ' + r.text + ' |').join('\n')
      return `### ${local[0].area} (${local.length})

| Mã | Trước | Hiển thị mới |
|---|---|---|
${body}`
    }).join('\n\n'),
  }
})
const oldLabels = rows.filter(row => row.old !== row.code).length

const report = `# V1 · Đối chiếu trạng thái và từ ngữ tiếng Việt

[Đặc tả](spec.md) · [Tải bảng CSV](trang-thai.csv) · [Từ điển giao diện](overlay/frontend/src/services/statusVi.ts) · [Kiểm thử](overlay/frontend/tests/status-vi.test.mjs) · [Kết quả kiểm tra](kiem-thu-tieng-viet.md)

**${sections[0].count} cách hiển thị trạng thái và kết quả** trên ${distinct(rows.filter(x => x.category === categories.state), 'code')} mã khác nhau. Ví dụ, “Đã giảm ảnh hưởng, chờ kiểm tra” cho biết sự cố còn mở. “Đã xử lý và đóng” chỉ xuất hiện khi đã đóng sự cố.

| Nhóm | Phạm vi | Dòng thay đổi | Mã khác nhau |
|---|---:|---:|---:|
${sections.map(s => s.line).join('\n')}
${stats('Tổng sau khi loại mã trùng giữa các nhóm', rows)}

Mỗi dòng tính một cặp **phạm vi và mã** có nhãn mới. Cùng một nhãn ở bảng, bộ lọc và hộp xác nhận trong cùng phạm vi được tính một lần. Cùng mã nhưng có nghĩa khác nhau được ghi ở từng phạm vi. Không cộng các cột mã khác nhau để ra tổng.

- ${rows.length - oldLabels} dòng đối chiếu với mã gốc ở các vị trí từng dùng mã hoặc để tra cứu khi mã xuất hiện. ${oldLabels} dòng đối chiếu với chữ cũ. Một số màn hình khác đã có tiếng Việt cho cùng mã.
- Đây là số nhãn từ điển hỗ trợ. Mã dự phòng hoặc ít gặp có thể chưa xuất hiện trong lần thử. Những nhãn giữ nguyên như “Thành công” ở tổng quan truy vết hay “Sẵn sàng phân tích” ở chân trang được loại khỏi thống kê.
- Trong CSV, lọc cột **Loại** theo “Trạng thái và kết quả” để chỉ xem các trạng thái. Tìm theo cột **Mã gốc** để xem những cách diễn đạt khác nhau cho cùng giá trị.

## Các trường hợp nên đọc trước

| Mã | Ý nghĩa tùy vị trí |
|---|---|
| ACKNOWLEDGED | Sự cố đã có người tiếp nhận. Với mô hình, đã nhận phản hồi hợp lệ. |
| MATCH | Có nội dung phù hợp khi tra cứu. Với lịch thu thập, bản tải về khớp nội dung đã duyệt. |
| INSUFFICIENT | Giám sát chưa đủ mẫu để kết luận. Trợ lý chưa đủ thông tin để tư vấn riêng. |
| P1 | Ở kết quả đánh giá đây là điểm ban đầu. Ở sự cố đây là mức ưu tiên cao. |
| MITIGATED và RESOLVED | Đã giảm ảnh hưởng vẫn phải kiểm tra lại. Chỉ RESOLVED có nghĩa là sự cố đã đóng. |
| APPROVED, PUBLISHED và REVOKED | Đã duyệt, đã phát hành và đã thu hồi là ba giai đoạn khác nhau. Dấu hiệu “Đang dùng” dựa trên phiên bản thực tế đang được sử dụng. |
| BELOW_THRESHOLD và ABSTAIN | Trường hợp đầu chưa đến ngưỡng cảnh báo. Trường hợp sau thiếu thông tin để đánh giá. Cả hai đều không bảo đảm trang web an toàn. |

## Từ ngữ khác trên giao diện

Các câu và tiêu đề cố định dưới đây được liệt kê riêng, ngoài số dòng của từ điển.

| Trước | Sau |
|---|---|
| Điểm P1 | Điểm rủi ro |
| Điểm P1 gốc | Điểm đánh giá ban đầu (P1) |
| Phân tích hạn chế. | Chỉ phân tích được một phần. |
| Mã trạng thái đầu vào | Tình trạng đầu vào, kèm mô tả và mã trong thông tin kỹ thuật |
| Trước P1 | Trước khi có điểm ban đầu |
| Chưa ghim tuyến | Chưa chọn kiểu phân tích |
| NONE@0 | Chưa có phiên bản đang dùng |
| Ghi nhận khắc phục | Ghi nhận đã giảm ảnh hưởng |
| Cô lập chức năng | Bật hoặc tạm ngừng chức năng |
| Chốt quyền gửi | Lệnh gửi đã ghi nhận |
| Chưa chốt gửi | Chưa ghi nhận lệnh gửi |
| Phiên bản prompt | Phiên bản chỉ dẫn |
| Mã nguyên nhân | Nguyên nhân |
| Span, Cha | Mã bước, Bước cha |

## Cách đọc báo cáo kiểm thử và hàng đợi

Đây là chú giải cho [báo cáo P0](p0-queue-report.md) và [lệnh vận hành](runtime/README.md). Các giá trị kỹ thuật vẫn giữ nguyên trong log và tệp kết quả. Không tính các dòng này vào thay đổi giao diện.

| Mã hoặc chỉ số | Cách hiểu |
|---|---|
| HOLD | Tạm hoãn phát hành vì còn điều kiện chưa đạt hoặc chưa xác minh |
| PASS / FAIL | Đạt / Không đạt bài kiểm tra |
| BLOCKED | Đang bị chặn, cần kiểm tra nguyên nhân |
| p95 | 95% lượt đo có thời gian xử lý không vượt quá giá trị này |
| pending | Số bản ghi đang chờ lưu |
| blocked | Số bản ghi bị cách ly, cần kiểm tra |
| retries | Số lần thử lại được ghi nhận |
| oldest_seconds | Thời gian chờ của bản ghi lâu nhất, tính bằng giây |
| TRACE_JOURNAL_STORED | Đã lưu vào nhật ký dự phòng |
| TRACE_JOURNAL_RETRY | Cần thử ghi lại |
| TRACE_JOURNAL_RECOVERED | Đã ghi bù thành công |
| TRACE_JOURNAL_BLOCKED | Bản ghi bị cách ly để kiểm tra |
| TRACE_JOURNAL_EXPIRED | Bản ghi đã quá thời hạn lưu |
| TRACE_JOURNAL_UNAVAILABLE | Chưa thể dùng nhật ký dự phòng |

${sections.map((s, i) => '## ' + (i + 1) + '. ' + s.name + ' (' + s.count + ' dòng)\n\n' + s.tables).join('\n\n')}
`

const check = process.argv.includes('--check')
for (const [name, content] of [['trang-thai.md', report], ['trang-thai.csv', csv]]) {
  const url = new URL(name, import.meta.url)
  if (check) assert(readFileSync(url, 'utf8') === content, 'Bảng cần cập nhật · ' + name)
  else writeFileSync(url, content, 'utf8')
}
console.log(stats('Tổng', rows))
