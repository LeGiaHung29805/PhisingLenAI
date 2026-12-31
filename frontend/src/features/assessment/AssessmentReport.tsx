import { useId, useState } from 'react'
import { Check, Clipboard, Info, Lightbulb, ShieldCheck, ShieldAlert } from 'lucide-react'
import { messageFor, type Assessment, type Report } from '../../services/assessment'
import { VerificationPage } from '../verification/VerificationPage'
import type { Account, Session } from '../../services/history'

const levels = {
  LOW: ['thấp', 'Đối chiếu địa chỉ với trang chính thức trước khi nhập thông tin.'],
  MEDIUM: ['trung bình', 'Tạm dừng và kiểm tra yêu cầu qua một kênh bạn đã biết.'],
  HIGH: ['cao', 'Dừng thao tác trên trang. Đừng nhập mật khẩu, gửi mã hoặc chuyển tiền.'],
  CRITICAL: ['rất cao', 'Dừng ngay. Nếu đã cung cấp thông tin, dùng thiết bị tin cậy để bảo vệ tài khoản.'],
}
const rules: Record<string, [string, string]> = {
  CROSS_DOMAIN_FORM: ['Biểu mẫu gửi dữ liệu tới địa chỉ khác.', 'Kiểm tra nơi nhận dữ liệu trước khi điền biểu mẫu.'],
  OTP_FIELD: ['Trang có ô nhập mã xác thực hoặc mã PIN.', 'Chỉ xác nhận giao dịch do chính bạn khởi tạo trong ứng dụng chính thức.'],
  PASSWORD_FIELD: ['Trang có ô nhập mật khẩu.', 'Tự mở ứng dụng hoặc trang chính thức để đăng nhập.'],
  SHORT_URL: ['Địa chỉ rút gọn có thể che nơi bạn sẽ đến.', 'Yêu cầu người gửi cung cấp địa chỉ đầy đủ.'],
  IP_HOST: ['Liên kết dùng dãy số thay cho tên miền.', 'Tìm địa chỉ chính thức của tổ chức từ một nguồn độc lập.'],
  NON_STANDARD_PORT: ['Địa chỉ dẫn đến một dịch vụ ít gặp trên trang này.', 'Hỏi trực tiếp tổ chức xem đây có phải địa chỉ của họ.'],
}
const effects: Record<string, string> = {
  PASSWORD_FIELD: 'Nếu đây là trang giả, người gửi có thể dùng mật khẩu của bạn để đăng nhập.',
  OTP_FIELD: 'Nếu nhập mã vào trang giả, bạn có thể vô tình cho phép một giao dịch.',
  CROSS_DOMAIN_FORM: 'Thông tin bạn điền có thể đến tay người khác.',
  SHORT_URL: 'Bạn chưa thể biết trang nào sẽ mở ra.',
  IP_HOST: 'Bạn khó nhận biết đó có phải trang của tổ chức mà bạn định truy cập.',
  NON_STANDARD_PORT: 'Bạn cần kiểm tra với tổ chức trước khi dùng dịch vụ này.',
}

function explainLink(a: Assessment) {
  const observed = new Set(a.evidence.map(e => e.excerpt))
  if (observed.has('at_symbol_present = 1')) return 'Liên kết có dấu @. Tên ở phía trước dấu này có thể khiến bạn nhầm trang mình sắp mở.'
  if (observed.has('is_https = 0')) return 'Kết nối đến địa chỉ này không được mã hóa. Người khác có thể đọc thông tin bạn gửi qua trang.'
  if (observed.has('is_punycode_xn = 1')) return 'Tên trang có ký tự đặc biệt. Hai địa chỉ trông rất giống nhau vẫn có thể dẫn đến hai nơi khác nhau.'
  return a.mode === 'B1'
    ? 'Mình chưa xác minh được ai đứng sau liên kết này. Chỉ nhìn địa chỉ thì chưa biết trang sẽ yêu cầu bạn làm gì.'
    : 'Mình thấy dấu hiệu cần kiểm tra thêm nhưng chưa thể xác nhận ai đứng sau trang này. Đừng dựa vào tên hay logo trên trang để quyết định.'
}

const suggestions = {
  T01: 'Giữ kín thông tin cá nhân, mật khẩu và mã xác thực.',
  T02: 'Xác minh người đại diện qua số liên hệ do bạn tự tìm.',
  T03: 'Đừng chuyển phí trước khi xác minh nơi thu tiền.',
  T04: 'Không nộp cọc để nhận việc hoặc mở khóa tiền đầu tư.',
  T05: 'Chỉ cài ứng dụng từ nhà phát hành đã xác minh.',
  T06: 'Kiểm tra chương trình nhận thưởng trên kênh chính thức.',
  T07: 'Kiểm tra địa chỉ đích trước khi mở liên kết từ mã QR.',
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

type Controls = { account: Account; reload: () => void; concise: boolean }

function RiskSummary({ a, session, id, concise }: {
  a: Assessment; session?: Session; id: string; concise?: boolean
}) {
  const current = a.p1.level === 'LOW' ? undefined : session?.guidance
  const level = current?.level ?? a.p1.level
  const [risk, first] = levels[level]
  const severe = level === 'HIGH' || level === 'CRITICAL'
  const hits = Object.keys(rules).filter(code => a.rule_hits?.includes(code)
    && (!a.rule_evidence || Object.hasOwn(a.rule_evidence, code)))
  const extra = a.labels.find(label => label.state === 'SUSPECTED')
  const scope = a.coverage.reason === 'HTML_INSUFFICIENT'
    ? 'Bản chụp chưa đủ để đánh giá cả trang. Mình chỉ kiểm tra địa chỉ liên kết.'
    : a.mode === 'B1' ? 'Mình chỉ kiểm tra địa chỉ liên kết, chưa đánh giá nội dung trang.'
    : 'Mình đã xem địa chỉ và nội dung trang bạn cung cấp.'
  const done = a.route === 'EXPLAIN_ONLY' || (!!session && session.state !== 'ACTIVE')
  const subtitle = current?.raised ? 'Tăng từ mức ' + levels[a.p1.level][0] + ' sau khi bạn xác nhận'
    : current ? 'Đã xét thông tin bạn cung cấp' : severe ? 'Dừng thao tác ngay' : 'Hãy kiểm tra trước khi tiếp tục'
  const why = current?.reasons.join(' ') || (hits.length
    ? rules[hits[0]][0] + ' ' + effects[hits[0]] : explainLink(a))
  const steps = current ? [...current.actions] : [first]
  if (current && severe && !current.raised) steps.unshift(first)
  if (hits.length) steps.push(rules[hits[0]][1])
  else if (extra) steps.push(suggestions[extra.id])
  else if (!current) steps.push('Nếu có yêu cầu bất thường, hãy gọi số công khai của tổ chức để xác minh.')
  const reasons = hits.map(code => rules[code][0])
  if (level === 'LOW') return <section className="card score risk-summary LOW" aria-label="Kết quả kiểm tra">
    <div className="risk-heading" role="status"><span><ShieldCheck size={32}/></span>
      <div><h2>Rủi ro thấp</h2><p>{first} Kết quả này không bảo đảm trang an toàn.</p></div>
    </div>
    {a.status === 'DEGRADED' && <p className="risk-limit">{scope}</p>}
  </section>
  return <section className={'card score risk-summary ' + level} aria-label="Kết quả kiểm tra">
    <div className="risk-heading" role="status" aria-atomic="true">
      <span><ShieldAlert size={32} aria-hidden="true"/></span>
      <div><h2>Rủi ro {risk}</h2><p>{subtitle}</p></div>
    </div>
    {done && <h3 className="advice">{session?.state === 'EXPIRED' ? 'Phiên đã hết hạn' :
      session?.stop_reason === 'SKIPPED' ? 'Đã dừng xác minh' : 'Kết luận của Mira'}</h3>}
    <p className="risk-reason">{why}</p>
    <aside>
      <h3 className="row"><Lightbulb size={20} aria-hidden="true"/>Việc nên làm</h3>
      <ol>{[...new Set(steps)].map(step => <li key={step}>{step}</li>)}</ol>
      {done && <>
        <h3>Để tránh gặp lại</h3>
        <p>Lưu sẵn trang chính thức vào dấu trang. Lần sau, hãy tự mở ứng dụng hoặc dùng dấu trang đó để đăng nhập.</p>
        <h3>Nếu bạn đã nhập thông tin</h3>
        <p>Đổi mật khẩu từ thiết bị tin cậy và đăng xuất các phiên lạ. Nếu đã gửi mã hoặc chuyển tiền, gọi ngay ngân hàng qua số trên thẻ và giữ lại tin nhắn.</p>
        {session?.advice_mode && session.advice_mode !== 'GENERAL' && session.advice &&
          <p className="risk-specific">{session.advice}</p>}
      </>}
    </aside>
    {(a.status === 'DEGRADED' || a.coverage.reason === 'HTML_INSUFFICIENT') && <p className="risk-limit">{a.mode === 'B1'
      ? scope : 'Một phần dữ liệu chưa thể kiểm tra. Hãy xác minh qua kênh độc lập.'}</p>}
    <details id={id} className="risk-why">
      <summary>{concise ? 'Xem bằng chứng và chi tiết' : 'Vì sao Mira khuyên như vậy?'}</summary>
      <p>{scope}</p>
      {reasons.length > 0 && <ul>{reasons.map(reason => <li key={reason}>{reason}</li>)}</ul>}
      <p>{current ? 'Mình đã xét những gì bạn vừa xác nhận cùng với kết quả kiểm tra liên kết. Bạn có thể xem lại câu trả lời trong cuộc trò chuyện.'
        : 'Một dấu hiệu riêng lẻ chưa đủ để kết luận trang lừa đảo. Mình khuyên bạn kiểm tra lại trước khi làm theo yêu cầu.'}</p>
      {a.snapshot_expired && <p>Bản chụp đã hết hạn. Bạn có thể kiểm tra lại với bản mới.</p>}
    </details>
  </section>
}

function Facts({ a, controls }: { a: Assessment; controls?: Controls }) {
  const id = useId()
  function open() {
    const node = document.getElementById(id) as HTMLDetailsElement | null
    if (!node) return
    node.open = true
    node.querySelector('summary')?.focus()
    node.scrollIntoView({ block: 'nearest' })
  }
  if (controls) return <VerificationPage item={a} account={controls.account} reload={controls.reload}
    open={open} summary={session => <RiskSummary a={a} session={session} id={id} concise={controls.concise}/>}/>
  return <>
    <RiskSummary a={a} id={id} session={a.session ?? undefined}/>
    <a className="back" href={'#/assessments/'+a.assessment_id}>Mở lượt để xác minh và góp ý</a>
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
  if (report.kind === 'result') return <Facts key={report.data.assessment_id} a={report.data} controls={controls}/>
  return <div className="batch">
    <div className="card block">
      <strong>{report.data.filter(r => r.result).length}/{report.data.length} liên kết có kết quả</strong>
      <p>Thứ tự trùng với danh sách đã gửi. Mở từng mục để xem chi tiết.</p>
      {retryBatch && <button className="secondary" onClick={retryBatch}>Thử lại danh sách với cùng khóa</button>}
    </div>
    {report.data.map(row => <details className="card block" key={row.index}>
      <summary>Liên kết {row.index + 1} · {row.result ? 'Rủi ro ' + levels[row.result.session?.guidance?.level ?? row.result.p1.level][0] : 'Chưa có kết quả'}</summary>
      {row.result ? <Facts a={row.result}/> : <>
        <p>{messageFor(row.error.code)}</p>
      </>}
    </details>)}
  </div>
}
