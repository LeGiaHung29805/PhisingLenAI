import { useEffect, useRef, useState } from 'react'
import { createApiClient } from '../../services/api'
import { validId } from '../../services/assessment'
import type { Account, Session } from '../../services/history'
import type { components } from '../../services/api.generated'

type Schema = components['schemas']
type Props = { account: Account, assessment: string, session: Session, locked: boolean, refresh: () => void }
type Option = { topic: string, code: string, label: string }
type Confirm = Schema['ContextConfirm']
type Preview = { payload: Confirm, before: string | null, next: string, remove: boolean }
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

export function ContextPanel({ account, assessment, session, locked, refresh }: Props) {
  const [selected, select] = useState('')
  const [topic, setTopic] = useState('')
  const [line, setLine] = useState('')
  const worker = useRef<Worker | null>(null)
  useEffect(() => () => { worker.current?.terminate(); worker.current = null }, [])
  const [state, show] = useState<Schema['ContextSnapshot']>()
  const [draft, preview] = useState<Preview>()
  const [notice, message] = useState('')
  const [busy, setBusy] = useState(false)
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
  const read = () => send(async signal => {
    const { data, response } = await api.GET(path, { params, signal })
    if (signal.aborted) return
    if (!data || !Array.isArray(data.facts) || data.revision !== session.session_version) {
      return problem(data ? 409 : response.status)
    }
    show(data)
  })
  const propose = async (option: Option, remove: boolean, signal: AbortSignal, expected?: string | null) => {
    if (!state) return
    preview(undefined)
    const body: Schema['ContextProposal'] = { topic: option.topic, code: option.code, object_key: 'A',
      revision: state.revision, retract: remove, idempotency_key: crypto.randomUUID() }
    const { data, response } = await api.POST('/api/v1/phishing/assessments/{assessment}/sessions/{session}/context/proposals',
      { params, signal, body })
    if (signal.aborted) return
    if (!data || !validId(data.proposal_id) || data.revision !== state.revision ||
      (expected !== undefined && data.replaces !== expected) || (remove && data.replaces !== option.code) || (data.replaces !== null &&
      !state.facts.some(v => v.topic === option.topic && v.object_key === 'A' && v.code === data.replaces && name(v.code)))) {
      return problem(response.status)
    }
    preview({ before: data.replaces, next: option.code, remove,
      payload: { revision: data.revision, proposal_id: data.proposal_id, request_id: crypto.randomUUID() } })
  }
  const prepare = (option: Option, remove: boolean) => send(signal => propose(option, remove, signal))
  const interpret = () => send(async signal => {
    if (!state || !topic || !line.trim()) return
    type Match = { topic: string; code: string; retract: boolean; previous: string | null }
    const payload = { line, topic, facts: state.facts }
    setLine('')
    let match: Match | null
    try {
      const w = worker.current ??= new Worker('/local-agent/worker.mjs', { type: 'module' })
      match = await new Promise<Match | null>((resolve, reject) => {
        const stop = () => reject(new Error('local input unavailable'))
        signal.addEventListener('abort', stop, { once: true })
        w.onerror = stop
        w.onmessage = e => {
          signal.removeEventListener('abort', stop)
          w.onmessage = null
          w.onerror = null
          if (e.data?.unavailable) stop()
          else resolve(e.data?.proposal ?? null)
        }
        w.postMessage(payload)
      })
    } catch {
      worker.current?.terminate()
      worker.current = null
      return message('Chưa tải được bộ đọc cục bộ. Bạn có thể chọn dữ kiện bên dưới.')
    }
    if (signal.aborted) return
    const choice = choices.find(v => v.topic === topic && v.code === match?.code)
    if (!match || !choice || match.topic !== topic || typeof match.retract !== 'boolean' ||
      !(match.previous === null || choices.some(v => v.topic === topic && v.code === match.previous))) {
      return message('Chưa xác định được một thay đổi. Hãy nói một ý của bạn hoặc chọn dữ kiện bên dưới.')
    }
    await propose(choice, match.retract, signal, match.previous)
  })
  const confirm = (p: Preview) => send(async signal => {
    const { data, response } = await api.POST('/api/v1/phishing/assessments/{assessment}/sessions/{session}/context/confirm',
      { params, signal, body: p.payload })
    if (signal.aborted) return
    if (!data || data.revision !== p.payload.revision + 1) return problem(response.status)
    preview(undefined)
    show(undefined)
    select('')
    refresh()
  })
  const option = choices.find(v => v.code === selected)
  const facts = choices.filter(c => state?.facts.some(v => v.topic === c.topic && v.object_key === 'A' && v.code === c.code))
  return <details className="supplement" onToggle={e => {
    if (e.currentTarget.open && !state && !busy) void read()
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
          onClick={() => void interpret()}>Tìm mã và xem trước</button>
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
    {draft && <div className="preview" role="status">
      <p>{draft.remove ? 'Rút thông tin' : draft.before ? 'Thay “' + name(draft.before) + '” bằng' : 'Bổ sung'} <b>{name(draft.next)}</b></p>
      <div className="actions">
        <button type="button" className="primary" disabled={disabled} onClick={() => void confirm(draft)}>Xác nhận dữ kiện</button>
        <button type="button" className="quiet" disabled={disabled} onClick={() => preview(undefined)}>Hủy xem trước</button>
      </div>
    </div>}
    <div aria-live="polite">{busy ? 'Đang kiểm tra dữ kiện…' : notice}</div>
    {!state && !busy && <button type="button" className="quiet" onClick={refresh}>Đọc lại thông tin phiên</button>}
  </details>
}
