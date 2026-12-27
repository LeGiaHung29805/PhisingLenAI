import { useEffect, useState } from 'react'
import { checkHealth } from '../services/health'

const WORKBENCH = './ENG02_Workbench_Demo_2026-12-17.html'

const resources = [
  { label: 'Kiến trúc hệ thống', detail: 'Thành phần, dữ liệu và luồng xử lý', href: './ENG02_04_Architecture_Explorer_v4.1.html' },
  { label: 'Luồng giao diện', detail: 'Các trạng thái người dùng và quản trị', href: './ENG02_05_UI_Workflow_v4.1.html' },
  { label: 'Hợp đồng OpenAPI', detail: 'Endpoint và schema tích hợp backend', href: './ENG02_OpenAPI_v4.1.json' },
]

function ArrowIcon() {
  return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h14m-5-5 5 5-5 5" /></svg>
}

function ShieldIcon() {
  return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 3 4.5 6.2v5.4c0 4.4 3.1 7.8 7.5 9.4 4.4-1.6 7.5-5 7.5-9.4V6.2L12 3Z" /><path d="m8.7 12 2.1 2.1 4.6-4.8" /></svg>
}

function SparkIcon() {
  return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 2c0 6.1 3.9 10 10 10-6.1 0-10 3.9-10 10 0-6.1-3.9-10-10-10 6.1 0 10-3.9 10-10Z" /></svg>
}

export function App() {
  const [apiConnected, setApiConnected] = useState<boolean | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    checkHealth(controller.signal)
      .then(setApiConnected)
      .catch(() => { if (!controller.signal.aborted) setApiConnected(false) })
    return () => controller.abort()
  }, [])

  const status = apiConnected === null
    ? 'Đang kiểm tra API'
    : apiConnected
      ? 'API đã kết nối'
      : 'Giao diện sẵn sàng'

  return (
    <div className="site-shell">
      <header className="site-header">
        <a className="site-brand" href="#top" aria-label="PhisingLenAI — về đầu trang">
          <span className="brand-mark"><ShieldIcon /></span>
          <span><strong>PhisingLen<span>AI</span></strong><small>Human-centered security</small></span>
        </a>
        <nav aria-label="Điều hướng chính">
          <a href="#capabilities">Khả năng</a>
          <a href="#resources">Tài liệu</a>
          <a className="header-cta" href={WORKBENCH}>Mở Workbench <ArrowIcon /></a>
        </nav>
      </header>

      <main id="top">
        <section className="landing-hero" aria-labelledby="hero-title">
          <div className="hero-copy">
            <p className="eyebrow"><SparkIcon /> Explainable phishing intelligence</p>
            <h1 id="hero-title">Kiểm tra trước khi tin.</h1>
            <p className="hero-lead">Phân tích dấu hiệu trong URL và bản sao HTML tĩnh, giải thích căn cứ, rồi hướng dẫn bạn xác minh bằng kênh độc lập.</p>
            <div className="hero-actions">
              <a className="primary-action" href={WORKBENCH}>Bắt đầu kiểm tra <ArrowIcon /></a>
              <a className="secondary-action" href="#capabilities">Xem các chức năng</a>
            </div>
            <div className="trust-row" aria-label="Cam kết an toàn của hệ thống">
              <span><i /> Không mở URL sống</span>
              <span><i /> Không thực thi JavaScript</span>
              <span><i /> Dữ liệu được bảo vệ</span>
            </div>
          </div>

          <div className="hero-visual" aria-label="Quá trình phân tích an toàn">
            <div className="visual-glow" />
            <div className="scan-window">
              <div className="window-top"><span /><span /><span /><small>PhisingLenAI / scan</small></div>
              <div className="address-row"><span className="lock-dot">⌁</span><strong>parcel-check.example/retry</strong><span className="scan-chip">Đang kiểm tra</span></div>
              <div className="signal-grid">
                <article><small>Tín hiệu</small><strong>Phí giao lại</strong><span className="signal-tag warning">Cần xác minh</span></article>
                <article><small>Phạm vi</small><strong>URL + HTML</strong><span className="signal-tag neutral">B3 · Tĩnh</span></article>
              </div>
              <div className="evidence-row"><span className="evidence-icon"><ShieldIcon /></span><div><small>Căn cứ E02</small><strong>Thời hạn 15 phút tạo áp lực thao tác</strong></div></div>
              <div className="scan-line" />
            </div>
            <div className="floating-card privacy-card"><ShieldIcon /><span><strong>Phân tích tĩnh</strong><small>Không truy cập website</small></span></div>
            <div className="floating-card evidence-card"><span className="metric">6</span><span><strong>Tình huống mẫu</strong><small>Đủ nhánh để thử</small></span></div>
          </div>
        </section>

        <section className="capabilities" id="capabilities" aria-labelledby="capabilities-title">
          <div className="section-heading">
            <p className="eyebrow">Một Workbench, hai không gian</p>
            <h2 id="capabilities-title">Đủ luồng cho người dùng và quản trị</h2>
            <p>Giao diện giữ nguyên toàn bộ luồng nghiệp vụ v4.1, đồng thời tổ chức thông tin rõ ràng để dễ sử dụng và kiểm tra.</p>
          </div>

          <div className="bento-grid">
            <article className="bento-card user-flow">
              <span className="card-index">01</span>
              <div><p className="card-kicker">Người dùng</p><h3>Kiểm tra, hiểu căn cứ, nhận lời khuyên</h3><p>Nhập URL/HTML, thử sáu tình huống, trả lời hoặc bỏ qua, sửa câu trả lời, gửi góp ý và tiếp tục từ lịch sử.</p></div>
              <div className="mini-steps"><span className="done">1</span><i /><span className="done">2</span><i /><span className="active">3</span><i /><span>4</span><i /><span>5</span></div>
            </article>

            <article className="bento-card admin-flow">
              <span className="card-index">02</span>
              <p className="card-kicker">Quản trị</p>
              <h3>Sidebar dashboard rõ trạng thái</h3>
              <p>Theo dõi vận hành, nguồn cảnh báo, phản hồi, mô hình và quy trình duyệt–phát hành–thu hồi tri thức.</p>
              <div className="dashboard-preview"><span /><div><i /><i /><i /></div><div><b /><b /><b /><b /></div></div>
            </article>

            <article className="bento-card hax-card">
              <span className="card-index">18</span>
              <p className="card-kicker">Microsoft HAX</p>
              <h3>Ánh xạ đủ 18 hướng dẫn</h3>
              <p>Hiển thị giới hạn, cho sửa và bỏ qua, giải thích bằng căn cứ, kiểm soát tùy chọn và thông báo thay đổi.</p>
              <span className="honesty-note">Đã ánh xạ thiết kế · chưa tự tuyên bố đạt 18/18</span>
            </article>

            <article className="bento-card safe-card">
              <span className="card-index"><ShieldIcon /></span>
              <p className="card-kicker">An toàn mặc định</p>
              <h3>Bảo vệ theo thiết kế</h3>
              <p>Hệ thống không tự động mở website, không chạy script từ HTML được cung cấp và hạn chế lưu dữ liệu nhạy cảm.</p>
            </article>
          </div>
        </section>

        <section className="resources-section" id="resources" aria-labelledby="resources-title">
          <div className="section-heading compact">
            <p className="eyebrow">Dành cho đội triển khai</p>
            <h2 id="resources-title">Tài liệu đi cùng giao diện</h2>
          </div>
          <div className="resource-list">
            {resources.map((resource, index) => (
              <a key={resource.href} href={resource.href}>
                <span className="resource-number">0{index + 1}</span>
                <span><strong>{resource.label}</strong><small>{resource.detail}</small></span>
                <ArrowIcon />
              </a>
            ))}
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <span>PhisingLenAI · Nền tảng phân tích rủi ro website</span>
        <span className={`runtime-status ${apiConnected ? 'online' : ''}`} role="status"><i />{status}</span>
      </footer>
    </div>
  )
}
