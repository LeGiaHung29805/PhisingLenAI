import { useCallback, useEffect, useMemo, useReducer, useState } from 'react'
import {
  Activity, CalendarClock, Layers, BookOpenCheck, Boxes, ChartNoAxesCombined, ChevronRight, Database, Fingerprint,
  Gauge, History, KeyRound, MessagesSquare, RefreshCw, ShieldCheck, Siren, UsersRound,
} from 'lucide-react'
import { createApiClient } from '../../services/api'
import { Admin, Badge, Loading, ReadError, resolve, type Role, type S, type Period } from './shared'
import { Overview, AgentOps } from './Dashboard'
import { TraceView } from './TraceView'
import { Users, Feedback } from './Accounts'
import { Incidents, AuditLog } from './Incidents'
import { KnowledgeReview, Models, Sources } from './KnowledgeReview'
import { Cards, Jobs } from './Editorial'
import { Reports } from './Reports'
import './admin.css'

const sections = [
  ['overview', 'Tổng quan', Gauge, ['SUPPORT', 'AUDITOR'], Overview],
  ['traces', 'Truy vết', Fingerprint, ['SUPPORT', 'AUDITOR'], TraceView],
  ['agentops', 'AgentOps', Activity, ['SUPPORT', 'AUDITOR'], AgentOps],
  ['incidents', 'Sự cố', Siren, ['SUPPORT', 'RELEASER', 'AUDITOR'], Incidents],
  ['users', 'Tài khoản', UsersRound, ['RELEASER', 'SUPPORT'], Users],
  ['sources', 'Nguồn dữ liệu', Database, ['KB_EDITOR', 'KB_REVIEWER', 'RELEASER'], Sources],
  ['knowledge', 'Kho tri thức', BookOpenCheck, ['KB_EDITOR', 'KB_REVIEWER', 'RELEASER', 'AUDITOR'], KnowledgeReview],
  ['cards', 'Mẫu ngữ cảnh', Layers, ['KB_REVIEWER', 'RELEASER'], Cards],
  ['jobs', 'Thu thập định kỳ', CalendarClock, ['RELEASER'], Jobs],
  ['feedback', 'Góp ý', MessagesSquare, ['SUPPORT', 'KB_REVIEWER'], Feedback],
  ['models', 'Mô hình', Boxes, ['RELEASER', 'ML_ENGINEER', 'AUDITOR'], Models],
  ['reports', 'Chất lượng', ChartNoAxesCombined, ['ML_ENGINEER', 'AUDITOR'], Reports],
  ['audit', 'Nhật ký truy cập', History, ['AUDITOR'], AuditLog],
] as const

const choices = [[15, '15 phút'], [60, '1 giờ'], [1440, '24 giờ'], [10080, '7 ngày']] as const
type Props = { access: string; logout: (message?: string) => void; section?: string }

export default function AdminPage({ access: token, logout, section }: Props) {
  const api = useMemo(() => createApiClient(() => token), [token])
  const [grant, setGrant] = useState<{ section?: string; data: S['AdminAccess'] }>()
  const [failure, setFailure] = useState<unknown>()
  const [minutes, duration] = useState(60)
  const [custom, setCustom] = useState<Period>()
  const [firstErrors, setFirstErrors] = useState(false)
  const [invalidDate, setInvalidDate] = useState(false)
  const [epoch, refresh] = useReducer(n => n + 1, 0)
  const expired = useCallback(() => logout('Phiên đã hết hạn. Vui lòng đăng nhập lại.'), [logout])
  useEffect(() => {
    const abort = new AbortController()
    setFailure(undefined)
    async function verify() {
      try {
        const { data } = await resolve(api.GET('/api/v1/admin/access', { signal: abort.signal }))
        if (abort.signal.aborted) return
        if (!Array.isArray(data.roles)) throw Error('Unverified grant')
        setGrant({ section, data }); setFailure(undefined)
      } catch (e) {
        if (abort.signal.aborted) return
        if (e instanceof Response && e.status === 401) expired()
        setGrant(undefined); setFailure(e)
      }
    }
    void verify()
    const timer = window.setInterval(() => { if (!document.hidden) void verify() }, 60_000)
    const visibility = () => { if (!document.hidden) void verify() }
    document.addEventListener('visibilitychange', visibility)
    return () => { abort.abort(); window.clearInterval(timer); document.removeEventListener('visibilitychange', visibility) }
  }, [api, section, expired, epoch])
  const period = useMemo(() => {
    if (custom) return custom
    const at = Date.now()
    return { from: new Date(at - minutes * 60000).toISOString(), to: new Date(at).toISOString() }
  }, [minutes, custom, epoch])
  useEffect(() => {
    if (section !== 'traces') setFirstErrors(false)
  }, [section])
  const showActive = useCallback((nav: HTMLElement | null) => {
    if (!nav || nav.scrollWidth <= nav.clientWidth) return
    const selected = nav.querySelector<HTMLElement>('[aria-current="page"]')
    if (!selected) return
    const { left, width } = selected.getBoundingClientRect()
    nav.scrollLeft += left - nav.getBoundingClientRect().left - (nav.clientWidth - width) / 2
  }, [])
  if (failure) return <div className="ops ops-denied">
    <KeyRound size={28}/><h1>Quyền truy cập vận hành</h1>
    <ReadError error={failure}/>
    <button className="secondary" onClick={refresh}>Kiểm tra lại quyền</button>
  </div>
  if (!grant || grant.section !== section) return <Loading/>
  const access = grant.data
  const has = (...roles: Role[]) => roles.some(r => access.roles.includes(r))
  const allowed = sections.filter(item => has(...item[3]))
  const current = section ? allowed.find(item => item[0] === section) : allowed[0]
  const Content = current?.[4]
  const key = current?.[0]
  const timed = ['overview', 'agentops', 'traces', 'audit'].includes(key || '')
  return <Admin.Provider value={{ api, access, has, period, epoch, expired, refresh, firstErrors, openErrors: () => setFirstErrors(true) }}>
    <div className="ops">
      <aside>
        <div className="ops-brand"><ShieldCheck size={20}/><span>Vận hành</span></div>
        <nav key={key} ref={showActive} aria-label="Khu vực quản trị">
          {allowed.map(([slug, title, Icon]) => <a key={slug} href={'#/admin/' + slug}
            aria-current={key === slug ? 'page' : undefined}>
            <Icon size={18} aria-hidden="true"/><span>{title}</span>
            {key === slug && <ChevronRight size={15} aria-hidden="true"/>}
          </a>)}
        </nav>
        <div className="ops-roles"><small>Quyền hiện tại</small>
          {access.roles.filter(r => r !== 'USER').map(r => <code key={r}>{r}</code>)}
        </div>
      </aside>
      <div className="ops-body">
        <div className="ops-top">
          <div>
            <div className="ops-crumb">Vận hành <ChevronRight size={14}/><Badge tone="info">{access.env}</Badge></div>
            <h1>{current?.[1] || 'Không có quyền truy cập'}</h1>
          </div>
          <div className="ops-actions">
            {timed && <select aria-label="Khoảng thời gian" value={custom ? 0 : minutes} onChange={e => {
              const next = Number(e.target.value)
              duration(next || minutes)
              setCustom(next ? undefined : period)
              setInvalidDate(false)
              if (next) refresh()
            }}>
              {choices.map(([v, text]) => <option key={v} value={v}>{text} qua</option>)}
              <option value="0">Tùy chỉnh UTC</option>
            </select>}
            <button className="secondary" onClick={refresh}><RefreshCw size={16}/> Làm mới</button>
          </div>
        </div>
        {timed && custom && <form className="ops-fields ops-range" onSubmit={e => {
          e.preventDefault()
          const form = new FormData(e.currentTarget)
          const a = Date.parse(form.get('start') + 'Z')
          const b = Date.parse(form.get('end') + 'Z')
          const day = 86400000
          const past = key === 'audit' ? 90 : 30
          const bad = !Number.isFinite(a + b) || a >= b || b - a > 7 * day || b > Date.now() ||
            a < Date.now() - past * day
          setInvalidDate(bad)
          if (!bad) setCustom({ from: new Date(a).toISOString(), to: new Date(b).toISOString() })
        }}>
          <label>Từ (UTC)<input required type="datetime-local" name="start" defaultValue={period.from.slice(0, 16)}/></label>
          <label>Đến trước (UTC)<input required type="datetime-local" name="end" defaultValue={period.to.slice(0, 16)}/></label>
          <button className="ops-main">Áp dụng khoảng giờ</button>
          {invalidDate && <small role="alert">Chọn tối đa 7 ngày liên tiếp trong {key === 'audit' ? 90 : 30} ngày qua.</small>}
        </form>}
        {Content ? <Content key={String(key) + access.revision + access.roles.join()}/> :
          <div role="alert" className="ops-notice warn">Chọn một mục được cấp quyền trong thanh điều hướng.</div>}
      </div>
    </div>
  </Admin.Provider>
}
