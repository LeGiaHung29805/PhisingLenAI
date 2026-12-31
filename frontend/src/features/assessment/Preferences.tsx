import { useState } from 'react'
import { ArrowLeft, Settings2 } from 'lucide-react'
import { RequestError, type Account, type Preferences as Settings } from '../../services/history'
import { usePreferences } from './useAccount'

const options = [
  ['invite_verify', 'Mời xác minh', 'Áp dụng cho lượt kiểm tra mới. Bạn vẫn có thể chủ động trả lời hoặc tiếp tục phiên cũ.'],
  ['allow_explain', 'Cho phép diễn giải bên ngoài', 'Mỗi lượt cần xác nhận riêng. Chỉ gửi mã bằng chứng và dữ kiện đã xác nhận khi đủ điều kiện. Tắt để chặn lần gửi tiếp theo. Dữ liệu đã gửi không thể thu hồi.'],
  ['concise', 'Hiển thị ngắn gọn', 'Thu gọn phần chi tiết khi xem kết quả. Bạn vẫn có thể mở từng căn cứ.'],
  ['remember_presentation', 'Ghi nhớ cách trình bày', 'Cho phép dùng góp ý để điều chỉnh cách hiển thị về sau. Bạn luôn có thể tự chọn chế độ ngắn gọn.'],
  ['contribute_context', 'Đóng góp dữ kiện', 'Tổng hợp mã đã xác nhận từ lần kiểm tra mới cùng ít nhất 4 người khác. Khi tắt, dữ kiện của bạn ngừng đóng góp cho mẫu chưa phát hành. Mẫu đã phát hành vẫn được sử dụng đến khi hết hạn hoặc thu hồi.'],
] as const

export function Preferences(account: Account) {
  const { value, setValue, run, busy, notice } = usePreferences(account)
  const [message, setMessage] = useState('')
  function toggle(key: Exclude<keyof Settings, 'revision'>) {
    if (!value || busy) return
    const patch = { expected_revision: value.revision, idempotency_key: crypto.randomUUID(), [key]: !value[key] }
    setMessage('')
    void run(async api => {
      try {
        const saved = await api.save(patch)
        return () => { setValue(saved); setMessage('Đã lưu tùy chọn.') }
      } catch (error) {
        if (!(error instanceof RequestError && error.status === 409)) throw error
        const current = await api.preferences()
        return () => {
          setValue(current)
          setMessage('Tùy chọn đã thay đổi ở nơi khác. Đã tải lại bản mới nhất. Hãy kiểm tra trước khi đổi.')
        }
      }
    })
  }
  return <section className="personal">
    <a href="#/" className="back"><ArrowLeft size={17}/>Kiểm tra liên kết</a>
    <h1>Tùy chọn</h1>
    <p>Mỗi thay đổi được lưu ngay cho tài khoản của bạn. Điểm rủi ro ban đầu luôn được giữ nguyên.</p>
    <div className="card options">
      <h2 className="row"><Settings2 size={20}/>Xác minh và dữ liệu</h2>
      {value && options.map(([key, title, detail]) => <div className="preference" key={key}>
        <div><strong id={key}>{title}</strong><p id={key + '-info'}>{detail}</p></div>
        <button className="toggle" role="switch" aria-labelledby={key} aria-describedby={key+'-info'}
          aria-checked={value[key]} disabled={busy} onClick={() => toggle(key)}><span/></button>
      </div>)}
      <div role="status">{busy ? 'Đang cập nhật…' : message}</div>
      {notice}
    </div>
  </section>
}
