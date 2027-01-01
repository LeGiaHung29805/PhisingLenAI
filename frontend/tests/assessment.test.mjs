import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { masked, prepare, validAddress } from '../src/features/assessment/input.ts'
import { checkedSession, historyApi, validPage, validPreferences } from '../src/services/history.ts'
import { classify, factTopic } from '../src/services/mira.ts'
import { followup, sources, validSafety } from '../src/services/safety.ts'
import { previewChoice } from '../src/services/verification.ts'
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

test('M6 labels follow the frozen extractor and keep lexical fragments opaque', async () => {
  const { signals } = await import('../src/services/xai.ts')
  const order = JSON.parse(readFileSync(new URL('../../src/phisinglenai/features/schema.json', import.meta.url)))
  assert.deepEqual(Object.keys(signals), [...order, 'host_path_ngrams'])
  assert.equal(new Set(Object.values(signals)).size, 63)
})

function explained() {
  const snapshot_id = crypto.randomUUID()
  return {
    ...item, mode: 'B3', status: 'OK', labels: [], rule_hits: ['PASSWORD_FIELD'], rule_evidence: { PASSWORD_FIELD: 'E02' },
    evidence: [
      { id: 'E01', snapshot_id, source: 'URL', excerpt: 'url_length = 18', locator: 'url' },
      { id: 'E02', snapshot_id, source: 'HTML', excerpt: 'password_input_count = 1', locator: 'input[2]' },
    ],
    xai: { version: 'snapshot-xai-v1', class_index: 1, method: 'B3_TREE_SHAP',
      output_space: 'CATBOOST_RAW', base_value: -.4, raw_output: .35, remainder: -.1, snapshot_id },
    attribution: [
      { feature: 'url_length', contribution: .6, evidence_id: 'E01', reason: null },
      { feature: 'external_link_ratio', contribution: .25, evidence_id: null, reason: 'NO_DENOMINATOR' },
    ],
  }
}

test('M6 accepts linked contributions and separate B0 observations including expired snapshots', () => {
  const a = explained()
  assert(validAssessment(a))
  assert(validAssessment({ ...a, snapshot_expired: true }))
  a.attribution[1] = { feature: 'password_input_count', contribution: .25, evidence_id: 'E02', reason: null }
  assert(validAssessment(a))
  delete a.xai
  delete a.attribution
  a.status = 'DEGRADED'
  a.xai_unavailable = 'ADDITIVITY_FAILED'
  assert(validAssessment(a))
  assert(!validAssessment({ ...a, xai_unavailable: 'XAI_TIMEOUT' }))
  assert(validAssessment({ ...a, xai_unavailable: 'XAI_TIMEOUT', evidence: [], rule_evidence: {} }))
})

test('M6 rejects wrong output scale, broken sums, leaked excerpts, missing and forged references', () => {
  for (const change of [
    a => { a.xai.method = 'B1_REFERENCE' }, a => { a.xai.output_space = 'LOGISTIC_MARGIN' },
    a => { a.xai.class_index = 0 }, a => { a.xai.snapshot_id = crypto.randomUUID() },
    a => { a.xai.base_value = NaN }, a => { a.xai.raw_output += .002 },
    a => { a.xai_unavailable = 'XAI_TIMEOUT' }, a => { a.attribution[0].evidence_id = 'E02' },
    a => { a.attribution[1].feature = 'host_path_ngrams' }, a => { a.attribution[1].feature = 'url_length' },
    a => { a.attribution[1].reason = null }, a => { a.attribution.reverse() },
    a => { a.attribution[1].contribution = Infinity }, a => { a.attribution[1].feature = 'private' },
    a => { a.evidence[0].excerpt += '?token=x' }, a => { a.evidence[0].locator = '<script>' },
    a => { a.evidence[0].excerpt = 'url_length = 1e999' }, a => { a.evidence[0].locator = 'input[1]' },
    a => { a.evidence[0].excerpt = 'url_length = 1 (1/2)' }, a => { a.attribution[1].feature = 'path_length' },
    a => { a.evidence[0].source = 'HTML' }, a => { a.rule_evidence.PASSWORD_FIELD = 'E01' },
    a => { a.evidence[1].excerpt = 'password_input_count = 0' }, a => { a.rule_evidence = {} },
    a => { delete a.attribution }, a => { delete a.xai },
  ]) {
    const a = explained()
    change(a)
    assert(!validAssessment(a), String(change))
  }
})

test('M6 verifies B1 logistic output without turning a hash into a cited word', () => {
  const a = explained()
  a.mode = 'B1'
  a.xai.output_space = 'LOGISTIC_MARGIN'
  a.xai.method = 'B1_REFERENCE'
  a.rule_hits = []
  a.rule_evidence = {}
  a.evidence.pop()
  a.attribution[1] = { feature: 'host_path_ngrams', contribution: .25, evidence_id: null, reason: 'HASHED_GROUP' }
  a.p1 = { score: 1 / (1 + Math.exp(-.35)), level: 'MEDIUM' }
  assert(validAssessment(a))
  assert(!validAssessment({ ...a, p1: { score: .6, level: 'MEDIUM' } }))
  a.attribution[1].evidence_id = 'E01'
  assert(!validAssessment(a))
})

test('free text stays local and never becomes an automatically confirmed command', () => {
  for (const [text, candidate] of [['  CÓ Ạ! ', 'YES'], ['KHÔNG.', 'NO'], ['Không   rõ', 'UNKNOWN']]) {
    assert.deepEqual(previewChoice(text.normalize('NFD')), { candidate, confirmed: false })
  }
  for (const text of ['có lẽ không', 'có, OTP 123456', 'không?', 'secret-marker', '']) {
    assert.equal(previewChoice(text), null)
  }
})

test('reloading a session rejects an exposed shadow or inconsistent turns', () => {
  const active = fixtures.Session
  assert(validAssessment({ ...item, session: active }))
  const done = { ...active, state: 'COMPLETED', pending_question_id: null, turn_id: null,
    next_question: null, remaining_turns: 0 }
  assert(validAssessment({ ...item, session: done }))
  for (const patch of [{ p2_shadow: .7 }, { turn_id: null }, { state: 'EXPIRED' }, { session_version: -1 },
    { pending_question_id: null }, { answers: [null] }, { answers: [{ origin: 'AGENT', answer: 'YES' }] }]) {
    assert(!validAssessment({ ...item, session: { ...active, ...patch } }))
  }
})

test('M10 separate opt-in is part of the command identity, even after a lost reply', () => {
  const opted = prepare('single', draft, op, true).operation
  assert.equal(opted.body.include_explanation, true)
  assert.notEqual(opted.body.idempotency_key, op.body.idempotency_key)
  assert.deepEqual(prepare('single', draft, opted, true).operation, opted)
  const no = prepare('single', draft, opted, false).operation
  assert(!no.body.include_explanation)
  assert.notEqual(no.body.idempotency_key, opted.body.idempotency_key)
})

test('M10 history and consent data fail closed on malformed revisions, IDs and duplicate pages', () => {
  const entry = { assessment_id: id, created_at: '2026-01-01T08:22:02Z', level: 'HIGH', mode: 'B3' }
  const page = { items: [entry], next_cursor: null }
  assert(validPage(page))
  assert(!validPage({ ...page, items: [entry, entry] }))
  assert(!validPage({ ...page, next_cursor: 'https://other.example' }))
  for (const patch of [{ level: 'SAFE' }, { mode: 'X' }, { assessment_id: 'x' }, { created_at: 'x' }]) {
    assert(!validPage({ ...page, items: [{ ...entry, ...patch }] }))
  }
  const settings = { invite_verify: true, allow_explain: false, remember_presentation: true,
    contribute_context: false, concise: false, revision: 0 }
  assert(validPreferences(settings))
  for (const patch of [{ allow_explain: 'yes' }, { contribute_context: null }, { revision: -1 }]) {
    assert(!validPreferences({ ...settings, ...patch }))
  }
})

test('M10 rejects invalid advice, forged citations and responses for a different session', () => {
  const done = { ...fixtures.Session, state: 'COMPLETED', pending_question_id: null, turn_id: null,
    next_question: null, remaining_turns: 0, advice_mode: 'GENERAL', advice: 'Hướng dẫn', citations: [] }
  assert.equal(checkedSession(done, item), done)
  assert.throws(() => checkedSession(done, item, crypto.randomUUID()))
  for (const patch of [{ p2_shadow: .4 }, { advice: {} }, { citations: ['E01'] },
    { advice_mode: 'EXPLAIN', citations: ['E59'] }, { advice_mode: 'TEMPLATE', citations: ['https://bad.example'] },
    { advice_mode: 'TEMPLATE', citations: ['CARD:a:b', 'CARD:a:b'] }, { citations: 'E01' }]) {
    assert.throws(() => checkedSession({ ...done, ...patch }, item))
    assert(!validAssessment({ ...item, session: { ...done, ...patch } }))
  }
})

test('M10 request paths, deletion headers, CAS conflicts and acknowledgments stay unambiguous', async t => {
  let response
  const requests = transport(t, () => response)
  const api = historyApi('in-memory', new AbortController().signal)
  response = Response.json({ items: [], next_cursor: null }, { headers })
  await api.list('abc')
  assert.equal(new URL(requests.at(-1).url).searchParams.get('cursor'), 'abc')
  const key = crypto.randomUUID()
  response = Response.json({ deletion_job_id: id }, { status: 202, headers })
  assert.equal(await api.clear(key), id)
  assert.equal(new URL(requests.at(-1).url).searchParams.get('confirm'), 'all')
  response = new Response(null, { status: 204, headers })
  await api.remove(id, key, true)
  assert(requests.at(-1).url.endsWith('/verify/sessions/' + id))
  for (const req of requests.slice(1)) {
    assert.equal(req.method, 'DELETE')
    assert.equal(req.headers.get('Idempotency-Key'), key)
  }
  response = Response.json({ ...fixtures.Error, message_vi: 'private-marker' }, { status: 409, headers })
  await assert.rejects(api.save(fixtures.PreferencePatch), e => e.status === 409 && !e.message.includes('private-marker'))
  assert.equal(requests.length, 4)
  response = Response.json({ feedback_id: id, state: 'REVIEWED' }, { status: 202, headers })
  await assert.rejects(api.feedback(fixtures.Feedback))
  response = Response.json({ feedback_id: id, state: 'PENDING' }, { status: 202, headers })
  assert.equal((await api.feedback(fixtures.Feedback)).feedback_id, id)
})

test('session deletion checks the revision and never retries a stale confirmation', async t => {
  let response
  const requests = transport(t, () => response)
  const api = historyApi('in-memory', new AbortController().signal)
  const session = { session_id: crypto.randomUUID(), session_version: 7 }
  const key = crypto.randomUUID()
  response = Response.json({ revision: 8, replayed: false }, { headers })
  await api.eraseContext(id, session, key)
  assert.equal(requests[0].method, 'DELETE')
  assert(requests[0].url.endsWith('/assessments/' + id + '/sessions/' + session.session_id + '/context'))
  assert.equal(requests[0].headers.get('Idempotency-Key'), key)
  assert.deepEqual(await requests[0].json(), { revision: 7 })
  response = Response.json({ revision: 7, replayed: true }, { headers })
  await assert.rejects(api.eraseContext(id, session, key))
  response = Response.json({}, { status: 409, headers })
  await assert.rejects(api.eraseContext(id, session, key), e => e.status === 409)
  assert.equal(requests.length, 3)
})

test('Mira limits questions to topic codes and scoped evidence IDs', () => {
  assert.deepEqual(classify('Có nên cung cấp mã OTP 123456?'), { intent: 'OTP' })
  assert.deepEqual(classify('Tôi lỡ đọc rồi thì sao?', 'OTP'), { intent: 'LEAK' })
  assert.deepEqual(classify('toi chua chuyen tien coc', 'JOB'), { intent: 'JOB' })
  assert.deepEqual(classify('Toi da chuyen tien roi thi sao?', 'JOB'), { intent: 'PAID' })
  assert.deepEqual(classify('E01 là gì?'), { intent: 'EVIDENCE' })
  assert.deepEqual(classify('e01 là gì?', undefined, true), { intent: 'EVIDENCE', evidence_id: 'E01' })
  assert.deepEqual(classify('Xem https://example.invalid/foo?private=marker'), { intent: 'LINK' })
  assert.deepEqual(classify('Hôm nay thời tiết ra sao?'), { intent: 'UNKNOWN' })
})

test('Mira distinguishes self-declarations from questions before local review', () => {
  assert.equal(factTopic('Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.'), 'JOB')
  assert.equal(factTopic('Tôi mới thấy tiền trên sàn giao dịch.'), 'INVEST')
  assert.equal(factTopic('Tôi chưa cho họ điều khiển thiết bị.'), 'RECOVERY')
  assert.equal(factTopic('Tôi chưa nộp cọc thì sao?'), undefined)
  assert.equal(factTopic('Nếu tôi chuyển tiền cọc'), undefined)
  assert.equal(factTopic('Tôi đã lộ OTP', 'JOB'), undefined)
})

test('contextual safety renders allowlisted references and usable follow-up questions', () => {
  const plan = {title:'t', now:'a', verify:'v', prevent:'p', condition:'if', recovery:'b', source:'otp'}
  assert(validSafety(plan))
  assert(validAssessment({...item, safety:plan}))
  assert(!validAssessment({...item, safety:{...plan, now:[]}}))
  assert(!validSafety({...plan, source:'constructor'}))
  assert(!validSafety({...plan, source:'https://example.invalid'}))
  for (const [source, [, url]] of Object.entries(sources)) {
    assert(url.startsWith('https://'))
    assert.notEqual(classify(followup({...plan, source})).intent, 'UNKNOWN')
  }
  assert.equal(classify(followup(plan)).intent, 'LEAK')
  assert.equal(classify(followup({...plan,source:'pressure'})).intent, 'TRANSFER')
  assert.equal(classify(followup({...plan,source:'device'})).intent, 'DEVICE')
})
