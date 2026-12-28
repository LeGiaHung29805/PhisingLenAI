import { useState } from 'react'
import {
  Activity, AlarmClock, ArrowUpRight, CircleAlert, ClipboardCheck, Clock3, Database, FileCheck2,
  Gauge, Layers, MessagesSquare, SearchCheck, Server, ShieldCheck, Zap,
} from 'lucide-react'
import {
  Badge, Bars, count, Empty, Freshness, ms, Panel, percent, resolve, Stat, time, useAdmin, useRead, type S,
} from './shared'

type Summary = S['MonitoringSummary']
const phases: Record<string, string> = {
  snapshot_checked: 'Kiểm tra đầu vào', bundle_selected: 'Chọn mô hình',
  inference_finished: 'Suy luận', evidence_checked: 'Kiểm tra bằng chứng', route_decided: 'Định tuyến',
}
const labels = { VERIFY: 'Mời xác minh', EXPLAIN_ONLY: 'Chỉ giải thích', SKIP: 'Bỏ qua',
  TEMPLATE: 'Mẫu đã duyệt', GENERAL: 'Hướng dẫn chung', EXPLAIN: 'Diễn giải',
  MATCH: 'Khớp', MISS: 'Không khớp', HINT: 'Gợi ý', ERROR: 'Lỗi', OFF: 'Không tra', REVOKED: 'Đã thu hồi',
  ACKNOWLEDGED: 'Phản hồi hợp lệ', LATE_DISCARDED: 'Đã bỏ phản hồi muộn', UNKNOWN: 'Chưa rõ',
  NOT_COMMITTED: 'Chưa cam kết', RESPONSE_REJECTED: 'Phản hồi bị loại' }

function Chart({ data }: { data: Summary }) {
  const [unit, setUnit] = useState<'requests'|'latency'>('requests')
  const points = data.timeline
  const volume = unit === 'requests'
  const value = (row: S['TimeTraffic']) => volume ? row.requests : row.latency.p95_ms
  const peak = Math.max(1, ...points.map(row => value(row) ?? 0))
  const gap = Math.max(1, Math.ceil(peak / 4))
  const max = 4 * gap
  const unitText = volume ? 'yêu cầu' : 'ms'
  return <Panel title="Lưu lượng API" icon={<Activity size={18}/>}
    extra={<div className="ops-toggle">
      <button aria-pressed={volume} onClick={() => setUnit('requests')}>Yêu cầu</button>
      <button aria-pressed={!volume} onClick={() => setUnit('latency')}>p95</button>
    </div>}>
    {data.requests ? <>
      <div className="ops-chart" role="img" aria-label={'Biểu đồ 12 khoảng, cao nhất ' + peak + ' ' + unitText + '. Xem số liệu trong bảng bên dưới.'}>
        {[4, 3, 2, 1, 0].map(i => <div className="ops-tick" key={i}><span>{count(i * gap)}</span><i/></div>)}
        <div className="ops-columns">{points.map(row =>
          <div key={row.at} title={time(row.at) + ' UTC · ' + count(value(row)) + ' ' + unitText}>
            <i style={{ height: 100 * (value(row) ?? 0) / max + '%' }}/>
            {volume && row.errors_5xx > 0 && <b style={{ height: 100 * row.errors_5xx / max + '%' }}/>}
          </div>)}</div>
      </div>
      <div className="ops-axis"><span>{time(data.start).slice(0, 5)}</span><span>UTC</span><span>{time(data.end).slice(0, 5)}</span></div>
      <div className="ops-key"><span>{volume ? 'Tất cả yêu cầu' : 'p95 (ms)'}</span>{volume && <span>Lỗi 5xx</span>}</div>
      <details><summary>Xem số liệu theo thời gian</summary>
        <div className="ops-table" tabIndex={0}><table>
          <thead><tr><th>Bắt đầu (UTC)</th><th>Yêu cầu</th><th>5xx</th><th>p95</th></tr></thead>
          <tbody>{points.map(p => <tr key={p.at}><td>{time(p.at)}</td><td>{p.requests}</td>
            <td>{p.errors_5xx}</td><td>{ms(p.latency.p95_ms)}</td></tr>)}</tbody>
        </table></div>
      </details>
    </> : <Empty>Chưa có yêu cầu của người dùng. Lượt đọc dashboard và kiểm tra sức khỏe được tính riêng.</Empty>}
  </Panel>
}

function Latency({ data }: { data: Summary }) {
  const goals = { B1: 150, B3: 500, B4: 800 }
  return <Panel title="Thời gian đến P1" icon={<Gauge size={19}/>}>
    <small>Từ tiếp nhận đến ghi nhận P1. Mỗi tuyến có ngưỡng p95 riêng.</small>
    <div className="ops-modes">
      {data.modes.map(r => {
        const target = goals[r.mode]
        const late = (r.p95_ms ?? 0) > target
        return <div key={r.mode}>
          <div className="ops-panel-title"><b>{r.mode} · {r.mode === 'B1' ? 'URL' : r.mode === 'B3' ? 'URL + HTML' : 'Shadow'}</b>
            <Badge tone={late ? 'warn' : r.n ? 'ok' : ''}>{r.n ? ms(r.p95_ms) : 'Chưa có mẫu'}</Badge></div>
          <span className={'ops-track' + (late ? ' exceed' : '')}>
            <i style={{ width: Math.min(100, 100 * (r.p95_ms ?? 0) / target) + '%' }}/>
          </span>
          <small>{r.n} lượt · Ngưỡng {target} ms · p50 {ms(r.p50_ms)} · p99 {ms(r.p99_ms)}</small>
        </div>
      })}
    </div>
  </Panel>
}

export function Overview() {
  const { period, api, openErrors } = useAdmin()
  const [mode, setMode] = useState<'' | 'B1' | 'B3' | 'B4'>('')
  const query = { ...period, mode: mode || undefined }
  const { value: data, status } = useRead(JSON.stringify(query), async signal =>
    (await resolve(api.GET('/api/v1/admin/monitoring/summary', { params: { query }, signal }))).data)
  const q = data?.queue
  return <>
    <div className="ops-reconcile">
      {data && <Freshness data={data}/>}
      <select aria-label="Tuyến mô hình" value={mode} onChange={e => setMode(e.target.value as typeof mode)}>
        <option value="">Tất cả tuyến</option><option>B1</option><option>B3</option><option>B4</option>
      </select>
    </div>
    {status}
    {data && q && <>
      {mode && <small>Chỉ hiện lượt có bản ghim {mode}. Bỏ lọc tuyến để xem cả lỗi trước khi chọn mô hình.</small>}
      <div className="ops-kpis">
        <Stat icon={<Server/>} name="Yêu cầu API" value={count(data.requests)} help={count(data.completed) + ' có phản hồi'}/>
        <Stat icon={<ShieldCheck/>} name="Đánh giá" tone="teal" value={count(data.assessments)} help={count(data.degraded) + ' / ' + count(data.full_requests) + ' yêu cầu đầy đủ bị hạ cấp'}/>
        <Stat icon={<CircleAlert/>} name="Tỷ lệ lỗi 5xx" tone="rose" value={percent(data.rate_5xx)}
          help={count(data.errors_5xx) + ' / ' + count(data.completed) + ' phản hồi'}/>
        <Stat icon={<Clock3/>} name="p95 API" tone="amber" value={ms(data.p95_ms)} help={'p50 ' + ms(data.latency.p50_ms) + ' · p99 ' + ms(data.latency.p99_ms)}/>
      </div>
      <div className="ops-pair wide"><Chart data={data}/><Latency data={data}/></div>
      <div className="ops-pair">
        <Panel title="Lỗi trước P1" icon={<CircleAlert size={19}/>} extra={<a href="#/admin/traces" onClick={openErrors}>Tra cứu <ArrowUpRight size={15}/></a>}>
          <div className="ops-number">{data.errors_before_p1} <small>lượt lỗi, trong đó {data.failures_before_p1} lỗi máy chủ</small></div>
          <Bars items={data.stages} empty="Không ghi nhận lỗi trước P1 trong phạm vi này."/>
          {!!data.reasons.length && <details><summary>Mã nguyên nhân</summary><Bars items={data.reasons}/></details>}
        </Panel>
        <Panel title="Độ đầy đủ truy vết" icon={<FileCheck2 size={19}/>}>
          {data.ingress ? <div className="ops-number">{percent(data.ingress.coverage)}
            <small>{data.ingress.complete} / {data.ingress.expected} lượt khớp sổ nhận</small></div> :
            <small>Bỏ lọc để đối chiếu với sổ nhận của toàn môi trường.</small>}
          <dl className="ops-list">
            <dt>Đủ mốc trong luồng sự kiện</dt><dd>{data.complete} / {data.attempts} · {percent(data.completeness)}</dd>
            {data.ingress && <>
              <dt>Đủ mốc nhưng thiếu sổ nhận</dt><dd>{data.ingress.unregistered}</dd>
              <dt>p95 trễ nhập sự kiện</dt><dd>{ms(data.ingress.p95_ingest_ms)}</dd>
              <dt>Đến muộn trên 5 phút</dt><dd>{data.ingress.late} / {data.ingress.events}</dd>
              <dt>Đồng hồ lệch trên 5 giây</dt><dd>{data.ingress.clock_skew}</dd>
            </>}
            <dt>Thiếu phản hồi HTTP</dt><dd>{data.missing_terminal}</dd>
            <dt>Thiếu mốc tiếp nhận</dt><dd>{data.orphans}</dd>
            <dt>Sự kiện bị loại theo nhóm lượt</dt><dd>{data.invalid}</dd>
            <dt>Vượt hạn mức (429)</dt><dd>{data.throttled}</dd>
          </dl>
          <details><summary>Lỗi ghi tại tiến trình trả lời</summary>
            <small>Tích lũy từ khi khởi động tiến trình API này, có thể đổi khi chuyển máy chủ.</small>
            <dl className="ops-list">
              <dt>Sổ nhận / truy vết</dt><dd>{data.worker_failures.ingress_failures} / {data.worker_failures.trace_failures}</dd>
              <dt>Ghi lỗi kiểm toán / nhật ký</dt><dd>{data.worker_failures.audit_failures} / {data.worker_failures.log_failures}</dd>
            </dl>
          </details>
        </Panel>
      </div>
      <div className="ops-pair">
        <Panel title="Thời lượng từng bước" icon={<Clock3 size={18}/>}>
          <div className="ops-table" tabIndex={0}>
            <table><thead><tr><th>Bước</th><th>n</th><th>p50</th><th>p95</th><th>p99</th></tr></thead>
              <tbody>{Object.entries(phases).map(([key, name]) => {
                const row = data.stage_latency.find(r => r.stage === key)
                return row && <tr key={key}><td>{name}</td><td>{row.n}</td>
                  <td>{ms(row.p50_ms)}</td><td>{ms(row.p95_ms)}</td><td>{ms(row.p99_ms)}</td></tr>
              })}</tbody>
            </table>
          </div>
          <small>Chỉ dùng bước có đồng hồ đo riêng. Một lần suy luận gồm cả thời gian thử tuyến dự phòng.</small>
        </Panel>
        <Panel title="Bằng chứng mô hình" icon={<SearchCheck size={18}/>}>
          <dl className="ops-list">
            <dt>Chỉ gửi URL</dt><dd>{count(data.url_only)}</dd>
            <dt>Hạ cấp trên yêu cầu đầy đủ</dt><dd>{percent(data.degraded_rate)}</dd>
            <dt>Có xếp hạng / XAI lỗi</dt><dd>{data.ranked} / {data.xai_unavailable}</dd>
            <dt>Tín hiệu truy được theo E-ID</dt><dd>{data.grounded} / {data.signals} · {percent(data.grounding_rate)}</dd>
            <dt>Liên kết bằng chứng lỗi</dt><dd>{data.invalid_links}</dd>
            <dt>Nhãn chưa thể kết luận</dt><dd>{data.abstained} / {data.predicted} · {percent(data.abstention_rate)}</dd>
          </dl>
          <small>Kiểm tra mã bằng chứng, vị trí và hash nguồn của các tín hiệu xếp hạng. Thiếu tín hiệu thì chưa tính độ phủ.</small>
        </Panel>
      </div>
      <Panel title="Hoạt động theo API" icon={<Layers size={18}/>} extra={<Badge>Không gộp mục trong lô</Badge>}>
        {!!data.operations.length && <div className="ops-table" tabIndex={0}>
          <table><thead><tr><th>Thao tác</th><th>Yêu cầu</th><th>4xx</th><th>5xx</th><th>p50</th><th>p95</th><th>p99</th></tr></thead>
            <tbody>{data.operations.map(row => <tr key={row.operation}><td><code>{row.operation}</code></td>
              <td>{count(row.requests)}</td><td>{row.errors_4xx}</td><td>{row.errors_5xx}</td>
              <td>{ms(row.latency.p50_ms)}</td><td>{ms(row.latency.p95_ms)}</td><td>{ms(row.latency.p99_ms)}</td>
            </tr>)}</tbody></table>
        </div>}
        <small>{data.items.requests} mục trong lô · {data.items.errors_5xx} lỗi máy chủ · {data.item_degraded} hạ cấp · {data.replayed} lượt trả lại kết quả cũ</small>
      </Panel>
      <div className="ops-pair">
        <Panel title="Bản đang phục vụ" icon={<Database size={18}/>}>
          <Bars items={data.bundles}/><details><summary>Tri thức, bằng chứng và định tuyến</summary>
            <Bars items={data.releases}/><Bars items={data.evidence}/><Bars items={data.routes} names={labels}/>
          </details>
        </Panel>
        <Panel title="Hàng đợi xử lý" icon={<AlarmClock size={18}/>}>
          <dl className="ops-list">
            <dt>Chờ chuyển tiếp</dt><dd>{q.outbox_pending}</dd>
            <dt>Chờ xóa tệp</dt><dd>{q.object_purges}</dd>
            <dt>Thời gian chờ lâu nhất</dt><dd>{q.oldest_s == null ? '—' : q.oldest_s + ' giây'}</dd>
            <dt>Xóa thất bại sau thử lại</dt><dd>{q.failed_purge}</dd>
            <dt>Quyền xử lý quá hạn</dt><dd>{q.expired_leases}</dd>
          </dl>
        </Panel>
      </div>
    </>}
  </>
}


export function AgentOps() {
  const { period, api } = useAdmin()
  const [tab, pick] = useState<'agent' | 'llm'>('agent')
  type Cut = { variant?: 'V2' | 'V3'; release?: string; prompt?: string; model?: string; mode?: 'B1' | 'B3' | 'B4' }
  const [cut, setCut] = useState<Cut>({})
  const { value: data, status } = useRead(JSON.stringify([period, tab, cut]), async signal => {
    const params = { query: { ...period, ...cut } }
    return (await resolve(tab === 'agent'
      ? api.GET('/api/v1/admin/agentops', { params, signal })
      : api.GET('/api/v1/admin/llmops', { params, signal }))).data
  })
  return <>
    <div className="ops-reconcile">
      {data && <Freshness data={data}/>}
      <div className="ops-toggle">
        <button aria-pressed={tab === 'agent'} onClick={() => pick('agent')}>Agent &amp; RAG</button>
        <button aria-pressed={tab === 'llm'} onClick={() => pick('llm')}>LLMOps</button>
      </div>
    </div>
    <details className="ops-slices">
      <summary>Lọc theo phiên bản {Object.keys(cut).length ? '· ' + Object.values(cut).join(' / ') : ''}</summary>
      <form className="ops-fields" onSubmit={e => {
        e.preventDefault()
        const pairs = [...new FormData(e.currentTarget)].filter(([,v]) => v)
        setCut(Object.fromEntries(pairs) as Cut)
      }} onReset={() => setCut({})} autoComplete="off">
        <label>Tuyến mô hình<select name="mode"><option value="">Tất cả</option><option>B1</option><option>B3</option><option>B4</option></select></label>
        <label>Bộ chọn câu<select name="variant" aria-label="Bộ chọn câu"><option value="">Tất cả</option><option>V2</option><option>V3</option></select></label>
        <label>Phiên bản KB<input name="release" maxLength={80}/></label>
        <label>Mô hình diễn giải<input name="model" maxLength={80}/></label>
        <label>Phiên bản prompt<input name="prompt" maxLength={80}/></label>
        <button className="ops-main">Lọc</button>
        <button type="reset" className="secondary">Bỏ lọc</button>
      </form>
    </details>
    {status}
    {data && tab === 'agent' && <>
      <div className="ops-kpis">
        <Stat icon={<MessagesSquare/>} name="Bắt đầu xác minh" value={percent(data.acceptance)} help={data.accepted + ' / ' + data.invited + ' lượt được mời'}/>
        <Stat icon={<ClipboardCheck/>} tone="teal" name="Dùng mẫu" value={percent(data.template_rate)} help="Trên các lần tư vấn mới"/>
        <Stat icon={<SearchCheck/>} name="Tra cứu khớp" value={percent(data.match_rate)} help={data.enabled_lookups + ' lượt tra cứu bật'}/>
        <Stat icon={<CircleAlert/>} tone="rose" name="Lỗi tra cứu" value={percent(data.lookup_error_rate)} help={data.lookup_errors + ' lượt lỗi'}/>
      </div>
      <small>Mời xác minh tính theo P1 có tuyến VERIFY và bật lời mời. Tỷ lệ dừng và quay lại tính theo lúc mở phiên. Tra cứu và tư vấn tính theo lúc nhận yêu cầu.</small>
      {data.opening_unknown > 0 && <p className="ops-note">Thiếu thời điểm mở của {data.opening_unknown} phiên cũ, đã loại khỏi số phiên mở.</p>}
      {data.provisional && <p className="ops-note">Số liệu tạm tính. Một số phiên chưa hết thời hạn 24 giờ.</p>}
      <div className="ops-pair">
        <Panel title="Phiên xác minh">
          <dl className="ops-list">
            <dt>Đã mở / còn hoạt động</dt><dd>{data.opened} / {data.still_open}</dd>
            <dt>Tiếp tục trong khoảng đo</dt><dd>{data.resumed} · {percent(data.resume_rate)}</dd>
            <dt>Bỏ qua trong phiên</dt><dd>{data.skipped} · {percent(data.skip_rate)}</dd>
            <dt>Số câu đã hỏi</dt><dd>{data.turns}</dd>
            <dt>Chưa rõ trên dữ kiện còn hiệu lực</dt><dd>{data.answers_unknown} / {data.confirmed} · {percent(data.unknown_rate)}</dd>
            <dt>Lượt sửa / rút ngữ cảnh</dt><dd>{data.edits} / {data.withdrawals}</dd>
            <dt>Phiên đã xóa</dt><dd>{data.deleted_sessions}</dd>
          </dl>
          <details><summary>Phiên bản bộ chọn câu</summary><Bars items={data.selectors}/></details>
        </Panel>
        <Panel title="Truy xuất tri thức"><Bars items={data.lookup} names={labels}/>
          <small>Không tính các lượt tắt tra cứu vào tỷ lệ khớp. Recall@5 cần bộ truy vấn có đáp án đã thẩm định.</small>
          <details><summary>Kiểm tra trích dẫn</summary><Bars items={data.citations}/></details>
        </Panel>
        <Panel title="Hình thức tư vấn"><Bars items={data.advice} names={labels}/>
          <small>Hướng dẫn chung chiếm {percent(data.general_rate)}. Đã loại {data.rereads} lượt đọc lại hoặc gửi lại yêu cầu cũ.</small>
        </Panel>
        <Panel title="Lý do dùng dự phòng"><Bars items={data.fallbacks}/>
          <small>{data.fallback_without_dispatch} lượt không cam kết gửi · {data.fallback_after_dispatch} lượt sau khi cam kết gửi.</small>
        </Panel>
        <Panel title="Đề xuất ngữ cảnh">
          <dl className="ops-list">
            <dt>Đã tạo</dt><dd>{data.context.proposed}</dd>
            <dt>Đã xác nhận / còn hợp lệ</dt><dd>{data.context.accepted} / {data.context.accepted + data.context.pending} · {percent(data.context.acceptance)}</dd>
            <dt>Đang chờ</dt><dd>{data.context.pending}</dd>
            <dt>Hết hạn</dt><dd>{data.context.expired} · {percent(data.context.expiry_rate)}</dd>
            <dt>Mất hiệu lực trước hạn</dt><dd>{data.context.invalidated}</dd>
          </dl>
          {data.context.missing > 0 && <p className="ops-note">Chưa đối soát được {data.context.missing} đề xuất, đã loại khỏi các tỷ lệ.</p>}
          <small>Tính theo lúc tạo. Còn hợp lệ gồm đã xác nhận và đang chờ. Tỷ lệ hết hạn tính trên các đề xuất đã đối soát.</small>
        </Panel>
        <Panel title="Ghi ngữ cảnh">
          <dl className="ops-list">
            <dt>Lệnh ghi đã tiếp nhận</dt><dd>{data.context.writes}</dd>
            <dt>Lỗi máy chủ</dt><dd>{data.context.write_failures} · {percent(data.context.failure_rate)}</dd>
            <dt>Lệnh bị từ chối</dt><dd>{data.context.write_rejected}</dd>
            <dt>Thay đổi dữ kiện đã lưu</dt><dd>{data.context.committed}</dd>
            <dt>Sửa dữ kiện</dt><dd>{data.edits} · {percent(data.context.edit_rate)}</dd>
            <dt>Rút dữ kiện</dt><dd>{data.withdrawals} · {percent(data.context.withdrawal_rate)}</dd>
          </dl>
          <small>Tính lỗi trên lệnh trả lời, xác nhận và xóa. Tỷ lệ sửa và rút tính trên thay đổi dữ kiện đã lưu. Đã loại lệnh phát lại.</small>
        </Panel>
      </div>
    </>}
    {data && tab === 'llm' && <>
      <div className="ops-kpis">
        <Stat icon={<Database/>} name="Giữ chỗ" value={count(data.reserved)} help={data.cancelled + ' lượt hủy'}/>
        <Stat icon={<Zap/>} name="Chốt quyền gửi" value={count(data.committed)} help={'Tối đa ' + data.cap + ' lần / đánh giá'}/>
        <Stat icon={<ShieldCheck/>} tone="teal" name="Có bằng chứng gửi" value={count(data.sent)} help={data.unknown + ' lượt chưa rõ'}/>
        <Stat icon={<Clock3/>} tone="amber" name="Hết thời gian" value={count(data.timeout)} help={data.timeout_confirmed + ' có bằng chứng gửi'}/>
      </div>
      <div className="ops-pair">
        <Panel title="Bằng chứng từ nhà cung cấp">
          <Bars items={data.delivery} names={labels}/>
          <small>Đã bỏ {data.late_discarded} phản hồi đến muộn. Thiếu xác nhận không đồng nghĩa với chưa gửi.</small>
        </Panel>
        <Panel title="Mức sử dụng">
          <dl className="ops-list">
            <dt>Token đã biết</dt><dd>{count(data.tokens)}</dd>
            <dt>Độ phủ token</dt><dd>{percent(data.token_coverage)}</dd>
            <dt>Chi phí đã biết</dt><dd>{data.cost == null ? 'Chưa xác định' : data.cost + ' ' + (data.currency || '(chưa rõ đơn vị)')}</dd>
            <dt>Đủ giá / có bằng chứng</dt><dd>{data.billed} / {data.sent} · {percent(data.coverage)}</dd>
            <dt>p95 phản hồi nhà cung cấp</dt><dd>{ms(data.provider_latency.p95_ms)}</dd>
            <dt>Tỷ lệ hết giờ có xác nhận</dt><dd>{percent(data.timeout_rate)}</dd>
          </dl>
        </Panel>
        <Panel title="Số lần gửi theo đánh giá">
          <Bars items={[{ code: 'Chưa chốt gửi', n: data.zero }, { code: 'Một lần', n: data.one }, { code: 'Chưa rõ', n: data.unconfirmed }]}/>
          <small>{data.n} đánh giá trong khoảng đo · {data.orphan_reservations} bản ghi ngân sách đã tách khỏi lịch sử.</small>
        </Panel>
        <Panel title="Mô hình và prompt"><Bars items={data.providers}/><Bars items={data.prompts}/></Panel>
      </div>
      <p className="ops-note">Dấu “—” cho biết chưa có dữ liệu hoặc chưa có mẫu số. Chi phí không cộng gộp các mô hình khi thiếu thông tin tiền tệ.</p>
    </>}
  </>
}
