// Loaded only into the private diagnostic gateway. Measure from request headers to response finish.
import { channel } from 'node:diagnostics_channel'
import { appendFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
let history = []
let timer
channel('http.server.request.start').subscribe(({ response }) => {
  const start = performance.now()
  response.once('finish', () => {
    const duration = performance.now() - start
    const trace = response.getHeader('x-trace-id')
    if (!trace) return
    const key = createHash('sha256').update(process.env.PLA_STUDY_SALT + trace).digest('hex').slice(0, 24)
    history.push([key, duration])
    clearTimeout(timer)
    timer = setTimeout(() => {
      appendFileSync(process.env.PLA_STUDY_EDGE, JSON.stringify(history) + '\n')
      history = []
    }, 350)
  })
})
