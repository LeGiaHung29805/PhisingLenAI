// Diagnostic only. Local test tokens enter on stdin. No credentials or raw IDs in output.
import { request } from 'node:https'
import { randomUUID, createHash } from 'node:crypto'
const chunks = []
for await (const part of process.stdin) chunks.push(part)
const { port, ca, users, refs, accounts, salt } = JSON.parse(Buffer.concat(chunks))
const origin = 'https://127.0.0.1:' + port
let active = 0
async function send(i, lane) {
  const ref = refs[i % refs.length]
  const body = JSON.stringify({ url: ref.url, idempotency_key: randomUUID() })
  const headers = { ...users[lane % accounts], 'Content-Type': 'application/json' }
  const t = performance.now()
  return new Promise((resolve, reject) => {
    let written, secure
    const req = request(origin + '/api/v1/phishing/analyze', {
      method: 'POST', headers, ca, timeout: 20000,
    }, res => {
      let text = ''
      res.setEncoding('utf8').on('data', part => { text += part }).on('end', () => {
        const result = JSON.parse(text)
        const end = performance.now()
        if (res.statusCode !== 200 || result.mode !== 'B1' ||
          Math.abs(result.p1.score - ref.b1) > 1e-6 || result.trace_id !== res.headers['x-trace-id'])
          return reject(new Error('B1 result mismatch ' + res.statusCode))
        const hash = createHash('sha256').update(salt + result.trace_id).digest('hex').slice(0, 24)
        resolve({ hash, connect: secure ? secure - t : 0, write: written - t, total: end - t, i })
      })
    })
    req.once('socket', socket => {
      if (socket.connecting) socket.once('secureConnect', () => { secure = performance.now() })
    })
    req.once('finish', () => { written = performance.now() })
    req.on('error', reject).on('timeout', () => req.destroy())
    req.end(body)
  })
}
for (let i = 0; i < 12; i++) await send(i, i)
for (const parallel of [1, 10, 30]) {
  active = 0
  const rows = []
  const start = performance.now()
  await Promise.all(Array.from({length: parallel}, async (_, lane) => {
    while (active < 60) rows.push(await send(active++, lane))
  }))
  const elapsed = performance.now() - start
  if (new Set(rows.map(r => r.hash)).size !== 60) throw new Error('missing trace')
  if (parallel === 30) console.log(JSON.stringify({ accounts, rows, elapsed }))
}
