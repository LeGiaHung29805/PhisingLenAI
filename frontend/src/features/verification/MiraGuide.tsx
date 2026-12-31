import { MiraIdentity, type MiraPose } from '../../app/Mira'
import type { Assessment } from '../../services/assessment'
import type { Session } from '../../services/history'
import { signals } from '../../services/xai'

type Props = {
  item: Assessment
  session?: Session
  open: (id: string) => void
}

function poseFor(item: Assessment, session?: Session): MiraPose {
  if (session?.state === 'ACTIVE') return 'clarifying'
  if (session && session.state !== 'EXPIRED') return 'completed'
  if (item.p1.level === 'CRITICAL' || item.p1.level === 'HIGH') return 'warning'
  if (item.status === 'DEGRADED' || !item.evidence.length) return 'insufficient'
  return 'explaining'
}

export function MiraGuide({ item, session, open }: Props) {
  const pose = poseFor(item, session)
  const signal = item.attribution?.find(t => t.evidence_id && t.contribution !== 0
    && item.evidence.some(e => e.id === t.evidence_id))
  const evidence = signal?.evidence_id ?? item.evidence[0]?.id
  return <div className="mira-guide">
    <div className="row between">
      <MiraIdentity pose={pose}/>
      {evidence && <button className="secondary" onClick={() => open(evidence)}>Xem căn cứ {evidence}</button>}
    </div>
    {!session && <div className="mira-lead">
      {pose === 'warning' ? 'Hãy dừng thao tác và giữ kín mã xác thực.' :
        pose === 'insufficient' ? 'Dữ liệu còn hạn chế. Mình chỉ giải thích phần đã kiểm tra.' :
        'Mình đã xem các dấu hiệu. Cùng đối chiếu trước khi quyết định nhé.'}
    </div>}
    {!session && <details>
      <summary>Tôi nên kiểm tra thêm gì?</summary>
      <div className="mira-answer">
        {signal && <>Dấu hiệu “{signals[signal.feature]}” làm {signal.contribution > 0 ? 'tăng' : 'giảm'} điểm so với mốc tham chiếu.
          Bạn có thể đối chiếu ở mục {evidence}. </>}
        {item.mode === 'B1' ? 'Điểm chỉ dựa trên địa chỉ, chưa xét nội dung trang. '
          : pose === 'insufficient' && 'Mình chưa có đủ căn cứ để giải thích đầy đủ đánh giá này. '}
        So sánh tên miền với địa chỉ chính thức bạn đã biết. Hãy tự mở ứng dụng của tổ chức để xác minh yêu cầu.
      </div>
    </details>}
  </div>
}
