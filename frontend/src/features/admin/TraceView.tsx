import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ArrowLeft, Check, ChevronRight, Copy as CopyGlyph, GitCompareArrows, Search, SlidersHorizontal } from 'lucide-react'
import type { paths } from '../../services/api.generated'
import { validId } from '../../services/assessment'
import {
  Badge, Empty, Freshness, ms, Panel, resolve, TicketForm, time, useAdmin, usePages, useRead,
  type S, type Ticket, type Purpose,
} from './shared'

type Query = paths['/api/v1/admin/monitoring/traces']['get']['parameters']['query']
type Trace = S['Trace']
type Entry = S['TraceEntry']
const stageNames: Record<string, string> = {
  request_received: 'Nhận yêu cầu', access_checked: 'Kiểm tra quyền', idempotency_checked: 'Kiểm tra trùng',
  snapshot_checked: 'Kiểm tra bản chụp', bundle_selected: 'Chọn mô hình', inference_finished: 'Suy luận',
  evidence_checked: 'Đối chiếu bằng chứng', route_decided: 'Định tuyến', assessment_committed: 'Ghi P1',
  request_finished: 'Hoàn tất yêu cầu', session_opened: 'Mở phiên', session_closed: 'Đóng phiên',
  question_selected: 'Chọn câu hỏi', fact_confirmed: 'Xác nhận', fact_replaced: 'Sửa thông tin',
  revision_checked: 'Kiểm tra phiên bản phiên',
  context_replaced: 'Thay ngữ cảnh', context_withdrawn: 'Rút dữ kiện',
  context_proposed: 'Đề xuất ngữ cảnh', context_saved: 'Lưu ngữ cảnh', context_resumed: 'Tiếp tục phiên', context_deleted: 'Xóa ngữ cảnh',
  citation_checked: 'Kiểm tra trích dẫn', advice_invalidated: 'Loại tư vấn cũ', kb_lookup: 'Tra cứu tri thức',
  llm_reserved: 'Giữ chỗ', dispatch_committed: 'Chốt quyền gửi', llm_sent: 'Nhận xác nhận',
  llm_finished: 'Kết thúc diễn giải', advice_emitted: 'Trả lời', fallback: 'Dùng dự phòng',
}
const stateNames = { OK: 'Thành công', ERROR: 'Lỗi', DENIED: 'Bị từ chối', PARTIAL: 'Thiếu dữ liệu', DEGRADED: 'Hạ cấp' }
function EntryState({ entry }: { entry: Entry }) {
  return <Badge tone={entry.status === 'OK' ? 'ok' : entry.status === 'ERROR' ? 'bad' : 'warn'}>
    {entry.http_status ?? '—'} · {stateNames[entry.status]}
  </Badge>
}

function Copy({ code }: { code: string }) {
  const [copied, set] = useState(false)
  const [failed, warn] = useState(false)
  return <div className="ops-copy"><code>{code}</code>
    <button className="icon" aria-label={copied ? 'Đã sao chép mã' : 'Sao chép mã'} onClick={async () => {
      try { await navigator.clipboard.writeText(code); set(true); warn(false) } catch { warn(true) }
    }}>{copied ? <Check size={15}/> : <CopyGlyph size={15}/>}</button>
    {failed && <small role="status">Chọn mã và sao chép thủ công.</small>}
  </div>
}


function Timeline({ trace }: { trace: Trace }) {
  const entry = trace.attempt
  if (!entry) return <Empty>Không tìm thấy dữ liệu còn hiệu lực cho mã này.</Empty>
  const events = trace.events || []
  return <article className="ops-trace">
    <div className="ops-actions"><EntryState entry={entry}/>{entry.before_p1 && <Badge tone="bad">Trước P1</Badge>}</div>
    <Copy code={entry.trace_id}/>
    <small>{entry.operation} · {time(entry.occurred_at)} UTC · {ms(entry.duration_ms)}</small>
    {!entry.complete && <p className="ops-notice warn">PARTIAL · Thiếu mốc hoặc nhánh xử lý. Chưa thể kết luận hết thời gian.</p>}
    <dl className="ops-list">
      {entry.before_p1 && !Object.keys(entry.versions).length && <>
        <dt>Phiên bản</dt><dd>Chưa có phiên bản ghim</dd>
      </>}
      <dt>Tuyến / hành động</dt><dd>{entry.mode ?? '—'} / {entry.route ?? '—'}</dd>
      <dt>Kiểm tra trùng</dt><dd>{entry.claim ?? '—'}</dd>
      <dt>Tra cứu / dự phòng</dt><dd>{entry.lookup ?? '—'} / {entry.fallback ?? '—'}</dd>
      {trace.context_version !== undefined && <><dt>Ngữ cảnh</dt><dd>v{trace.context_version} · {trace.turn_count} câu</dd></>}
      {trace.decision && <>
        <dt>Câu được phát</dt><dd>{trace.decision.question ?? '—'}</dd>
        <dt>Mốc tri thức</dt><dd>{trace.decision.epoch ?? '—'}</dd>
        <dt>Kiểu tư vấn</dt><dd>{trace.decision.mode ?? '—'}</dd>
        <dt>Mã trích dẫn</dt><dd>{trace.decision.citations.join(', ') || '—'}</dd>
      </>}
    </dl>
    <details><summary>Liên kết và phiên bản</summary>
      <small>Truy vết gốc</small><Copy code={entry.root_trace_id}/>
      <small>Mã lần xử lý</small><Copy code={entry.attempt_id}/>
      {entry.batch_trace_id && <><small>Mã lô · mục {(entry.item_index ?? 0) + 1}</small><Copy code={entry.batch_trace_id}/></>}
      <dl className="ops-list">{Object.entries(entry.versions).map(([key, value]) =>
        <div key={key}><dt>{key}</dt><dd><code>{value}</code></dd></div>)}</dl>
      {trace.revisions?.map(row => <p key={row.revision}>v{row.revision} · {row.question ?? 'Đã che mã câu hỏi'}</p>)}
    </details>
    {trace.dispatch && <details open>
      <summary>Ngân sách diễn giải của đánh giá</summary>
      <dl className="ops-list">
        <dt>Trạng thái</dt><dd>{trace.llm_calls?.[0]?.status ?? '—'}</dd>
        <dt>Bằng chứng</dt><dd>{trace.dispatch.evidence}</dd>
        <dt>Mô hình / prompt</dt><dd>{trace.dispatch.model ?? '—'} / {trace.dispatch.prompt ?? '—'}</dd>
        <dt>Độ trễ nhà cung cấp</dt><dd>{ms(trace.dispatch.provider_ms)}</dd>
        <dt>Token / chi phí</dt><dd>{trace.dispatch.tokens ?? '—'} / {trace.dispatch.cost ?? '—'}</dd>
      </dl>
    </details>}
    <h3>Diễn biến xử lý</h3>
    <small>Thời gian tính từ lúc tiếp nhận. Mở từng bước để xem mã sự kiện và quan hệ cha con.</small>
    <ol className="ops-timeline">{events.map(e => <li key={e.event_id} data-status={e.status}>
      <details open={e.status === 'ERROR' && e.stage !== 'request_finished'}>
        <summary><span>{stageNames[e.stage] ?? e.stage}</span><code>{e.elapsed_ms === null ? '—' : '+' + ms(e.elapsed_ms)}</code></summary>
        <small><code>{e.stage}</code> · {e.status}</small>
        <small>Span <code>{e.span_id}</code> · Cha <code>{e.parent_span_id || 'gốc'}</code></small>
        <small>Sự kiện <code>{e.event_id}</code></small>
        {e.duration_ms !== null && <small>Thời lượng ghi nhận {ms(e.duration_ms)}</small>}
      </details>
      {e.reason !== 'OK' && <code>{e.reason}</code>}
    </li>)}</ol>
  </article>
}

function Inspection({ items, header, close }: { items: string[]; header: Ticket; close: () => void }) {
  const { api } = useAdmin()
  const back = useRef<HTMLButtonElement>(null)
  const { value, status } = useRead(items.join(), async signal => {
    const result = items.length === 2
      ? await resolve(api.GET('/api/v1/admin/monitoring/compare', { params: { header, query: { left: items[0], right: items[1] } }, signal }))
      : await resolve(api.GET('/api/v1/admin/monitoring/traces/{id}', { params: { path: { id: items[0] }, header }, signal }))
    const data = 'items' in result.data ? result.data.items : [result.data]
    if (data.length !== items.length || data.some((t, i) => t.trace_id !== items[i]) ||
      result.audit !== (data.every(t => t.stages.length) ? 'OK' : 'MISSING')) throw Error('Invalid audit')
    return { data, trace: result.trace }
  })
  useEffect(() => { back.current?.focus() }, [])
  return <Panel title={items.length === 2 ? 'So sánh truy vết' : 'Chi tiết truy vết'}
    extra={<button className="secondary" ref={back} onClick={close}><ArrowLeft size={16}/> Về danh sách</button>}>
    {status}
    {value && <>
      <div className={items.length === 2 ? 'ops-pair' : ''}>{value.data.map(t => <Timeline trace={t} key={t.trace_id}/>)}</div>
      <small>Mã đối chiếu nhật ký truy cập</small><Copy code={value.trace}/>
    </>}
  </Panel>
}

function Explorer({ header }: { header: Ticket }) {
  const { api, period, epoch, firstErrors } = useAdmin()
  const [filters, setFilters] = useState<Partial<Query>>(firstErrors ? { before_p1: true } : {})
  const [bad, setBad] = useState(false)
  const [selected, select] = useState<string[]>([])
  const [opened, open] = useState<string[]>([])
  const opener = useRef<HTMLButtonElement>(null)
  const page = usePages(JSON.stringify([filters, period]))
  const query = { ...period, ...filters, cursor: page.cursor }
  const { value: data, status } = useRead(JSON.stringify(query), async signal =>
    (await resolve(api.GET('/api/v1/admin/monitoring/traces', { params: { header, query }, signal }))).data)
  function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const next = Object.fromEntries(Array.from(form.entries()).filter(([, val]) => val)) as Record<string, string>
    if ((next.trace_id && !validId(next.trace_id)) || (next.reason && !/^[A-Z0-9_]{1,64}$/.test(next.reason)) ||
        (next.version && !/^[A-Za-z0-9][A-Za-z0-9_.+-]{0,79}$/.test(next.version))) { setBad(true); return }
    setBad(false); page.reset(); setFilters(next as Partial<Query>); select([])
  }
  function inspect(ids: string[], origin: HTMLButtonElement) {
    opener.current = origin; open(ids)
  }
  return <>
    <div className="ops-results" hidden={opened.length > 0}>
      <Panel title="Tìm truy vết" icon={<Search size={17}/>} extra={data && <Freshness data={data}/>}>
        <form className="ops-search" autoComplete="off" onSubmit={search}>
          <div className="ops-fields">
            <label className="grow">Mã truy vết<input name="trace_id" spellCheck={false} maxLength={36} placeholder="Nhập UUID chính xác"/></label>
            <label>Trạng thái<select name="status"><option value="">Tất cả</option>
              {Object.entries(stateNames).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
            <label className="ops-check"><input type="checkbox" name="before_p1" value="true" defaultChecked={firstErrors}/> Lỗi trước P1</label>
            <button className="ops-main"><Search size={17}/> Tìm kiếm</button>
          </div>
          <details><summary><SlidersHorizontal size={15}/> Bộ lọc nâng cao</summary>
            <div className="ops-fields">
              <label>Bước xử lý<select name="stage"><option value="">Tất cả</option>
                {Object.entries(stageNames).map(([k, v]) => <option value={k} key={k}>{v}</option>)}</select></label>
              {([['mode', 'Tuyến', ['B1','B3','B4']], ['route', 'Hành động', ['SKIP','VERIFY','EXPLAIN_ONLY']],
                ['lookup', 'Tra cứu', ['OFF','MATCH','MISS','ERROR','REVOKED','HINT']]] as const).map(([key,title,values]) =>
                  <label key={key}>{title}<select name={key}><option value="">Tất cả</option>
                    {values.map(v => <option key={v}>{v}</option>)}</select></label>)}
              <label>Phiên bản<input maxLength={80} name="version"/></label>
              <label className="ops-check"><input type="checkbox" name="missing_assessment" value="true"/> Chưa có đánh giá</label>
              <label>Mã lý do<input name="reason" placeholder="NOT_READY" maxLength={64}/></label>
              <label>Từ số ms<input name="min_ms" min={0} max={3600000} type="number"/></label>
              <label className="ops-check"><input type="checkbox" name="guard" value="true"/> Lỗi kiểm soát</label>
            </div>
          </details>
          {bad && <p role="alert">Chỉ tìm theo mã hệ thống. Không nhập URL hoặc nội dung người dùng.</p>}
        </form>
      </Panel>
      {status}
      {data && <Panel title="Các lượt xử lý" extra={<button className="secondary" disabled={selected.length !== 2}
          onClick={e => inspect(selected, e.currentTarget)}><GitCompareArrows size={17}/> So sánh ({selected.length}/2)</button>}>
        {!data.items.length ? <Empty>Không tìm thấy lượt nào trong phạm vi phiếu và bộ lọc.</Empty> :
          <ul className="ops-rows">{data.items.map(entry => <li key={entry.attempt_id} className="ops-result">
            <input type="checkbox" aria-label={'Chọn ' + entry.trace_id} checked={selected.includes(entry.trace_id)}
              disabled={selected.length === 2 && !selected.includes(entry.trace_id)}
              onChange={e => select(e.target.checked ? [...selected,entry.trace_id] : selected.filter(x => x !== entry.trace_id))}/>
            <div className="ops-row-text">
              <div className="ops-actions"><EntryState entry={entry}/><strong>{entry.operation}</strong>
                {entry.before_p1 && <Badge tone="bad">Trước P1</Badge>}
                <small>{ms(entry.duration_ms)} · {time(entry.occurred_at)} UTC</small>
              </div>
              <code>{entry.trace_id}</code>
              <small>{stageNames[entry.stage] ?? entry.stage} · {entry.reason_code} · {entry.mode ?? 'Chưa ghim tuyến'}</small>
            </div>
            <button className="secondary" aria-label={'Xem ' + entry.trace_id}
              onClick={e => inspect([entry.trace_id], e.currentTarget)}>Xem <ChevronRight size={16}/></button>
          </li>)}</ul>}
        {page.nav(data.next_cursor, data.partial)}
      </Panel>}
    </div>
    {opened.length > 0 && <Inspection key={epoch} items={opened} header={header} close={() => {
      open([]); requestAnimationFrame(() => opener.current?.focus())
    }}/>}
  </>
}

export function TraceView() {
  const { has, period, epoch } = useAdmin()
  const [header, set] = useState<Ticket>()
  const options: Purpose[] = []
  if (has('SUPPORT')) options.push('SUPPORT_CASE', 'INCIDENT')
  if (has('AUDITOR')) options.push('AUDIT', 'QUALITY_REVIEW')
  return <>
    <Panel title="Phạm vi tra cứu" extra={<Badge>Chỉ đọc</Badge>}>
      <small>Dùng phiếu được cấp cho tài khoản và môi trường hiện tại. Mỗi lượt tìm, xem và so sánh đều được ghi nhật ký.</small>
      <TicketForm options={options} onChange={set}/>
    </Panel>
    {header && <Explorer key={period.from + period.to + epoch + header['X-Access-Purpose']} header={header}/>}
  </>
}
