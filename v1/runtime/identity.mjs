// Workstation issuer for a single first-party client. No guest, signup or password grant.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { createServer } from 'node:https'
import { timingSafeEqual, scryptSync, randomBytes } from 'node:crypto'
import Provider from 'oidc-provider'
import { SessionStore } from './store.mjs'

const read = (name) => readFileSync(join(process.env.PLA_HOME, name))
const { issuer, origin, audience, client } = JSON.parse(read('public.json'))
const { jwks, cookies, people } = JSON.parse(read('issuer.json'))
// Do not let Node print an error cause containing the signing JWK.
process.on('uncaughtException', (e) => {
  console.error('issuer stopped', e.name)
  process.exit(1)
})
const provider = new Provider(issuer, {
  adapter: SessionStore,
  jwks,
  cookies: { keys: cookies },
  clients: [
    {
      client_id: client,
      token_endpoint_auth_method: 'none',
      grant_types: ['authorization_code'],
      response_types: ['code'],
      redirect_uris: [origin + '/'],
      id_token_signed_response_alg: 'RS256',
    },
  ],
  pkce: { required: () => true },
  responseTypes: ['code'],
  clientBasedCORS: (_, value, rp) => value === origin && rp.clientId === client,
  ttl: {
    AccessToken: 900,
    IdToken: 900,
    Interaction: 300,
    Session: 3600,
    Grant: 3600,
    AuthorizationCode: 60,
  },
  features: {
    devInteractions: { enabled: false },
    resourceIndicators: {
      enabled: true,
      defaultResource: () => audience,
      useGrantedResource: () => true,
      getResourceServerInfo: (_, resource) => {
        if (resource !== audience) throw Error('unavailable')
        return { scope: 'assessment', audience, accessTokenFormat: 'jwt', jwt: { sign: { alg: 'RS256' } } }
      },
    },
  },
  interactions: { url: (_, item) => '/session/' + encodeURIComponent(item.uid) },
  async findAccount(_, accountId) {
    if (!Object.values(people).some((item) => item.sub === accountId)) return undefined
    return {
      accountId,
      async claims() {
        return { sub: accountId }
      },
    }
  },
})
provider.on('server_error', (_, e) => console.error('oidc failure', e.name, e.code || ''))
const dispatch = provider.callback()
const pending = new Map()
let failed = []
function reject(res, status = 400) {
  res.writeHead(status, { 'Content-Type': 'text/plain; charset=utf-8' })
  res.end('Yêu cầu không hợp lệ hoặc đã hết hạn.')
}
async function interaction(req, res) {
  const { uid, prompt, params, session, grantId } = await provider.interactionDetails(req, res)
  if (req.url !== '/session/' + encodeURIComponent(uid) || params.client_id !== client) return reject(res)
  if (prompt.name === 'consent' && req.method === 'GET') {
    const grant = grantId
      ? await provider.Grant.find(grantId)
      : new provider.Grant({
          accountId: session.accountId,
          clientId: client,
        })
    if (!grant || grant.clientId !== client || grant.accountId !== session.accountId) return reject(res)
    grant.addOIDCScope('openid')
    grant.addResourceScope(audience, 'assessment')
    const id = await grant.save()
    return provider.interactionFinished(
      req,
      res,
      { consent: { grantId: id } },
      { mergeWithLastSubmission: true },
    )
  }
  if (prompt.name !== 'login') return reject(res)
  if (req.method === 'GET') {
    for (const [id, item] of pending) if (item.until < Date.now()) pending.delete(id)
    if (pending.size >= 128) return reject(res, 429)
    const csrf = randomBytes(24).toString('hex')
    pending.set(uid, { csrf, until: Date.now() + 300000 })
    res.setHeader('Content-Type', 'text/html; charset=utf-8')
    return res.end(
      `<!DOCTYPE html><html lang="vi"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Đăng nhập · PhisingLenAI</title>
    <style>body{margin:0;background:#f5f6fe;color:#171b41;font:16px system-ui}main{max-width:23rem;margin:10vh auto;padding:2rem}
    form{background:white;padding:1.5rem;border-radius:18px;box-shadow:0 5px 16px #39417814}label{display:block;font-weight:600}
    input,button{width:100%;padding:.85rem;border:1px solid #bbc0dc;border-radius:10px;box-sizing:border-box;margin:.4em 0 1.25em;font:inherit}
    button{color:white;background:#5145db;cursor:pointer}small{color:#525980}</style>
    <main><strong>PhisingLenAI · V1</strong><h1>Đăng nhập</h1><form method="post">
    <input type="hidden" name="csrf" value="` +
        csrf +
        `"><label>Tài khoản<input required name="login" maxlength="32" autocomplete="username"></label>
    <label>Mật khẩu<input required name="password" type="password" maxlength="128" autocomplete="current-password"></label>
    <button>Đăng nhập</button><small>Máy thử riêng · Chỉ dùng dữ liệu tổng hợp.</small></form></main></html>`,
    )
  }
  const transaction = pending.get(uid)
  if (
    req.method !== 'POST' ||
    req.headers.origin !== issuer ||
    !transaction ||
    transaction.until < Date.now() ||
    !req.headers['content-type']?.startsWith('application/x-www-form-urlencoded')
  )
    return reject(res, 403)
  pending.delete(uid)
  failed = failed.filter((when) => Date.now() - when < 60000)
  if (failed.length >= 10) return reject(res, 429)
  let body = ''
  for await (const part of req) {
    if (body.length + part.length > 2048) return reject(res, 413)
    body += part
  }
  const form = new URLSearchParams(body)
  if (form.get('csrf') !== transaction.csrf) return reject(res, 403)
  const name = form.get('login')
  const record = Object.hasOwn(people, name) ? people[name] : undefined
  const digest = scryptSync(form.get('password') || '', record?.salt || 'unknown', 64)
  if (!record || !timingSafeEqual(digest, Buffer.from(record.hash, 'hex'))) {
    failed.push(Date.now())
    return reject(res, 403)
  }
  return provider.interactionFinished(
    req,
    res,
    { login: { accountId: record.sub } },
    { mergeWithLastSubmission: false },
  )
}
createServer({ cert: read('server.pem'), key: read('server.key'), minVersion: 'TLSv1.2' }, (req, res) => {
  if (req.headers.host !== new URL(issuer).host) return reject(res, 400)
  res.setHeader('Cache-Control', 'no-store')
  res.setHeader('Referrer-Policy', 'same-origin')
  res.setHeader(
    'Content-Security-Policy',
    "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'self' " + origin,
  )
  if (req.url.startsWith('/session/'))
    interaction(req, res).catch((e) => {
      console.error('interaction', e.name)
      reject(res)
    })
  else dispatch(req, res)
}).listen(Number(new URL(issuer).port), '127.0.0.1')
