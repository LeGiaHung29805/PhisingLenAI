import { useEffect, useRef, useState } from 'react'
import { Pause, Play } from 'lucide-react'
import sheetUrl from '../../../docs/specs/v4.1/mira.webp'
import { drawMira } from './miraMotion'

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

export function Mira({ pose, persistent = false }: { pose: MiraPose | 'portrait'; persistent?: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null)
  const [paused, pause] = useState(false)
  const drawn = useRef<typeof pose | undefined>(undefined)
  const elapsed = useRef(0)
  const [reduced, reduce] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [ready, show] = useState(false)
  const [visible, setVisible] = useState(false)
  const [small, setSmall] = useState(false)
  useEffect(() => {
    const node = canvas.current!.parentElement!
    const media = window.matchMedia('(prefers-reduced-motion: reduce)')
    const update = () => reduce(media.matches)
    update()
    media.addEventListener('change', update)
    // A sticky guide stays on screen while the document is visible, even
    // when its question is replaced. Never test visibility of a hidden canvas.
    if (persistent) {
      const sync = () => setVisible(!document.hidden)
      sync()
      document.addEventListener('visibilitychange', sync)
      return () => {
        document.removeEventListener('visibilitychange', sync)
        media.removeEventListener('change', update)
      }
    }
    const observer = new IntersectionObserver(([entry]) => {
      setVisible(entry.isIntersecting)
      setSmall(entry.boundingClientRect.width < 48)
    })
    observer.observe(node)
    return () => { observer.disconnect(); media.removeEventListener('change', update) }
  }, [persistent])

  useEffect(() => {
    const node = canvas.current!
    const pen = node.getContext('2d')
    if (!pen || reduced || small) { show(false); return }
    if (!visible || (paused && drawn.current === pose && ready)) return
    let frame = 0
    let last = -Infinity
    const sheet = new Image()
    const render = (now: number) => {
      if (now - last >= 1000 / 30 - 1) {
        if (Number.isFinite(last)) elapsed.current += (now - last) / 1000
        drawMira(pen, sheet, pose, elapsed.current)
        drawn.current = pose
        last = now
      }
      if (!paused) frame = requestAnimationFrame(render)
    }
    sheet.onload = () => { render(performance.now()); show(true) }
    sheet.src = sheetUrl
    return () => { sheet.onload = null; cancelAnimationFrame(frame) }
  }, [pose, reduced, small, visible, paused, ready])

  return <span className="mira" data-pose={pose} data-animated={ready || undefined}>
    <canvas ref={canvas} width="444" height="444" aria-hidden="true"/>
    {ready && <button type="button" className="mira-toggle"
      aria-label={paused ? 'Tiếp tục hoạt ảnh Mira' : 'Tạm dừng hoạt ảnh Mira'}
      onClick={() => pause(!paused)}>
      {paused ? <Play size={13} aria-hidden="true"/> : <Pause size={13} aria-hidden="true"/>}
    </button>}
  </span>
}

export function MiraWelcome({ pose = 'portrait' }: { pose?: MiraPose | 'portrait' }) {
  return <div className="mira-stage">
    <Mira pose={pose}/>
    <div className="mira-signature"><b>Mira</b>Trợ lý AI kiểm chứng</div>
  </div>
}

export function MiraIdentity({ pose }: { pose: MiraPose }) {
  return <div className="mira-identity">
    <Mira pose={pose} persistent/>
    <div><strong>Mira · Trợ lý AI</strong><small>{states[pose]}</small></div>
  </div>
}
