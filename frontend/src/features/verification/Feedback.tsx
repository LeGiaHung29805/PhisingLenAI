import { useState } from 'react'
import { CheckCircle2, MessageSquareText } from 'lucide-react'
import type { Assessment } from '../../services/assessment'
import type { Account, Feedback as Input, Session } from '../../services/history'
import { useCommand } from '../assessment/useAccount'

const reasons = {
  FALSE_POSITIVE: 'Có thể cảnh báo nhầm', MISSED_SIGN: 'Bỏ sót dấu hiệu', UNCLEAR: 'Khó hiểu',
  IRRELEVANT_QUESTION: 'Câu hỏi chưa liên quan', UNHELPFUL: 'Hướng dẫn chưa hữu ích',
}

type Kind = Input['kind']

export function Feedback({ account, item, session }: { account: Account; item: Assessment; session?: Session }) {
  const { run, busy, notice, clear } = useCommand(account)
  const [target, setTarget] = useState('ASSESSMENT')
  const [kind, setKind] = useState<Kind>('UNCLEAR')
  const [sent, setSent] = useState<string[]>([])
  const choices = new Map([['ASSESSMENT', 'Kết quả kiểm tra']])
  item.evidence.forEach((e, i) => choices.set(e.id, (e.source === 'URL' ? 'Địa chỉ' : 'Nội dung trang') + ' · Mục ' + (i + 1)))
  for (const q of session?.answers ?? []) choices.set('QUESTION:' + q.question_id, 'Câu hỏi · ' + (q.prompt || q.question_id))
  if (session?.pending_question_id) choices.set('QUESTION:' + session.pending_question_id, 'Câu hỏi · ' + session.next_question)
  if (session?.advice && session.state !== 'EXPIRED') choices.set('ADVICE', 'Hướng dẫn sau xác minh')
  const active = choices.has(target) ? target : 'ASSESSMENT'
  const kinds: Kind[] = active === 'ADVICE' ? ['UNCLEAR', 'UNHELPFUL']
    : active.startsWith('QUESTION:') ? ['UNCLEAR', 'IRRELEVANT_QUESTION'] : ['UNCLEAR', 'FALSE_POSITIVE', 'MISSED_SIGN']
  const current = kinds.includes(kind) ? kind : 'UNCLEAR'
  const code = active + '/' + current
  function send() {
    if (busy || sent.includes(code)) return
    const request = { assessment_id: item.assessment_id, target: active, kind: current, idempotency_key: crypto.randomUUID() }
    void run(async api => {
      await api.feedback(request)
      return () => setSent(prev => [...prev, code])
    })
  }
  return <details className="feedback">
    <summary><MessageSquareText size={16}/>Góp ý về lượt này</summary>
    {current === 'UNCLEAR' && <p>Nếu bạn đã bật “Ghi nhớ cách trình bày”, góp ý “Khó hiểu” sẽ bật chế độ ngắn gọn cho các lượt sau. Bạn có thể đổi lại trong Tùy chọn.</p>}
    <p>Chỉ gửi loại góp ý và mục bạn chọn để chờ thẩm định. Góp ý không thay đổi kết quả hiện tại.</p>
    <div className="feedback-fields">
      <label>Mục cần góp ý<select value={active} disabled={busy} onChange={e => {
        clear(); setTarget(e.target.value); setKind('UNCLEAR')
      }}>
        {[...choices].map(([id, label]) => <option value={id} key={id}>{label}</option>)}
      </select></label>
      <label>Loại góp ý<select value={current} disabled={busy} onChange={e => { clear(); setKind(e.target.value as Kind) }}>
        {kinds.map(k => <option key={k} value={k}>{reasons[k]}</option>)}
      </select></label>
      <button className="secondary" disabled={busy || sent.includes(code)} onClick={send}>Gửi góp ý</button>
    </div>
    {notice}
    <div role="status">{sent.includes(code) && <span className="row"><CheckCircle2 size={16}/>Đã nhận góp ý, đang chờ thẩm định.</span>}</div>
  </details>
}
