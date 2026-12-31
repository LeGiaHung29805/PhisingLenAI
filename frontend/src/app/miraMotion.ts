import type { MiraPose } from './Mira'

type Pose = MiraPose | 'portrait'
type Pen = CanvasRenderingContext2D
type Eye = [x: number, y: number, angle: number, width: number, height: number]
type Gesture = { pivot: [number, number]; outline: string; angle: number }
type PoseData = { tile: number; eyes: Eye[]; lean: number; gesture?: Gesture }

// Coordinates in a 444-unit square, relative to each cell of the shared artwork.
const poses: Record<Pose, PoseData> = {
  idle: {
    tile: 0, eyes: [[203,122,.36,19,13], [268,143,.30,18,12]], lean: .026,
    gesture: { pivot: [333,312], angle: .13,
      outline: 'M315 332 L316 290 Q307 254 317 230 L319 210 Q331 204 331 232 L336 241 L365 163 H444 V318 L361 304 L353 337 Z' },
  },
  processing: { tile: 1, eyes: [[218,148,.3,18,7], [281,164,.05,16,6]], lean: .021 },
  clarifying: { tile: 2, eyes: [[202,140,-.32,20,13], [263,115,-.44,17,13]], lean: .046 },
  explaining: {
    tile: 3, eyes: [[186,123,.32,19,13], [248,144,.29,18,12]], lean: .027,
    gesture: { pivot: [326,329], angle: .095,
      outline: 'M307 316 L317 283 L376 235 L444 235 V345 L342 341 Z' },
  },
  warning: { tile: 4, eyes: [[195,142,-.03,19,13], [263,137,-.12,18,13]], lean: .014 },
  insufficient: { tile: 5, eyes: [[200,134,-.33,20,13], [263,111,-.40,17,13]], lean: .034 },
  completed: { tile: 6, eyes: [], lean: .032 },
  portrait: { tile: 7, eyes: [[197,113,.36,18,12], [258,137,.31,18,12]], lean: .022 },
}

function pivot(p: Pen, x: number, y: number, angle: number) {
  p.translate(x, y)
  p.rotate(angle)
  p.translate(-x, -y)
}

// Draw eyelids in each eye's local coordinates. The closing stroke travels
// faster than the opening stroke. Keep the smiling, closed eyes untouched.
function blink(p: Pen, [x, y, angle, w, h]: Eye, amount: number) {
  if (amount <= 0) return
  p.save()
  p.translate(x, y)
  p.rotate(angle)
  p.scale(w / 18, h / 12)
  const edge = -13 + 17 * amount
  const skin = p.createRadialGradient(0, 0, 8, 0, 0, 23)
  skin.addColorStop(0, '#ffdecd')
  skin.addColorStop(.57, '#ffdacdfc')
  skin.addColorStop(1, '#ffdecd00')
  p.fillStyle = skin
  p.beginPath()
  p.moveTo(-24, edge)
  p.quadraticCurveTo(0, edge + 22 * amount, 24, edge)
  p.lineTo(24, -17)
  p.lineTo(-24, -17)
  p.fill()
  p.strokeStyle = '#482429'
  p.lineWidth = 3.5
  p.lineCap = 'round'
  p.beginPath()
  p.moveTo(-16, edge - 2)
  p.quadraticCurveTo(0, edge + 10 * amount, 16, edge - 2)
  p.stroke()
  p.restore()
}

function star(p: Pen, x: number, y: number, size: number, color: string) {
  p.save()
  p.translate(x, y)
  p.scale(size, size)
  p.fillStyle = color
  p.fill(new Path2D('M0 -1 Q.11 -.12 1 0 Q.11 .12 0 1 Q-.11 .12 -1 0 Q-.11 -.12 0 -1'))
  p.restore()
}

function accents(p: Pen, pose: Pose, t: number) {
  const beat = (1 + Math.sin(2 * t)) / 2
  const gold = '#f4a72e'
  const violet = '#7863eb'
  p.save()
  p.lineCap = 'round'
  p.lineJoin = 'round'
  if (pose === 'processing' || pose === 'portrait') {
    // A sweep follows the tablet, fading at both edges.
    const scan = (t / Math.PI) % 1
    const x = pose === 'portrait' ? 209 : 300
    const y = pose === 'portrait' ? 365 : 332
    p.globalAlpha = Math.sin(scan * Math.PI)
    const glow = p.createLinearGradient(x - 62, 0, x + 62, 0)
    glow.addColorStop(0, '#77faff00')
    glow.addColorStop(.5, '#9bfaff')
    glow.addColorStop(1, '#77faff00')
    p.fillStyle = glow
    p.shadowBlur = 9
    p.shadowColor = '#6fe5ff'
    p.fillRect(x - 62, y - 40 + 80 * scan, 124, 5)
    star(p, x + 29, y - 24, 12 + beat * 7, 'white')
  } else if (pose === 'clarifying' || pose === 'insufficient') {
    p.translate(357, 143 - 15 * beat)
    p.rotate(.12 * Math.sin(t * 2))
    p.fillStyle = '#ffffffed'
    p.fill(new Path2D('M-32 0 A32 32 0 1 1 -12 30 L-29 39 L-25 20 Z'))
    if (pose === 'clarifying') {
      p.strokeStyle = violet
      p.lineWidth = 6
      p.stroke(new Path2D('M-10 -8 C-9 -24 19 -19 9 -4 Q0 1 0 7 M0 17 L0 17.5'))
    } else {
      p.fillStyle = violet
      for (let i = -1; i <= 1; i++) {
        p.beginPath()
        p.arc(i * 13, -4 * Math.sin(4 * t - i), 4, 0, 2 * Math.PI)
        p.fill()
      }
    }
  } else if (pose === 'warning') {
    p.strokeStyle = '#ff9b3f'
    p.lineWidth = 3 + beat * 3
    p.globalAlpha = .45 + .55 * beat
    p.stroke(new Path2D('M341 243 l7 -17 M355 253 l14 -12 M361 269 l18 -4'))
    star(p, 295, 275, 6 + beat * 6, '#fffbd4')
  } else if (pose === 'explaining') {
    for (let i = 0; i < 3; i++) {
      const y = 237 - i * 18 - 10 * beat
      p.fillStyle = i === 2 ? violet : '#a194fd'
      p.beginPath()
      p.roundRect(345, y, (i === 0 ? 32 : 52) * (.7 + .3 * beat), 8, 4)
      p.fill()
    }
  } else {
    star(p, 78, 123 - beat * 16, 11 + beat * 13, gold)
    star(p, 103, 82 + beat * 10, 15 - beat * 8, violet)
    star(p, 366, 147 + beat * 13, 18 - beat * 9, pose === 'completed' ? '#17ba8d' : gold)
  }
  p.restore()
}

// One cycle is exactly four seconds. The same renderer drives the React avatar
// and the frame-by-frame export, independent of refresh rate.
export function drawMira(p: Pen, sheet: HTMLImageElement, pose: Pose, seconds: number) {
  const { tile, eyes, gesture, lean } = poses[pose]
  const phase = (seconds % 4) / 4
  const t = phase * Math.PI * 2
  const w = sheet.naturalWidth / 4
  const h = sheet.naturalHeight / 2
  const draw = () => p.drawImage(sheet, (tile % 4) * w, Math.floor(tile / 4) * h, w, h, 0, 0, 444, 444)
  const breath = Math.sin(t - .8)
  const nod = pose === 'completed' || pose === 'processing' ? 1 - Math.cos(2 * t) : 0
  const eyelid = (phase - (pose === 'warning' ? .63 : .39)) * 4
  const close = Math.max(0, 1 - Math.abs(eyelid) / (eyelid < 0 ? .08 : .12))
  const hand = gesture && new Path2D(gesture.outline)
  p.clearRect(0, 0, p.canvas.width, p.canvas.height)
  p.save()
  p.scale(p.canvas.width / 444, p.canvas.height / 444)
  p.translate(0, 2 - 3 * breath)
  pivot(p, 215, 420, .009 * Math.sin(t))
  // The sleeve, torso and hair overlap at the collar. Cut the hand out of
  // both layers before rotating it about its own wrist.
  p.save()
  if (pose === 'idle') {
    // Hair behind the moving forearm must cover the full arc of the wrist.
    const hair = p.createLinearGradient(294, 0, 350, 0)
    hair.addColorStop(0, '#362832')
    hair.addColorStop(1, '#594356')
    p.fillStyle = hair
    p.fill(new Path2D('M300 190 Q353 198 343 270 L340 338 L319 335 Z'))
  }
  if (hand) {
    const rest = new Path2D(hand)
    rest.rect(0, 0, 444, 444)
    p.clip(rest, 'evenodd')
  }
  p.save()
  p.beginPath()
  p.rect(0, 219, 444, 225)
  p.clip()
  draw()
  p.restore()
  p.save()
  p.translate(0, 2.6 * nod)
  pivot(p, 222, 228, lean * Math.sin(t + .35 * Math.sin(2 * t)))
  p.beginPath()
  p.rect(0, 0, 444, 230)
  p.clip()
  draw()
  for (const eye of eyes) blink(p, eye, close)
  p.restore()
  p.restore()
  if (hand && gesture) {
    p.save()
    const swing = pose === 'idle' ? Math.sin(4 * t) * (.58 + .42 * Math.cos(t)) : Math.sin(2 * t)
    pivot(p, ...gesture.pivot, gesture.angle * swing)
    p.clip(hand)
    draw()
    p.restore()
  }
  accents(p, pose, t)
  p.restore()
}
