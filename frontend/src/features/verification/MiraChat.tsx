import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { ArrowUp, BookOpen, Check, ChevronRight, LockKeyhole, Trash2 } from 'lucide-react'
import { Mira, MiraWelcome, type MiraPose } from '../../app/Mira'
import { createApiClient } from '../../services/api'
import type { Assessment } from '../../services/assessment'
import type { Account } from '../../services/history'
import { classify, type Query, type Reply } from '../../services/mira'
import { signals } from '../../services/xai'
import '../../styles/mira-chat.css'

type Turn = { text: string; query: Query; reply?: Reply; error?: string }
type Props = {
  account: Account; item?: Assessment; locked?: boolean; pose?: MiraPose
  open?: (id: string) => void; header?: ReactNode; children?: ReactNode
  review?: (text: string) => boolean; answering?: boolean; greeting?: string; closed?: boolean
}
const Store = createContext<Map<string, Turn[]> | null>(null)
const Conversation = createContext<{ busy: boolean; send: (text: string) => void } | null>(null)

export function useMiraHistory() { return useContext(Store)! }

// This map only lives for the signed-in tab. Confirmed facts belong to the server session.
export function MiraMemory({ children }: { children: ReactNode }) {
  const [store] = useState(() => new Map<string, Turn[]>())
  return <Store.Provider value={store}>{children}</Store.Provider>
}

export function MiraSteps({ step, limited }: { step: number; limited?: boolean }) {
  const stages = ['Kiểm tra', 'Đối chiếu', ...(!limited ? ['Xác minh'] : []), 'Hướng dẫn']
  return <ol className="mira-steps" aria-label="Tiến trình kiểm tra">
    {stages.map((title, i) => <li key={title} className={i < step ? 'done' : ''}
      aria-current={i === step ? 'step' : undefined}>
      <span>{i < step ? <Check size={16}/> : i+1}</span>{title}
    </li>)}
  </ol>
}

export function MiraComposer({ preview, value, update }: {
  preview?: () => void; value?: string; update?: (s: string) => void
}) {
  const { send, busy } = useContext(Conversation)!
  const [draft, set] = useState('')
  const text = value ?? draft
  const edit = update ?? set
  function submit() {
    if (busy || !text.trim()) return
    if (preview) { preview(); return }
    edit('')
    send(text)
  }
  return <form className="mc-form" onSubmit={e => {e.preventDefault(); submit()}}>
    <textarea id={update ? 'mira-answer' : undefined} aria-label={update ? 'Trả lời Mira' : 'Nhắn Mira'}
      placeholder={update ? 'Ví dụ, tôi không biết' : 'Hỏi Mira về bước này…'} value={text} rows={2}
      maxLength={500} autoComplete="off" spellCheck={false} onChange={e => edit(e.target.value)}
      onKeyDown={e => {if(e.key==='Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
        e.preventDefault(); submit()
      }}}/>
    <button type="submit" aria-label={preview ? 'Xem lại lựa chọn' : 'Gửi tin nhắn'} disabled={busy || !text.trim()}>
      <ArrowUp size={21}/>
    </button>
  </form>
}

const modes = { LOCAL: 'Mira', RAG: 'Kho tri thức', ASSESSMENT: 'Kết quả đã lưu', GEMINI: 'Diễn giải qua Gemini' }
const starters = ['Nhận biết phishing', 'Tuyển dụng đòi tiền cọc', 'Bị lộ OTP']
const scoped = ['Vì sao có điểm này?', 'Xem căn cứ', 'Bước tiếp theo?']

export function MiraChat({ review, account, item, closed, open, locked, header, greeting, pose, children, answering }: Props) {
  const store = useMiraHistory()
  const scope = item?.assessment_id ?? 'home'
  const scroll = useRef<HTMLDivElement>(null)
  const active = useRef<AbortController | null>(null)
  const [log, setLog] = useState(() => store.get(scope) ?? [])
  const [waiting, wait] = useState(false)
  const [provider, gemini] = useState<boolean>()
  const busy = waiting || !!locked

  useEffect(() => () => active.current?.abort(), [])
  useEffect(() => {
    if (closed) { active.current?.abort(); store.delete(scope); setLog([]) }
  }, [closed, scope, store])
  useEffect(() => {
    if (scroll.current) scroll.current.scrollTop = scroll.current.scrollHeight
  }, [log, waiting])
  function save(next: Turn[]) {
    setLog(next)
    // Never redisplay a withdrawn source or an old explanation after reopening a case.
    store.delete(scope)
    store.set(scope, next.map(t => t.reply && ['GEMINI','RAG'].includes(t.reply.source)
      ? {text:t.text, query:t.query, error:'Hãy hỏi lại để đối chiếu với nguồn còn hiệu lực.'} : t))
    if (store.size > 20) store.delete(store.keys().next().value!)
  }
  async function send(raw: string, retry?: Turn) {
    const text = raw.trim()
    if (!text || active.current || locked || text.length > 500) return
    if (!retry && review?.(text)) return
    const turns = retry ? log.slice(0, -1) : log
    const query: Query = retry?.query ?? {
      ...classify(text, turns.at(-1)?.query.intent, !!item),
      ...(item && { assessment_id: item.assessment_id }),
    }
    const controller = new AbortController()
    active.current = controller
    const timeout = window.setTimeout(() => controller.abort('timeout'), 15000)
    const turn: Turn = { text, query }
    const append = (value: Turn) => [...turns.slice(-29), value]
    setLog(append(turn)); wait(true)
    try {
      const { data, response } = await createApiClient(() => account.access).GET('/api/v1/phishing/mira/chat', {
        params: { query }, signal: controller.signal,
      })
      if (controller.signal.aborted) return
      if (response.status === 401) return account.logout('Phiên đã hết hạn. Hãy đăng nhập lại.')
      if ([403, 404, 410].includes(response.status)) {
        store.delete(scope)
        setLog([{ ...turn, error: 'Không còn quyền xem lượt này. Hãy mở lại Lịch sử.' }])
        return
      }
      if (!data || typeof data.message !== 'string' || !Object.hasOwn(modes, data.source)
          || !Array.isArray(data.references) || !data.references.every(v => typeof v === 'string')
          || !Array.isArray(data.evidence) || !data.evidence.every(id => item?.evidence.some(e => e.id === id)))
        throw Error('No verified response')
      gemini(data.gemini_available)
      save(append({ ...turn, reply: data }))
    } catch {
      if (!controller.signal.aborted || controller.signal.reason === 'timeout')
        save(append({ ...turn, error: 'Mình chưa nhận được phản hồi. Hãy kiểm tra kết nối và thử lại.' }))
    } finally {
      clearTimeout(timeout)
      active.current = null
      wait(false)
    }
  }
  return <Conversation.Provider value={{ busy, send }}>
    {header ?? <div className="mira-hero"><MiraWelcome pose={waiting ? 'processing' : pose}/></div>}
    <div className="mc-body">
      {greeting && <div className="mira-answer">{greeting}</div>}
      {children}
      {!!log.length && <div className="mc">
        <div ref={scroll} className="mc-log" tabIndex={0} role="log" aria-label="Trao đổi ở lượt này" aria-live="polite">
          {log.map(({text, reply, error}, i) => <div key={i}>
            <div className="mc-mine">{text}</div>
            {reply ? <div className="mc-line"><Mira pose={reply.source === 'RAG' ? 'completed' : 'explaining'}/>
              <div className="mc-bubble"><small className="mc-attribution">{modes[reply.source]}</small>
                {reply.message}
                {reply.evidence.map(id => {
                  const a = item?.attribution?.find(t => t.evidence_id === id)
                  return <button key={id} onClick={() => open?.(id)} className="mc-proof">
                    <span>{id} · {a && Object.hasOwn(signals, a.feature) ? signals[a.feature] +
                      (a.contribution > 0 ? ' ↑' : a.contribution < 0 ? ' ↓' : '') : 'Xem căn cứ'}</span><ChevronRight size={15}/>
                  </button>
                })}
                {!!reply.references.length && <details><summary><BookOpen size={14}/> Nguồn đối chiếu</summary>
                  {reply.references.map(v => <code key={v}>{v}</code>)}</details>}
              </div></div> : error && <div className="mc-error" role="alert">{error}
                {i === log.length - 1 && <button onClick={() => void send(text,log[i])}>Thử lại</button>}
              </div>}
          </div>)}
          {waiting && <div className="mc-line"><Mira pose="processing"/><span className="mc-bubble">Mira đang đối chiếu…</span></div>}
        </div>
        <button type="button" className="mc-reset" disabled={busy} onClick={() => {
          store.delete(scope); setLog([])
        }}><Trash2 size={14}/>Xóa trao đổi trong thẻ</button>
      </div>}
      {!answering && <div className="mc">
        <div className="mc-chips">
          {(item ? scoped : starters).map(t => <button key={t} disabled={busy} onClick={() => void send(t)}>{t}</button>)}
        </div>
        <MiraComposer/>
      </div>}
      <div className="mc-note"><LockKeyhole size={13}/>Không nhập OTP, mật khẩu hay thông tin riêng.</div>
      {provider !== undefined && <div className="mc-note">{provider ? 'Gemini chỉ diễn giải sau khi bạn đồng ý.' : 'Trợ lý cục bộ · Gemini chưa bật'}</div>}
    </div>
  </Conversation.Provider>
}
