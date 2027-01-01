import { ShieldAlert, ChevronRight } from 'lucide-react'
import { riskText } from '../../services/safety'
import { MiraIdentity, type MiraPose } from '../../app/Mira'
import type { Assessment } from '../../services/assessment'
import type { Session } from '../../services/history'

type Props = {
  item: Assessment
  session?: Session
  open: () => void
}

function poseFor(item: Assessment, session?: Session): MiraPose {
  const level = session?.guidance?.level ?? item.p1.level
  if (level === 'CRITICAL' || level === 'HIGH') return 'warning'
  if (session?.state === 'ACTIVE') return 'clarifying'
  if (session && session.state !== 'EXPIRED') return 'completed'
  if (item.status === 'DEGRADED' || !item.evidence.length) return 'insufficient'
  return 'explaining'
}

export function MiraGuide({ item, session, open }: Props) {
  const pose = poseFor(item, session)
  const level = session?.guidance?.level ?? item.p1.level
  const plan = session?.safety ?? item.safety
  return <aside className="mira-guide" aria-label="Mira và mức rủi ro hiện tại">
    <div aria-hidden="true" className={'rail-risk score ' + level}>
      <ShieldAlert size={24} aria-hidden="true"/>
      <div><strong>Rủi ro {riskText[level]}</strong>
        {session?.guidance?.raised && <small>Tăng từ mức {riskText[item.p1.level]}</small>}
      </div>
    </div>
    <div className="card rail-profile"><MiraIdentity pose={pose}/></div>
    <div className="card rail-check">
      <strong>{session && plan ? plan.title : 'Phạm vi kiểm tra'}</strong>
      <p>{item.mode === 'B1' ? 'Mình mới kiểm tra được địa chỉ liên kết.' : 'Mình đã kiểm tra liên kết và nội dung trang bạn gửi.'}</p>
      <button className="secondary" onClick={open}>Xem lý do<ChevronRight size={17} aria-hidden="true"/></button>
    </div>
  </aside>
}
