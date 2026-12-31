import { useState } from 'react'
import { Activity, CheckCheck, LockKeyhole, Siren } from 'lucide-react'
import {
  Badge, Confirm, count, Empty, Freshness, Panel, resolve, TicketForm, time, useAdmin, usePages, useRead,
  type S, type Ticket,
} from './shared'

const states = { OPEN: 'Mới mở', ACKNOWLEDGED: 'Đang điều tra', MITIGATED: 'Đã khắc phục', RESOLVED: 'Đã đóng' }
const rules: Record<string, string> = {
  HTTP_5XX: 'Lỗi máy chủ trên 1%', P95_B1: 'B1 quá 150 ms', P95_B3: 'B3 quá 500 ms', P95_B4: 'B4 quá 800 ms',
  DEGRADED_INCREASE: 'Tăng hạ cấp so với tuần trước', LLM_TIMEOUT: 'Hết giờ diễn giải trên 5%',
  LOOKUP_ERROR: 'Lỗi tra cứu trên 2%', TRACE_GAPS: 'Thiếu mốc truy vết', COLLECTOR_STALE: 'Chậm thu thập',
  OUTBOX_AGE: 'Hàng đợi quá 5 phút', PURGE_EXHAUSTED: 'Không xóa được dữ liệu',
  COST_UNKNOWN: 'Thiếu giá trên 5%', DAILY_BUDGET: 'Đạt 80% hạn mức ngày', PRIVACY_BREACH: 'Lộ dữ liệu',
  ACCESS_BREACH: 'Truy cập sai quyền', P1_CHANGED: 'Điểm P1 bị thay đổi', DUPLICATE_DISPATCH: 'Gửi lặp',
  EVIDENCE_MISMATCH: 'Sai bằng chứng', REVOKED_SOURCE_USED: 'Dùng nguồn đã thu hồi',
  MISSING_AUDIT: 'Thiếu nhật ký quản trị', INVALID_TELEMETRY: 'Dữ liệu giám sát không hợp lệ',
}

type IncidentTicket = { 'X-Ticket-Ref': string; 'X-Access-Purpose': 'INCIDENT' }
function Actions({ item, header }: { item: S['Incident']; header: IncidentTicket }) {
  const { api, has } = useAdmin()
  const params = { path: { id: item.id }, header }
  const common = { resource: item.rule + ' · ' + item.id, before: states[item.state] }
  function send(body: Omit<S['IncidentUpdate'], 'expected_revision'>) {
    return api.POST('/api/v1/admin/monitoring/incidents/{id}/transition',
      { params, body: { ...body, expected_revision: item.revision } })
  }
  if (item.state === 'OPEN' && has('SUPPORT')) return <Confirm {...common} title="Nhận xử lý"
    after={states.ACKNOWLEDGED} choices={['INVESTIGATING'] as const} run={cmd => send({ ...cmd, state: 'ACKNOWLEDGED' })}/>
  if (!has('RELEASER')) return null
  if (item.state === 'ACKNOWLEDGED') return <Confirm {...common} title="Ghi nhận khắc phục" proof
    after={states.MITIGATED} choices={item.mitigation_reasons}
    run={cmd => send({ ...cmd, state: 'MITIGATED' })}/>
  if (item.state === 'MITIGATED') return <Confirm {...common} title="Đóng sự cố" after={states.RESOLVED} proof={item.severity !== 'P2'}
    disabled={item.healthy_windows < 2} choices={['VERIFIED'] as const} run={cmd => send({ ...cmd, state: 'RESOLVED' })}/>
  return null
}

export function Incidents() {
  const { api, has } = useAdmin()
  const [state, set] = useState<S['Incident']['state'] | ''>('')
  const [severity, level] = useState<S['Incident']['severity'] | ''>('')
  const [evidence, show] = useState('')
  const [ticket, setTicket] = useState<Ticket>()
  const header: IncidentTicket | undefined = ticket && {
    'X-Ticket-Ref': ticket['X-Ticket-Ref'], 'X-Access-Purpose': 'INCIDENT',
  }
  const page = usePages(JSON.stringify([state, severity]))
  const { value, status } = useRead(JSON.stringify([state, severity, page.cursor]), async signal => (await resolve(
    api.GET('/api/v1/admin/monitoring/incidents', { params: { query: { cursor: page.cursor, state: state || undefined, severity: severity || undefined } }, signal })
  )).data)
  const control = useRead('controls', async signal =>
    (await resolve(api.GET('/api/v1/admin/monitoring/controls', { signal }))).data)
  const controls = control.value
  return <>
    {has('SUPPORT', 'RELEASER') && <Panel title="Phiếu xử lý">
      <small>Cần phiếu sự cố đúng vai để thay đổi trạng thái hoặc cô lập chức năng. Máy chủ xác minh lại khi ghi.</small>
      <TicketForm options={['INCIDENT']} onChange={setTicket}/>
      {header && <small role="status">Đã nhận mã phiếu cho thao tác tiếp theo.</small>}
    </Panel>}
    {status}
    {value && <>
      <Freshness data={value}/>
      <Panel title="Theo dõi sự cố" icon={<Siren size={19}/>} extra={
        <div className="ops-actions">
        <select aria-label="Mức sự cố" value={severity} onChange={e => level(e.target.value as typeof severity)}>
          <option value="">Mọi mức</option><option>P0</option><option>P1</option><option>P2</option>
        </select>
        <select aria-label="Lọc sự cố" value={state} onChange={e => set(e.target.value as typeof state)}>
          <option value="">Tất cả trạng thái</option>
          {Object.entries(states).map(([s, title]) => <option key={s} value={s}>{title}</option>)}
        </select></div>}>
        {!value.items.length && <Empty>{value.stale ? 'Dữ liệu chưa cập nhật, chưa thể kết luận trạng thái.' : 'Chưa có sự cố trong bộ lọc.'}</Empty>}
        <ul className="ops-rows">{value.items.map(item => <li key={item.id}>
          <div className="ops-panel-title"><div className="ops-actions">
            <Badge tone={item.severity === 'P0' || item.severity === 'P1' ? 'bad' : 'warn'}>{item.severity}</Badge>
            <strong>{rules[item.rule] ?? item.rule}</strong>
          </div><Badge tone={item.state === 'RESOLVED' ? 'ok' : 'info'}>{states[item.state]}</Badge></div>
          <small>{item.rule} · {item.version} · {item.owner_role} · {item.occurrences} lần cảnh báo</small>
          <p>Từ {time(item.first_seen)} đến {time(item.last_seen)} UTC · n = {count(item.sample)} · Giá trị {count(item.observed)}</p>
          {item.state === 'MITIGATED' && <small>Đã đạt {item.healthy_windows} / 2 khoảng kiểm tra liên tiếp.</small>}
          {item.state === 'MITIGATED' && item.severity !== 'P2' &&
            <small>Khi đóng cần mã biên bản kiểm tra lại sau khắc phục do người kiểm toán độc lập xác nhận.</small>}
          {item.evidence_id && <small>Kiểm chứng <code>{item.evidence_id}</code></small>}
          {!!item.history.length && <details>
            <summary>Nhật ký xử lý · {item.history.length} thay đổi gần nhất</summary>
            <ol className="ops-history">{item.history.map(step =>
              <li key={step.revision}><strong>{states[step.state]}</strong> · {step.reason}
                <small>v{step.revision} · {time(step.changed_at)} UTC</small>
                <code>{step.trace_id}</code>
                {step.evidence_id && <small>Kiểm chứng <code>{step.evidence_id}</code></small>}
              </li>)}</ol>
          </details>}
          {header && <Actions item={item} header={header}/>}
        </li>)}</ul>
        {page.nav(value.next_cursor, value.partial)}
      </Panel>
    </>}
    {control.status}
    {controls && <Panel title="Cô lập chức năng" icon={<LockKeyhole size={17}/>} extra={<Badge>v{controls.revision}</Badge>}>
      <small>Áp dụng cho môi trường hiện tại. Khôi phục cần mã kiểm thử đạt sau khi cô lập. Quyền gọi mô hình còn phụ thuộc cấu hình và sự đồng ý của người dùng.</small>
      <ul className="ops-rows">{(['RAG', 'EXPLAIN'] as const).map(component => {
        const enabled = component === 'RAG' ? controls.rag_enabled : controls.explain_enabled
        const label = component === 'RAG' ? 'Tra cứu tri thức' : 'Diễn giải qua nhà cung cấp'
        return <li key={component}><div className="ops-panel-title">
          <div className="ops-actions"><strong>{label}</strong><Badge tone={enabled ? 'ok' : 'warn'}>{enabled ? 'Cho phép' : 'Đã cô lập'}</Badge></div>
          {header && has('RELEASER') && <Confirm title={(enabled ? 'Cô lập ' : 'Khôi phục ') + component}
            before={enabled ? 'Cho phép' : 'Cô lập'} after={enabled ? 'Cô lập' : 'Cho phép'}
            resource={label} proof={!enabled} choices={enabled ? ['INCIDENT','BUDGET','SECURITY_REVIEW'] as const : ['SMOKE_VERIFIED'] as const}
            run={cmd => api.POST('/api/v1/admin/monitoring/controls', { params: { header },
              body: { ...cmd, component, enabled: !enabled, expected_revision: controls.revision },
            })} onDone={(_, trace) => show(trace)}/>}
        </div></li>
      })}</ul>
      {evidence && <p className="ops-notice ok" role="status"><CheckCheck size={18}/> Mã kiểm chứng thao tác <code>{evidence}</code></p>}
    </Panel>}
    {value && <Panel title="Trạng thái luật cảnh báo" icon={<Activity size={17}/>}>
      {value.signals.length === 0 ? <Empty>Chưa có lượt thu thập hoàn tất.</Empty> :
        <div className="ops-table" tabIndex={0}>
          <table><thead><tr><th>Luật</th><th>Trạng thái đã đo</th><th>Giá trị</th><th>Mẫu</th></tr></thead>
            <tbody>{value.signals.map(r => <tr key={r.rule}>
              <td>{rules[r.rule] ?? r.rule}<small>{r.rule}</small></td>
              <td><Badge tone={r.status === 'FIRING' ? 'bad' : value.stale || r.status === 'INSUFFICIENT' ? 'warn' : 'ok'}>
                {r.status === 'FIRING' ? 'Cảnh báo' : r.status === 'INSUFFICIENT' ? 'Thiếu mẫu' : value.stale ? 'Đã cũ' : 'Trong ngưỡng'}
              </Badge></td>
              <td>{count(r.observed)}</td><td>{r.sample}</td>
            </tr>)}</tbody></table>
        </div>}
    </Panel>}
  </>
}

export function AuditLog() {
  const { api, period } = useAdmin()
  const [ticket, set] = useState<Ticket>()
  type Filter = { action?: string; result?: 'ALLOW'|'DENY'|'OK'|'MISSING'|'ERROR'|'REPLAY'|'COMMITTED'
    trace_id?: string; actor_ref?: string; resource_ref?: string }
  const [filters, choose] = useState<Filter>({})
  const page = usePages(JSON.stringify([ticket, filters, period]))
  const query = { ...filters, ...period, cursor: page.cursor }
  const { value, status } = useRead(JSON.stringify([ticket, query]), async signal =>
    (await resolve(api.GET('/api/v1/admin/audit-events', { signal,
      params: { header: { 'X-Access-Purpose': 'AUDIT', 'X-Ticket-Ref': ticket!['X-Ticket-Ref'] },
        query } }))).data, !!ticket)
  return <>
    <Panel title="Kiểm toán 90 ngày"><small>Dùng phiếu kiểm toán còn hạn. Mã người dùng và nội dung riêng tư đã được che.</small>
      <TicketForm options={['AUDIT']} onChange={set}/>
      {ticket && <details className="ops-slices">
        <summary>Lọc sự kiện {Object.keys(filters).length ? '· ' + Object.values(filters).join(' / ') : ''}</summary>
        <form autoComplete="off" className="ops-fields" onSubmit={e => {
          e.preventDefault()
          choose(Object.fromEntries([...new FormData(e.currentTarget)].filter(([,v]) => v)) as Filter)
        }} onReset={() => choose({})}>
          <label>Thao tác<input name="action" maxLength={64} placeholder="TRACE_READ"/></label>
          <label>Kết quả<select name="result"><option value="">Tất cả</option>
            {['ALLOW','DENY','OK','MISSING','ERROR','REPLAY','COMMITTED'].map(t => <option key={t}>{t}</option>)}
          </select></label>
          <label>Mã thao tác<input name="trace_id" maxLength={36}/></label>
          <label>Mã người thao tác đã che<input name="actor_ref" maxLength={24}/></label>
          <label>Mã đối tượng đã che<input name="resource_ref" maxLength={24}/></label>
          <button className="ops-main">Lọc</button>
          <button type="reset" className="secondary">Bỏ lọc</button>
        </form>
      </details>}
    </Panel>
    {status}
    {value && <Panel title="Sự kiện quản trị">
      {!value.items.length && <Empty>Chưa có sự kiện được ghi nhận.</Empty>}
      <ul className="ops-rows">{value.items.map((r, i) => <li key={i}>
        <div className="ops-panel-title"><strong>{r.action}</strong>
          <Badge tone={r.result === 'DENY' || r.result === 'ERROR' ? 'bad' : 'info'}>{r.result ?? 'Chưa rõ'}</Badge></div>
        <small>{time(r.created_at)} UTC · {r.actor_role ?? 'Hệ thống'} · {r.access_purpose ?? '—'} · {r.reason}</small>
        {(r.before_version || r.after_version) && <small>{r.component} · {r.before_version || '—'} → {r.after_version || '—'}</small>}
        {r.trace_id && <code>{r.trace_id}</code>}
        <details><summary>Tham chiếu đã che</summary>
          <small>Người thao tác <code>{r.actor_ref || '—'}</code></small>
          <small>Đối tượng <code>{r.resource_ref || '—'}</code></small>
          {r.row_count != null && <small>{count(r.row_count)} bản ghi</small>}
        </details>
      </li>)}</ul>
      {page.nav(value.next_cursor, value.partial)}
    </Panel>}
  </>
}
