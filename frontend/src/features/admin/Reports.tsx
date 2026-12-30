import { useState } from 'react'
import { FileDown, ShieldCheck } from 'lucide-react'
import { Badge, Confirm, count, Empty, Panel, percent, resolve, sha256, TicketForm, time, useAdmin, usePages, useRead, type S, type Ticket } from './shared'

function Export({ range }: { range: { start: string; end: string } }) {
  const { api } = useAdmin()
  const [ticket, authorize] = useState<Ticket>()
  const [receipt, issued] = useState<S['ExportReceipt']>()
  const [notice, done] = useState('')
  const header = { 'X-Ticket-Ref': ticket?.['X-Ticket-Ref'] ?? '', 'X-Access-Purpose': 'AUDIT' as const }
  return <Panel title="Xuất báo cáo đã che" icon={<FileDown size={18}/>} extra={<Badge>AUDITOR</Badge>}>
    <p>Chỉ xuất ngày UTC đã kết thúc. Mỗi tệp được tải một lần, tối đa 15 phút và trong thời hạn phiếu.</p>
    <TicketForm options={['AUDIT']} onChange={v => { authorize(v); issued(undefined); done('') }}/>
    {ticket && !receipt && <Confirm title="Chuẩn bị JSON" resource={range.start.slice(0,10) + ' đến trước ' + range.end.slice(0,10) + ' UTC'}
      before="Chưa tạo" after="Báo cáo tổng hợp" choices={['QUALITY_AUDIT'] as const}
      run={cmd => api.POST('/api/v1/admin/monitoring/exports', { params: { header }, body: { ...cmd, ...range } })}
      onDone={data => { issued(data as S['ExportReceipt']); done('') }}/>}
    {ticket && receipt && <>
      <small>Hết hạn {time(receipt.expires_at)} UTC · SHA-256 <code>{receipt.sha256}</code></small>
      <Confirm title="Tải JSON" resource={receipt.sha256} before="Sẵn sàng" after="Hết quyền tải" choices={['QUALITY_AUDIT'] as const}
        run={async () => {
          const params = { path: { id: receipt.export_id }, header }
          const current = (await resolve(api.GET('/api/v1/admin/monitoring/exports/{id}', { params }))).data
          if (current.status !== 'READY' || current.export_id !== receipt.export_id ||
            current.sha256 !== receipt.sha256 || Date.parse(current.expires_at) !== Date.parse(receipt.expires_at))
            throw Error('Export receipt mismatch')
          const { data, response } = await api.GET('/api/v1/admin/monitoring/exports/{id}/download', {
            params, parseAs: 'text',
          })
          if (!response.ok) throw response
          if (!data || await sha256(data) !== receipt.sha256) throw Error('Checksum mismatch')
          return { response, data: { text: data } }
        }}
        onDone={data => {
          const url = URL.createObjectURL(new Blob([(data as { text: string }).text], { type: 'application/json' }))
          const link = document.createElement('a')
          link.href = url; link.download = 'quality-' + range.start.slice(0,10) + '.json'; link.click()
          window.setTimeout(() => URL.revokeObjectURL(url), 1000)
          issued(undefined); done('Đã xác minh SHA-256 và gửi tệp tới trình duyệt. Quyền tải đã được sử dụng.')
        }}/>
    </>}
    {notice && <p role="status">{notice}</p>}
  </Panel>
}

function interval(ci?: number[] | null) {
  return ci ? ' (' + percent(ci[0]) + ' – ' + percent(ci[1]) + ')' : ''
}
export function Reports() {
  const { api, has } = useAdmin()
  const [duration, choose] = useState(1)
  const day = 86400000
  // Keep the period fixed if midnight passes while reviewing a receipt.
  const [end] = useState(() => Math.floor(Date.now() / day) * day)
  const period = { from: new Date(end - duration * day).toISOString(), to: new Date(end).toISOString() }
  const { value, status } = useRead(period.to + period.from, async signal =>
    (await resolve(api.GET('/api/v1/admin/monitoring/quality', { params: { query: period }, signal }))).data)
  const page = usePages('runs')
  const history = useRead(page.cursor || '', async signal =>
    (await resolve(api.GET('/api/v1/admin/ml/runs', { params: { query: { cursor: page.cursor } }, signal }))).data)
  return <>
    <div className="ops-fields">
      <label>Kỳ báo cáo<select value={duration} onChange={e => choose(Number(e.target.value))}>
        <option value={1}>Hôm qua</option><option value={7}>7 ngày trọn vẹn</option>
      </select></label>
      <small>Từ {period.from.slice(0,10)} đến trước {period.to.slice(0,10)} UTC. Áp dụng cho cả màn hình và tệp xuất.</small>
    </div>
    {status}
    {value && <Panel title="Nhãn đến trễ" icon={<ShieldCheck size={18}/>} extra={<Badge>Chốt {time(value.as_of)} UTC</Badge>}>
      <p>Chỉ tính trên nhãn đã được hai người thẩm định. CI 95% lấy mẫu lại theo nhóm độc lập, tối thiểu 10 nhóm.</p>
      {value.partial && <p className="ops-notice warn">Vượt giới hạn báo cáo. Hãy thu hẹp khoảng thời gian.</p>}
      {value.suppressed && <p className="ops-notice warn">Một số nhóm bị ẩn để bảo vệ dữ liệu. Không hiển thị số tổng có thể suy ngược.</p>}
      {!value.items.length && <Empty>Chưa có nhóm đủ điều kiện công bố.</Empty>}
      <ul className="ops-rows">{value.items.map((r, i) => <li key={i}>
        <div className="ops-actions"><strong>{r.bundle}</strong><Badge>{r.mode}</Badge>
          <small>{r.labelled} / {r.n} có nhãn · {r.groups} nhóm · Ngưỡng {percent(r.threshold)}</small></div>
        {r.threshold == null && <small>Chưa có ngưỡng đối chứng cho kỳ này. Chưa tính recall, FPR và macro-F1.</small>}
        <div className="ops-pair">
          <dl className="ops-list">
            <dt>Recall</dt><dd>{percent(r.recall)}{interval(r.ci95?.recall)}</dd>
            <dt>FPR</dt><dd>{percent(r.fpr)}{interval(r.ci95?.fpr)}</dd>
            <dt>Macro-F1</dt><dd>{percent(r.macro_f1)}{interval(r.ci95?.macro_f1)}</dd>
            <dt>PR-AUC</dt><dd>{count(r.pr_auc)}</dd>
            <dt>ECE / Brier</dt><dd>{count(r.ece)} / {count(r.brier)}</dd>
          </dl>
          <dl className="ops-list">
            <dt>Độ phủ nhãn</dt><dd>{percent(r.coverage)}</dd>
            <dt>Tuổi nhãn trung vị (ngày)</dt><dd>{r.median_label_age_days?.toLocaleString('vi-VN', { maximumFractionDigits: 2 }) ?? '—'}</dd>
            <dt>Bản đối chứng</dt><dd>{r.reference ?? '—'}</dd>
            <dt>PSI của điểm</dt><dd>{count(r.psi)}</dd>
            <dt>Độ phủ DOM / chênh lệch</dt><dd>{percent(r.dom_rate)} / {percent(r.dom_delta)}</dd>
          </dl>
        </div>
      </li>)}</ul>
    </Panel>}
    <Panel title="Hồ sơ thực nghiệm đã công bố">
      {history.status}
      {history.value && <>
        {!history.value.items.length && <Empty>Chưa có hồ sơ được công bố cho môi trường này.</Empty>}
        <ul className="ops-rows">{history.value.items.map(row => <li key={row.run_id}>
          <strong>{row.run_id}</strong> · {row.bundle} · {row.schema}
          <small>Recall {percent(row.metrics.recall)} · FPR {percent(row.metrics.fpr)} · Độ phủ {percent(row.metrics.coverage)}</small>
          <code>{row.data_card}</code></li>)}</ul>
        {page.nav(history.value.next_cursor, history.value.partial)}
      </>}
    </Panel>
    {has('AUDITOR') && <Export key={period.from} range={{ start: period.from, end: period.to }}/>}
  </>
}
