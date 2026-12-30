import { useState, type FormEvent } from 'react'
import { FileDiff, FilePlus2 } from 'lucide-react'
import { ReferenceCheck } from './ReferenceCheck'
import { Schedule } from './Editorial'
import { knowledgeDiff, type Change } from './knowledgeDiff'
import { validId } from '../../services/assessment'
import { Badge, Confirm, Empty, Panel, percent, resolve, sha256, short, time, useAdmin, usePages, useRead, type S } from './shared'

function SourceForm() {
  const { api } = useAdmin()
  const [draft, set] = useState<Omit<S['SourceRegistration'], 'idempotency_key'>>()
  const [error, warn] = useState(false)
  function prepare(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    try {
      const url = new URL(String(form.get('uri')))
      const expires = new Date(String(form.get('expires')))
      if (url.protocol !== 'https:' || url.username || url.password || url.hash || url.search || expires.getTime() <= Date.now()) throw Error()
      set({ uri: url.href, content_hash: String(form.get('hash')), expires_at: expires.toISOString(), license: String(form.get('license')).trim() })
    } catch { warn(true) }
  }
  return <Panel title="Đăng ký nguồn" icon={<FilePlus2 size={18}/>}>
    <small>Chỉ đăng ký tham chiếu HTTPS và mã SHA-256 của nội dung đã kiểm tra. Hệ thống không tự tải trang.</small>
    <form className="ops-fields" onSubmit={prepare} autoComplete="off" onChange={() => { set(undefined); warn(false) }}>
      <label className="grow">Địa chỉ nguồn<input name="uri" type="url" required maxLength={1024} placeholder="https://…"/></label>
      <label>Quyền sử dụng<input name="license" required maxLength={160}/></label>
      <label>Hết hạn (giờ máy)<input type="datetime-local" name="expires" required/></label>
      <label className="grow">SHA-256<input name="hash" required pattern="[0-9a-f]{64}" maxLength={64}/></label>
      <button className="ops-main">Kiểm tra nguồn</button>
    </form>
    {error && <p role="alert">Cần địa chỉ HTTPS không có thông tin đăng nhập, truy vấn hay mã neo và hạn trong tương lai.</p>}
    {draft && <Confirm title="Gửi đăng ký" resource={draft.uri + ' · ' + draft.content_hash}
      before="Chưa đăng ký" after={'Chờ thẩm định · ' + draft.license} choices={['SUBMITTED'] as const}
      run={cmd => api.POST('/api/v1/admin/sources', { body: { ...draft, idempotency_key: cmd.idempotency_key } })}/>}
  </Panel>
}

export function Sources() {
  const { api, has, epoch } = useAdmin()
  const [last, setLast] = useState('')
  const page = usePages('sources')
  const { value, status } = useRead(page.cursor || '', async signal =>
    (await resolve(api.GET('/api/v1/admin/sources', { params: { query: { cursor: page.cursor } }, signal }))).data)
  return <>
    {import.meta.env.VITE_LOCAL_AGENT === '1' && <ReferenceCheck/>}
    {has('KB_EDITOR') && <SourceForm key={epoch}/>}
    {last && <p className="ops-note" role="status">Mã kiểm chứng <code>{last}</code></p>}
    {status}
    {value && <Panel title="Quyền sử dụng nguồn">
      {!value.items.length && <Empty>Chưa có nguồn đủ hồ sơ.</Empty>}
      <ul className="ops-rows">{value.items.map(row => {
        const actions: S['SourceChange']['state'][] = row.state === 'PENDING' ? ['APPROVED','REJECTED'] : row.state === 'APPROVED' ? ['REVOKED'] : []
        return <li key={row.id}>
          <div className="ops-panel-title"><strong>{row.uri}</strong>
            <Badge tone={row.state === 'APPROVED' ? 'ok' : 'warn'}>{row.state}</Badge></div>
          <p>{row.license} · Hết hạn {time(row.expires_at)} UTC · v{row.revision}</p>
          <small>Mã nguồn <code>{row.id}</code></small>
          <small>SHA-256 <code>{row.content_hash}</code></small>
          {has('RELEASER') && <div className="ops-actions">{actions.map(state =>
            <Confirm key={state} title={state === 'APPROVED' ? 'Phê duyệt' : state === 'REJECTED' ? 'Từ chối' : 'Thu hồi nguồn'}
              resource={row.uri + ' · v' + row.revision} before={row.state} after={state}
              choices={state === 'APPROVED' ? ['REVIEWED'] : ['LICENSE','OUTDATED','INCIDENT']}
              run={cmd => api.PATCH('/api/v1/admin/sources/{id}', { params: { path: { id: row.id } },
                body: { ...cmd, expected_revision: row.revision, state } })} onDone={(_, trace) => setLast(trace)}/>
          )}</div>}
          <Schedule source={row} done={setLast}/>
        </li>
      })}</ul>
      {page.nav(value.next_cursor)}
    </Panel>}
  </>
}

function Draft() {
  const { api } = useAdmin()
  const [raw, change] = useState('')
  const [error, warn] = useState(false)
  const [data, set] = useState<{ draft: Omit<S['Draft'], 'idempotency_key'>; id: string }>()
  async function check() {
    try {
      const doc = JSON.parse(raw)
      const ids = Array.from(new Set<string>(doc.items.map((item: { source_id?: string }) => item.source_id)))
      if (!ids.length || !ids.every(validId) || typeof doc.id !== 'string' || !Array.isArray(doc.questions)) throw Error()
      set({ draft: { diff: raw, source_ids: ids, hash: await sha256(raw) }, id: doc.id })
    } catch { warn(true) }
  }
  return <Panel title="Bản thảo mới">
    <label>Tài liệu gói tri thức (JSON)
      <textarea rows={4} maxLength={200000} spellCheck={false} value={raw} onChange={e => { set(undefined); change(e.target.value); warn(false) }}/>
    </label>
    <small>Chỉ dùng gói đã rà soát nguồn. Không nhập lời khai, prompt, dữ liệu thật hoặc bộ đánh giá.</small>
    <div className="ops-actions">
      <button className="secondary" disabled={!raw} onClick={() => void check()}>Đối chiếu nguồn và mã băm</button>
      {data?.draft.diff === raw && <Confirm title="Gửi bản thảo" choices={['SUBMITTED'] as const} before="Chưa gửi"
        after="Chờ người khác duyệt" resource={data.id + ' · ' + data.draft.hash}
        run={cmd => api.POST('/api/v1/admin/knowledge/drafts', { body: { ...data.draft, idempotency_key: cmd.idempotency_key } })}/>}
    </div>
    {error && <p role="alert">Tài liệu chưa hợp lệ. Kiểm tra id, items, source_id và questions.</p>}
  </Panel>
}

function Changes({ changes }: { changes: Change[] }) {
  if (!changes.length) return <small>Không có thay đổi nội dung so với gói đang dùng.</small>
  return <div className="ops-diff">
    <strong>So với gói đang dùng · {changes.length} mục thay đổi</strong>
    {changes.map(change =>
      <details key={change.group + '/' + change.id}>
        <summary>{change.kind} · {change.group} · {change.id}</summary>
        {change.fields.map(f => <div key={f.label}>
          <strong>{f.label}</strong>
          <div className="ops-versions">
            <div><small>Đang dùng</small><span>{f.before}</span></div>
            <div><small>Bản đề xuất</small><span>{f.after}</span></div>
          </div>
        </div>)}
      </details>)}
  </div>
}

function Candidate({ id, snapshot, completed }: {
  id: string; snapshot: S['KnowledgeReleasePage']; completed: (trace: string) => void
}) {
  const { api, has } = useAdmin()
  const current = snapshot.current_version
  const { value, status } = useRead(JSON.stringify([id, current, snapshot.epoch]), async signal => {
    async function read(key: string) {
      const result = (await resolve(api.GET('/api/v1/admin/knowledge/releases',
        { params: { query: { candidate_id: key } }, signal }))).data
      const row = result.items[0]
      if (result.current_version !== current || result.epoch !== snapshot.epoch) throw new Response(null, { status: 409 })
      if (!row || row.id !== key || (row.diff && await sha256(row.diff) !== row.hash)) throw Error('Invalid package')
      if (row.diff) {
        const parsed = JSON.parse(row.diff)
        if (parsed.id !== key || parsed.question_version !== row.question_version) throw Error('Package mismatch')
      }
      return row
    }
    const row = await read(id)
    const [activeId, hash] = current.split('@')
    const active = current === 'NONE@0' ? null : activeId === id ? row : await read(activeId)
    if (active && active.hash !== hash) throw Error('Mismatched active package')
    const changes = row.diff && active !== row && (!active || active.diff)
      ? knowledgeDiff(active?.diff ?? null, row.diff) : null
    const diff = row.diff ? JSON.stringify(JSON.parse(row.diff), null, 2) : null
    return { row, diff, changes }
  })
  if (!value) return status
  const { row } = value
  const target = row.id + '@' + row.hash
  const active = current.startsWith(target + '@')
  const done = (_: unknown, trace: string) => completed(trace)
  return <div className="ops-candidate">
    <small>Mã SHA-256 <code>{row.hash}</code></small>
    {value.changes && <Changes changes={value.changes}/>}
    {!active && !value.changes && <p className="ops-note">Thiếu tài liệu gốc để so sánh. Hãy kiểm tra hồ sơ phát hành.</p>}
    {value.diff ? <details>
      <summary>Xem toàn bộ gói đã kiểm tra SHA-256</summary>
      <pre tabIndex={0} role="region" aria-label="Nội dung gói tri thức">{value.diff}</pre>
    </details> : <p>Phiên bản cũ chưa có tài liệu đối chiếu.</p>}
    <div className="ops-actions">
      {has('KB_REVIEWER') && row.diff && row.state === 'DRAFT' && !row.decision &&
        (['APPROVED','REJECTED'] as const).map(decision => <Confirm key={decision}
          title={decision === 'APPROVED' ? 'Duyệt bản thảo' : 'Từ chối bản thảo'} resource={target}
          before={row.state} after={decision} choices={decision === 'APPROVED' ? ['REVIEWED'] : ['QUALITY','LICENSE','CORRECTION']}
          run={cmd => api.POST('/api/v1/admin/knowledge/review', { body: { ...cmd, candidate_id: id, hash: row.hash, decision } })}
          onDone={done}/>)}
      {has('RELEASER') && row.diff && row.state === 'APPROVED' && row.decision === 'APPROVED' &&
        <Confirm title="Phát hành" resource={row.question_version} before={current} after={target} choices={['REVIEWED','CORRECTION']}
          run={cmd => api.POST('/api/v1/admin/knowledge/publish', { body: { ...cmd, kb: id, questions: row.question_version, hash: row.hash, current_version: current } })}
          onDone={done}/>}
      {has('RELEASER') && row.diff && row.state === 'PUBLISHED' && !active &&
        <Confirm title="Quay lui tri thức" resource={row.question_version} before={current} after={target} choices={['RECOVERY','INCIDENT']}
          run={cmd => api.POST('/api/v1/admin/rollback', { body: { ...cmd, scope: 'KNOWLEDGE', target_version: target, current_version: current } })}
          onDone={done}/>}
      {has('RELEASER') && (row.state === 'APPROVED' || row.state === 'PUBLISHED') &&
        <Confirm title="Thu hồi bản" resource={target} before={row.state} after="REVOKED" choices={['SOURCE_REVOKED','QUALITY','INCIDENT']}
          run={cmd => api.POST('/api/v1/admin/knowledge/revoke', { body: { ...cmd, scope: 'RELEASE', release_id: id, target_id: id, current_version: current } })}
          onDone={done}/>}
    </div>
  </div>
}

function KnowledgeGaps() {
  const { api } = useAdmin()
  const { value, status } = useRead('gaps', async signal =>
    (await resolve(api.GET('/api/v1/admin/knowledge/gaps', { signal }))).data)
  const labels = { MISS: 'Chưa có mục khớp', HINT: 'Chỉ có gợi ý', REVOKED: 'Đã thu hồi', ERROR: 'Lỗi tra cứu' }
  return <Panel title="Khoảng trống tri thức">
    {status}
    {value && <>
      <small>Bảy ngày UTC đã kết thúc, từ {value.start.slice(0,10)} đến trước {value.end.slice(0,10)}.
        Mỗi nhóm cần ít nhất {value.min_owners} chủ khác nhau. Số lượt làm tròn xuống theo bội số {value.min_owners}.</small>
      {value.partial && <p className="ops-note">Chỉ hiển thị 100 nhóm đầu tiên.</p>}
      {!value.items.length && <Empty>Chưa có nhóm đủ điều kiện hiển thị.</Empty>}
      {!!value.items.length && <ul className="ops-rows">{value.items.map(row =>
        <li key={[row.day,row.release,row.reason].join('/')}>
          <div className="ops-panel-title"><strong>{labels[row.reason]}</strong>
            <Badge tone="warn">Từ {row.minimum} lượt</Badge></div>
          <small>{row.day} UTC · <code>{row.release}</code></small>
        </li>)}</ul>}
    </>}
  </Panel>
}

export function KnowledgeReview() {
  const { api, has, epoch } = useAdmin()
  const canInspect = has('KB_EDITOR','KB_REVIEWER','RELEASER')
  const [candidate, show] = useState('')
  const [proof, save] = useState('')
  const page = usePages('knowledge')
  const { value, status } = useRead(page.cursor || '', async signal =>
    (await resolve(api.GET('/api/v1/admin/knowledge/releases', { params: { query: { cursor: page.cursor } }, signal }))).data)
  return <>
    {has('KB_EDITOR') && <Draft key={epoch}/>}
    {canInspect && <KnowledgeGaps/>}
    {!canInspect && <p className="ops-note">Bạn có thể xem lịch sử phiên bản. Nội dung gói chỉ dành cho người xử lý tri thức.</p>}
    {proof && <p className="ops-note" role="status">Mã kiểm chứng <code>{proof}</code></p>}
    {status}
    {value && <Panel title="Phiên bản tri thức" extra={<Badge>Mốc {value.epoch}</Badge>}>
      <small>Đang dùng <code>{value.current_version}</code></small>
      {!value.items.length && <Empty>Chưa có bản phát hành.</Empty>}
      <ul className="ops-rows">{value.items.map(row => <li key={row.id}>
        <div className="ops-panel-title">
          <div className="ops-actions"><strong>{row.id}</strong><Badge>{row.decision ?? row.state}</Badge>
            {value.current_version.startsWith(row.id + '@') && <Badge tone="ok">Đang dùng</Badge>}</div>
          {canInspect && <button className="secondary" aria-expanded={candidate === row.id} onClick={() => show(candidate === row.id ? '' : row.id)}>
            <FileDiff size={16}/>{candidate === row.id ? 'Thu gọn' : 'Đối chiếu'}
          </button>}
        </div>
        <small>Bộ câu hỏi {row.question_version} · Hạn {time(row.valid_until)} UTC · {short(row.hash)}</small>
        {canInspect && candidate === row.id && <Candidate id={row.id} snapshot={value} completed={trace => { show(''); save(trace) }}/>}
      </li>)}</ul>
      {page.nav(value.next_cursor)}
    </Panel>}
  </>
}

export function Models() {
  const { api, has } = useAdmin()
  const [last, set] = useState('')
  const page = usePages('model')
  const { value, status } = useRead(page.cursor || '', async signal =>
    (await resolve(api.GET('/api/v1/admin/models', { params: { query: { cursor: page.cursor } }, signal }))).data)
  return <>
    {last && <p className="ops-note" role="status">Mã kiểm chứng <code>{last}</code></p>}
    {status}
    {value && <Panel title="Gói mô hình" extra={<Badge>Phiên bản đã đăng ký</Badge>}>
      <small>Chỉ chuyển tuyến sau khi máy chủ xác minh gói, phiên bản cũ và tính tương thích. Đánh giá đã ghi giữ nguyên bản ghim.</small>
      {!value.items.length && <Empty>Chưa có gói được đăng ký.</Empty>}
      <ul className="ops-rows">{value.items.map(row => {
        const active = row.active_revision != null
        const target = row.bundle + '@' + row.artifact_hash
        const current = row.mode ? value.active[row.mode] : ''
        return <li key={row.bundle}>
          <div className="ops-actions"><strong>{row.bundle}</strong><Badge>{row.mode}</Badge><Badge tone={active ? 'ok' : ''}>
            {active ? 'Đang dùng · v' + row.active_revision : row.state}
          </Badge></div>
          <small>Lược đồ {row.schema} · Hồ sơ {row.data_card}</small>
          <small>SHA-256 <code>{row.artifact_hash}</code></small>
          <p>Recall {percent(row.metrics.recall)} · FPR {percent(row.metrics.fpr)} · Độ phủ {percent(row.metrics.coverage)}</p>
          {!active && current && row.artifact_hash && row.state === 'APPROVED' && has('RELEASER') &&
            <div className="ops-actions">{([false, true] as const).map(back => <Confirm key={String(back)}
              title={back ? 'Quay lui mô hình' : 'Chuyển phiên bản'} before={current} after={target} resource={'Tuyến ' + row.mode}
              choices={back ? ['RECOVERY','INCIDENT'] : ['REVIEWED','QUALITY']}
              run={cmd => api.POST(back ? '/api/v1/admin/rollback' : '/api/v1/admin/models/promote',
                { body: { ...cmd, scope: 'MODEL', current_version: current, target_version: target } })}
              onDone={(_, trace) => set(trace)}/>)}</div>}
        </li>
      })}</ul>
      {page.nav(value.next_cursor)}
    </Panel>}
  </>
}
