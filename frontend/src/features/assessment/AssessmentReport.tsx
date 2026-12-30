import { useId, useState } from 'react'
import { AlertCircle, Check, Clipboard, Eye, Info, Lightbulb, ScanSearch, ShieldAlert } from 'lucide-react'
import { messageFor, type Assessment, type Report } from '../../services/assessment'
import { masked } from './input'
import { VerificationPage } from '../verification/VerificationPage'
import type { Account } from '../../services/history'
import { Explanation } from './Explanation'
import { signals } from '../../services/xai'

const levels = {
  LOW: ['thấp', 'Hãy kiểm tra lại tên miền và người gửi trước khi cung cấp thông tin. Điểm thấp vẫn có thể bỏ sót rủi ro.'],
  MEDIUM: ['trung bình', 'Tạm dừng trước khi mở. Hãy xác minh yêu cầu qua ứng dụng chính thức hoặc một kênh bạn đã biết.'],
  HIGH: ['cao', 'Không mở liên kết, nhập mật khẩu hoặc chuyển tiền. Liên hệ trực tiếp với tổ chức qua kênh chính thức.'],
  CRITICAL: ['rất cao', 'Dừng thao tác ngay. Không cung cấp mã xác thực hay cài đặt ứng dụng. Nếu đã nhập thông tin, liên hệ đơn vị liên quan để bảo vệ tài khoản.'],
}
const reasons: Record<string, string> = {
  URL_ONLY: 'Bạn chỉ gửi địa chỉ. Hệ thống chưa đọc nội dung trang.',
  HTML_OK: 'Mô hình sử dụng địa chỉ và bản chụp HTML.',
  HTML_TOO_LARGE: 'Mã HTML vượt 2 MiB.',
  HTML_INSUFFICIENT: 'Đoạn HTML chưa đủ cấu trúc để đánh giá cả trang. Hãy bổ sung bản chụp đầy đủ.',
  HTML_EMPTY: 'Mã HTML trống.',
  HTML_INVALID: 'Không thể đọc mã HTML.',
  B3_TIMEOUT: 'Phân tích HTML quá thời gian chờ.',
  B3_UNAVAILABLE: 'Chưa có mô hình phân tích HTML phù hợp.',
  B3_FAILED: 'Mô hình phân tích HTML chưa trả được kết quả.',
}
const rules: Record<string, string> = {
  IP_HOST: 'Liên kết dùng địa chỉ IP thay cho tên miền.',
  NON_STANDARD_PORT: 'Liên kết dùng cổng khác cổng mặc định.',
  SHORT_URL: 'Liên kết đi qua dịch vụ rút gọn.',
  CROSS_DOMAIN_FORM: 'Đích của biểu mẫu là tên miền khác hoặc địa chỉ IP.',
  PASSWORD_FIELD: 'Trang có ô nhập mật khẩu.',
  OTP_FIELD: 'Trang có ô nhập mã OTP hoặc PIN.',
}

function describe(excerpt: string) {
  const match = /^([a-z0-9_]+) = (\d+(?:\.\d+)?(?:e[+-]?\d+)?)( \(\d+\/\d+\))?$/.exec(excerpt)
  if (!match) return masked(excerpt)
  const n = match[2]
  switch (match[1]) {
    case 'hostname_length': return 'Tên máy chủ dài ' + n + ' ký tự'
    case 'html_byte_size': return 'Bản chụp HTML có ' + n + ' byte'
    case 'url_length': return 'Địa chỉ dài ' + n + ' ký tự'
    case 'path_length': return 'Đường dẫn dài ' + n + ' ký tự'
    case 'query_length': return 'Chuỗi truy vấn dài ' + n + ' ký tự'
    case 'subdomain_count': return 'Có ' + n + ' tên miền phụ'
    case 'is_https': return n === '1' ? 'Dùng HTTPS' : 'Không dùng HTTPS'
    default: return Object.hasOwn(signals, match[1])
      ? signals[match[1]] + ' · ' + n.replace('.', ',') + (match[3] ?? '') : masked(excerpt)
  }
}

const labelNames = {
  T01: 'Thu thập thông tin', T02: 'Mạo danh', T03: 'Yêu cầu phí giả',
  T04: 'Việc làm hoặc đầu tư', T05: 'Cài đặt ứng dụng', T06: 'Nhận thưởng', T07: 'Liên kết qua mã QR',
}
const states = { SUSPECTED: 'Nghi vấn', BELOW_THRESHOLD: 'Dưới ngưỡng', ABSTAIN: 'Chưa đủ căn cứ' }
const versions = {
  bundle: 'Gói mô hình', kb: 'Kho tri thức', questions: 'Bộ câu hỏi', extractor: 'Bộ trích xuất',
  calibration: 'Hiệu chuẩn', taxonomy: 'Bộ nhãn', policy: 'Chính sách', schema: 'Lược đồ',
}
const steps: Record<string, string> = {
  request_received: 'Tiếp nhận', access_checked: 'Kiểm tra quyền', idempotency_checked: 'Đối chiếu khóa',
  snapshot_checked: 'Kiểm tra bản chụp', bundle_selected: 'Chọn mô hình', inference_finished: 'Tính điểm',
  evidence_checked: 'Kiểm tra căn cứ', route_decided: 'Chọn hướng xử lý',
  assessment_committed: 'Ghi kết quả', request_finished: 'Kết thúc',
}

export function CopyId({ title, value }: { title: string; value: string }) {
  const [status, setStatus] = useState('')
  async function copy() {
    try {
      await navigator.clipboard.writeText(value)
      setStatus('Đã sao chép')
    } catch {
      setStatus('Hãy chọn mã để sao chép thủ công.')
    }
  }
  return <div className="identifier">
    <small>{title}</small>
    <div className="row">
      <code>{value}</code>
      <button className="icon" aria-label={'Sao chép ' + title.toLowerCase()} onClick={copy}>
        {status === 'Đã sao chép' ? <Check size={17} aria-hidden="true"/> : <Clipboard size={17} aria-hidden="true"/>}
      </button>
    </div>
    <small role="status">{status}</small>
  </div>
}

function Score({ a }: { a: Assessment }) {
  const { score, level } = a.p1
  const [risk, guidance] = levels[level]
  const { reason, dom, text } = a.coverage
  const limited = a.status === 'DEGRADED'
  const exact = String(score).replace('.', ',')
  const display = exact.length <= 6 ? exact : score < 0.0001 ? '<0,0001' : exact.slice(0, 6) + '…'
  const scope = reason && Object.hasOwn(reasons, reason) ? reasons[reason] : ''
  return <div className={'card score ' + level}>
    <div className="score-top">
      <div className="gauge">
        <svg aria-hidden="true" viewBox="0 0 104 104">
          <circle cx="52" cy="52" r="46" opacity=".13"/>
          <circle cx="52" cy="52" r="46" pathLength="1" strokeDasharray={`${score} 1`} transform="rotate(-90 52 52)"/>
        </svg>
        <strong className={display.length > 4 ? 'precise' : ''} title={exact}>{display}</strong>
        <small>Điểm P1</small>
      </div>
      <div className="verdict">
        <div className="row small-heading"><ScanSearch size={17} aria-hidden="true"/>Dự đoán của mô hình {a.mode}</div>
        <h2>Rủi ro {risk}</h2>
        <p>{scope} {a.mode === 'B1' && reason !== 'URL_ONLY' && 'Điểm chỉ dựa trên URL.'}</p>
        <div className="coverage row">
          <span>URL</span>
          <span className={dom && reason !== 'HTML_INSUFFICIENT' ? '' : 'missing'}>{reason === 'HTML_INSUFFICIENT' ? 'HTML chưa đủ' : dom ? 'Có cấu trúc trang' : 'Thiếu cấu trúc trang'}</span>
          <span className={text ? '' : 'missing'}>{text ? 'Có văn bản' : 'Thiếu văn bản'}</span>
        </div>
      </div>
      <aside>
        <h3 className="row"><Lightbulb size={20} aria-hidden="true"/>Việc nên làm</h3>
        <p>{guidance}</p>
      </aside>
    </div>
    {limited && <div className="notice row"><AlertCircle size={18} aria-hidden="true"/>
      <span><strong>Phân tích hạn chế.</strong> {a.evidence.length ? 'Phạm vi đánh giá đã bị thu hẹp.'
        : 'Chưa có căn cứ được xác nhận cho dự đoán này.'}</span>
    </div>}
  </div>
}

type Controls = { account: Account; reload: () => void; concise: boolean }

function Facts({ a, trace, controls }: { a: Assessment; trace: string; controls?: Controls }) {
  const [expanded, setExpanded] = useState(false)
  const hidden = controls?.concise && !expanded
  const prefix = useId()
  const hits = a.rule_hits?.filter(code => Object.hasOwn(rules, code)
    && (!a.rule_evidence || Object.hasOwn(a.rule_evidence, code))) ?? []
  function open(id: string) {
    const node = document.getElementById(prefix + id) as HTMLDetailsElement | null
    if (!node) return
    if (hidden) {
      setExpanded(true)
      requestAnimationFrame(() => { node.open = true; node.querySelector('summary')?.focus() })
      return
    }
    node.open = true
    node.querySelector('summary')?.focus()
    node.scrollIntoView({ block: 'nearest' })
  }
  const details = <>
    {controls?.concise && <button className="secondary" aria-expanded={!hidden} onClick={() => setExpanded(!expanded)}>
      {hidden ? 'Xem bằng chứng và chi tiết' : 'Thu gọn chi tiết'}
    </button>}
    <div hidden={hidden} className="details-group">
    <Explanation a={a} open={open}/>
    <div className="findings">
      <section className="card block">
        <h3 className="row"><Eye size={20} aria-hidden="true"/>Dữ liệu quan sát được</h3>
        <p>{a.evidence.length ? 'Mở từng mục để đối chiếu nguồn và bản chụp.' : 'Chưa có bằng chứng để hiển thị.'}</p>
        {a.snapshot_expired && <p>Bản HTML gốc đã hết hạn. Chỉ còn số liệu đã che và thông tin phiên bản.</p>}
        {a.evidence.map(e => <details key={e.id} id={prefix + e.id}>
          <summary><span className="tag">{e.id}</span> {e.source} · <bdi>{describe(e.excerpt)}</bdi></summary>
          <dl>
            <div><dt>Trích đoạn</dt><dd><bdi>{masked(e.excerpt)}</bdi></dd></div>
            <div><dt>Vị trí</dt><dd><bdi>{masked(e.locator)}</bdi></dd></div>
          </dl>
          <CopyId title="Mã bản chụp" value={e.snapshot_id}/>
        </details>)}
        {hits.length > 0 && <div className="rule-hits">
          <strong>Ghi nhận từ quy tắc</strong>
          <ul>{hits.map(code => {
            const ref = a.rule_evidence?.[code]
            return <li key={code}>{rules[code]} {ref &&
              <button className="tag" aria-label={'Xem bằng chứng ' + ref + ' cho ' + rules[code]}
                onClick={() => open(ref)}>{ref}</button>}</li>
          })}</ul>
          <small>Riêng từng dấu hiệu chưa đủ để kết luận trang lừa đảo.</small>
        </div>}
      </section>
      <section className="card block">
        <h3 className="row"><ShieldAlert size={20} aria-hidden="true"/>Dấu hiệu dự đoán</h3>
        <p>{a.labels.some(label => label.state !== 'ABSTAIN')
          ? 'Mỗi dấu hiệu được đánh giá riêng, có thể có sai sót.'
          : 'Chưa đủ căn cứ để kết luận về từng dấu hiệu.'}</p>
        {a.labels.map(label => <details key={label.id}>
          <summary>
            {labelNames[label.id]}
            <span className={'prediction ' + label.state}>{states[label.state]}</span>
          </summary>
          {label.state === 'ABSTAIN'
            ? <p>{label.id} · Thiếu mô hình hoặc bằng chứng để kết luận.</p>
            : <>
                <p>{label.id} · {label.model} · Điểm {label.score} · Ngưỡng {label.threshold}</p>
                <div className="row links">Căn cứ
                  {label.evidence_ids.map(id => <button key={id} className="tag" onClick={() => open(id)}>{id}</button>)}
                </div>
              </>}
        </details>)}
      </section>
    </div>
    </div>
    <div className="card block metadata">
      <CopyId title="Mã lượt kiểm tra" value={a.assessment_id}/>
      <details>
        <summary>Thông tin kỹ thuật</summary>
        <div className="technical">
          <CopyId title="Mã truy vết gốc" value={a.trace_id}/>
          <CopyId title="Mã truy vết yêu cầu" value={trace}/>
          <dl>
            {a.coverage.reason && Object.hasOwn(reasons, a.coverage.reason) &&
              <div><dt>Mã trạng thái đầu vào</dt><dd><code>{a.coverage.reason}</code></dd></div>}
            <div><dt>Điểm P1 gốc</dt><dd>{a.p1.score}</dd></div>
            <div><dt>Hướng xử lý</dt><dd>{a.route} · Tối đa {a.max_turns} câu</dd></div>
            {(Object.keys(versions) as (keyof typeof versions)[]).map(k =>
              <div key={k}><dt>{versions[k]}</dt><dd>{a.versions[k]}</dd></div>)}
          </dl>
        </div>
      </details>
    </div>
  </>
  if (controls) return <VerificationPage item={a} account={controls.account} reload={controls.reload}
    open={open} score={<Score a={a}/>}>{details}</VerificationPage>
  return <>
    <Score a={a}/>
    <a className="back" href={'#/assessments/'+a.assessment_id}>Mở lượt để xác minh và góp ý</a>
    {details}
  </>
}

function TraceReport({ data, trace, audit }: Extract<Report, { kind: 'trace' }>) {
  return <div className="card block">
    <CopyId title="Mã truy vết" value={data.trace_id}/>
    {data.stages.length === 0
      ? <p className="notice row" role="alert"><Info aria-hidden="true"/>Thiếu dữ liệu truy vết. Hãy kiểm tra mã và bộ thu thập sự kiện.</p>
      : <>
          <p>Thời gian tính từ khi nhận yêu cầu. Dữ liệu đã che thông tin riêng tư.</p>
          <ol className="timeline">{data.stages.map((s, i) =>
            <li key={s.event_id ?? i} className={s.status}>
              <strong>{steps[s.stage] ?? 'Bước xử lý'}</strong>
              <code>{s.stage}</code><span>{s.status} · {s.reason}</span><small>{s.duration_ms} ms</small>
            </li>)}</ol>
        </>}
    <div className="rule-hits">
      <strong>Nhật ký truy cập</strong>
      <p>Đã ghi <code>TRACE_READ · {audit}</code></p>
      <CopyId title="Mã đối chiếu nhật ký truy cập" value={trace}/>
    </div>
  </div>
}

export function AssessmentReport({ report, retryBatch, ...controls }: Controls & { report: Report; retryBatch?: () => void }) {
  if (report.kind === 'trace') return <TraceReport {...report}/>
  if (report.kind === 'result') return <Facts key={report.data.assessment_id} a={report.data} trace={report.trace} controls={controls}/>
  return <div className="batch">
    <div className="card block">
      <strong>{report.data.filter(r => r.result).length}/{report.data.length} liên kết có kết quả</strong>
      <p>Thứ tự trùng với danh sách đã gửi. Mở từng mục để xem chi tiết.</p>
      <CopyId title="Mã truy vết danh sách" value={report.trace}/>
      {retryBatch && <button className="secondary" onClick={retryBatch}>Thử lại danh sách với cùng khóa</button>}
    </div>
    {report.data.map(row => <details className="card block" key={row.index}>
      <summary>Liên kết {row.index + 1} · {row.result ? 'Rủi ro ' + levels[row.result.p1.level][0] : 'Chưa có kết quả'}</summary>
      {row.result ? <Facts a={row.result} trace={report.trace}/> : <>
        <p>{messageFor(row.error.code)}</p>
        <CopyId title="Mã truy vết" value={row.error.trace_id}/>
      </>}
    </details>)}
  </div>
}
