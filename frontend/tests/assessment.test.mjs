import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { masked, prepare, validAddress } from '../src/features/assessment/input.ts'
import { requestAssessment, validAssessment, validId } from '../src/services/assessment.ts'

const fixtures = JSON.parse(readFileSync(new URL(
  '../../docs/specs/002-hax-postgresql-handover/contracts/examples.json', import.meta.url
)))
const item = fixtures.Assessment
const address = 'https://parcel.example/one'
const draft = { address, source: 'url', extra: '' }
const op = prepare('single', draft).operation
const id = item.assessment_id

test('URL validation does not correct or open suspicious links', () => {
  for (const url of ['https://example.com:8000', 'http://[::1]/a', 'https://tên.example?x=2#x', address]) {
    assert.equal(validAddress(url), true, url)
  }
  for (const url of [
    'ftp://example.com', 'https://', 'javascript:noop', 'https://@example.com',
    'https://u:p@host/', 'https://example.com:0/a', 'https://127.0.0', 'http://example:65536/',
    'https://foo bar/', 'https://foo\\x', 'https://a_1.example', 'https:///example', 'https://name:/',
    'https://example.com/path%xy', 'https://%65xample.com/', 'https://a..b', address + '\n',
    address + 'a'.repeat(16385),
  ]) assert.equal(validAddress(url), false, url.slice(0, 40))
  assert.equal(masked('https://a.example?token=x\nhttps://b.example/#y'), 'https://a.example?•••\nhttps://b.example/#•••')
})

test('same draft replays one operation, changing any source rotates the key', () => {
  assert.deepEqual(prepare('single', draft, op).operation, op)
  assert(validId(op.body.idempotency_key))
  assert(!('html' in op.body || 'snapshot_ref' in op.body))
  const html = { ...draft, source: 'html', extra: '<p>text</p>' }
  const first = prepare('single', html, op).operation
  assert.notEqual(first.body.idempotency_key, op.body.idempotency_key)
  assert.equal(first.body.html, html.extra)
  assert(!('snapshot_ref' in first.body))
  assert.deepEqual(prepare('single', html, first).operation, first)
  assert.notEqual(prepare('single', { ...html, extra: 'other' }, first).operation.body.idempotency_key, first.body.idempotency_key)
  const ref = prepare('single', { ...draft, source: 'snapshot', extra: id.toUpperCase() }, first).operation
  assert.equal(ref.body.snapshot_ref, id)
  assert(!('html' in ref.body))
  assert.notEqual(ref.body.idempotency_key, first.body.idempotency_key)
  assert.notEqual(prepare('single', { ...draft, address: address + '2' }, op).operation.body.idempotency_key, op.body.idempotency_key)
})

test('invalid references, empty HTML and escaped or UTF-8 payloads over 4 MiB stay local', () => {
  for (const [source, extra] of [['snapshot', 'bad-id'], ['html', '  '], ['html', 'ế'.repeat(1500000)], ['html', '"'.repeat(2100000)]]) {
    assert.equal(prepare('single', { ...draft, source, extra }).field, 'extra')
  }
  for (const mode of ['review', 'support']) {
    assert.deepEqual(prepare(mode, { ...draft, address: id }).operation, { kind: mode, id })
    assert.equal(prepare(mode, draft).field, 'address')
    assert.equal(prepare(mode, { address: '00000000-0000-0000-0000-000000000000' }).field, 'address')
  }
})

test('batch bounds, line errors, distinct keys and exact retries', () => {
  for (const lines of [[], Array(101).fill(address), [address, 'bad']]) {
    assert.equal(prepare('batch', { address: lines.join('\n') }).field, 'address')
  }
  const batch = { address: Array(100).fill(address).join('\r\n') }
  const previous = prepare('batch', batch).operation
  assert.equal(new Set(previous.body.items.map(i => i.idempotency_key)).size, 100)
  assert.deepEqual(prepare('batch', batch, previous).operation, previous)
})

test('only coherent results with a P1, no shadow score and grounded labels are displayable', () => {
  assert(validAssessment(item))
  const e = item.evidence[0]
  const l = item.labels[0]
  for (const patch of [
    { p1: null }, { p1: { score: 1.05, level: 'LOW' } }, { p1: { score: null, level: 'LOW' } },
    { p1: { score: 0, level: 'SAFE' } }, { p2_shadow: .4 }, { trace_id: 'raw' }, { max_turns: 4 },
    { versions: {} }, { coverage: null }, { evidence: [e, e] }, { labels: [null] }, { labels: [l, l] },
    { labels: [{ ...l, score: .1 }] }, { evidence: [{ ...e, excerpt: {} }] },
    { labels: [{ ...l, state: 'SUSPECTED', score: .7, threshold: .2, evidence_ids: ['E04'] }] },
    { evidence: [e, { ...e, id: 'E02', snapshot_id: crypto.randomUUID() }] },
  ]) assert.equal(validAssessment({ ...item, ...patch }), false)
})

function transport(t, respond) {
  const real = globalThis.fetch
  globalThis.location = new URL('https://app.example/')
  t.after(() => { globalThis.fetch = real; delete globalThis.location })
  const requests = []
  globalThis.fetch = async request => {
    requests.push(request)
    return respond(request)
  }
  return requests
}
const trace = fixtures.Error.trace_id
const headers = { 'X-Trace-Id': trace }
const call = (operation = op) => requestAssessment('in-memory', operation, new AbortController().signal)

test('typed requests use bearer, do not cache, separate creation and request traces', async t => {
  const requests = transport(t, () => Response.json(item, { headers }))
  for (const operation of [op, { kind: 'review', id }]) {
    const report = await call(operation)
    assert.equal(report.kind, 'result')
    assert.equal(report.trace, trace)
    assert.equal(report.data.trace_id, item.trace_id)
  }
  assert.equal(requests.length, 2)
  assert.deepEqual(await requests[0].json(), op.body)
  assert.equal(requests[1].method, 'GET')
  assert.equal(new URL(requests[1].url).pathname, '/api/v1/phishing/assessments/' + id)
  for (const req of requests) {
    assert.equal(req.headers.get('Authorization'), 'Bearer in-memory')
    assert.equal(req.cache, 'no-store')
    assert.equal(req.referrerPolicy, 'no-referrer')
    assert.equal(req.credentials, 'omit')
    assert.equal(req.redirect, 'error')
  }
})

test('mixed batches preserve order and reject missing, extra or ambiguous responses', async t => {
  const batch = prepare('batch', { address: address + '\n' + address }).operation
  let results = [{ index: 0, result: item }, { index: 1, error: fixtures.Error }]
  transport(t, () => Response.json({ results }, { headers }))
  assert.deepEqual((await call(batch)).data, results)
  results[1].result = item
  assert.equal((await call(batch)).kind, 'problem')
  results = [results[0], results[0]]
  assert.equal((await call(batch)).kind, 'problem')
  results.pop()
  assert.equal((await call(batch)).kind, 'problem')
})

for (const [status, code, retry] of [
  [401, 'UNAUTHORIZED', false], [403, 'FORBIDDEN', false], [404, 'NOT_FOUND', false],
  [409, 'CONFLICT', false], [409, 'REQUEST_IN_PROGRESS', true], [410, 'DELETED', false],
  [413, 'TOO_LARGE', false], [422, 'INVALID_REQUEST', false], [429, 'RATE_LIMITED', true],
  [500, 'INTERNAL_ERROR', false], [503, 'NOT_READY', true],
]) {
  test(`HTTP ${status} ${code} never leaks arbitrary errors or silently replays`, async t => {
    const requests = transport(t, () => Response.json({
      code, message_vi: 'raw-marker', trace_id: trace, retryable: retry,
    }, { status, headers: { ...headers, 'Retry-After': '2' } }))
    const before = Date.now()
    const result = await call()
    assert.equal(result.kind, 'problem')
    assert.equal(result.trace, trace)
    assert.equal(result.status, status)
    assert.equal(result.retry, retry)
    if (retry) assert(result.waitUntil >= before + 2000)
    assert(!JSON.stringify(result).includes('raw-marker'))
    assert.equal(requests.length, 1)
  })
}

test('lost response, malformed successful reply, absent trace and mismatched ID do not render a score', async t => {
  const cases = [
    () => { throw new Error('raw-marker') },
    () => new Response('<html>raw-marker</html>', { headers }),
    () => Response.json(item),
    () => Response.json({ ...item, assessment_id: crypto.randomUUID() }, { headers }),
    () => Response.json({}, { headers }),
  ]
  const requests = transport(t, () => cases.shift()())
  while (cases.length > 0) {
    const problem = await call({ kind: 'review', id })
    assert.equal(problem.kind, 'problem')
    assert(!problem.message.includes('raw-marker'))
  }
  assert.equal(requests.length, 5)
})

test('trace detail must match the requested ID and committed audit outcome', async t => {
  const request = { kind: 'support', id: trace }
  const valid = { ...fixtures.Trace, trace_id: trace }
  const current = crypto.randomUUID()
  let audit = 'OK'
  let data = valid
  transport(t, () => Response.json(data, { headers: { 'X-Trace-Id': current, 'X-Audit-Result': audit } }))
  assert.deepEqual(await call(request), { kind: 'trace', data, trace: current, audit })
  data = { ...data, trace_id: id }
  assert.equal((await call(request)).kind, 'problem')
  data = { ...valid, stages: [] }
  assert.equal((await call(request)).kind, 'problem')
  audit = 'MISSING'
  assert.deepEqual(await call(request), { kind: 'trace', data, trace: current, audit })
})
