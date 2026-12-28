import { createContext, useContext, useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { AlertTriangle, ArrowLeft, ArrowRight, CheckCircle2, Clock3, Inbox, KeyRound, RefreshCw, X } from 'lucide-react'
import type { components } from '../../services/api.generated'
import { createApiClient } from '../../services/api'
import { validId } from '../../services/assessment'

export type S = components['schemas']
export type Role = S['AdminAccess']['roles'][number]
export type Purpose = 'SUPPORT_CASE' | 'INCIDENT' | 'AUDIT' | 'QUALITY_REVIEW'
export type Ticket = { 'X-Ticket-Ref': string; 'X-Access-Purpose': Purpose }
export type Period = { from: string; to: string }
type Environment = {
  api: ReturnType<typeof createApiClient>
  access: S['AdminAccess']
  has: (...roles: Role[]) => boolean
  period: Period
  firstErrors: boolean
  openErrors: () => void
  expired: () => void
  refresh: () => void
  epoch: number
}
export const Admin = createContext<Environment | null>(null)
export function useAdmin() {
  const env = useContext(Admin)
  if (!env) throw Error('Missing operator session')
  return env
}
type Problem = { message: string; trace?: string; status: number }
type Wire<T> = Promise<{ response: Response; data?: T; error?: unknown }>

const errors: Record<number, string> = {
  401: 'Phiên đăng nhập đã hết hạn.',
  403: 'Tài khoản hoặc phiếu truy cập không có quyền cho thao tác này. Kiểm tra lại phạm vi và thời hạn.',
  404: 'Không còn bản ghi trong phạm vi được phép.',
  409: 'Phiên bản, phạm vi hoặc bằng chứng không còn phù hợp. Tải lại dữ liệu trước khi tiếp tục.',
  410: 'Dữ liệu đã bị xóa hoặc hết hạn.',
  422: 'Dữ liệu gửi lên chưa hợp lệ. Kiểm tra mã, khoảng thời gian và lý do.',
  429: 'Quá nhiều yêu cầu. Vui lòng thử lại sau một phút.',
  503: 'Dịch vụ tạm thời không khả dụng. Chưa thể xác nhận kết quả.',
}
function problem(error: unknown): Problem {
  return error instanceof Response ? {
    status: error.status, message: errors[error.status] ?? 'Yêu cầu không thành công.',
    trace: validId(error.headers.get('X-Trace-Id')) ? error.headers.get('X-Trace-Id')! : undefined,
  } : { status: 0, message: 'Không thể xác nhận phản hồi. Kiểm tra kết nối và tải lại dữ liệu.' }
}
export async function resolve<T>(wire: Wire<T>) {
  const { data, response } = await wire
  if (!response.ok) throw response
  const trace = response.headers.get('X-Trace-Id')
  if (!validId(trace) || !data || typeof data !== 'object') throw Error('Invalid response')
  return { data, trace, audit: response.headers.get('X-Audit-Result') }
}

type Result<T> = { key: string; value?: T; error?: Problem }
export function useRead<T>(key: string, run: (signal: AbortSignal) => Promise<T>, active = true) {
  const { expired, epoch } = useAdmin()
  const [state, set] = useState<Result<T>>()
  const [retry, again] = useState(0)
  const identity = JSON.stringify([key, epoch, retry])
  useEffect(() => {
    if (!active) { set(undefined); return }
    const abort = new AbortController()
    run(abort.signal).then(value => {
      if (!abort.signal.aborted) set({ key: identity, value })
    }).catch(e => {
      if (abort.signal.aborted) return
      const error = problem(e)
      if (error.status === 401) expired()
      set({ key: identity, error })
    })
    return () => abort.abort()
  }, [identity, active, expired])
  const valid = active && state?.key === identity
  const value = valid ? state.value : undefined
  const error = valid ? state.error : undefined
  return { value, error, status: error ? <Issue error={error} retry={() => again(n => n + 1)}/> :
    active && !valid ? <Loading/> : null }
}

export function Loading() {
  return <p role="status" className="ops-loading"><RefreshCw size={18}/> Đang tải dữ liệu…</p>
}
export function Issue({ error, retry }: { error: Problem; retry?: () => void }) {
  return <div className="ops-notice bad" role="alert">
    <AlertTriangle size={19} aria-hidden="true"/>
    <div>{error.message}{error.trace && <small>Mã đối chiếu <code>{error.trace}</code></small>}</div>
    {retry && <button type="button" className="secondary" onClick={retry}>Thử lại</button>}
  </div>
}
export function Empty({ children }: { children: ReactNode }) {
  return <div className="ops-empty"><Inbox aria-hidden="true" size={23}/><p>{children}</p></div>
}
export function Badge({ children, tone = '' }: { children: ReactNode; tone?: 'ok' | 'bad' | 'warn' | 'info' | '' }) {
  return <span className={`ops-badge ${tone}`}>{children}</span>
}
export function Panel({ title, icon, extra, children, className = '' }: {
  title: string; icon?: ReactNode; extra?: ReactNode; children: ReactNode; className?: string
}) {
  return <section className={'ops-panel ' + className}>
    <div className="ops-panel-title"><h2>{icon}{title}</h2>{extra}</div>
    {children}
  </section>
}
export const count = (n: number | null | undefined) => n == null ? '—' : n.toLocaleString('vi-VN', { maximumFractionDigits: 6 })
export const percent = (n: number | null | undefined) => n == null ? '—' : n.toLocaleString('vi-VN', { style: 'percent', maximumFractionDigits: 2 })
export const ms = (n: number | null | undefined) => n == null ? '—' : count(n) + ' ms'
export const time = (at?: string | null) => !at ? '—' : new Date(at).toLocaleString('vi-VN', {
  day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false, timeZone: 'UTC',
})
export const short = (id: string) => id.length > 19 ? id.slice(0, 8) + '…' + id.slice(-6) : id
export function Freshness({ data }: { data: Pick<S['MonitoringSummary'], 'stale'|'partial'|'as_of'|'last_collection'> & { low_volume?: boolean } }) {
  return <div className="ops-fresh" role="status">
    <Badge tone={data.stale ? 'warn' : 'ok'}>{data.stale ? 'STALE · Chậm dữ liệu' : 'Đã đồng bộ'}</Badge>
    {data.partial && <Badge tone="warn">PARTIAL · Thiếu dữ liệu</Badge>}
    {data.low_volume && <Badge>Ít mẫu</Badge>}
    <small><Clock3 size={14}/> Chốt lúc {time(data.as_of)} UTC</small>
    {data.stale && <small>{data.last_collection ? 'Lần thu gần nhất ' + time(data.last_collection) + ' UTC' : 'Chưa nhận tín hiệu từ bộ thu thập.'}</small>}
  </div>
}
export function Stat({ name, value, help, icon, tone = '' }: {
  name: string; value: ReactNode; help: ReactNode; icon?: ReactNode; tone?: string
}) {
  return <div className={'ops-stat ' + tone}>
    <div><span>{name}</span>{icon}</div>
    <strong>{value}</strong><small>{help}</small>
  </div>
}
export function Bars({ items, names = {}, empty = 'Chưa có dữ liệu trong khoảng đã chọn.' }: {
  items: S['OpsCount'][]; names?: Record<string, string>; empty?: string
}) {
  const top = Math.max(1, ...items.map(r => r.n))
  if (!items.length) return <Empty>{empty}</Empty>
  return <ul className="ops-bars">{items.map(r =>
    <li key={r.code}><span>{names[r.code] || r.code}</span>
      <span className="ops-track"><i style={{ width: 100 * r.n / top + '%' }}/></span>
      <strong>{count(r.n)}</strong></li>)}</ul>
}

export function usePages(key: string) {
  const { epoch } = useAdmin()
  const scope = JSON.stringify([key, epoch])
  const [page, set] = useState<{ scope: string; cursors: string[] }>({ scope, cursors: [] })
  const trail = page.scope === scope ? page.cursors : []
  const cursor = trail.at(-1)
  return { cursor, reset: () => set({ scope, cursors: [] }), nav(next?: string | null, partial?: boolean) {
    if (!next && !trail.length && !partial) return null
    return <div className="ops-pager">
      {partial && <small>Danh sách chưa đầy đủ. Thu hẹp bộ lọc để xem chi tiết.</small>}
      <button className="secondary" disabled={!trail.length} onClick={() => set({ scope, cursors: trail.slice(0, -1) })}>
        <ArrowLeft size={16}/> Trang trước
      </button>
      <span>Trang {trail.length + 1}</span>
      <button className="secondary" disabled={!next} onClick={() => next && set({ scope, cursors: [...trail, next] })}>
        Trang sau <ArrowRight size={16}/>
      </button>
    </div>
  } }
}

const purposes = { INCIDENT: 'Điều tra sự cố', SUPPORT_CASE: 'Hỗ trợ theo phiếu', AUDIT: 'Kiểm toán', QUALITY_REVIEW: 'Rà soát chất lượng' }
export function TicketForm({ options, onChange, children }: {
  options: Purpose[]; onChange: (t?: Ticket) => void; children?: ReactNode
}) {
  const [purpose, setPurpose] = useState<Purpose>(options[0])
  const [ref, setRef] = useState('')
  const [error, setError] = useState(false)
  return <form className="ops-fields ops-ticket" autoComplete="off" onSubmit={e => {
    e.preventDefault()
    setError(!validId(ref.trim()))
    if (validId(ref.trim())) onChange({ 'X-Access-Purpose': purpose, 'X-Ticket-Ref': ref.trim() })
  }}>
    {options.length > 1 && <label>Mục đích<select value={purpose} onChange={e => {
      setPurpose(e.target.value as Purpose); onChange(undefined)
    }}>{options.map(p => <option value={p} key={p}>{purposes[p]}</option>)}</select></label>}
    <label>Mã phiếu truy cập<input required type="password" maxLength={36} autoComplete="off"
      value={ref} placeholder="Mã phiếu được cấp" aria-invalid={error} onChange={e => {
        setError(false); setRef(e.target.value); onChange(undefined)
      }}/></label>
    {children}
    <button className="ops-main"><KeyRound size={16}/> Xác thực phiếu</button>
    {error && <p role="alert">Mã phiếu không đúng định dạng UUID.</p>}
  </form>
}


export const reasons = {
  TEAM_CHANGE: 'Thay đổi nhiệm vụ', REVIEWED: 'Đã kiểm tra', ACCESS_REVOKED: 'Thu hồi quyền',
  SECURITY_REVIEW: 'Rà soát bảo mật', ACCOUNT_RECOVERY: 'Khôi phục tài khoản',
  DUPLICATE: 'Trùng phản hồi', OUT_OF_SCOPE: 'Ngoài phạm vi', INSUFFICIENT_EVIDENCE: 'Thiếu bằng chứng',
  INVESTIGATING: 'Bắt đầu điều tra', ISOLATED: 'Đã cô lập', ROLLED_BACK: 'Đã quay lui',
  REPAIRED: 'Đã khắc phục', VERIFIED: 'Đã kiểm chứng', INCIDENT: 'Xử lý sự cố', BUDGET: 'Giới hạn ngân sách',
  SMOKE_VERIFIED: 'Đã kiểm thử sau cô lập', QUALITY_AUDIT: 'Kiểm toán chất lượng',
  QUALITY: 'Kiểm soát chất lượng', RECOVERY: 'Phục hồi', LICENSE: 'Quyền sử dụng',
  OUTDATED: 'Đã lỗi thời', SOURCE_REVOKED: 'Nguồn bị thu hồi', CORRECTION: 'Đính chính',
  SUBMITTED: 'Gửi thẩm định', EXPIRED: 'Hết hạn',
} as const

type Command<R extends string> = { reason: R; idempotency_key: string; evidence_id?: string }
export function Confirm<R extends string>({ title, before, after, resource, choices, run, proof = false, disabled, onDone }: {
  title: string; before: string; after: string; resource: string
  choices: readonly R[]; run: (command: Command<R>) => Wire<unknown>
  proof?: boolean; disabled?: boolean; onDone?: (data: unknown, trace: string) => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [reason, setReason] = useState<R | ''>('')
  const [evidence, setEvidence] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<Problem>()
  const [key, setKey] = useState('')
  const { expired, refresh } = useAdmin()
  const active = useRef(false)
  useEffect(() => { active.current = true; return () => { active.current = false } }, [])
  function open() {
    setKey(crypto.randomUUID()); setError(undefined); setReason(''); setEvidence('')
    dialog.current?.showModal()
  }
  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!reason || busy || (proof && !validId(evidence))) return
    setBusy(true); setError(undefined)
    try {
      const { data, trace } = await resolve(run({
        reason, idempotency_key: key, ...(proof ? { evidence_id: evidence } : {}),
      }))
      dialog.current?.close()
      if (!active.current) return
      onDone?.(data, trace)
      refresh()
    } catch (err) {
      const issue = problem(err)
      if (issue.status === 401) expired()
      setError(issue)
    } finally { setBusy(false) }
  }
  return <>
    <button type="button" className="secondary" disabled={disabled} onClick={open}>{title}</button>
    <dialog ref={dialog} className="ops-confirm" aria-label={title} onCancel={e => { if (busy) e.preventDefault() }}>
      <form onSubmit={submit}>
        <div className="ops-panel-title"><h2>{title}</h2>
          <button aria-label="Đóng" type="button" className="icon" disabled={busy} onClick={() => dialog.current?.close()}><X/></button>
        </div>
        <p>{resource}</p>
        <div className="ops-change"><div><small>Hiện tại</small><strong>{before}</strong></div>
          <ArrowRight size={17}/><div><small>Sau xác nhận</small><strong>{after}</strong></div></div>
        <label>Lý do<select required disabled={busy} value={reason} onChange={e => {
          setReason(e.target.value as R); setKey(crypto.randomUUID())
        }}><option value="">Chọn lý do</option>
          {choices.map(r => <option key={r} value={r}>{reasons[r as keyof typeof reasons] ?? r}</option>)}
        </select></label>
        {proof && <label>Mã truy vết kiểm chứng<input autoComplete="off" value={evidence} maxLength={36} required
          onChange={e => { setEvidence(e.target.value.trim()); setKey(crypto.randomUUID()) }}/></label>}
        {error && <Issue error={error}/>}
        <div className="ops-actions">
          <button type="button" className="secondary" disabled={busy} onClick={() => dialog.current?.close()}>Hủy</button>
          <button className="ops-main" disabled={busy || !reason || (proof && !validId(evidence))}>
            <CheckCircle2 size={17}/>{busy ? 'Đang ghi…' : 'Xác nhận'}
          </button>
        </div>
      </form>
    </dialog>
  </>
}

export function ReadError({ error }: { error: unknown }) {
  return <Issue error={problem(error)}/>
}

export async function sha256(raw: string) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(raw))
  return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('')
}
