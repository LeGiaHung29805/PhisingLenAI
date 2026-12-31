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
  return <div className="mira-guide">
    <div className="row between">
      <MiraIdentity pose={pose}/>
      <button className="secondary" onClick={open}>Xem lý do</button>
    </div>
  </div>
}
