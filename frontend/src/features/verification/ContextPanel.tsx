import { useEffect, useImperativeHandle, type Ref, useRef, useState } from 'react'
import { createApiClient } from '../../services/api'
import { validId } from '../../services/assessment'
import type { Account, Session, Answer } from '../../services/history'
import type { components } from '../../services/api.generated'

type Schema = components['schemas']
export type ContextInput = { review: (topic: string, line: string) => void }
type Props = { input?: Ref<ContextInput>, account: Account, assessment: string, session: Session, locked: boolean, pauseQuestion: (paused: boolean) => void, refresh: () => void, submit: (body: Answer) => void }
type Option = { topic: string, code: string, label: string }
type Confirm = Schema['ContextConfirm']
type Preview = { payload: Confirm, before: string | null, next: string, remove: boolean, follow?: Option }
type Match = { topic: string; code: string; retract: boolean; previous: string | null }
type Interpretation = { status: string; changes: Match[] }
const notices: Record<string, string> = {
  known: 'Bạn đã xác nhận thông tin này. Không cần xác nhận lại.',
  unsupported: 'Chưa có lựa chọn cho trường hợp đã nộp đủ. Bạn có thể kết thúc với các dữ kiện đã xác nhận.',
  conflict: 'Ý mới khác với dữ kiện đã xác nhận. Để thay đổi, hãy nói rõ “đính chính” hoặc sửa lựa chọn bên dưới.',
}
const jobSlot = (code: string) => ['PART_PAID','UNPAID'].includes(code) ? 0 : 1
const groups = [
  ['JOB', 'Tuyển dụng', [
    ['UNPAID', 'Tôi chưa nộp cọc'], ['PART_PAID', 'Tôi đã nộp một phần tiền cọc'],
    ['SAME', 'Bên nhận cọc vẫn như cũ'], ['CHANGED', 'Bên nhận cọc đã thay đổi'],
  ]],
  ['INVEST', 'Đầu tư', [
    ['DISPLAY', 'Chỉ thấy tiền trên sàn'], ['CREDITED', 'Đã kiểm tra tiền về ngân hàng'],
    ['FEE_EXTRA', 'Họ yêu cầu nộp phí riêng'], ['FEE_DEDUCT', 'Phí trừ trong khoản rút'],
  ]],
  ['RECOVERY', 'Dịch vụ lấy lại tiền', [
    ['FEE_UNPAID', 'Tôi chưa trả phí dịch vụ'], ['FEE_SENT', 'Tôi đã trả phí dịch vụ'],
    ['ACCESS_DENIED', 'Tôi chưa cho điều khiển thiết bị'], ['ACCESS_GIVEN', 'Tôi đã cho điều khiển thiết bị'],
  ]],
] as const
const choices: Option[] = groups.flatMap(([topic, , items]) => items.map(([code, label]) => ({ topic, code, label })))
const path = '/api/v1/phishing/assessments/{assessment}/sessions/{session}/context'
const name = (code: string) => choices.find(v => v.code === code)?.label
const describe = (status: number) => status === 409 ? 'Phiên đã thay đổi. Hãy đọc lại trước khi chọn.'
  : status === 422 ? 'Kho tri thức của phiên này chưa hỗ trợ lựa chọn đó.'
  : 'Chưa xác nhận được kết quả. Hãy đọc lại phiên trước khi tiếp tục.'

type Plan = {
  topic: string | null, question: string, prompt: string, why: string, text?: string, refs?: string[],
  confirmed: string[], options: string[]
}

export function contextPlan(session: Session) {
  const p = (session as Session & {context_plan?: Plan}).context_plan
  if (!p || session.state !== 'ACTIVE' || p.question !== session.pending_question_id ||
    p.prompt !== session.next_question || typeof p.why !== 'string' ||
    !Array.isArray(p.options) || !Array.isArray(p.confirmed) ||
    ![...p.options, ...p.confirmed].every(code => choices.some(v => v.topic === p.topic && v.code === code)) ||
    p.options.some(code => p.confirmed.includes(code)) ||
    (p.text && (typeof p.text !== 'string' || !Array.isArray(p.refs) || !p.refs.length ||
        !p.refs.every(ref => typeof ref === 'string' && ref.startsWith('ITEM:'))))) return
  return p
}

export function ContextPanel({ input, account, assessment, session, locked, pauseQuestion, refresh, submit }: Props) {
  const plan = contextPlan(session)
  const details = useRef<HTMLDetailsElement>(null)
  const [selected, select] = useState('')
  const [topic, setTopic] = useState(plan?.topic ?? '')
  const [line, setLine] = useState('')
  const worker = useRef<Worker | null>(null)
  useEffect(() => () => { worker.current?.terminate(); worker.current = null }, [])
  const [state, show] = useState<Schema['ContextSnapshot']>()
  const [draft, preview] = useState<Preview>()
  const [notice, message] = useState('')
  const [busy, setBusy] = useState(false)
  const [firstSaved, setFirstSaved] = useState(false)
  useEffect(() => {
    pauseQuestion(!!draft || busy || firstSaved)
    return () => pauseQuestion(false)
  }, [draft, busy, firstSaved, pauseQuestion])
  const current = useRef<AbortController | null>(null)
  const api = createApiClient(() => account.access)
  const params = { path: { assessment, session: session.session_id } }
  useEffect(() => () => { current.current?.abort(); current.current = null }, [])
  const disabled = locked || busy
  async function send(work: (signal: AbortSignal) => Promise<void>) {
    if (disabled || current.current) return
    const ctrl = new AbortController()
    current.current = ctrl
    message('')
    setBusy(true)
    try { await work(AbortSignal.any([ctrl.signal, AbortSignal.timeout(30000)])) }
    catch { if (!ctrl.signal.aborted) { preview(undefined); message(describe(0)) } }
    finally { if (current.current === ctrl) { current.current = null; setBusy(false) } }
  }
  const problem = (status: number) => {
    preview(undefined)
    if (status === 401) return account.logout('Hãy đăng nhập lại để tiếp tục.')
    message(describe(status))
    show(undefined)
  }
  const read = (next?: Option) => send(async signal => {
    const { data, response } = await api.GET(path, { params, signal })
    if (signal.aborted) return
    if (!data || !Array.isArray(data.facts) || data.revision !== session.session_version) {
      return problem(data ? 409 : response.status)
    }
    show(data)
    if (next) await propose(next, false, signal, null, data)
  })
  const propose = async (option: Option, remove: boolean, signal: AbortSignal, expected?: string | null, snapshot = state, follow?: Option) => {
    if (!snapshot) return
    preview(undefined)
    const body: Schema['ContextProposal'] = { topic: option.topic, code: option.code, object_key: 'A',
      revision: snapshot.revision, retract: remove, idempotency_key: crypto.randomUUID() }
    const { data, response } = await api.POST('/api/v1/phishing/assessments/{assessment}/sessions/{session}/context/proposals',
      { params, signal, body })
    if (signal.aborted) return
    if (!data || !validId(data.proposal_id) || data.revision !== snapshot.revision ||
      (expected !== undefined && data.replaces !== expected) || (remove && data.replaces !== option.code) || (data.replaces !== null &&
      !snapshot.facts.some(v => v.topic === option.topic && v.object_key === 'A' && v.code === data.replaces && name(v.code)))) {
      return problem(response.status)
    }
    preview({ before: data.replaces, next: option.code, remove, follow,
      payload: { revision: data.revision, proposal_id: data.proposal_id, request_id: crypto.randomUUID() } })
  }
  const prepare = (option: Option, remove: boolean) => send(signal => propose(option, remove, signal))
  useImperativeHandle(input, () => ({
    review(topic, line) {
      if (!details.current || disabled || draft || firstSaved) return
      details.current.open = true
      setTopic(topic)
      void interpret(topic, line)
      details.current.scrollIntoView({block: 'nearest'})
    },
  }))
  const interpret = (topic: string, line: string) => send(async signal => {
    if (!topic || !line.trim()) return
    let snapshot = state
    if (!snapshot) {
      const { data, response } = await api.GET(path, { params, signal })
      if (signal.aborted) return
      if (!data || !Array.isArray(data.facts) || data.revision !== session.session_version) {
        return problem(data ? 409 : response.status)
      }
      snapshot = data
      show(data)
    }
    const facts = snapshot.facts
    const payload = { line, topic, facts, question: plan?.topic === topic ? plan.question : undefined }
    setLine('')
    let result: Interpretation
    try {
      const w = worker.current ??= new Worker('/local-agent/worker.mjs', { type: 'module' })
      result = await new Promise<Interpretation>((resolve, reject) => {
        const stop = () => reject(new Error('local input unavailable'))
        signal.addEventListener('abort', stop, { once: true })
        w.onerror = stop
        w.onmessage = e => {
          signal.removeEventListener('abort', stop)
          w.onmessage = null
          w.onerror = null
          if (e.data?.unavailable) stop()
          else resolve(e.data)
        }
        w.postMessage(payload)
      })
    } catch {
      worker.current?.terminate()
      worker.current = null
      return message('Chưa tải được bộ đọc cục bộ. Bạn có thể chọn dữ kiện bên dưới.')
    }
    if (signal.aborted) return
    const fallback = 'Chưa xác định được một thay đổi. Hãy nói một ý của bạn hoặc chọn dữ kiện bên dưới.'
    if (!result || !Array.isArray(result.changes) || result.changes.length > 2) return message(fallback)
    if (!result.changes.length) {
      return message(Object.hasOwn(notices, result.status) ? notices[result.status] : fallback)
    }
    const [match, second] = result.changes
    const choice = choices.find(v => v.topic === topic && v.code === match?.code)
    const follow = choices.find(v => v.topic === topic && v.code === second?.code)
    if (result.status !== 'preview' || !match || !choice || match.topic !== topic ||
      typeof match.retract !== 'boolean' ||
      !(match.previous === null || choices.some(v => v.topic === topic && v.code === match.previous)) ||
      (!match.retract && facts.some(f => f.topic === topic && f.object_key === 'A' && f.code === match.code)) ||
      (result.changes.length === 2 && (!second || !follow || topic !== 'JOB' || second.topic !== topic ||
        second.retract !== false || match.retract || second.previous !== null ||
        jobSlot(second.code) !== 1 || jobSlot(match.code) !== 0 ||
        facts.some(f => f.topic === topic && jobSlot(f.code) === 1)))) return message(fallback)
    await propose(choice, match.retract, signal, match.previous, snapshot, follow)
  })
  const confirm = (p: Preview) => send(async signal => {
    const { data, response } = await api.POST('/api/v1/phishing/assessments/{assessment}/sessions/{session}/context/confirm',
      { params, signal, body: p.payload })
    if (signal.aborted) return
    if (!data || data.revision !== p.payload.revision + 1) return problem(response.status)
    preview(undefined)
    show(undefined)
    select('')
    if (p.follow) {
      // Keep only a candidate code. Re-read the exact revision after the
      // first explicit approval. A changed head invalidates the second draft.
      setFirstSaved(true)
      const fresh = await api.GET(path, { params, signal })
      if (signal.aborted) return
      const view = fresh.data
      if (!view || view.revision !== data.revision || !Array.isArray(view.facts) ||
        !view.facts.some(f => f.topic === 'JOB' && f.object_key === 'A' && f.code === p.next) ||
        view.facts.some(f => f.topic !== 'JOB' || f.object_key !== 'A' || jobSlot(f.code) === 1)) {
        return problem(view ? 409 : fresh.response.status)
      }
      return propose(p.follow, false, signal, null, view)
    }
    refresh()
  })
  const option = choices.find(v => v.code === selected)
  const facts = choices.filter(c => state?.facts.some(v => v.topic === c.topic && v.object_key === 'A' && v.code === c.code))
  const suggest = (choice: Option) => {
    if (details.current) details.current.open = true
    if (!state) void read(choice)
    else void prepare(choice, false)
  }
  return <>
    {plan && !firstSaved && <section className="question" aria-live="polite" data-guidance={plan.question}>
      {plan.confirmed.length > 0 && <p>Đã xác nhận · {plan.confirmed.map(name).join(' · ')}</p>}
      {plan.text && <>
        <p>{plan.text}</p>
        <small style={{overflowWrap:'anywhere'}}>Mục tham chiếu · {plan.refs?.join(' · ')}</small>
      </>}
      {!draft && <>
        <h3>{plan.prompt}</h3>
        <p>{plan.why}</p>
        <div className="actions" style={{flexWrap:'wrap'}}>
          {choices.filter(c => c.topic === plan.topic && plan.options.includes(c.code)).map(c =>
            <button type="button" className="secondary" disabled={disabled} key={c.code}
              onClick={() => suggest(c)}>{c.label}</button>)}
          <button type="button" className="primary" disabled={disabled} onClick={() => submit({
            skip:true, session_id:session.session_id, session_version:session.session_version,
            question_id:plan.question, idempotency_key:crypto.randomUUID(),
          })}>{plan.options.length ? 'Chưa rõ hoặc trường hợp khác · kết thúc tư vấn' : 'Hoàn tất tư vấn'}</button>
        </div>
      </>}
    </section>}
    <details ref={details} className="supplement" onToggle={e => {
    if (e.currentTarget.open && !state && !busy && !firstSaved) void read()
  }}>
    <summary>Bổ sung hoặc rút dữ kiện</summary>
    <p>Chọn từng ý của cùng một sự việc. Chỉ mã lựa chọn được gửi để xem trước. Điểm ban đầu giữ nguyên.</p>
    {state && !draft && <>
      {facts.map(f => <div className="row between" key={f.code}>
        <span>{f.label}</span>
        <button className="quiet" type="button" disabled={disabled} aria-label={'Rút ý ' + f.label}
          onClick={() => void prepare(f, true)}>Rút ý này</button>
      </div>)}
      {import.meta.env.VITE_LOCAL_AGENT === '1' && <fieldset style={{ minWidth: 0 }}>
        <legend>Diễn đạt bằng lời của bạn</legend>
        <p id="local-note">Câu chỉ được xử lý trên thiết bị. Không nhập mật khẩu, mã xác thực hoặc số tài khoản.
          Khi xem trước, trình duyệt gửi mã dữ kiện đề xuất. Bạn quyết định có lưu hay không.</p>
        <label>Nhóm tình huống
          <select style={{ width: '100%' }} disabled={disabled} value={topic}
            onChange={e => {setTopic(e.target.value); setLine(''); message('')}}>
            <option value="">Chọn nhóm</option>
            {groups.map(([key,label]) => <option key={key} value={key}>{label}</option>)}
          </select>
        </label>
        <label>Câu bổ sung hoặc đính chính
          <input type="text" style={{ width: '100%', boxSizing: 'border-box' }} value={line}
            autoComplete="off" autoCorrect="off" spellCheck={false} maxLength={500} aria-describedby="local-note"
            disabled={!topic || disabled} onChange={e => setLine(e.target.value)}/>
        </label>
        <button className="secondary" type="button" disabled={!topic || !line.trim() || disabled}
          onClick={() => void interpret(topic, line)}>Tìm mã và xem trước</button>
      </fieldset>}
      <label>Dữ kiện của bạn
        <select style={{width:'100%',maxWidth:'100%'}} value={selected} disabled={disabled}
          onChange={e => select(e.target.value)}>
          <option value="">Chọn một thông tin</option>
          {groups.map(([key, group, items]) => <optgroup label={group} key={key}>
            {items.map(([code, label]) => <option key={code} value={code}
              disabled={facts.some(f => f.code === code)}>{label}</option>)}
          </optgroup>)}
        </select>
      </label>
      <button className="secondary" disabled={!option || disabled} type="button"
        onClick={() => option && void prepare(option, false)}>Xem trước dữ kiện</button>
    </>}
    {firstSaved && <p>Đã lưu ý thứ nhất. Ý thứ hai chỉ được lưu nếu bạn xác nhận riêng.</p>}
    {draft && <div className="preview mira-answer" role="status">
      <strong>Mình hiểu như thế này</strong>
      {draft.follow && <p>Có hai ý trong câu. Hãy kiểm tra từng ý. Ý tiếp theo là “{draft.follow.label}”.</p>}
      <p>{draft.remove ? 'Rút thông tin' : draft.before ? 'Thay “' + name(draft.before) + '” bằng' : 'Bổ sung'} <b>{name(draft.next)}</b></p>
      <div className="actions">
        <button type="button" className="primary" disabled={disabled} onClick={() => void confirm(draft)}>Xác nhận dữ kiện</button>
        <button type="button" className="quiet" disabled={disabled} onClick={() => firstSaved ? refresh() : preview(undefined)}>Hủy xem trước</button>
      </div>
    </div>}
    <div aria-live="polite">{busy ? 'Đang kiểm tra dữ kiện…' : notice}</div>
    {!state && !draft && !busy && <button type="button" className="quiet" onClick={refresh}>Đọc lại thông tin phiên</button>}
  </details>
  </>
}
