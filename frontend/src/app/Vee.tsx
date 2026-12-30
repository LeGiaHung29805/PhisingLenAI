const states = {
  idle: 'Sẵn sàng',
  processing: 'Đang phân tích',
  clarifying: 'Cần làm rõ',
  explaining: 'Giải thích kết quả',
  warning: 'Cảnh báo rủi ro',
  insufficient: 'Chưa đủ dữ liệu',
  completed: 'Đã kết thúc xác minh',
}

export type VeePose = keyof typeof states

export function Vee({ pose }: { pose: VeePose | 'portrait' }) {
  return <span className="vee" data-pose={pose} aria-hidden="true"/>
}

export function VeeWelcome() {
  return <div className="vee-stage">
    <Vee pose="portrait"/>
    <div className="vee-signature"><b>Vee</b>Trợ lý AI kiểm chứng</div>
  </div>
}

export function VeeIdentity({ pose }: { pose: VeePose }) {
  return <div className="vee-identity">
    <Vee pose={pose}/>
    <div><strong>Vee · Trợ lý AI</strong><small>{states[pose]}</small></div>
  </div>
}
