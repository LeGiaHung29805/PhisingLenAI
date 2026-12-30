// Same-origin frontend and API gateway. Never proxy cookies or accept an upstream from a URL.
import { createServer } from 'node:https'
import { Agent, request } from 'node:http'
import { readFileSync, createReadStream, statSync } from 'node:fs'
import { join, extname } from 'node:path'
const dir = process.env.PLA_HOME
const read = (name) => readFileSync(join(dir, name))
const { issuer, origin, ports } = JSON.parse(read('public.json'))
const type = {
  '.js': 'text/javascript',
  '.mjs': 'text/javascript',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.svg': 'image/svg+xml',
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css',
  '.wasm': 'application/wasm',
  '.zip': 'application/zip',
  '.json': 'application/json',
}
// Retire idle connections before the API timeout. Keep active uploads and
// slow responses on their original socket. Never replay an uncertain POST.
class UpstreamPool extends Agent {
  keepSocketAlive(socket) {
    if (!super.keepSocketAlive(socket)) return false
    socket.setTimeout(750)
    return true
  }
  reuseSocket(socket, req) {
    socket.setTimeout(35000)
    super.reuseSocket(socket, req)
  }
}
const agent = new UpstreamPool({ keepAlive: true, maxFreeSockets: 8, scheduling: 'lifo' })
// Rotate ties to avoid holding new requests behind a busy worker. Count
// every attempt until the upstream closes, including rejected requests.
const pending = ports.map(() => 0)
let next = 0
function takePort() {
  let index = next
  for (let i = 1; i < ports.length; i++) {
    const candidate = (next + i) % ports.length
    if (pending[candidate] < pending[index]) index = candidate
  }
  pending[index]++
  next = (index + 1) % ports.length
  return index
}
createServer({ cert: read('server.pem'), key: read('server.key'), minVersion: 'TLSv1.2' }, (req, res) => {
  function fail(code) {
    if (res.headersSent) return res.destroy()
    res.writeHead(code)
    res.end()
  }
  if (req.headers.host !== new URL(origin).host) return fail(400)
  res.setHeader('X-Content-Type-Options', 'nosniff')
  res.setHeader('Referrer-Policy', 'no-referrer')
  res.setHeader('Cache-Control', 'no-store')
  res.setHeader(
    'Content-Security-Policy',
    "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; connect-src 'self' " +
      issuer +
      "; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; worker-src 'self'",
  )
  const path = req.url.split('?')[0]
  if (path.startsWith('/api/')) {
    if (req.headers.origin && req.headers.origin !== origin) return fail(403)
    const headers = {}
    for (const key of [
      'authorization',
      'content-type',
      'content-length',
      'idempotency-key',
      'x-ticket-ref',
      'x-access-purpose',
      'x-ops-ticket',
      'x-ops-purpose',
      'accept',
    ]) {
      if (req.headers[key]) headers[key] = req.headers[key]
    }
    const index = takePort()
    const port = ports[index]
    const upstream = request(
      { agent, hostname: '127.0.0.1', port, path: req.url, method: req.method, headers, timeout: 35000 },
      (reply) => {
        for (const key of [
          'content-type',
          'content-length',
          'retry-after',
          'x-trace-id',
          'content-disposition',
          'x-audit-result',
        ]) {
          if (reply.headers[key]) res.setHeader(key, reply.headers[key])
        }
        res.statusCode = reply.statusCode
        reply.on('error', () => res.destroy()).pipe(res)
      },
    )
    upstream.once('close', () => { pending[index]-- })
    upstream.on('error', () => fail(502)).on('timeout', () => upstream.destroy())
    req.on('aborted', () => upstream.destroy()).pipe(upstream)
    return
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') return fail(405)
  const name = path === '/' ? 'index.html' : path.slice(1)
  if (
    !/^(?:index\.html|(?:assets|local-agent)\/[A-Za-z0-9][A-Za-z0-9._-]{0,150})$/.test(name) ||
    !Object.hasOwn(type, extname(name))
  )
    return fail(404)
  const filename = join(dir, 'ui', name)
  const info = statSync(filename, { throwIfNoEntry: false })
  if (!info?.isFile()) return fail(404)
  res.setHeader('Content-Type', type[extname(name)])
  res.setHeader('Content-Length', info.size)
  createReadStream(filename)
    .on('error', () => fail(404))
    .pipe(res)
}).listen(Number(new URL(origin).port), '127.0.0.1')
