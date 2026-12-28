import { Log, OidcClient, WebStorageStateStore } from 'oidc-client-ts'
import { validId } from './assessment'

export type Session = { access: string; expires: number }
export type Destination = { support: boolean; assessment?: string; view?: 'history' | 'preferences' | 'admin'; section?: string }

Log.setLevel(Log.NONE)

export function destination(hash: string): Destination {
  const admin = hash.match(/^#\/admin(?:\/([a-z-]{1,24}))?$/)
  if (admin) return { support: false, view: 'admin', section: admin[1] }
  const id = hash.match(/^#\/assessments\/([^/]+)$/)?.[1]
  if (validId(id)) return { support: false, assessment: id.toLowerCase() }
  if (hash === '#/history' || hash === '#/preferences') return { support: false, view: hash === '#/history' ? 'history' : 'preferences' }
  return { support: hash === '#/support' }
}

export function setDestination(to: Destination) {
  const segment = to.section && /^[a-z-]{1,24}$/.test(to.section) ? '/' + to.section : ''
  const hash = to.view === 'admin' ? '#/admin' + segment : to.view === 'history' || to.view === 'preferences' ? '#/' + to.view : to.support ? '#/support' : validId(to.assessment) ? '#/assessments/' + to.assessment : ''
  history.replaceState(null, '', '/' + hash)
}

function secure(value: string | undefined): boolean {
  if (!value) return false
  try {
    const url = new URL(value)
    return url.protocol === 'https:' && !url.username && !url.password && !url.hash && !url.search
  } catch {
    return false
  }
}

const authority = import.meta.env.VITE_OIDC_AUTHORITY?.trim()
const clientId = import.meta.env.VITE_OIDC_CLIENT_ID?.trim()
const scope = import.meta.env.VITE_OIDC_SCOPE?.trim() || 'openid'
const prefix = 'pla.signin.'
export const configured = !!(authority && secure(authority) && clientId && scope.split(/\s+/).includes('openid')
  && !scope.split(/\s+/).includes('offline_access') && window.isSecureContext)

async function client() {
  if (!configured) throw new Error('OIDC unavailable')
  const oidc = new OidcClient({
    authority, client_id: clientId, redirect_uri: location.origin + '/',
    response_type: 'code', response_mode: 'query', scope, disablePKCE: false,
    stateStore: new WebStorageStateStore({ store: sessionStorage, prefix }),
    staleStateAgeInSeconds: 600, requestTimeoutInSeconds: 15, loadUserInfo: false,
    fetchRequestCredentials: 'omit',
  })
  await oidc.clearStaleState()
  const metadata = await oidc.metadataService.getMetadata()
  if (metadata.issuer !== authority || !secure(metadata.authorization_endpoint) || !secure(metadata.token_endpoint)) {
    throw new Error('Invalid provider')
  }
  return oidc
}

export async function signIn(silent = false) {
  const oidc = await client()
  const request = await oidc.createSigninRequest({
    prompt: silent ? 'none' : 'login', state: destination(location.hash), nonce: crypto.randomUUID(),
  })
  location.replace(request.url)
}

// The library stores only a short-lived PKCE transaction between navigations.
// No user store, silent refresh loop, tokens from links or raw input in storage.
export async function resume(): Promise<Session | null> {
  const url = new URL(location.href)
  const callback = url.searchParams.has('code') || url.searchParams.has('error')
  const to = destination(url.hash)
  setDestination(to)
  if (!callback) {
    const navigation = performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming | undefined
    if (configured && (to.assessment || to.view) && navigation?.type === 'reload') await signIn(true)
    return null
  }
  if (!url.searchParams.get('state') || url.searchParams.has('access_token') || url.hash) throw new Error('Invalid callback')
  const oidc = await client()
  const result = await oidc.processSigninResponse(url.href)
  if (!result.access_token || result.token_type?.toLowerCase() !== 'bearer' || !result.id_token
    || !result.expires_at || result.expires_at <= Date.now() / 1000) throw new Error('Invalid response')
  const state = result.userState as Destination | undefined
  if (state) setDestination(state)
  return { access: result.access_token, expires: result.expires_at * 1000 }
}
