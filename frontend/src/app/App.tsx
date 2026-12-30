import { lazy, Suspense, useCallback, useEffect, useReducer, useRef, useState } from 'react'
import { ArrowRight, Gauge, Link2, History, Settings2, BookOpen, CircleHelp, Info, KeyRound, LogOut, RefreshCw, ShieldCheck, X } from 'lucide-react'
import { HistoryPage } from '../features/assessment/HistoryPage'
import { Preferences } from '../features/assessment/Preferences'
import { AssessmentPage } from '../features/assessment/AssessmentPage'
import { checkHealth, type Availability } from '../services/health'
import { configured, destination, resume, setDestination, signIn, type Session } from '../services/session'
import { MiraMemory } from '../features/verification/MiraChat'
import { MiraWelcome } from './Mira'
import { ShieldArt } from './ShieldArt'

const AdminPage = lazy(() => import('../features/admin/AdminPage'))

const availability = {
  checking: 'Đang kiểm tra kết nối',
  connected: 'Sẵn sàng phân tích',
  starting: 'Phân tích chưa sẵn sàng',
  offline: 'Chưa kết nối API',
}

function ServiceStatus({ revision, refresh }: { revision: number; refresh: () => void }) {
  const [status, setStatus] = useState<Availability>('checking')
  useEffect(() => {
    const controller = new AbortController()
    setStatus('checking')
    checkHealth(controller.signal).then(value => {
      if (!controller.signal.aborted) setStatus(value)
    })
    return () => controller.abort()
  }, [revision])
  return <button className={'status ' + status} onClick={refresh}
    disabled={status === 'checking'} title="Kiểm tra lại kết nối">
    <span className="led"/><span aria-live="polite">{availability[status]}</span>
    <RefreshCw size={14} aria-hidden="true"/><span className="sr-only">Kiểm tra lại kết nối</span>
  </button>
}

function Guide() {
  const dialog = useRef<HTMLDialogElement>(null)
  return <>
    <button className="quiet help" aria-label="Hướng dẫn" onClick={() => dialog.current?.showModal()}>
      <CircleHelp size={19} aria-hidden="true"/><span>Hướng dẫn</span>
    </button>
    <dialog ref={dialog} aria-labelledby="guide-title">
      <div className="row between">
        <h2 id="guide-title">Kiểm tra một liên kết</h2>
        <button className="icon" aria-label="Đóng hướng dẫn" onClick={() => dialog.current?.close()}><X/></button>
      </div>
      <ol>
        <li><strong>Sao chép địa chỉ</strong> từ tin nhắn mà không mở trang. Bỏ mật khẩu, mã xác thực và dữ liệu cá nhân trước khi gửi.</li>
        <li><strong>Dán liên kết</strong> bắt đầu bằng http:// hoặc https://. Nếu bạn đã có mã HTML hoặc mã bản chụp, có thể bổ sung một trong hai.</li>
        <li><strong>Đọc mức rủi ro và phạm vi.</strong> Mô hình có thể nhầm. Kiểm tra các dấu hiệu quan sát được và xác minh người gửi qua kênh độc lập.</li>
        <li><strong>Vào Lịch sử</strong> để tiếp tục xác minh, gửi góp ý hoặc xóa kết quả. Trong Tùy chọn, bạn có thể đổi cách trình bày và quyền sử dụng dữ liệu. Khi gặp lỗi, gửi mã truy vết cho bộ phận hỗ trợ.</li>
      </ol>
      <a href="#/admin" className="quiet nav-link" onClick={() => dialog.current?.close()}>Khu vực vận hành</a>
    </dialog>
  </>
}

const signInError = 'Không thể đăng nhập. Hãy kiểm tra kết nối hoặc liên hệ quản trị viên.'

export function App() {
  const [session, setSession] = useState<Session | null>(null)
  const [busy, setBusy] = useState(true)
  const [message, setMessage] = useState('')
  const [revision, refresh] = useReducer(n => n + 1, 0)
  const [route, setRoute] = useState(() => destination(location.hash))
  const channel = useRef<BroadcastChannel | null>(null)
  const logout = useCallback((notice = '', notify = true) => {
    setSession(null)
    setDestination({ support: false })
    setRoute({ support: false })
    setMessage(notice)
    if (notify) channel.current?.postMessage('clear')
  }, [])

  useEffect(() => {
    const bus = typeof BroadcastChannel === 'function' ? new BroadcastChannel('pla.session') : null
    channel.current = bus
    let active = true
    if (bus) bus.onmessage = () => logout('Phiên đã thay đổi trong thẻ khác. Hãy đăng nhập lại.', false)
    resume().then(value => {
      if (!active) return
      setRoute(destination(location.hash))
      setSession(value)
      if (value) bus?.postMessage('clear')
    }).catch(() => { if (active) setMessage(signInError) })
      .finally(() => { if (active) setBusy(false) })
    function change() {
      const to = destination(location.hash)
      setDestination(to)
      setRoute(to)
    }
    function leave(e: PageTransitionEvent) {
      if (e.persisted) document.body.hidden = true
    }
    function restore(e: PageTransitionEvent) {
      if (e.persisted) location.replace('/')
    }
    window.addEventListener('hashchange', change)
    window.addEventListener('pagehide', leave)
    window.addEventListener('pageshow', restore)
    return () => {
      active = false
      bus?.close()
      window.removeEventListener('hashchange', change)
      window.removeEventListener('pagehide', leave)
      window.removeEventListener('pageshow', restore)
    }
  }, [logout])

  useEffect(() => {
    if (!session) return
    const expire = () => logout('Phiên đã hết hạn. Hãy đăng nhập lại.')
    const onFocus = () => { if (Date.now() >= session.expires) expire() }
    const timer = window.setTimeout(expire, session.expires - Date.now())
    window.addEventListener('focus', onFocus)
    return () => {
      clearTimeout(timer)
      window.removeEventListener('focus', onFocus)
    }
  }, [session, logout])

  async function login() {
    setMessage('')
    setBusy(true)
    try {
      await signIn()
    } catch {
      setMessage(signInError)
      setBusy(false)
    }
  }

  return <>
    <a className="skip" href="#content" onClick={event => {
      event.preventDefault()
      document.getElementById('content')?.focus()
    }}>Đến nội dung chính</a>
    <header>
      <div className="wrap row between">
        <div className="brand"><span><ShieldCheck size={26} aria-hidden="true"/></span>PhisingLen<span>AI</span></div>
        <nav className="row" aria-label="Tiện ích">
          {session && route.view === 'admin' && <a className="quiet nav-link" href="#/" aria-label="Kiểm tra liên kết" title="Kiểm tra liên kết">
            <Link2 size={18} aria-hidden="true"/><span>Kiểm tra liên kết</span>
          </a>}
          {session && route.support && <a className="quiet nav-link" href="#/admin" aria-label="Vận hành" title="Vận hành">
            <Gauge size={18} aria-hidden="true"/><span>Vận hành</span>
          </a>}
          {session && !route.support && route.view !== 'admin' && <>
            <a className="quiet nav-link" href="#/history" aria-label="Lịch sử" aria-current={route.view === 'history' ? 'page' : undefined}>
              <History size={18}/><span>Lịch sử</span>
            </a>
            <a className="quiet nav-link" href="#/preferences" aria-label="Tùy chọn" aria-current={route.view === 'preferences' ? 'page' : undefined}>
              <Settings2 size={18}/><span>Tùy chọn</span>
            </a>
          </>}
          <Guide/>
          {session && <button className="quiet logout" onClick={() => logout()} aria-label="Đăng xuất">
            <LogOut size={18} aria-hidden="true"/><span>Đăng xuất</span>
          </button>}
        </nav>
      </div>
    </header>
    <main id="content" tabIndex={-1} className={session && route.view === 'admin' ? 'ops-wrap' : 'wrap'}>
      {session
        ? <MiraMemory>{route.view === 'admin' ? <Suspense fallback={<p role="status">Đang mở khu vực vận hành…</p>}>
          <AdminPage access={session.access} section={route.section} logout={logout}/>
        </Suspense> : route.view === 'history' ? <HistoryPage access={session.access} logout={logout}/>
        : route.view === 'preferences' ? <Preferences access={session.access} logout={logout}/>
        : <AssessmentPage access={session.access} route={route} logout={logout} refresh={refresh}/>}</MiraMemory>
        : <section className="welcome card" aria-labelledby="welcome-title">
            <div className="welcome-copy">
              <p className="eyebrow"><KeyRound size={17} aria-hidden="true"/> {route.support ? 'Dành cho bộ phận hỗ trợ' : 'Phòng tránh lừa đảo'}</p>
              <h1 id="welcome-title">{route.view === 'admin' ? 'Khu vực vận hành' : route.support ? 'Tra cứu mã truy vết' : route.assessment
                ? 'Xem lại kết quả' : <>Kiểm tra liên kết <em>trước khi mở</em></>}</h1>
              <p>{route.view === 'admin' ? 'Đăng nhập bằng tài khoản được phân quyền. Các lượt truy cập sẽ được ghi vào nhật ký.' : route.support ? 'Đăng nhập bằng tài khoản có quyền tra cứu. Mỗi lần đọc đều được ghi nhật ký.'
                : route.assessment ? 'Đăng nhập bằng tài khoản đã tạo lượt kiểm tra để xem lại kết quả.'
                : import.meta.env.VITE_LOCAL_AGENT === '1'
                  ? 'Mira dùng mô hình nghiên cứu B1 và B3 trên máy này. Chỉ dùng dữ liệu tổng hợp và tài khoản thử.'
                  : 'Phát hiện dấu hiệu đáng ngờ và xem cách xử lý mà không cần truy cập trang đích.'}</p>
              {message && <p className="alert" role="alert">{message}</p>}
              {configured ? <>
                <button className="primary" onClick={login} disabled={busy}>
                  {busy ? 'Đang đăng nhập…' : 'Đăng nhập để tiếp tục'}<ArrowRight size={20} aria-hidden="true"/>
                </button>
                <small>{route.support ? 'Quyền truy cập do máy chủ xác nhận.' : 'Kết quả được lưu theo tài khoản của bạn.'}</small>
              </> : <p className="notice row"><Info size={20} aria-hidden="true"/>
                Chưa cấu hình đăng nhập. Hãy liên hệ quản trị viên để kết nối tài khoản tổ chức.</p>}
            </div>
            {route.support || route.view === 'admin' ? <ShieldArt/> : <MiraWelcome/>}
          </section>}
    </main>
    <footer className="wrap row between">
      <ServiceStatus revision={revision} refresh={refresh}/>
      <span className="row"><BookOpen size={16} aria-hidden="true"/>Kết quả hỗ trợ đánh giá và có thể có sai sót.</span>
    </footer>
  </>
}
