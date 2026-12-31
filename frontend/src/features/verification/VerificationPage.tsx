import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Check, ChevronRight, CircleHelp, ListChecks, Pencil, ShieldCheck, Trash2 } from 'lucide-react'
import { requestAssessment, type Assessment } from '../../services/assessment'
import { RequestError, type Account, type Answer, type Session } from '../../services/history'
import { previewChoice } from '../../services/verification'
import { ConfirmDelete } from '../assessment/HistoryPage'
import { useCommand } from '../assessment/useAccount'
import { MiraChat, MiraComposer, MiraSteps } from './MiraChat'
import { MiraGuide } from './MiraGuide'
import { factTopic } from '../../services/mira'
import { ContextPanel, contextPlan, type ContextInput } from './ContextPanel'
import { Feedback } from './Feedback'

const labels = { YES: 'Có', NO: 'Không', UNKNOWN: 'Không rõ' }
type Choice = keyof typeof labels
type Past = NonNullable<Session['answers']>[number]
type Option = NonNullable<Session['options']>[number]

function answerLabel(a: Past) {
  return a.options?.find(o => o.code === a.option_code)?.label ?? labels[a.answer]
}
type Props = { item: Assessment; account: Account; reload: () => void; open: (id: string) => void; score: ReactNode; children: ReactNode }

function Advice({ session: s, open }: { session: Session; open: Props['open'] }) {
  const reason = s.stop_reason === 'SKIPPED' ? 'Bạn đã bỏ qua phần còn lại.'
    : s.state === 'EXPIRED' ? 'Phiên đã hết hạn.'
    : s.lookup === 'REVOKED' ? 'Nguồn hướng dẫn không còn hiệu lực.'
    : s.lookup === 'ERROR' ? 'Chưa thể tra cứu nguồn hướng dẫn.'
    : s.fallback_reason === 'TIMEOUT' ? 'Đã hết thời gian chờ diễn giải.'
    : 'Chưa có hướng dẫn riêng phù hợp.'
  return <div className="advice">
    <h2 className="row"><ShieldCheck size={21}/>{s.advice_mode === 'EXPLAIN' ? 'Diễn giải theo dữ kiện'
      : s.advice_mode === 'TEMPLATE' ? 'Hướng dẫn theo dữ kiện' : 'Hướng dẫn chung'}</h2>
    {s.advice_mode === 'EXPLAIN' && <small>Diễn giải qua Gemini</small>}
    <p>{s.advice || 'Hãy làm theo hướng dẫn trong kết quả kiểm tra phía trên.'}</p>
    {s.citations?.length ? <div className="sources-used">Nguồn đối chiếu
      {s.citations.map(id => /^E\d/.test(id)
        ? <button key={id} className="tag" onClick={() => open(id)}>{id}</button>
        : <code key={id}>{id}</code>)}
    </div> : <small>{reason} Điểm ban đầu không thay đổi.</small>}
  </div>
}

function Question({ session: s, busy, submit }: {
  session: Session; busy: boolean; submit: (body: Answer) => void
}) {
  const confirmButton = useRef<HTMLButtonElement>(null)
  const [editing, setEditing] = useState<Past>()
  const [choice, setChoice] = useState<Choice>()
  const [selected, select] = useState<Option>()
  const options = editing ? editing.options : s.options
  const [draft, setDraft] = useState('')
  const [skip, setSkip] = useState(false)
  const question = editing?.prompt ?? editing?.question_id ?? s.next_question
  const pending = editing?.question_id ?? s.pending_question_id!
  const last = !editing && s.remaining_turns === 0
  function reset(answer?: Past) {
    setDraft('')
    setChoice(undefined)
    select(undefined)
    setSkip(false)
    setEditing(answer)
  }
  function confirm() {
    if (busy || (!choice && !skip)) return
    const command = { session_id: s.session_id, question_id: pending, session_version: s.session_version,
      idempotency_key: crypto.randomUUID() }
    if (skip) submit({ ...command, skip: true })
    else if (choice) submit({ ...command, answer: choice, ...(selected ? { option_code: selected.code } : {}),
      ...(editing ? { replaces_turn_id: editing.turn_id } : {}) })
  }
  if (contextPlan(s) && !s.answers?.length) return null
  return <fieldset className="question" disabled={busy}>
    <legend className="sr-only">Xác minh theo ngữ cảnh</legend>
    {!!s.answers?.length && <div className="past">
      <strong>Thông tin bạn đã xác nhận</strong>
      {s.answers.map(answer => <div className="row between" key={answer.turn_id}>
        <span>{answer.prompt ?? answer.question_id} <b>{answerLabel(answer)}</b></span>
        <button className="quiet" onClick={() => reset(answer)} aria-label={'Sửa câu ' + answer.question_id}>
          <Pencil size={15}/>Sửa
        </button>
      </div>)}
    </div>}
    {(!contextPlan(s) || editing) && <>
    <div className="question-heading row between">
      <span className="row"><CircleHelp size={18}/>{editing ? 'Sửa câu trả lời' : 'Xác minh thêm'}</span>
      <small>{editing ? 'Không tốn lượt hỏi' : last ? 'Câu cuối' : 'Còn tối đa ' + (s.remaining_turns + 1) + ' câu'}</small>
    </div>
    <div className="mira-answer">
      <h2>{question}</h2>
      {!editing && s.why && <details><summary>Vì sao Mira hỏi?</summary><p>{s.why}</p></details>}
    </div>
    {options ? <div className="mira-options" role="radiogroup" aria-label="Chọn một câu trả lời">
      {options.map(option => <label key={option.code}>
        <input type="radio" name={'choice-' + s.session_id} checked={selected?.code === option.code}
          onChange={() => {
            setSkip(false)
            select(option)
            setChoice(option.answer)
            setDraft('')
          }}/>
        <span>{option.label}</span>
      </label>)}
    </div> : <div className="choices" role="group" aria-label="Chọn câu trả lời">
      {(Object.keys(labels) as Choice[]).map(value => <button className="secondary" key={value}
        aria-pressed={choice === value} onClick={() => { setSkip(false); setChoice(value); setDraft('') }}>
        {choice === value && <Check size={16}/>}{labels[value]}
      </button>)}
    </div>}
    <label className="mc-label" htmlFor="mira-answer">Nhập câu trả lời ngắn</label>
    <MiraComposer value={draft} update={text => {
      setDraft(text)
      select(undefined)
      setChoice(previewChoice(text)?.candidate)
      setSkip(false)
    }} preview={choice ? () => confirmButton.current?.focus() : undefined}/>
    <div aria-live="polite" className="preview">
      {skip ? 'Kết thúc ngay với thông tin đã xác nhận. Bạn sẽ không thể sửa thêm.'
        : choice ? <>{editing ? 'Thay “' + answerLabel(editing) + '” bằng ' : 'Bạn chọn '}<strong>{selected?.label ?? labels[choice]}</strong>.
          {last ? ' Đây là câu cuối. Hãy kiểm tra các câu trước khi kết thúc.'
            : !editing && ' Phiên có thể kết thúc khi đã đủ thông tin.'}</>
        : draft ? 'Gửi để hỏi thêm hoặc chọn một câu trả lời ở trên.' : 'Chỉ lưu lựa chọn sau khi bạn xác nhận.'}
    </div>
    <div className="actions">
      <button ref={confirmButton} className="primary" disabled={!choice && !skip} onClick={confirm}>
        {skip ? 'Xác nhận bỏ qua' : editing ? 'Xác nhận sửa' : last ? 'Xác nhận và kết thúc' : 'Xác nhận'}
      </button>
      {editing || skip ? <button className="quiet" onClick={() => reset()}>Hủy</button>
        : <button className="quiet" onClick={() => { reset(); setSkip(true) }}>Bỏ qua</button>}
    </div>
    </>}
  </fieldset>
}

export function VerificationPage({ account, item, reload, open, score, children }: Props) {
  const [session, setSession] = useState(item.session ?? undefined)
  const [closed, setClosed] = useState(!!item.verification_closed)
  const [dismissed, setDismissed] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [noticeText, setNotice] = useState(item.verification_closed ? 'Phiên xác minh đã đóng. Kết quả ban đầu vẫn còn.' : '')
  const { busy, notice, run, error } = useCommand(account)
  const active = session?.state === 'ACTIVE'
  const invite = item.invite_verify !== false && item.route === 'VERIFY' && !dismissed
  const contextInput = useRef<ContextInput>(null)
  const [contextBusy, pauseQuestion] = useState(false)
  const [generation, reset] = useState(0)

  useEffect(() => {
    if (!session?.expires_at || session.state === 'EXPIRED') return
    const timer = setTimeout(reload, Math.max(0, Date.parse(session.expires_at) - Date.now() + 1000))
    return () => clearTimeout(timer)
  }, [session, reload])

  function change(answer?: Answer) {
    const key = crypto.randomUUID()
    setNotice('')
    void run(async api => {
      try {
        const value = answer ? await api.answer(item, answer) : await api.start(item, key)
        return () => { setSession(value); reset(n => n + 1) }
      } catch (e) {
        if (!(e instanceof RequestError)) throw e
        if ([403, 404].includes(e.status)) return reload
        if (e.status !== 409 && e.status !== 410) throw e
        // A stale tab must not reapply its choice to a different turn.
        const latest = await requestAssessment(account.access, { kind: 'review', id: item.assessment_id },
          AbortSignal.timeout(35000))
        if (latest.kind !== 'result') return reload
        return () => {
          setSession(latest.data.session ?? undefined)
          setClosed(!latest.data.session)
          reset(n => n + 1)
          setNotice(latest.data.session ? 'Phiên đã thay đổi. Đã tải lại dữ liệu mới nhất, hãy kiểm tra trước khi trả lời.'
            : 'Phiên xác minh đã đóng hoặc không còn nguồn phù hợp.')
        }
      }
    })
  }
  function erase() {
    if (!session) return
    const key = crypto.randomUUID()
    setDeleting(false)
    void run(async api => {
      try { await api.eraseContext(item.assessment_id, session, key) }
      catch (e) {
        if (e instanceof RequestError && [403, 404, 410].includes(e.status)) return reload
        if (e instanceof RequestError && e.status === 409) {
          const latest = await requestAssessment(account.access, { kind: 'review', id: item.assessment_id },
            AbortSignal.timeout(35000))
          if (latest.kind !== 'result' || !latest.data.session) return reload
          return () => {
            setSession(latest.data.session ?? undefined)
            reset(n => n + 1)
            setNotice('Phiên đã thay đổi. Chưa xóa dữ kiện. Hãy kiểm tra phiên mới trước khi xác nhận lại.')
          }
        }
        throw e
      }
      return () => { setSession(undefined); setClosed(true); setNotice('Đã xóa phần xác minh. Kết quả ban đầu vẫn còn.') }
    })
  }
  function reviewStatement(text: string) {
    if (import.meta.env.VITE_LOCAL_AGENT !== '1' || !active || !contextInput.current) return false
    const topic = factTopic(text, contextPlan(session)?.topic)
    if (!topic) return false
    contextInput.current.review(topic, text)
    return true
  }
  const limited = !session && (closed || item.route === 'EXPLAIN_ONLY')
  const step = active ? 2 : session ? 3 : limited ? 2 : 1
  return <>
    <MiraSteps step={step} limited={limited}/>
    <div className="mira-case">
      {score}
      <section className="card verify mira-panel" aria-label="Cùng Mira kiểm chứng">
        <MiraChat review={reviewStatement} account={account} item={item} open={open} closed={closed}
          header={<MiraGuide item={item} session={session} open={open}/>}
          answering={active && !contextPlan(session)} locked={busy || !!error || contextBusy}>
          <div aria-live="polite">{busy ? 'Đang cập nhật phiên…' : noticeText}</div>
          {session ? <>
            {active ? <Question key={generation} session={session} busy={busy || !!error || contextBusy}
              submit={change}/> : <>
              <Advice session={session} open={open}/>
              {!!session.answers?.length && <details>
                <summary>Thông tin bạn đã xác nhận</summary>
                {session.answers.map(a => <p key={a.turn_id}>{a.prompt ?? a.question_id} <b>{answerLabel(a)}</b></p>)}
              </details>}
            </>}
            {active && <ContextPanel input={contextInput} key={session.session_id + '-' + session.session_version}
              account={account} assessment={item.assessment_id} session={session}
              locked={busy || !!error} pauseQuestion={pauseQuestion} refresh={reload} submit={change}/>}
          </> : !closed && item.route !== 'EXPLAIN_ONLY' && <div className="invite">
            {invite && <div><h2 className="row"><ListChecks size={21}/>Xác minh thêm</h2>
              <p>Trả lời tối đa {item.max_turns} câu để nhận hướng dẫn phù hợp. Bạn có thể bỏ qua mà vẫn giữ kết quả.</p>
              <small>Chỉ lưu lựa chọn đã xác nhận trong phiên tối đa 24 giờ.</small>
            </div>}
            <div className="actions">
              <button className={invite ? 'primary' : 'quiet'} onClick={() => change()} disabled={busy || !!error}>
                {invite ? 'Bắt đầu xác minh' : 'Tự kiểm tra thêm'}<ChevronRight size={17}/>
              </button>
              {invite && <button className="quiet" disabled={busy} onClick={() => setDismissed(true)}>Để sau</button>}
            </div>
          </div>}
          {notice}
          {error && <button className="quiet" onClick={reload}>Đọc lại phiên</button>}
        </MiraChat>
        <div className="mc-management">
          {session && <div className="actions footer-actions">
            <small>Thông tin tự khai được lưu tối đa 24 giờ từ khi mở phiên. Điểm ban đầu không thay đổi.</small>
            {session.state !== 'EXPIRED' && <button className="quiet red" disabled={busy} onClick={() => setDeleting(true)}>
              <Trash2 size={15}/>Xóa phần xác minh</button>}
          </div>}
          <Feedback account={account} item={item} session={session}/>
        </div>
      </section>
      <div className="mira-data">{children}</div>
    </div>
    {deleting && <ConfirmDelete scope="session" accept={erase} cancel={() => setDeleting(false)}/>}
  </>
}
