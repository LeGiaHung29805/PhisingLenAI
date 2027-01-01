import { useId, useState } from 'react'
import { Check, Clipboard, Info, ArrowUpRight, LifeBuoy, ShieldCheck, ShieldAlert } from 'lucide-react'
import { messageFor, type Assessment, type Report } from '../../services/assessment'
import { riskText, sources } from '../../services/safety'
import { VerificationPage } from '../verification/VerificationPage'
import type { Account, Session } from '../../services/history'

const rules: Record<string, string> = {
  CROSS_DOMAIN_FORM: 'Biểu mẫu gửi thông tin tới địa chỉ khác.',
  OTP_FIELD: 'Trang có ô nhập mã xác thực hoặc mã PIN.',
  PASSWORD_FIELD: 'Trang có ô nhập mật khẩu.',
  SHORT_URL: 'Địa chỉ rút gọn có thể che nơi bạn sẽ đến.',
  IP_HOST: 'Liên kết dùng dãy số thay cho tên miền.',
  NON_STANDARD_PORT: 'Địa chỉ dẫn đến một dịch vụ ít gặp trên trang này.',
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
  const plan = session?.safety ?? a.safety
  const low = level === 'LOW'
  const active = session?.state === 'ACTIVE'
  const done = low || a.route === 'EXPLAIN_ONLY' || !!a.verification_closed || (!!session && !active)
  const hits = Object.keys(rules).filter(code => a.rule_hits?.includes(code)
    && (!a.rule_evidence || Object.hasOwn(a.rule_evidence, code)))
  const scope = a.coverage.reason === 'HTML_INSUFFICIENT'
    ? 'Bản chụp chưa đủ để đánh giá cả trang. Mình chỉ kiểm tra địa chỉ liên kết.'
    : a.mode === 'B1' ? 'Mình chỉ kiểm tra địa chỉ liên kết, chưa đánh giá nội dung trang.'
    : 'Mình đã xem địa chỉ và nội dung trang bạn cung cấp.'
  const subtitle = current?.raised ? 'Tăng từ mức ' + riskText[a.p1.level] + ' sau khi bạn xác nhận'
    : low ? 'Kết quả này không bảo đảm trang an toàn.' : plan?.title
  const why = current?.reasons[0] ?? (hits.length
    ? rules[hits[0]] + ' ' + effects[hits[0]] : a.safety?.possibility ?? explainLink(a))
  const fallback = low ? 'Đối chiếu địa chỉ với trang chính thức trước khi nhập thông tin.'
    : 'Tạm dừng thao tác. Đừng gửi mã hoặc chuyển tiền khi chưa xác minh người nhận.'
  const actions = [...new Set([plan?.now ?? current?.actions[0] ?? fallback, ...current?.actions ?? []])]
  const details = current?.reasons.slice(1) ?? []
  const references = plan ? [plan.source, ...(['bank', 'otp', 'device'].includes(plan.source) ? ['vn'] : []), 'help'] : []
  const Icon = low ? ShieldCheck : ShieldAlert
  const limited = a.status === 'DEGRADED' || a.coverage.reason === 'HTML_INSUFFICIENT'
  const conclusion = session?.state === 'EXPIRED' ? 'Phiên đã hết hạn'
    : session?.stop_reason === 'SKIPPED' ? 'Đã dừng xác minh'
    : session?.stop_reason === 'SOURCE_UNAVAILABLE' ? 'Kết quả kiểm tra ban đầu' : 'Kết luận của Mira'
  return <section className={'card score risk-summary ' + level + (active ? ' ongoing' : '')} aria-label="Kết quả kiểm tra">
    <div className="risk-heading" role="status" aria-atomic="true">
      <span><Icon size={30} aria-hidden="true"/></span>
      <div><h2>Rủi ro {riskText[level]}</h2>{subtitle && <p>{subtitle}</p>}</div>
    </div>
    {done && <h3 className="advice">{conclusion}</h3>}
    {!active && !done && plan && <h3 className="safety-topic">{plan.title}</h3>}
    {low ? <p className="risk-reason">{scope} Hiện mình chưa thấy đủ dấu hiệu để cảnh báo cao hơn.</p>
      : <p className="risk-reason">{why}</p>}
    {details.map(text => <p key={text}>{text}</p>)}
    <aside className="safety-steps">
      <h3>Việc nên làm{done ? '' : ' ngay'}</h3>
      <ol>{actions.map(step => <li key={step}>{step}</li>)}
        {done && plan && <li>{plan.verify}</li>}
      </ol>
    </aside>
    {plan && (done ? <>
      <div className="safety-recovery">
        <h3 className="row"><LifeBuoy size={19} aria-hidden="true"/>{plan.condition}</h3>
        <p>{plan.recovery}</p>
      </div>
      <h3>Để tránh gặp lại</h3>
      <p>{plan.prevent}</p>
    </> : <details className="safety-help">
      <summary>{plan.condition}</summary><p>{plan.recovery}</p>
    </details>)}
    {limited && !low && <p className="risk-limit">{a.mode === 'B1'
      ? scope : 'Một phần dữ liệu chưa thể kiểm tra. Hãy xác minh qua kênh độc lập.'}</p>}
    {!low && <details id={id} className="risk-why">
      <summary>{concise ? 'Xem bằng chứng và chi tiết' : 'Vì sao Mira khuyên như vậy?'}</summary>
      {!limited && <p>{scope}</p>}
      {hits.length > 0 && <ul>{hits.map(code => <li key={code}>{rules[code]} {effects[code]}</li>)}</ul>}
      {current && <p>Mình đã xét câu trả lời bạn xác nhận cùng kết quả kiểm tra ban đầu.</p>}
      <p>Mình chưa xác minh được danh tính người gửi. Một dấu hiệu riêng lẻ chưa đủ để kết luận trang lừa đảo.</p>
      {a.snapshot_expired && <p>Bản chụp đã hết hạn. Bạn có thể kiểm tra lại với bản mới.</p>}
      {plan && !done && <>
        <p>{plan.verify}</p>
        <h3>Để tránh gặp lại</h3>
        <p>{plan.prevent}</p>
      </>}
      {session?.advice_mode && session.advice_mode !== 'GENERAL' && session.advice &&
        <p className="risk-specific">{session.advice}</p>}
      {references.length > 0 && <div className="safety-sources">
        <strong>Hướng dẫn tham khảo</strong>
        {references.map(key => <a key={key} target="_blank" rel="noopener noreferrer" href={sources[key][1]}>
          {sources[key][0]} <ArrowUpRight size={15} aria-hidden="true"/></a>)}
      </div>}
    </details>}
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
      <summary>Liên kết {row.index + 1} · {row.result ? 'Rủi ro ' + riskText[row.result.session?.guidance?.level ?? row.result.p1.level] : 'Chưa có kết quả'}</summary>
      {row.result ? <Facts a={row.result}/> : <>
        <p>{messageFor(row.error.code)}</p>
      </>}
    </details>)}
  </div>
}
