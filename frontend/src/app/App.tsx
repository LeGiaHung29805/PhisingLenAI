import { useEffect, useState } from 'react'
import { checkHealth } from '../services/health'

const resources = [
  ['Kiến trúc hệ thống', 'ENG02_04_Architecture_Explorer_v4.1.html'],
  ['Luồng giao diện', 'ENG02_05_UI_Workflow_v4.1.html'],
  ['Hợp đồng OpenAPI', 'ENG02_OpenAPI_v4.1.json'],
]

export function App() {
  const [status, setStatus] = useState('Đang kiểm tra API')
  useEffect(() => {
    const controller = new AbortController()
    checkHealth(controller.signal)
      .then(ok => setStatus(ok ? 'API đã kết nối' : 'API chưa kết nối'))
      .catch(() => { if (!controller.signal.aborted) setStatus('API chưa kết nối') })
    return () => controller.abort()
  }, [])

  return (
    <main>
      <header><strong>PhisingLenAI</strong><span role="status">{status}</span></header>
      <section className="intro">
        <p className="version">Đặc tả / v4.1</p>
        <h1>Phát hiện website phishing</h1>
        <p>Khám phá cách hệ thống đánh giá URL, đối chiếu nội dung trang và giải thích bằng chứng trong bản mô phỏng.</p>
        <a className="primary" href="./ENG02_Workbench_Demo_2026-12-17.html">Mở bản thử mới <span aria-hidden="true">↗</span></a>
      </section>
      <nav aria-label="Tài liệu thiết kế">
        <h2>Tài liệu thiết kế</h2>
        {resources.map(([label, href]) => <a key={href} href={'./' + href}>{label}<span aria-hidden="true">↗</span></a>)}
      </nav>
    </main>
  )
}
