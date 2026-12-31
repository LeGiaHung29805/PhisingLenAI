import { useRef, useState, type FormEvent } from 'react'
import { CodeXml, FileText, Fingerprint, History, Link2, List, LockKeyhole, ScanLine, Search, X } from 'lucide-react'
import { validId, type Operation } from '../../services/assessment'
import { byteSize, emptyDraft, masked, prepare, type Draft, type FormMode } from './input'

interface Props {
  mode: FormMode
  allowExplain?: boolean
  change: (mode: FormMode) => void
  disabled: boolean
  wait: number
  previous?: Operation
  submit: (op: Operation) => void
  dismiss: () => void
}

const modes = [
  ['single', 'Một URL', Link2],
  ['batch', 'Danh sách', List],
  ['review', 'Xem lại', History],
] as const
const sources = [
  ['url', 'Chỉ URL', Link2],
  ['html', 'HTML', CodeXml],
  ['snapshot', 'Mã bản chụp', FileText],
] as const

export function AssessmentForm({ mode, change, disabled, wait, previous, submit, dismiss, allowExplain }: Props) {
  const [draft, setDraft] = useState<Draft>(() => previous?.kind === 'review' ? { ...emptyDraft, address: previous.id } : emptyDraft)
  const [ticket, setTicket] = useState('')
  const [purpose, setPurpose] = useState<'INCIDENT' | 'SUPPORT_CASE' | 'AUDIT' | 'QUALITY_REVIEW'>('INCIDENT')
  const [explain, setExplain] = useState(false)
  const [editing, setEditing] = useState(false)
  const [error, setError] = useState<{ field: string; message: string }>()
  const form = useRef<HTMLFormElement>(null)
  const support = mode === 'support'
  const review = mode === 'review'
  const batch = mode === 'batch'
  const read = support || review
  const Icon = read ? Fingerprint : Link2

  function update(patch: Partial<Draft>) {
    setDraft({ ...draft, ...patch })
    setError(undefined)
    dismiss()
  }
  function onSubmit(event: FormEvent) {
    event.preventDefault()
    if (disabled || wait) return
    const entry = prepare(mode, draft, previous, !!allowExplain && explain)
    if (support && !validId(ticket.trim())) {
      setError({ field: 'ticket', message: 'Nhập mã phiếu đã cấp cho tài khoản này.' })
      form.current?.querySelector<HTMLInputElement>('#ticket')?.focus()
      return
    }
    if ('message' in entry) {
      setError(entry)
      form.current?.querySelector<HTMLElement>('#' + entry.field)?.focus()
    } else {
      setError(undefined)
      setEditing(false)
      submit(entry.operation.kind === 'support' ? { ...entry.operation, ticket: ticket.trim(), purpose } : entry.operation)
    }
  }

  const common = {
    id: 'address', autoComplete: 'off', autoCapitalize: 'none', autoCorrect: 'off', spellCheck: false,
    'aria-invalid': error?.field === 'address',
    'aria-describedby': error?.field === 'address' ? 'field-error' : 'address-help',
    value: read || editing ? draft.address : masked(draft.address),
    onFocus: () => setEditing(true),
    onBlur: () => setEditing(false),
    onChange: (e: FormEvent<HTMLInputElement | HTMLTextAreaElement>) => update({ address: e.currentTarget.value }),
  }
  const idHint = 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx'
  const label = support ? 'Mã truy vết' : review ? 'Mã lượt kiểm tra' : batch ? 'Danh sách liên kết' : 'Liên kết cần kiểm tra'
  return <form ref={form} autoComplete="off" noValidate onSubmit={onSubmit}>
    <fieldset disabled={disabled} className="fields">
      <legend className="sr-only">{support ? 'Tra cứu' : 'Dữ liệu kiểm tra'}</legend>
      {!support && <div role="group" aria-label="Cách kiểm tra" className="modes">
        {modes.map(([key, title, Glyph]) =>
          <button key={key} type="button" aria-pressed={mode === key} onClick={() => { if (key !== mode) change(key) }}>
            <Glyph size={18} aria-hidden="true"/>{title}
          </button>)}
      </div>}
      {support && <>
        <label className="field">Mục đích truy cập
          <select value={purpose} onChange={e => { setPurpose(e.target.value as typeof purpose); dismiss() }}>
            <option value="INCIDENT">Điều tra sự cố</option><option value="SUPPORT_CASE">Hỗ trợ theo phiếu</option>
            <option value="AUDIT">Kiểm toán</option><option value="QUALITY_REVIEW">Rà soát chất lượng</option>
          </select>
        </label>
        <div className="field">
          <label htmlFor="ticket">Mã phiếu truy cập</label>
          <div className="input-shell">
            <LockKeyhole size={20} aria-hidden="true"/>
            <input id="ticket" value={ticket} type="password" maxLength={36} autoComplete="off"
              aria-invalid={error?.field === 'ticket'} placeholder="Mã do quản trị viên cấp"
              onChange={e => { setTicket(e.target.value); setError(undefined); dismiss() }}/>
          </div>
        </div>
      </>}
      <div className="field">
        <label htmlFor="address">{label}</label>
        {batch
          ? <textarea {...common} rows={5} placeholder="Mỗi dòng một URL, tối đa 100 dòng"/>
          : <div className="input-shell">
              <Icon size={20} aria-hidden="true"/>
              <input {...common} inputMode={read ? 'text' : 'url'} placeholder={read ? idHint : 'https://…'}/>
              {draft.address && <button className="icon" type="button" aria-label="Xóa nội dung"
                onClick={() => { update({ address: '' }); form.current?.querySelector<HTMLInputElement>('#address')?.focus() }}>
                <X size={17} aria-hidden="true"/>
              </button>}
            </div>}
        <small id="address-help">{support ? 'Dùng mã truy vết của lần gọi API gặp lỗi.'
          : review ? 'Dùng mã đã lưu khi xem kết quả. Mỗi tài khoản chỉ xem được lượt của mình.'
          : batch ? 'Giữ đúng thứ tự. Mỗi liên kết dùng một lượt trong hạn mức.'
          : 'Dán địa chỉ đầy đủ bắt đầu bằng http:// hoặc https://.'}</small>
        {error?.field === 'address' && <p className="alert" id="field-error" role="alert">{error.message}</p>}
      </div>
      {mode === 'single' && <fieldset className="sources">
        <legend>Phạm vi kiểm tra</legend>
        <div className="row">
          {sources.map(([value, title, Glyph]) => <label key={value}>
            <input className="sr-only" type="radio" checked={draft.source === value} name="source"
              onChange={() => update({ source: value, extra: '' })}/>
            <Glyph size={17} aria-hidden="true"/>{title}
          </label>)}
        </div>
        {draft.source === 'url' ? <small>Chỉ phân tích địa chỉ, chưa đọc nội dung trang.</small> :
          <div className="field">
            <label htmlFor="extra">{draft.source === 'html' ? 'Mã HTML' : 'Mã bản chụp của bạn'}</label>
            {draft.source === 'html'
              ? <textarea rows={4} id="extra" autoComplete="off" spellCheck={false} autoCorrect="off" autoCapitalize="none"
                  aria-invalid={error?.field === 'extra'} aria-describedby={error?.field === 'extra' ? 'field-error' : 'extra-help'}
                  placeholder="Dán mã nguồn đã bỏ thông tin riêng tư" value={draft.extra}
                  onChange={e => update({ extra: e.target.value })}/>
              : <input id="extra" spellCheck={false} placeholder={idHint} value={draft.extra}
                  aria-invalid={error?.field === 'extra'} aria-describedby={error?.field === 'extra' ? 'field-error' : 'extra-help'}
                  onChange={e => update({ extra: e.target.value })}/>}
            <small id="extra-help">{draft.source === 'snapshot' ? 'Bản chụp phải còn hạn và khớp địa chỉ bên trên.'
              : byteSize(draft.extra) > 2 * 1024 * 1024 ? 'Vượt 2 MiB. Máy chủ sẽ chỉ phân tích URL.'
              : 'HTML được xử lý ngoại tuyến và có thể được lưu tối đa 7 ngày.'}</small>
            {error?.field === 'extra' && <p className="alert" id="field-error" role="alert">{error.message}</p>}
          </div>}
      </fieldset>}
      {allowExplain && mode === 'single' && <label className="allow-explain">
        <input type="checkbox" checked={explain} onChange={e => setExplain(e.target.checked)}/>
        <span>Yêu cầu diễn giải ngoài cho lượt này
          <small>Nếu đủ điều kiện, gửi mã bằng chứng và dữ kiện bạn xác nhận tối đa một lần. Không gửi URL hay HTML.</small>
        </span>
      </label>}
      <div className="form-end">
        <button className="primary" type="submit" disabled={disabled || !!wait || !draft.address.trim()}>
          {read ? <Search size={20} aria-hidden="true"/> : <ScanLine size={21} aria-hidden="true"/>}
          {disabled ? 'Đang xử lý…' : wait ? `Chờ ${wait} giây` : support ? 'Tra cứu' : review ? 'Xem kết quả'
            : batch ? 'Kiểm tra danh sách' : 'Kiểm tra'}
        </button>
        {!read && <small className="row privacy"><LockKeyhole size={15} aria-hidden="true"/>
          Loại bỏ mật khẩu và mã xác thực trước khi gửi.
        </small>}
      </div>
    </fieldset>
  </form>
}
