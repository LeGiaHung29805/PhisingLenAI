const states = {
  idle: 'Sẵn sàng',
  processing: 'Đang phân tích',
  clarifying: 'Cần làm rõ',
  explaining: 'Giải thích kết quả',
  warning: 'Cảnh báo rủi ro',
  insufficient: 'Chưa đủ dữ liệu',
  completed: 'Đã kết thúc xác minh',
}

export type MiraPose = keyof typeof states

export function Mira({ pose }: { pose: MiraPose | 'portrait' }) {
  return <span className="mira" data-pose={pose} aria-hidden="true"/>
}

export function MiraWelcome({ pose = 'portrait' }: { pose?: MiraPose | 'portrait' }) {
  return <div className="mira-stage">
    <Mira pose={pose}/>
    <div className="mira-signature"><b>Mira</b>Trợ lý AI kiểm chứng</div>
  </div>
}

export function MiraIdentity({ pose }: { pose: MiraPose }) {
  return <div className="mira-identity">
    <Mira pose={pose}/>
    <div><strong>Mira · Trợ lý AI</strong><small>{states[pose]}</small></div>
  </div>
}
