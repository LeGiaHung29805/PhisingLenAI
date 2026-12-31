import createClient from 'openapi-fetch'
import type { paths } from './api.generated'

/** Only use credentials provided in memory for this origin. No implicit retries. */
export function createApiClient(readToken: () => string | null = () => null) {
  const client = createClient<paths>({ baseUrl: location.origin, credentials: 'omit', redirect: 'error', cache: 'no-store', referrerPolicy: 'no-referrer' })
  client.use({
    onRequest({ request, schemaPath }) {
      if (new URL(request.url).origin !== location.origin) {
        throw new Error('Expected a same-origin API request')
      }
      if (schemaPath === '/api/v1/phishing/health' || schemaPath === '/api/v1/phishing/ready') {
        request.headers.delete('Authorization')
        return
      }
      const token = readToken()
      if (!token) throw new Error('Authentication required')
      request.headers.set('Authorization', 'Bearer ' + token)
    },
  })
  return client
}
