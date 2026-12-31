import { strict as assert } from 'node:assert'
import test from 'node:test'
import { createApiClient } from '../src/services/api.ts'

test('same-origin client keeps credentials off public probes and never retries mutations', async (t) => {
  const previousFetch = globalThis.fetch
  globalThis.location = new URL('https://app.example/')
  const seen = []
  globalThis.fetch = async (request) => {
    seen.push(request)
    if (request.method === 'GET') return Response.json({ status: 'ok' })
    return Response.json({
      code: 'REVISION_CONFLICT', message_vi: 'Tải lại phiên.',
      trace_id: 'd7634546-d843-45e7-8fb5-1511d5abe4d2', retryable: false,
    }, { status: 409 })
  }
  t.after(() => {
    globalThis.fetch = previousFetch
    delete globalThis.location
  })

  let token = 'fixture'
  const client = createApiClient(() => token)
  for (const probe of ['health', 'ready']) {
    const { data } = await client.GET('/api/v1/phishing/' + probe)
    assert.equal(data.status, 'ok')
    assert.equal(seen.at(-1).headers.has('Authorization'), false)
  }
  const mutation = {
    body: { expected_revision: 3, allow_explain: false, idempotency_key: 'fixture-1' },
  }
  const { response, error } = await client.PATCH('/api/v1/phishing/preferences', mutation)
  assert.equal(response.status, 409)
  assert.equal(error.code, 'REVISION_CONFLICT')
  assert.equal(seen.at(-1).headers.get('Authorization'), 'Bearer fixture')
  assert.equal(seen.at(-1).redirect, 'error')
  assert.deepEqual(await seen.at(-1).json(), mutation.body)
  await assert.rejects(client.GET('/api/v1/phishing/preferences', { baseUrl: 'https://other.example' }), /same-origin/)
  token = null
  await assert.rejects(client.GET('/api/v1/phishing/preferences'), /Authentication required/)
  assert.equal(seen.length, 3)
})
