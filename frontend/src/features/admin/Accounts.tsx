import { useState } from 'react'
import { Search, ShieldCheck } from 'lucide-react'
import { validId } from '../../services/assessment'
import {
  Badge, Confirm, Empty, Panel, resolve, TicketForm, time, useAdmin, usePages, useRead, type Role, type S,
  type Ticket,
} from './shared'

const roles: Role[] = ['USER', 'SUPPORT', 'KB_EDITOR', 'KB_REVIEWER', 'RELEASER', 'ML_ENGINEER', 'AUDITOR']
const kinds = { FALSE_POSITIVE: 'Cảnh báo nhầm', MISSED_SIGN: 'Bỏ sót dấu hiệu', UNCLEAR: 'Chưa rõ ràng',
  IRRELEVANT_QUESTION: 'Câu hỏi chưa phù hợp', UNHELPFUL: 'Tư vấn chưa hữu ích' }
const decisions = { PENDING: 'Chờ thẩm định', REVIEWED: 'Đã xem xét', REJECTED: 'Đã từ chối' }

function Account({ row }: { row: S['UserEntry'] }) {
  const { api, has } = useAdmin()
  const [newRoles, edit] = useState(row.roles)
  const enabled = row.state === 'ACTIVE'
  const requester = newRoles.includes('RELEASER') && !row.roles.includes('RELEASER')
  const params = { path: { id: row.id } }
  const resource = 'Tài khoản ' + row.subject_masked + ' · v' + row.revision
  const changed = newRoles.join() !== row.roles.join()
  const current = enabled ? 'Hoạt động' : 'Đã vô hiệu'
  const roleNames = row.roles.join(', ') || 'Chưa có quyền'
  return <li>
    <div className="ops-panel-title">
      <div className="ops-actions"><strong>{row.subject_masked}</strong>{row.self && <Badge>Bạn</Badge>}
        <Badge tone={enabled ? 'ok' : 'warn'}>{current}</Badge><small>v{row.revision}</small>
      </div>
      {has('RELEASER') && !row.self &&
        <Confirm title={enabled ? 'Vô hiệu hóa' : 'Kích hoạt'} resource={resource} before={current}
          after={enabled ? 'Đã vô hiệu' : 'Hoạt động'}
          choices={enabled ? ['ACCESS_REVOKED','SECURITY_REVIEW'] as const : ['ACCOUNT_RECOVERY','REVIEWED'] as const}
          run={cmd => api.PATCH('/api/v1/admin/users/{id}/state', { params,
            body: { ...cmd, expected_revision: row.revision, state: enabled ? 'DISABLED' : 'ACTIVE' } })}/>}
    </div>
    <code>{row.id}</code><small>{roleNames}</small>
    {has('RELEASER') && !row.self && <>
      {row.proposal && <div className="ops-notice warn">
        <div>Chờ người phát hành thứ hai xác nhận <strong>{row.proposal.join(', ')}</strong></div>
        {row.can_approve && <Confirm title="Duyệt đề xuất" before={roleNames} after={row.proposal.join(', ')}
          resource={resource} choices={['REVIEWED'] as const}
          run={cmd => api.PUT('/api/v1/admin/users/{id}/roles', { params,
            body: { ...cmd, expected_revision: row.revision, roles: row.proposal! } })}/>}
      </div>}
      <details>
        <summary><ShieldCheck size={16}/> Điều chỉnh quyền</summary>
        <div className="ops-fields">
          {roles.map(role => <label className="ops-check" key={role}>
            <input type="checkbox" checked={newRoles.includes(role)} onChange={e => edit(e.target.checked
              ? [...newRoles, role].sort() : newRoles.filter(other => role !== other))}/>{role}
          </label>)}
        </div>
        {requester && <small>Quyền RELEASER chỉ có hiệu lực sau khi một người phát hành khác duyệt.</small>}
        <Confirm title={requester ? 'Đề xuất cấp quyền' : 'Lưu quyền'} resource={resource}
          before={roleNames} after={newRoles.join(', ')} disabled={!changed || !newRoles.length || (requester && !!row.proposal)}
          choices={['TEAM_CHANGE', 'SECURITY_REVIEW', 'ACCESS_REVOKED'] as const} run={cmd => {
            const body = { ...cmd, expected_revision: row.revision, roles: newRoles }
            return requester ? api.POST('/api/v1/admin/users/{id}/proposals', { params, body }) :
              api.PUT('/api/v1/admin/users/{id}/roles', { params, body })
          }}/>
      </details>
    </>}
  </li>
}

export function Users() {
  const { api, has, epoch } = useAdmin()
  const staff = has('RELEASER')
  const [ticket, setTicket] = useState<Ticket>()
  const [search, find] = useState('')
  const [input, enter] = useState('')
  const [invalid, setInvalid] = useState(false)
  const page = usePages(search)
  function submit(ticketValue?: Ticket) {
    const term = input.trim()
    const bad = (!staff || !!term) && !validId(term)
    setInvalid(bad)
    if (bad) return
    find(term); page.reset(); setTicket(ticketValue)
  }
  const { value, status } = useRead(JSON.stringify([search, page.cursor, ticket]), async signal =>
    (await resolve(api.GET('/api/v1/admin/users', { signal, params: {
      query: { search: search || undefined, cursor: page.cursor }, header: ticket && { 'X-Access-Purpose': 'SUPPORT_CASE', 'X-Ticket-Ref': ticket['X-Ticket-Ref'] },
    } }))).data, staff || !!ticket)
  const field = <label className="grow">Mã tài khoản<input maxLength={36} placeholder="UUID chính xác" autoComplete="off"
    value={input} onChange={e => { enter(e.target.value); setInvalid(false); setTicket(undefined) }}/></label>
  return <>
    <Panel title={staff ? 'Tìm tài khoản' : 'Hỗ trợ theo tài khoản'} extra={<Badge>Đã che danh tính</Badge>}>
      {staff ? <form className="ops-fields" onSubmit={e => { e.preventDefault(); submit() }}>
        {field}<button className="ops-main"><Search size={16}/> Tìm kiếm</button>
      </form> : <TicketForm options={['SUPPORT_CASE']} onChange={v => v ? submit(v) : setTicket(undefined)}>{field}</TicketForm>}
      {invalid && <p role="alert">Nhập đúng mã tài khoản. Không dùng email hoặc tên đăng nhập.</p>}
    </Panel>
    {status}
    {value && <Panel title="Danh sách tài khoản">
      {!value.items.length && <Empty>Không có tài khoản phù hợp.</Empty>}
      <ul className="ops-rows">{value.items.map(row => <Account key={row.id + epoch} row={row}/>)}</ul>
      {page.nav(value.next_cursor, value.partial)}
    </Panel>}
  </>
}

export function Feedback() {
  const { api } = useAdmin()
  const [state, setState] = useState<S['FeedbackEntry']['state']>('PENDING')
  const page = usePages(state)
  const { value, status } = useRead(JSON.stringify([state, page.cursor]), async signal =>
    (await resolve(api.GET('/api/v1/admin/feedback', { params: { query: { state, cursor: page.cursor } }, signal }))).data)
  return <Panel title="Thẩm định phản hồi" extra={<select aria-label="Trạng thái phản hồi" value={state}
    onChange={e => setState(e.target.value as typeof state)}>
    {Object.entries(decisions).map(([code, label]) => <option key={code} value={code}>{label}</option>)}
  </select>}>
    <p className="ops-note">Duyệt góp ý chỉ cập nhật hàng chờ. Việc gán nhãn, huấn luyện và thay đổi tri thức cần quy trình riêng.</p>
    {status}
    {value && <>
      {!value.items.length && <Empty>Không có góp ý ở trạng thái này.</Empty>}
      <ul className="ops-rows">{value.items.map(row => {
        const params = { path: { id: row.id } }
        const resource = kinds[row.kind] + ' · ' + row.target + ' · ' + row.id
        return <li key={row.id}>
          <div className="ops-panel-title">
            <div className="ops-actions"><strong>{kinds[row.kind]}</strong><Badge>{row.target}</Badge></div>
            <small>{time(row.created_at)} UTC</small>
          </div>
          <code>{row.id}</code>
          {state === 'PENDING' && <div className="ops-actions">
            <Confirm title="Đã xem xét" resource={resource} before={decisions.PENDING} after={decisions.REVIEWED}
              choices={['REVIEWED'] as const} run={cmd => api.POST('/api/v1/admin/feedback/{id}/review',
                { params, body: { ...cmd, decision: 'REVIEWED' } })}/>
            <Confirm title="Từ chối" resource={resource} before={decisions.PENDING} after={decisions.REJECTED}
              choices={['DUPLICATE','OUT_OF_SCOPE','INSUFFICIENT_EVIDENCE'] as const}
              run={cmd => api.POST('/api/v1/admin/feedback/{id}/review', { params, body: { ...cmd, decision: 'REJECTED' } })}/>
          </div>}
        </li>
      })}</ul>
      {page.nav(value.next_cursor, value.partial)}
    </>}
  </Panel>
}
