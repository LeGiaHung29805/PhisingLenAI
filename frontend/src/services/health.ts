import { createApiClient } from './api'

const client = createApiClient()
export type Availability = 'connected' | 'starting' | 'offline' | 'checking'

export async function checkHealth(signal: AbortSignal): Promise<Availability> {
  const options = { signal: AbortSignal.any([signal, AbortSignal.timeout(6000)]) }
  try {
    const health = await client.GET('/api/v1/phishing/health', options)
    if (!health.response.ok || health.data?.status !== 'ok') return 'offline'
    const ready = await client.GET('/api/v1/phishing/ready', options)
    return ready.response.ok && ready.data?.status === 'ready' ? 'connected' : 'starting'
  } catch {
    return 'offline'
  }
}
