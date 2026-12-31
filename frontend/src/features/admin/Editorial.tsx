import { useState } from 'react'
import { Badge, Confirm, Empty, Panel, resolve, time, useAdmin, usePages, useRead, type S } from './shared'

const verbs = {
  approve: ['Duyệt mẫu', 'APPROVED'], reject: ['Từ chối mẫu', 'REJECTED'],
  publish: ['Phát hành mẫu', 'PUBLISHED'], revoke: ['Thu hồi mẫu', 'REVOKED'],
} as const

export function Cards() {
  const { api, has } = useAdmin()
  const [receipt, save] = useState('')
  const { value, status } = useRead('cards', async signal =>
    (await resolve(api.GET('/api/v1/context/cards', { signal }))).data)
  return <Panel title="Duyệt mẫu tổng hợp">
    <p>Kiểm tra tổ hợp mã và hướng dẫn trong Kho tri thức. Mẫu cần ít nhất 5 người đồng ý đóng góp.
      Hãy từ chối nếu tổ hợp hiếm có thể làm lộ danh tính.</p>
    {receipt && <p role="status">Mã kiểm chứng <code>{receipt}</code></p>}
    {status}
    {value && !value.length && <Empty>Chưa có mẫu đủ điều kiện để hiển thị.</Empty>}
    <ul className="ops-rows">{value?.map(row => {
      const actions: S['Decision']['action'][] = []
      if (has('KB_REVIEWER') && row.state === 'PENDING') actions.push('approve', 'reject')
      if (has('KB_REVIEWER') && row.state === 'APPROVED') actions.push('reject')
      if (has('RELEASER') && row.state === 'APPROVED') actions.push('publish')
      if (has('RELEASER') && row.state === 'PUBLISHED') actions.push('revoke')
      const name = 'Mẫu ' + row.card_id + ' · ' + row.scope
      return <li key={row.current_version}>
        <div className="ops-panel-title"><strong>{name}</strong>
          <Badge tone={row.state === 'PUBLISHED' ? 'ok' : 'warn'}>{row.state}</Badge></div>
        <p>{row.positive.map(n => 'CTX_R' + String(n).padStart(2, '0')).join(' · ')}</p>
        <small>Hướng dẫn <code>{row.guide_release} / {row.guide_key}</code> · Hết hạn {time(row.expires_at)} UTC</small>
        <small>Phiên bản <code>{row.current_version}</code></small>
        <div className="ops-actions">{actions.map(action =>
          <Confirm key={action} title={verbs[action][0]} before={row.state} after={verbs[action][1]}
            resource={name + ' · ' + row.guide_key + ' · ' + row.current_version}
            choices={action === 'approve' || action === 'publish' ? ['REVIEWED'] as const : ['QUALITY','INCIDENT','OUTDATED'] as const}
            run={cmd => api.POST('/api/v1/context/decision', { body: { ...cmd, card_id: row.card_id,
              current_version: row.current_version, action } })} onDone={(_, trace) => save(trace)}/>
        )}</div>
      </li>
    })}</ul>
  </Panel>
}

const cadences = { ONCE: 'Một lần', HOURLY: 'Mỗi giờ', DAILY: 'Mỗi ngày', WEEKLY: 'Mỗi tuần' }

export function Schedule({ source, done }: { source: S['Source']; done: (trace: string) => void }) {
  const { api, has } = useAdmin()
  const [repeat, set] = useState<keyof typeof cadences>('ONCE')
  if (!has('RELEASER') || source.state !== 'APPROVED' || Date.parse(source.expires_at) <= Date.now()) return null
  return <div className="ops-fields">
    <label>Chu kỳ kiểm tra<select value={repeat} onChange={e => set(e.target.value as keyof typeof cadences)}>
      {Object.entries(cadences).map(([key, text]) => <option key={key} value={key}>{text}</option>)}
    </select></label>
    <Confirm key={repeat} title="Lên lịch kiểm tra" resource={source.uri} before="Nguồn đã duyệt"
      after={cadences[repeat] + ' · Chỉ lưu mã băm'} choices={['REVIEWED'] as const}
      run={cmd => api.POST('/api/v1/admin/collection/jobs', { body: { ...cmd, source_id: source.id,
        schedule: repeat === 'ONCE' ? null : repeat } })} onDone={(_, trace) => done(trace)}/>
  </div>
}

export function Jobs() {
  const { api } = useAdmin()
  const page = usePages('jobs')
  const [receipt, save] = useState('')
  const { value, status } = useRead(page.cursor || '', async signal =>
    (await resolve(api.GET('/api/v1/admin/collection/jobs', { params: { query: { cursor: page.cursor } }, signal }))).data)
  return <Panel title="Lịch kiểm tra nguồn">
    <p>Đặt lịch trong <a href="#/admin/sources">Nguồn dữ liệu</a>. Worker chỉ đọc địa chỉ được vận hành cho phép.
      Khi nội dung thay đổi, hãy thẩm định lại trước khi cập nhật kho tri thức.</p>
    {receipt && <p role="status">Mã kiểm chứng <code>{receipt}</code></p>}
    {status}
    {value && !value.items.length && <Empty>Chưa có lịch kiểm tra nào.</Empty>}
    <ul className="ops-rows">{value?.items.map(job =>
      <li key={job.id + job.revision}>
        <div className="ops-panel-title"><strong>{cadences[job.schedule || 'ONCE']} · v{job.revision}</strong>
          <Badge tone={job.state === 'FAILED' ? 'warn' : 'info'}>{job.state}</Badge></div>
        <small>Tác vụ <code>{job.id}</code> · Nguồn <code>{job.source_id}</code></small>
        <p>Gần nhất {time(job.last_run_at)} · Kế tiếp {time(job.next_run_at)} (UTC)</p>
        <small>Kết quả {job.last_outcome || '—'} · Trùng {job.duplicates} · Lỗi liên tiếp {job.failures}
          {job.error_code && ' · ' + job.error_code}</small>
        {job.content_hash && <small>SHA-256 <code>{job.content_hash}</code></small>}
        {job.changed && <p className="ops-notice warn">Nội dung khác bản đã duyệt. Cần kiểm tra nguồn.</p>}
        {(job.state === 'QUEUED' || job.state === 'RUNNING') &&
          <Confirm title="Dừng lịch" resource={job.id + ' · v' + job.revision} before={job.state}
            after="STOPPED" choices={['REVIEWED','SOURCE_REVOKED','INCIDENT'] as const}
            run={cmd => api.POST('/api/v1/admin/collection/jobs/{id}/stop', {
              params: { path: { id: job.id } }, body: { ...cmd, expected_revision: job.revision } })}
            onDone={(_, trace) => save(trace)}/>}
      </li>
    )}</ul>
    {value && page.nav(value.next_cursor)}
  </Panel>
}
