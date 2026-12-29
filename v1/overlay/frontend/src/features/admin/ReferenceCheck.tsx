import { useState } from 'react'
import { Badge, Panel, resolve, short, time, useAdmin, useRead } from './shared'

type Passage = {
  source: string, title: string, url: string, captured: string, block: number, begin: number, end: number,
  payload: string, span_sha256: string
}
type Step = {
  step: string, level: 'DIRECT_DRAFT' | 'SYNTHESIS' | 'CONDITIONAL',
  scope: string, refs: Passage[], action?: string, basis?: Passage, prior_level?: 'SYNTHESIS' | 'CONDITIONAL'
}
type Review = {
  state: 'REVIEW_ONLY', release: string, release_hash: string, verified_files: number,
  items: { topic: string, code: string, guide: string, item: string, steps: Step[] }[]
}

// The workstation route is separate from the production OpenAPI document.
declare module '../../services/api.generated' {
  interface paths {
    '/api/v1/admin/knowledge/reference-check': {
      get: { responses: { 200: { content: { 'application/json': Review } } } }
    }
  }
}
const levels = {
  DIRECT_DRAFT: 'Trực tiếp · bản nháp',
  SYNTHESIS: 'Suy luận tổng hợp',
  CONDITIONAL: 'Có điều kiện',
}
const labels: Record<string,string> = {
  compare: 'Đối chiếu giao dịch', limit: 'Giới hạn kết luận', stop: 'Dừng chuyển hoặc giao dịch',
  notice: 'Giữ thông báo', terms: 'Đối chiếu biểu phí', verify: 'Xác minh độc lập',
  before: 'Kiểm tra trước khi trả', receipt: 'Giữ biên nhận', provider: 'Liên hệ nơi thanh toán',
  separate: 'Tách hai sự việc', records: 'Hồ sơ từng khoản', bank: 'Liên hệ ngân hàng',
  report: 'Trình báo', refuse: 'Từ chối truy cập', other_device: 'Đổi thiết bị', channel: 'Kênh chính thức',
}

export function ReferenceCheck() {
  const { api } = useAdmin()
  const [topic, select] = useState('JOB')
  const [revision, refresh] = useState(0)
  const {value, status} = useRead('reference-' + revision, async signal =>
    (await resolve(api.GET('/api/v1/admin/knowledge/reference-check', {signal}))).data, revision > 0)
  return <Panel title="Đối chiếu nguồn RAG">
    <p>Bản nghiên cứu chỉ dành cho thẩm định. Kiểm tra lại khi nguồn hoặc phiên bản thay đổi.</p>
    <button type="button" className="secondary" onClick={() => refresh(n => n + 1)}>Kiểm tra bản lưu</button>
    {status}
    {value?.state === 'REVIEW_ONLY' && <>
      <p role="status">Đã kiểm tra {value.verified_files} bản lưu · {value.items.length} mục · {value.items.reduce((n, item) => n+item.steps.length,0)} bước</p>
      <small>{value.release} · SHA-256 <code>{short(value.release_hash)}</code></small>
      <label>Nhóm tư vấn <select value={topic} onChange={e => select(e.target.value)}>
        <option value="JOB">Tuyển dụng</option>
        <option value="INVEST">Đầu tư</option>
        <option value="RECOVERY">Hỗ trợ lấy lại tiền</option>
      </select></label>
      <ul className="ops-rows">{value.items.filter(x => x.topic === topic).map(x =>
        <li key={x.item}>
          <strong>{x.code}</strong><p>{x.guide}</p>
          {x.steps.map(step =>
            <details key={step.step} style={{overflowWrap:'anywhere'}}>
              <summary>{labels[step.step] ?? step.step} <Badge tone={step.level === 'DIRECT_DRAFT' ? 'ok' : 'warn'}>{levels[step.level]}</Badge></summary>
              {step.basis && step.prior_level && <>
                <p>{step.action}</p>
                <a href={step.basis.url} target="_blank" rel="noopener noreferrer">{step.basis.source} · {step.basis.title}</a>
                <small>Đoạn {step.basis.block + 1}, câu {step.basis.begin + 1}–{step.basis.end} · SHA-256 <code>{step.basis.span_sha256}</code></small>
                <p>Bản trước · {levels[step.prior_level]}</p>
              </>}
              {step.scope && <p>{step.scope}</p>}
              <ol>{step.refs.map(r =>
                <li key={[r.source,r.block,r.begin,r.end].join('-')}>
                  <a href={r.url} target="_blank" rel="noopener noreferrer">{r.source} · {r.title}</a>
                  <small>Lưu lúc {time(r.captured)} UTC · Đoạn {r.block + 1}, câu {r.begin + 1}–{r.end}</small>
                  <small>SHA-256 tệp <code>{r.payload}</code></small>
                  <small>SHA-256 trích đoạn <code>{r.span_sha256}</code></small>
                </li>)}</ol>
            </details>)}
        </li>)}</ul>
    </>}
  </Panel>
}
