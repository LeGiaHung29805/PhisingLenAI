import { createApiClient } from './api'

const client = createApiClient()

export async function checkHealth(signal: AbortSignal): Promise<boolean> {
  const { data, response } = await client.GET('/api/v1/phishing/health', { signal })
  return response.ok && data?.status === 'ok'
}
