import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowLeft, ArrowUpRight, History, RefreshCw, Trash2 } from 'lucide-react'
import { RequestError, type Account, type Entry, type Job } from '../../services/history'
import { useMiraHistory } from '../verification/MiraChat'
import { useCommand } from './useAccount'

const risks = { LOW: 'Thấp', MEDIUM: 'Trung bình', HIGH: 'Cao', CRITICAL: 'Rất cao' }
const dates = new Intl.DateTimeFormat('vi-VN', { hour: '2-digit', minute: '2-digit',
  day: '2-digit', month: '2-digit', year: 'numeric' })

export function ConfirmDelete({ scope, accept, cancel }: {
  scope: 'all' | 'session' | 'one'; accept: () => void; cancel: () => void
}) {
  const ref = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const element = ref.current!
    element.showModal()
    return () => element.close()
  }, [])
  return <dialog className="confirm" aria-labelledby="confirm-title" ref={ref} onCancel={cancel}>
    <h2 id="confirm-title">{scope === 'session' ? 'Xóa phần xác minh?' : scope === 'all'
      ? 'Xóa toàn bộ lịch sử?' : 'Xóa lượt kiểm tra này?'}</h2>
    {scope === 'session'
      ? <p>Câu trả lời và hướng dẫn theo ngữ cảnh sẽ bị xóa. Điểm ban đầu và bằng chứng vẫn còn. Bạn không thể mở lại phiên này.</p>
      : <p>{scope === 'all' && 'Chỉ xóa những lượt đã có khi máy chủ nhận yêu cầu. '}
        Kết quả, bản chụp và phiên xác minh sẽ bị xóa. Góp ý chỉ còn loại và nhóm đối tượng, đã tách khỏi tài khoản.</p>}
    <p>Thao tác này không thể hoàn tác. Hạn mức đã dùng vẫn được giữ. Mẫu tổng hợp đã công bố không tự bị xóa. Bạn có thể yêu cầu rà soát.</p>
    <div className="actions">
      <button className="secondary" onClick={cancel}>Hủy</button>
      <button className="primary danger" onClick={accept}>Xác nhận xóa</button>
    </div>
  </dialog>
}

export function HistoryPage(account: Account) {
  const chats = useMiraHistory()
  const { run, busy, notice, error } = useCommand(account)
  const [rows, setRows] = useState<Entry[]>()
  const [cursor, setCursor] = useState<string | null>()
  const [target, setTarget] = useState<string>()
  const [job, setJob] = useState<{ id: string; info?: Job }>()
  const [message, setMessage] = useState('')
  const loadingJob = job && !['FAILED', 'COMPLETE'].includes(job.info?.state ?? '')
  const load = useCallback((after?: string, check?: string) => {
    void run(async api => {
      const info = check ? await api.status(check) : undefined
      const page = await api.list(after)
      return () => {
        if (check) setJob({ id: check, info })
        setRows(prev => after ? [...(prev ?? []), ...page.items] : page.items)
        setCursor(page.next_cursor)
      }
    })
  }, [run])
  useEffect(() => { load() }, [load])
  useEffect(() => {
    if (!job || !loadingJob || busy || error) return
    const timer = setTimeout(() => load(undefined, job.id), job.info ? 15000 : 250)
    return () => clearTimeout(timer)
  }, [job, loadingJob, busy, error, load])
  function remove(id: string) {
    const key = crypto.randomUUID()
    setTarget(undefined)
    setMessage('')
    setJob(undefined)
    void run(async api => {
      if (id === 'all') {
        const receipt = await api.clear(key)
        return () => { chats.clear(); setJob({ id: receipt }) }
      }
      try { await api.remove(id, key) }
      catch (e) { if (!(e instanceof RequestError && e.status === 410)) throw e }
      return () => {
        chats.delete(id)
        setRows(prev => prev?.filter(entry => entry.assessment_id !== id))
        setMessage('Đã xóa lượt kiểm tra.')
      }
    })
  }

  return <section className="personal">
    <a href="#/" className="back"><ArrowLeft size={17}/>Kiểm tra liên kết</a>
    <div className="row between">
      <h1>Lịch sử</h1>
      <button className="secondary" disabled={busy} onClick={() => load(undefined, job?.id)}><RefreshCw size={16}/>Cập nhật</button>
    </div>
    <p>Mở một lượt trong 30 ngày gần nhất để tiếp tục xác minh hoặc xem kết quả đã lưu.</p>
    <div role="status">
      {job ? job.info?.state === 'COMPLETE' ? 'Đã xóa lịch sử theo yêu cầu.'
        : job.info?.state === 'FAILED' ? 'Chưa xóa xong. Hãy liên hệ hỗ trợ.'
        : 'Đã nhận yêu cầu xóa. ' + (job.info ? 'Còn ' + job.info.pending_count + ' lượt.' : 'Đang kiểm tra tiến độ…')
        : busy ? 'Đang cập nhật lịch sử…' : message}
    </div>
    {notice}
    {rows && <div className="card archive">
      {!rows.length && !cursor && <div className="empty-list">
        <History size={36}/><h2>Chưa có lượt kiểm tra</h2><p>Kết quả sẽ xuất hiện ở đây sau khi bạn kiểm tra một liên kết.</p>
      </div>}
      {!!rows.length && <ul>{rows.map(({ assessment_id: id, created_at, level, mode }) =>
        <li key={id}>
          <span className={'risk-pill '+level}>{risks[level]}</span>
          <a href={'#/assessments/'+id}>
            <time dateTime={created_at}>{dates.format(new Date(created_at))}</time>
            <small>{mode === 'B1' ? 'URL' : 'Bản chụp'} · {id.slice(0, 8)}</small>
            <ArrowUpRight size={18}/>
          </a>
          <button className="icon" aria-label={'Xóa lượt ' + id.slice(0, 8)} disabled={busy || loadingJob}
            onClick={() => setTarget(id)}><Trash2 size={17}/></button>
        </li>)}</ul>}
      {(!!rows.length || cursor) && <div className="actions">
        {cursor && <button className="secondary" disabled={busy || loadingJob} onClick={() => load(cursor)}>Xem thêm</button>}
        <button className="quiet red" disabled={busy || loadingJob} onClick={() => setTarget('all')}>
          <Trash2 size={16}/>Xóa toàn bộ lịch sử
        </button>
      </div>}
    </div>}
    {target && <ConfirmDelete scope={target === 'all' ? 'all' : 'one'} cancel={() => setTarget(undefined)}
      accept={() => remove(target)}/>}
  </section>
}
