import { useCallback, useEffect, useReducer, useRef, useState } from 'react'
import { Activity, ArrowLeft, FileSearch, LoaderCircle, RefreshCw, ShieldAlert } from 'lucide-react'
import { createApiClient } from '../../services/api'
import { Mira } from '../../app/Mira'
import { requestAssessment, type Operation, type Problem, type Report } from '../../services/assessment'
import { setDestination, type Destination } from '../../services/session'
import { usePreferences } from './useAccount'
import { MiraChat, MiraSteps, useMiraHistory } from '../verification/MiraChat'
import { AssessmentForm } from './AssessmentForm'
import { AssessmentReport, CopyId } from './AssessmentReport'
import type { FormMode } from './input'

type Props = { access: string; route: Destination; logout: (message: string) => void; refresh: () => void }

function VersionNotice({ access, report }: { access: string; report: Extract<Report, { kind: 'result' }> }) {
  const [current, setCurrent] = useState<{ release: string; question_version: string } | null>()
  const pinned = report.data.versions
  useEffect(() => {
    const controller = new AbortController()
    const { signal } = controller
    const client = createApiClient(() => access)
    void client.GET('/api/v1/phishing/releases/current', { signal }).then(({ data }) => {
      if (signal.aborted) return
      const valid = (s: unknown) => typeof s === 'string' && /^[a-zA-Z0-9_.+-]{1,80}$/.test(s)
      setCurrent(data && valid(data.release) && valid(data.question_version) ? data : null)
    }).catch(() => { if (!signal.aborted) setCurrent(null) })
    return () => controller.abort()
  }, [access, report])
  if (report.data.session?.stop_reason === 'SOURCE_UNAVAILABLE') {
    return <p role="status">Nguồn của phiên này không còn hiệu lực. Hướng dẫn cũ đã được ẩn. Điểm ban đầu vẫn giữ nguyên.</p>
  }
  if (current === null) return <p role="status">Chưa đối chiếu được phiên bản hiện tại. Kết quả dưới đây dùng bản đã lưu.</p>
  if (!current || (current.release === pinned.kb && current.question_version === pinned.questions)) return null
  return <aside role="status" className="card version-notice">
    <strong>Kho tri thức hoặc bộ câu hỏi đã thay đổi</strong>
    <p>Lượt này giữ bản {pinned.kb} và bộ câu hỏi {pinned.questions}. Lượt mới dùng bản {current.release} và bộ câu hỏi {current.question_version}.</p>
    <p>Điểm và câu trả lời đã lưu không thay đổi. Chọn “Kiểm tra mới” nếu bạn muốn dùng bản hiện tại.</p>
  </aside>
}

function useCountdown(until: number) {
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    if (until <= Date.now()) return
    const timer = window.setInterval(() => {
      const time = Date.now()
      setNow(time)
      if (time >= until) clearInterval(timer)
    }, 250)
    return () => clearInterval(timer)
  }, [until])
  return Math.max(0, Math.ceil((until - Math.max(now, Date.now())) / 1000))
}

export function AssessmentPage({ access, route, logout, refresh }: Props) {
  const account = { access, logout }
  const history = useMiraHistory()
  const preferences = usePreferences(account, !route.support)
  const [formVersion, resetForm] = useReducer(n => n + 1, 0)
  const unavailable = useRef(false)
  const [mode, setMode] = useState<FormMode>(route.support ? 'support' : route.assessment ? 'review' : 'single')
  const [report, setReport] = useState<Report>()
  const [problem, setProblem] = useState<Problem>()
  const [busy, setBusy] = useState(false)
  const [until, setUntil] = useState(0)
  const wait = useCountdown(until)
  const pending = useRef<AbortController | null>(null)
  const last = useRef<Operation | undefined>(undefined)
  const result = useRef<HTMLElement>(null)
  const form = useRef<HTMLDivElement>(null)

  const clear = useCallback((next: FormMode) => {
    pending.current?.abort()
    pending.current = null
    last.current = undefined
    setMode(next)
    resetForm()
    setBusy(false)
    setReport(undefined)
    setProblem(undefined)
    setDestination({ support: next === 'support' })
  }, [])

  const run = useCallback(async (op: Operation) => {
    if (pending.current) return
    const controller = new AbortController()
    pending.current = controller
    last.current = op
    setBusy(true)
    setProblem(undefined)
    setReport(undefined)

    const reply = await requestAssessment(access, op, controller.signal)
    if (controller.signal.aborted) return
    pending.current = null
    setBusy(false)
    // Refresh public readiness on failure and recovery. Never replay a private request here.
    const failed = reply.kind === 'problem' && (reply.status === 0 || reply.status >= 500)
    if (failed || unavailable.current) refresh()
    unavailable.current = failed
    if (reply.kind === 'problem') {
      if (reply.status === 401) {
        const code = reply.trace ? ' Mã truy vết ' + reply.trace : ''
        logout(reply.message + code)
        return
      }
      if (reply.waitUntil) setUntil(reply.waitUntil)
      setProblem(reply)
      return
    }
    // Keep keys in memory only while there are retryable batch items.
    if (reply.kind !== 'results' || !reply.data.some(row => row.error?.retryable)) last.current = undefined
    if (reply.kind === 'result' && op.kind !== 'review') {
      const intro = history.get('home')
      if (intro?.length && !history.has(reply.data.assessment_id)) history.set(reply.data.assessment_id, intro)
      history.delete('home')
    }
    setReport(reply)
    if (reply.kind === 'result') setDestination({ support: false, assessment: reply.data.assessment_id })
  }, [access, logout, refresh, history])

  useEffect(() => {
    clear(route.support ? 'support' : route.assessment ? 'review' : 'single')
    if (route.assessment) {
      setDestination(route)
      void run({ kind: 'review', id: route.assessment })
    }
    return () => { pending.current?.abort() }
  }, [clear, route, run])

  useEffect(() => {
    if (report || problem) result.current?.focus()
  }, [report, problem])

  function reset(next: FormMode) {
    // Feedback can advance the preference revision. Read the authoritative
    // setting for the next assessment without collapsing the current report.
    if (report && next !== 'support' && preferences.value?.remember_presentation) {
      void preferences.run(async api => {
        const current = await api.preferences()
        return () => preferences.setValue(current)
      })
    }
    clear(next)
    requestAnimationFrame(() => form.current?.querySelector<HTMLElement>('#address')?.focus())
  }

  const support = mode === 'support'
  const read = mode === 'review' || support
  const retry = () => { if (last.current && !wait) void run(last.current) }
  if (report) return <section className="report" ref={result} tabIndex={-1} aria-labelledby="report-heading">
    <div className="row between report-title">
      <h1 id="report-heading">{support ? 'Chi tiết truy vết' : report.kind === 'results' ? 'Kết quả theo danh sách' : 'Kết quả kiểm tra'}</h1>
      <button className="secondary" onClick={() => reset(support ? 'support' : 'single')}>
        <ArrowLeft size={17} aria-hidden="true"/>{support ? 'Tra mã khác' : 'Kiểm tra mới'}
      </button>
    </div>
    {import.meta.env.VITE_LOCAL_AGENT === '1' && !support &&
      <p className="replay-note">Bản nghiên cứu trên máy này · Chỉ dùng dữ liệu tổng hợp.</p>}
    {mode === 'review' && report.kind === 'result' &&
      <VersionNotice key={report.data.assessment_id} access={access} report={report}/>}
    {report.kind === 'results' && <><MiraSteps step={1}/>
      <p className="mira-answer">Mira · Mở từng liên kết rồi chọn “Mở lượt để xác minh và góp ý” để mình đối chiếu đúng căn cứ.</p>
    </>}
    <AssessmentReport account={account} concise={!!preferences.value?.concise}
      reload={() => { if (report.kind === 'result') void run({ kind: 'review', id: report.data.assessment_id }) }}
      report={report} retryBatch={last.current?.kind === 'batch' ? retry : undefined}/>
  </section>

  const connectedEntry = !support && !read
  return <>
    <div className="intro">
      <h1>{support ? 'Tra cứu mã truy vết' : 'Kiểm tra liên kết'}</h1>
      <p>{support ? 'Dành cho hỗ trợ và kiểm toán. Mỗi lần tra cứu đều được ghi nhật ký.'
        : import.meta.env.VITE_LOCAL_AGENT === '1' ? 'Bản nghiên cứu · Chỉ dùng dữ liệu tổng hợp. Kết quả được lưu theo tài khoản thử.'
        : 'Nhận diện dấu hiệu lừa đảo mà không cần mở trang đích.'}</p>
    </div>
    {connectedEntry && <MiraSteps step={0}/>}
    <div className={connectedEntry ? 'workspace mira-entry' : 'workspace'}>
      <div ref={form} className="card entry">
        <AssessmentForm allowExplain={preferences.value?.allow_explain} key={formVersion} mode={mode} change={reset} disabled={busy} wait={wait}
          previous={last.current} submit={run} dismiss={() => {
            setProblem(undefined)
            setDestination({ support })
          }}/>
      </div>
      {connectedEntry && <section className="card mira-panel placeholder" aria-label="Cùng Mira kiểm chứng">
        <MiraChat account={account} locked={busy} pose={busy ? 'processing' : problem ? 'insufficient' : 'idle'}
          greeting={busy ? 'Mình đang đối chiếu dữ liệu. Bạn hãy giữ thẻ này mở nhé.'
            : problem ? 'Mình chưa có kết quả. Hãy kiểm tra lại thông tin hoặc thử lại khi có kết nối.'
            : mode === 'batch' ? 'Dán mỗi liên kết trên một dòng. Sau khi kiểm tra, mình sẽ cùng bạn xem từng kết quả.'
            : 'Bạn cứ dán liên kết, đừng mở thử nhé. Mình sẽ cùng bạn xem dấu hiệu đáng ngờ và cách xử lý.'}/>
      </section>}
      <section ref={result} tabIndex={-1} className={connectedEntry && !problem
        ? 'sr-only' : 'card placeholder' + (problem ? ' problem' : '')}
        aria-label="Phản hồi" aria-busy={busy}>
        {busy ? <div role="status">
          {connectedEntry || support ? <LoaderCircle className="spin" size={44} aria-hidden="true"/> : <Mira pose="processing"/>}
          <h2>{read ? 'Đang tra cứu…' : 'Đang kiểm tra…'}</h2>
          <p>{read ? 'Đang lấy dữ liệu theo quyền của bạn.' : 'Hãy giữ thẻ này mở cho đến khi nhận được phản hồi.'}</p>
        </div> : problem ? <>
          {connectedEntry || support ? <ShieldAlert size={44} aria-hidden="true"/> : <Mira pose="insufficient"/>}
          <h2>{read ? 'Chưa thể tra cứu' : 'Chưa có kết quả'}</h2>
          <p role="alert">{problem.status > 0 && <strong>{problem.status} · </strong>}{problem.message}</p>
          {problem.trace && <CopyId title="Mã truy vết" value={problem.trace}/>}
          {problem.retry
            ? <button className="secondary" onClick={retry} disabled={!!wait}>
                <RefreshCw size={17} aria-hidden="true"/>{wait ? `Thử lại sau ${wait} giây` : 'Thử lại'}
              </button>
            : <button className="secondary" onClick={() => reset(support ? 'support' : 'single')}>Bắt đầu lại</button>}
        </> : <>
          {support ? <Activity size={50} aria-hidden="true"/> : read ? <FileSearch size={50} aria-hidden="true"/> : !connectedEntry && <Mira pose="idle"/>}
          <h2>{support ? 'Chờ mã truy vết' : read ? 'Tìm kết quả đã lưu' : 'Chưa có kết quả'}</h2>
          <p>{support ? 'Chỉ các bước xử lý đã được che dữ liệu mới hiển thị ở đây.'
            : read ? 'Nhập mã lượt kiểm tra của bạn để đọc lại mà không cần phân tích lần nữa.'
            : 'Mình là Mira, trợ lý AI. Mình sẽ giúp bạn đọc kết quả và đối chiếu căn cứ. Hệ thống vẫn có thể bỏ sót rủi ro.'}</p>
        </>}
      </section>
    </div>
  </>
}
