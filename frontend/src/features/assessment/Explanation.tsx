import { ChartNoAxesColumn } from 'lucide-react'
import type { Assessment } from '../../services/assessment'
import { signals } from '../../services/xai'

const missing = {
  HASHED_GROUP: 'Mô hình gộp các cụm ký tự bằng phép băm nên không thể chỉ ra một từ cụ thể.',
  NO_DENOMINATOR: 'Thiếu mẫu số nên không đo được tỷ lệ. Mô hình dùng giá trị mặc định 0.',
  LOCATOR_UNAVAILABLE: 'Chưa xác định được vị trí để đối chiếu.',
}
const unavailable = {
  ADDITIVITY_FAILED: 'Tổng các phần đóng góp không khớp với đầu ra của mô hình.',
  XAI_TIMEOUT: 'Quá thời gian tính phần đóng góp.',
  XAI_UNAVAILABLE: 'Chưa thể tính phần đóng góp của từng dấu hiệu.',
}

const compact = new Intl.NumberFormat('vi-VN', { maximumSignificantDigits: 3, signDisplay: 'exceptZero' })
const precise = (value: number) => String(value).replace('.', ',')

export function Explanation({ a, open }: { a: Assessment; open: (id: string) => void }) {
  const { xai: x, attribution: top, xai_unavailable: reason } = a
  if (reason) return <section className="card block xai">
    <h3>Chưa có biểu đồ giải thích</h3>
    <p>{unavailable[reason]} Điểm P1 vẫn được giữ nguyên.</p>
  </section>
  if (!x || !top) return null
  const peak = Math.abs(top[0]?.contribution ?? 0)
  return <section className="card block xai">
    <h3 className="row"><ChartNoAxesColumn size={20} aria-hidden="true"/>Điều gì ảnh hưởng đến điểm?</h3>
    {top.length ? <>
      <p>Thanh hướng sang phải cho biết dấu hiệu làm tăng điểm so với mốc tham chiếu. Thanh hướng sang trái cho biết dấu hiệu làm giảm điểm.
        Thanh càng dài, ảnh hưởng càng lớn. {a.evidence.length > 0 && 'Chọn mã bằng chứng để đối chiếu với bản chụp.'}</p>
      <ol className="signals">
        {top.map(t => {
          const up = t.contribution > 0
          const id = t.evidence_id
          const name = signals[t.feature]
          return <li key={t.feature} className={up ? 'increase' : 'decrease'}>
            <span className="signal-name">{name}</span>
            <span className="track" aria-hidden="true">
              <span style={{ width: Math.abs(t.contribution) / peak * 50 + '%' }}/>
            </span>
            <strong>{up ? 'Tăng' : 'Giảm'} {compact.format(t.contribution)}</strong>
            {id && <button className="tag" aria-label={'Xem bằng chứng ' + id + ' cho ' + name}
              onClick={() => open(id)}>{id}</button>}
            {t.reason && <small>{missing[t.reason]}</small>}
          </li>
        })}
      </ol>
      <small>Các số trên dùng thang điểm nội bộ của mô hình trước khi quy đổi sang P1.
        Chúng không phải tỷ lệ phần trăm hay bằng chứng kết luận lừa đảo.</small>
    </> : <p>Không có đóng góp khác 0 so với mốc tham chiếu.</p>}
    <details>
      <summary>Cách tính và mốc tham chiếu</summary>
      <p>{a.mode === 'B1'
        ? 'B1 so sánh với địa chỉ mẫu https://example.org/ và kết hợp hai thành phần trước khi quy đổi sang P1.'
        : 'B3 dùng TreeSHAP với mốc trung bình của mô hình CatBoost. Hệ thống hiệu chuẩn đầu ra để tính P1.'}
        {' '}Cộng giá trị mốc, các đóng góp bên trên và phần còn lại để đối chiếu với điểm nội bộ.</p>
      <dl>
        <div><dt>Giá trị mốc</dt><dd>{precise(x.base_value)}</dd></div>
        <div><dt>Tổng các dấu hiệu trên</dt><dd>{precise(top.reduce((sum, t) => sum + t.contribution, 0))}</dd></div>
        <div><dt>Phần còn lại</dt><dd>{precise(x.remainder)}</dd></div>
        <div><dt>Điểm nội bộ</dt><dd>{precise(x.raw_output)}</dd></div>
        {top.map(t => <div key={t.feature}><dt>{t.feature}</dt><dd>{precise(t.contribution)}</dd></div>)}
        <div><dt>Thang điểm</dt><dd>{x.output_space} · Lớp {x.class_index}</dd></div>
        <div><dt>Phương pháp</dt><dd>{x.method} · {x.version}</dd></div>
      </dl>
    </details>
  </section>
}
