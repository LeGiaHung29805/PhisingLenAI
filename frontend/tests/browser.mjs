import { strict as assert } from 'node:assert'
import { writeFile } from 'node:fs/promises'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import { chromium, firefox } from 'playwright'

const [, , origin, output] = process.argv
const base = '/api/v1/phishing'
const analyze = base + '/analyze'
const support = '/api/v1/admin/monitoring/traces/'
const url = 'https://parcel.example/path?token=secret-marker'
const html = '<form><input type="password"><p>secret-marker</p></form>'
const records = []
const failures = []
const axePath = createRequire(import.meta.url).resolve('axe-core/axe.min.js')
const button = (page, name) => page.getByRole('button', { name, exact: true })
const heading = (page, name) => page.getByRole('heading', { name, exact: true }).waitFor()
const address = page => page.locator('#address')
const body = page => page.locator('body').innerText()
const at = path => r => new URL(r.url()).pathname === path
const screens = []

async function actor(browser, who, width = 1440) {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true, viewport: { width, height: 900 }, reducedMotion: 'reduce',
  })
  await context.addCookies([{ name: 'fixture', value: who, url: origin + '/oidc/authorize', secure: true, httpOnly: true }])
  const page = await context.newPage()
  page.setDefaultTimeout(8000)
  page.on('pageerror', error => failures.push(error.name))
  page.on('console', msg => {
    if (/secret-marker|parcel\.example|Bearer |code_verifier/.test(msg.text())) failures.push('unmasked log')
  })
  await page.route('**/*', route => {
    if (new URL(route.request().url()).origin === origin) return route.continue()
    failures.push('unexpected network')
    return route.abort()
  })
  return page
}

async function login(page, path = '') {
  await page.goto(origin + '/' + path)
  await button(page, 'Đăng nhập để tiếp tục').click()
  await button(page, 'Đăng xuất').waitFor()
  assert.equal(new URL(page.url()).search, '')
}

async function checkStorage(page) {
  const clean = await page.evaluate(() => [localStorage, sessionStorage].every(store => store.length === 0))
  assert(clean, 'No user data, token or residual PKCE state expected')
}

async function capture(page, name, audit = true) {
  await page.evaluate(() => document.fonts.ready)
  const size = await page.evaluate(() => [document.documentElement.scrollWidth, innerWidth])
  assert(size[0] <= size[1] + 1, `${name} overflow ${size}`)
  assert(!/secret-marker|parcel\.example|Bearer /.test(await body(page)), 'private data in screenshot')
  await checkStorage(page)
  await page.screenshot({ path: join(output, name + '.png'), fullPage: true, animations: 'disabled' })
  if (audit) {
    await page.addScriptTag({ path: axePath })
    const violations = await page.evaluate(async () => {
      const report = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] },
      })
      return report.violations.map(v => [v.id, v.nodes.map(n => n.target)])
    })
    if (violations.length) failures.push([name, violations])
  }
  screens.push({ name, width: size[1], axe: audit })
}

async function control(page, scenario) {
  const r = await page.request.post(origin + '/_lab/' + scenario)
  assert.equal(r.status(), 204)
}

async function record(page, action, response, status) {
  assert.equal(response.status(), status, action)
  const headers = response.headers()
  const trace = headers['x-trace-id']
  assert.match(trace, /^[\da-f-]{36}$/)
  assert.equal(headers['cache-control'], 'no-store')
  assert(!records.some(item => item.trace === trace))
  const json = await response.json()
  assert(!/secret-marker|parcel\.example|Bearer |data_redacted/.test(JSON.stringify(json)), action + ' leaked data')
  if (status >= 400) assert.equal(json.trace_id, trace)
  const counts = await (await page.request.get(origin + '/_lab/counts')).json()
  const details = json.assessment_id ? {
    assessment: json.assessment_id, root: json.trace_id, p1: json.p1, mode: json.mode, coverage: json.coverage,
    evidence: json.evidence.map(e => e.id), snapshot: json.evidence[0]?.snapshot_id,
  } : json.stages ? { target: json.trace_id, audit: headers['x-audit-result'], stages: json.stages.map(s => [s.stage, s.status]) }
    : json.results ? { items: json.results.map(r => r.result?.assessment_id ?? r.error?.code) } : { code: json.code }
  records.push({ action, status, trace, worker: headers['x-test-worker'], ...details, counts })
  return json
}

async function act(page, action, path, status, trigger) {
  const [response] = await Promise.all([page.waitForResponse(at(path)), trigger()])
  return record(page, action, response, status)
}

async function single(page, withHtml = false) {
  await address(page).fill(url)
  if (withHtml) {
    await page.getByText('HTML', { exact: true }).click()
    await page.locator('#extra').fill(html)
  }
}

async function lostResponse(page) {
  await page.goto(origin)
  await button(page, 'Đăng nhập để tiếp tục').waitFor()
  await capture(page, '01-login')
  await page.keyboard.press('Tab')
  assert(await page.locator('.skip').evaluate(node => node === document.activeElement))
  await page.keyboard.press('Enter')
  await button(page, 'Hướng dẫn').click()
  await page.getByRole('dialog').waitFor()
  await page.keyboard.press('Escape')
  await button(page, 'Đăng nhập để tiếp tục').click()
  await address(page).waitFor()
  await capture(page, '02-empty')
  assert(await button(page, 'Kiểm tra').isDisabled())
  await address(page).fill('https://user@invalid.example')
  await page.keyboard.press('Enter')
  await page.locator('#field-error').waitFor()
  assert(await address(page).evaluate(node => node === document.activeElement))
  await address(page).fill(url)
  await page.keyboard.press('Tab')
  assert(!(await address(page).inputValue()).includes('secret-marker'))
  await page.getByRole('radio', { name: 'Chỉ URL' }).focus()
  await page.keyboard.press('ArrowRight')
  await page.keyboard.press('Tab')
  assert(await page.locator('#extra').evaluate(node => node === document.activeElement))
  await page.keyboard.insertText(html)
  await page.keyboard.press('Tab')
  assert(await button(page, 'Kiểm tra').evaluate(node => node === document.activeElement))

  let release, started
  const hold = new Promise(resolve => { release = resolve })
  const sent = new Promise(resolve => { started = resolve })
  let first, count = 0, original
  await page.route('**' + analyze, async route => {
    count++
    started()
    await hold
    original = route.request().postData()
    const response = await route.fetch()
    first = await record(page, 'A_LOST', response, 200)
    await route.abort('failed')
  })
  await page.keyboard.press('Enter')
  await sent
  const submit = page.locator('.entry button[type=submit]')
  assert(await submit.isDisabled())
  await submit.evaluate(node => { node.click(); node.form.requestSubmit() })
  await heading(page, 'Đang kiểm tra…')
  release()
  await button(page, 'Thử lại').waitFor()
  assert.equal(count, 1)
  await page.unroute('**' + analyze)
  let replay
  await page.route('**' + analyze, async route => {
    assert(route.request().postData() === original, 'retry body or key changed')
    const received = await route.fetch()
    replay = await record(page, 'A_RETRY', received, 200)
    const changed = await route.fetch({ postData: { ...JSON.parse(original), url: url + '2' } })
    await record(page, 'A_CONFLICT', changed, 409)
    await route.fulfill({ response: received })
  }, { times: 1 })
  await Promise.all([page.waitForResponse(at(analyze)), button(page, 'Thử lại').click()])
  assert.deepEqual(replay, first)
  assert.equal(replay.mode, 'B3')
  assert.deepEqual(replay.evidence.map(e => e.id), ['E01', 'E02'])
  assert.deepEqual(replay.evidence.map(e => e.source), ['URL', 'HTML'])
  assert.equal(replay.labels[2].state, 'ABSTAIN')
  assert.equal(replay.labels[2].score, null)
  assert.equal(new Set(replay.evidence.map(e => e.snapshot_id)).size, 1)
  await heading(page, 'Rủi ro trung bình')
  await capture(page, '03-result')
  await page.locator('.risk-why summary').click()
  const text = await body(page)
  for (const id of [first.trace_id, records.find(r => r.action === 'A_RETRY').trace, first.assessment_id, first.evidence[0].snapshot_id]) {
    assert(!text.includes(id))
  }
  assert(!/Điểm P1|E01|E02|Dưới ngưỡng|Chưa đủ căn cứ|Thông tin kỹ thuật|Dấu hiệu dự đoán|byte|tên máy chủ/i.test(text))
  assert(text.includes('Việc nên làm'))
  await capture(page, '04-evidence')
  const read = await act(page, 'A_RELOAD', base + '/assessments/' + first.assessment_id, 200, () => page.reload())
  assert.deepEqual(read, first)
  await heading(page, 'Rủi ro trung bình')
  return first
}

async function main() {
  const browser = await chromium.launch()
  try {
    const a = await actor(browser, 'a')
    const first = await lostResponse(a)
    await allScenarios(a, browser, first)
    await control(a, 'full')
    await control(a, 'history')
    await historyJourney(await actor(browser, 'desktop'), 'desktop')
    const mobile = await firefox.launch()
    try {
      await historyJourney(await actor(mobile, 'mobile', 360), 'mobile')
    } finally {
      await mobile.close()
    }
    assert.deepEqual(failures, [])
  } finally {
    await browser.close()
  }
}

// Exercise the display guard with controlled reads after the genuine API round trip.
async function checkXaiFallback(page, original, width) {
  const readPath = base + '/assessments/' + original.assessment_id
  async function show(data) {
    await page.route('**' + readPath, route => route.fulfill({
      status: 200, headers: { 'X-Trace-Id': crypto.randomUUID(), 'Cache-Control': 'no-store' }, json: data,
    }), { times: 1 })
    await page.reload()
  }
  const failed = { ...original, status: 'DEGRADED', xai_unavailable: 'ADDITIVITY_FAILED', snapshot_expired: true }
  delete failed.xai
  delete failed.attribution
  await show(failed)
  await page.locator('.risk-summary').waitFor()
  if (failed.p1.level !== 'LOW') {
    await page.locator('.risk-why summary').click()
    assert((await body(page)).includes('Bản chụp đã hết hạn'))
  }
  assert(await page.locator('.risk-summary').count() && !await page.locator('.signals').count())
  await capture(page, 'observations-only-' + width)
  await show({ ...original, xai: { ...original.xai, snapshot_id: crypto.randomUUID() } })
  await page.getByText('Phản hồi không hợp lệ.', { exact: false }).waitFor()
  assert(!await page.locator('.risk-summary, .signals, .findings').count())
  await checkStorage(page)
}

// Optional local 016 measurement. Include browser interaction, TLS, two API workers,
// authentication, PostgreSQL, XAI and the visible React report. Each run has a new key.
const timings = []
async function timeChart(page, mode, width) {
  for (let i = 0; i < 10; i++) {
    await single(page, mode === 'B3')
    const response = page.waitForResponse(at(analyze))
    const start = performance.now()
    await button(page, 'Kiểm tra').click()
    const reply = await response
    assert.equal(reply.status(), 200)
    const data = await reply.json()
    await page.locator('.risk-summary h2').waitFor()
    const elapsed = performance.now() - start
    assert(data.xai && data.mode === mode && data.versions.bundle === 'run016-' + mode)
    assert(!/secret-marker|parcel\.example/.test(JSON.stringify(data)))
    timings.push({ mode, width, ms: Math.round(elapsed) })
    await button(page, 'Kiểm tra mới').click()
  }
}

async function realModels() {
  for (const [engine, width] of [[chromium, 1440], [firefox, 390]]) {
    const browser = await engine.launch()
    try {
      const page = await actor(browser, 'a', width)
      await login(page)
      for (const mode of ['B1', 'B3']) {
        if (mode === 'B3') await button(page, 'Kiểm tra mới').click()
        if (process.env.M5_REPLAY_ROOT && process.env.M6_TIMING === '1') await timeChart(page, mode, width)
        await single(page, mode === 'B3')
        const data = await act(page, mode, analyze, 200, () => button(page, 'Kiểm tra').click())
        assert.equal(data.mode, mode)
        assert(data.versions.bundle.startsWith((process.env.M5_REPLAY_ROOT ? 'run016-' : 'fixture-') + mode))
        assert.equal(data.status, 'OK')
        assert(data.labels.every(item => item.state === 'ABSTAIN' && item.score === null))
        const panel = page.locator('.risk-summary')
        const low = data.p1.level === 'LOW'
        await panel.waitFor()
        if (!low) await panel.locator('.risk-why summary').click()
        assert(data.attribution.length && data.xai)
        for (const t of data.attribution) {
          if (t.evidence_id) assert(data.evidence.some(e => e.id === t.evidence_id))
          else assert(t.reason)
        }
        const text = await panel.innerText()
        assert(!/secret-marker|parcel\.example|Bearer |Điểm|E01|byte|Dưới ngưỡng/.test(text))
        assert(!text.includes(data.xai.output_space) && !text.includes(data.versions.bundle))
        assert(!text.includes(data.coverage.reason) && !text.includes(data.evidence[0].snapshot_id))
        if (mode === 'B3' && !low) {
          assert(data.rule_evidence.PASSWORD_FIELD)
          assert(text.includes('ô nhập mật khẩu'))
        }
        await page.evaluate(() => document.fonts.ready)
        await panel.screenshot({ path: join(output, 'chart-' + mode + '-' + width + '.png'), animations: 'disabled' })
        await capture(page, 'real-' + mode + '-' + width)
        const read = await act(page, 'read-' + mode, base + '/assessments/' + data.assessment_id,
          200, () => page.reload())
        assert.deepEqual(data, read)
        await page.locator('.risk-summary h2').waitFor()
        assert.equal(await page.locator('.risk-summary h2').count(), 1)
        if (mode === 'B3') await checkXaiFallback(page, data, width)
      }
    } finally {
      await browser.close()
    }
  }
  assert.deepEqual(failures, [])
}

if (process.env.M11_ADMIN_DRILL) {
  const { adminScenarios } = await import('./admin.browser.mjs')
  await adminScenarios({ actor, login, capture, heading, button, failures, body, at, origin, control })
} else if (process.env.M5_REPLAY_ROOT || process.env.M6_TEST_MODELS === '1') await realModels()
else await main()
await writeFile(join(output, 'browser.json'), JSON.stringify({ records, screens, timings }, null, 2))

async function isolate(page, first) {
  await login(page)
  await capture(page, '05-mobile')
  await button(page, 'Xem lại').click()
  await address(page).fill(first.assessment_id)
  const failed = await act(page, 'B_DENIED', base + '/assessments/' + first.assessment_id, 404,
    () => button(page, 'Xem kết quả').click())
  await page.getByText(failed.trace_id).waitFor()
  assert(!(await body(page)).includes(first.trace_id))
  assert(!await page.locator('.risk-summary').count())
  await capture(page, '06-denied')
  await button(page, 'Một URL').click()
  await single(page)
  const own = await act(page, 'B_OWN', analyze, 200, () => button(page, 'Kiểm tra').click())
  await heading(page, 'Rủi ro trung bình')
  assert.notEqual(own.assessment_id, first.assessment_id)
  assert.equal(own.coverage.reason, 'URL_ONLY')
  assert((await page.locator('.risk-reason').innerText()).length > 20)
  await capture(page, '07-mobile-result')
  return own
}

async function unavailable(page) {
  await control(page, 'url')
  await button(page, 'Kiểm tra mới').click()
  await single(page, true)
  const partial = await act(page, 'A_FALLBACK', analyze, 200, () => button(page, 'Kiểm tra').click())
  assert.equal(partial.mode, 'B1')
  assert.equal(partial.status, 'DEGRADED')
  assert.equal(partial.coverage.reason, 'B3_UNAVAILABLE')
  await page.locator('.risk-limit').waitFor()
  assert((await body(page)).includes('chỉ kiểm tra địa chỉ liên kết'))
  await capture(page, '08-fallback')
  await control(page, 'off')
  await button(page, 'Kiểm tra mới').click()
  await single(page, true)
  const error = await act(page, 'A_UNAVAILABLE', analyze, 503, () => button(page, 'Kiểm tra').click())
  await page.getByText('Phân tích chưa sẵn sàng', { exact: true }).waitFor()
  await page.getByText(error.trace_id).waitFor()
  assert(!await page.locator('.risk-summary').count())
  // Never capture a form that contains the raw HTML or a sensitive URL.
  await page.locator('.placeholder.problem').screenshot({ path: join(output, '09-unavailable.png') })
  await checkStorage(page)
  return error.trace_id
}

async function lookup(page, trace, status, label) {
  await page.getByLabel('Mã phiếu truy cập').fill(process.env.M11_TEST_TICKET)
  await address(page).fill(trace)
  const data = await act(page, label, support + trace, status, () => button(page, 'Tra cứu').click())
  if (status === 200) await heading(page, 'Chi tiết truy vết')
  else await page.getByText(data.trace_id, { exact: true }).waitFor()
  return data
}

async function diagnostics(a, b, staff, failure) {
  await login(staff, '#/support')
  const detail = await lookup(staff, failure, 200, 'SUPPORT_READ')
  assert(detail.stages.some(s => s.stage === 'bundle_selected' && s.status === 'ERROR'))
  assert((await body(staff)).includes(records.at(-1).trace))
  assert((await body(staff)).includes('TRACE_READ · OK'))
  await capture(staff, '10-trace')
  await b.goto(origin + '/#/support')
  await heading(b, 'Tra cứu mã truy vết')
  await lookup(b, failure, 403, 'B_FORBIDDEN')
  assert(!(await body(b)).includes('bundle_selected'))
  await control(a, 'collector-off')
  const missing = await act(a, 'A_NO_COLLECTOR', analyze, 503, () => button(a, 'Thử lại').click())
  await a.getByText(missing.trace_id).waitFor()
  await control(a, 'collector-on')
  await button(staff, 'Tra mã khác').click()
  const data = await lookup(staff, missing.trace_id, 200, 'SUPPORT_MISSING')
  assert.deepEqual(data.stages, [])
  assert((await body(staff)).includes('Thiếu dữ liệu truy vết'))
  assert((await body(staff)).includes('TRACE_READ · MISSING'))
  await capture(staff, '11-missing')
  await control(a, 'full')
}

async function allScenarios(a, browser, first) {
  const second = await firefox.launch()
  try {
    const b = await actor(second, 'b', 360)
    const own = await isolate(b, first)
    const failure = await unavailable(a)
    const staff = await actor(browser, 'support', 1024)
    await diagnostics(a, b, staff, failure)
    await extraCases(a, first, own)
    await errorsAndExpiry(a, own)
  } finally {
    await second.close()
  }
}

async function extraCases(a, first, own) {
  await act(a, 'A_RECOVER', analyze, 200, () => button(a, 'Thử lại').click())
  await a.getByText('Sẵn sàng phân tích', { exact: true }).waitFor()
  await heading(a, 'Rủi ro trung bình')
  await button(a, 'Kiểm tra mới').click()
  await a.setViewportSize({ width: 390, height: 844 })
  await address(a).fill(url)
  await a.getByText('Mã bản chụp', { exact: true }).click()
  await a.locator('#extra').fill(first.evidence[0].snapshot_id)
  const ref = await act(a, 'A_SNAPSHOT', analyze, 200, () => button(a, 'Kiểm tra').click())
  assert.equal(ref.coverage.source, 'SNAPSHOT_REF')
  assert.equal(ref.mode, 'B3')
  await heading(a, 'Rủi ro trung bình')
  await button(a, 'Kiểm tra mới').click()
  await button(a, 'Danh sách').click()
  await address(a).fill([url, 'https://faß.example/', 'https://second.example/'].join('\n'))
  const batch = await act(a, 'A_BATCH', analyze + '/batch', 200, () => button(a, 'Kiểm tra danh sách').click())
  assert.equal(batch.results.length, 3)
  assert(batch.results[0].result && batch.results[2].result)
  assert.equal(batch.results[1].error.code, 'INVALID_REQUEST')
  await heading(a, 'Kết quả theo danh sách')
  await a.locator('.batch > details > summary').nth(1).click()
  assert(!(await body(a)).includes(batch.results[1].error.trace_id))
  await capture(a, '12-batch')
  await button(a, 'Kiểm tra mới').click()
  await control(a, 'no-evidence')
  await single(a)
  await act(a, 'A_NO_EVIDENCE', analyze, 200, () => button(a, 'Kiểm tra').click())
  await a.locator('.risk-summary h2').waitFor()
  await capture(a, '13-no-evidence')
  await control(a, 'evidence')

  for (const [score, label] of [
    [.3499, 'thấp'], [.35, 'trung bình'], [.6499, 'trung bình'],
    [.65, 'cao'], [.8499, 'cao'], [.85, 'rất cao'],
  ]) {
    await control(a, 'score-' + score)
    await button(a, 'Kiểm tra mới').click()
    await single(a)
    await act(a, 'P1_' + score, analyze, 200, () => button(a, 'Kiểm tra').click())
    await heading(a, 'Rủi ro ' + label)
    assert(!(await a.locator('.risk-summary').innerText()).includes(String(score).replace('.', ',')))
    assert.equal(await a.locator('.mira-case').count(), score < .35 ? 0 : 1)
    if (score < .35) {
      assert.equal(await a.locator('.mc-form,.risk-why').count(), 0)
      await capture(a, 'risk-low')
    }
    if (score === .85) await capture(a, '14-critical')
  }

  // A new login for B in A's browser must never show A's previous result or pending response.
  await button(a, 'Kiểm tra mới').click()
  await button(a, 'Xem lại').click()
  await address(a).fill(first.assessment_id)
  const readPath = base + '/assessments/' + first.assessment_id
  let resume, pending
  const hold = new Promise(resolve => { resume = resolve })
  const started = new Promise(resolve => { pending = resolve })
  await a.route('**' + readPath, async route => {
    const response = await route.fetch()
    await record(a, 'A_IN_FLIGHT', response, 200)
    pending()
    await hold
    await route.fulfill({ response })
  }, { times: 1 })
  await button(a, 'Xem kết quả').click()
  await started
  await button(a, 'Đăng xuất').click()
  await button(a, 'Đăng nhập để tiếp tục').waitFor()
  assert.equal(new URL(a.url()).hash, '')
  resume()
  await a.context().addCookies([{ name: 'fixture', value: 'b', url: origin + '/oidc/authorize', secure: true, httpOnly: true }])
  await button(a, 'Đăng nhập để tiếp tục').click()
  await heading(a, 'Chưa có kết quả')
  await a.locator('.placeholder .mira[data-pose="idle"]').waitFor()
  assert.equal(await address(a).inputValue(), '')
  await checkStorage(a)
  await button(a, 'Xem lại').click()
  await address(a).fill(first.assessment_id)
  await act(a, 'SWITCH_DENIED', readPath, 404, () => button(a, 'Xem kết quả').click())
  await heading(a, 'Chưa thể tra cứu')
  assert(!(await body(a)).includes(first.trace_id))
  await address(a).fill(own.assessment_id)
  const fixtureRequest = a.waitForRequest(r => new URL(r.url()).pathname === base + '/assessments/' + own.assessment_id)
  await act(a, 'SWITCH_OWN', base + '/assessments/' + own.assessment_id, 200, () => button(a, 'Xem kết quả').click())
  await heading(a, 'Rủi ro trung bình')
  assert(!(await body(a)).includes(first.assessment_id))
  await verification(a, own, await (await fixtureRequest).headerValue('authorization'))
  await checkStorage(a)
}

// Transport faults are injected in the browser only. The final 401 comes from FastAPI.
async function errorsAndExpiry(page, own) {
  await button(page, 'Kiểm tra mới').click()
  await single(page)
  const id = '44a219a5-fe93-4b74-ac71-f6dba00ce5b9'
  let calls = 0
  await page.route('**' + analyze, route => {
    calls++
    return route.fulfill({
      status: 429, headers: { 'Retry-After': '2', 'X-Trace-Id': id },
      json: { code: 'RATE_LIMITED', message_vi: 'secret-marker', trace_id: id, retryable: true },
    })
  }, { times: 1 })
  await button(page, 'Kiểm tra').click()
  await page.getByText(id).waitFor()
  assert(await page.locator('.placeholder button.secondary').isDisabled())
  assert(await page.locator('.entry button[type=submit]').isDisabled())
  assert(!(await body(page)).includes('secret-marker'))
  await button(page, 'Thử lại').waitFor()
  assert.equal(calls, 1)
  await page.route('**' + analyze, route => route.fulfill({
    status: 200, headers: { 'X-Trace-Id': id }, json: { ...own, p2_shadow: 0.1 },
  }), { times: 1 })
  await button(page, 'Thử lại').click()
  await page.getByText('Phản hồi không hợp lệ.', { exact: false }).waitFor()
  assert(!await page.locator('.risk-summary').count())
  await page.route('**' + analyze, route => {
    const headers = route.request().headers()
    delete headers.authorization
    return route.continue({ headers })
  }, { times: 1 })
  const error = await act(page, 'EXPIRED', analyze, 401, () => button(page, 'Thử lại').click())
  await button(page, 'Đăng nhập để tiếp tục').waitFor()
  assert((await body(page)).includes(error.trace_id))
  assert(!await address(page).count())
  assert(!new URL(page.url()).hash)
  await checkStorage(page)
  await page.goto(origin + '/?access_token=secret-marker#access_token=secret-marker')
  await button(page, 'Đăng nhập để tiếp tục').waitFor()
  assert.equal(page.url(), origin + '/')
  assert(!await address(page).count())
  await checkStorage(page)
}

// M7 API exercise using only the synthetic OIDC fixture in memory. The React page
// reloads the real assessment after the losing tab gets 409. The full UI is M10.
async function verification(page, original, authorization) {
  const other = await page.context().newPage()
  const id = () => crypto.randomUUID()
  const call = (tab, path, body, method = 'POST') => tab.evaluate(async args => {
    const response = await fetch(args.path, {
      method: args.method, credentials: 'omit', redirect: 'error', cache: 'no-store',
      headers: { authorization: args.authorization, 'content-type': 'application/json',
        'idempotency-key': args.key },
      body: JSON.stringify(args.body),
    })
    return { status: response.status, worker: response.headers.get('x-test-worker'),
      result: response.status === 204 ? null : await response.json() }
  }, { path, method, authorization, body, key: id() })
  try {
    await other.goto(origin)
    const readPath = base + '/assessments/' + original.assessment_id
    const start = { assessment_id: original.assessment_id, idempotency_key: id() }
    const first = await call(page, base + '/verify/start', start)
    const resumed = await call(other, base + '/verify/start', start)
    assert.equal(first.status, 200)
    assert.notEqual(first.worker, resumed.worker)
    assert.deepEqual(first.result, resumed.result)
    const session = first.result
    const path = readPath + '/sessions/' + session.session_id + '/context'
    const preview = await call(page, path + '/proposals', { revision: 0, object_key: 'A',
      topic: 'CHAT', code: 'PENDING', idempotency_key: id() })
    assert.equal(preview.status, 201)
    const confirmed = await call(page, path + '/confirm', { revision: 0,
      proposal_id: preview.result.proposal_id, request_id: id() })
    assert.deepEqual(confirmed.result, { revision: 1, replayed: false })
    const answer = { session_id: session.session_id, session_version: 1, question_id: session.pending_question_id }
    const replies = await Promise.all([page, other].map((tab, i) => call(tab, base + '/verify/answer',
      { ...answer, answer: i ? 'UNKNOWN' : 'NO', idempotency_key: id() })))
    assert.deepEqual(replies.map(r => r.status).sort(), [200, 409])
    assert.notEqual(replies[0].worker, replies[1].worker)
    const { session: latest, ...result } = await act(page, 'M7_RELOAD', readPath, 200, () => page.reload())
    assert.deepEqual(result, original)
    assert.deepEqual(latest, replies.find(r => r.status === 200).result)
    assert.equal(latest.session_version, 2)
    assert.equal(latest.p2_shadow, null)
    assert.equal(latest.state, 'COMPLETED')
    await heading(page, 'Rủi ro trung bình')
    const removed = await call(page, base + '/verify/sessions/' + session.session_id, undefined, 'DELETE')
    assert.equal(removed.status, 204)
    assert.deepEqual((await call(other, readPath, undefined, 'GET')).result, { ...original, verification_closed: true })
    await checkStorage(other)
  } finally {
    await other.close()
  }
}

async function historyJourney(page, role) {
  const link = name => page.getByRole('link', { name, exact: true })
  const click = name => button(page, name).click()
  const answerPath = base + '/verify/answer'
  const seen = []
  page.on('request', request => {
    if (at(answerPath)(request)) seen.push(request.postDataJSON())
  })
  await login(page)
  await link('Lịch sử').click()
  await heading(page, 'Chưa có lượt kiểm tra')
  await link('Tùy chọn').click()
  const toggle = async name => {
    const widget = page.getByRole('switch', { name })
    await widget.waitFor()
    const before = await widget.getAttribute('aria-checked')
    await widget.click()
    await page.locator('[role=switch][aria-checked="' + (before === 'false') + '"]').and(widget).waitFor()
  }
  await toggle('Cho phép diễn giải bên ngoài')
  await toggle('Ghi nhớ cách trình bày')
  await capture(page, 'm10-settings-' + role)
  assert.equal(await page.getByRole('switch', { name: 'Đóng góp dữ kiện' }).getAttribute('aria-checked'), 'false')
  await link('Kiểm tra liên kết').click()
  await single(page, true)
  await page.getByRole('checkbox').check()
  const sent = page.waitForRequest(at(analyze))
  await click('Kiểm tra')
  assert.equal((await sent).postDataJSON().include_explanation, true)
  await heading(page, 'Rủi ro trung bình')
  const assessment = new URL(page.url()).hash.split('/').at(-1)
  const p1 = await page.locator('.risk-summary h2').innerText()
  await page.locator('.mira-guide button.secondary').click()
  await page.locator('.risk-why[open] summary:focus').waitFor()
  assert.equal(await page.locator('.risk-summary h2').innerText(), p1)
  await click('Bắt đầu xác minh')
  await page.locator('.mira-guide .mira[data-pose="clarifying"]').waitFor()
  const q1 = 'Người gửi có thúc giục bạn làm ngay không?'
  const q2 = 'Người gửi liên kết có phải người lạ không?'
  await heading(page, q1)
  await page.locator('.mira-options small').filter({hasText: 'khóa tài khoản'}).waitFor()
  const continuous = await page.locator('.mira-guide canvas').elementHandle()
  await capture(page, 'risk-medium-' + role)
  await page.getByText('Nhập câu trả lời ngắn').click()
  const input = page.getByPlaceholder('Ví dụ, tôi không biết')
  await input.fill('Mã bí mật 123456')
  assert(await button(page, 'Xác nhận').isDisabled())
  await input.fill('Có ạ')
  assert(await button(page, 'Xác nhận').isEnabled())
  const radios = page.getByRole('radiogroup', { name: 'Chọn một câu trả lời' }).getByRole('radio')
  assert.equal(await radios.count(), 5)
  await radios.first().check()
  await page.keyboard.press('ArrowDown')
  assert(await radios.nth(1).isChecked())
  assert.equal(await input.inputValue(), '')
  assert.equal(seen.length, 0)
  await capture(page, 'm10-confirm-' + role)
  const avatar = page.locator('.mira-guide .mira')
  assert.equal(await avatar.locator('button').count(), 0)
  await page.emulateMedia({ reducedMotion: 'no-preference' })
  const canvas = avatar.locator('canvas')
  await avatar.evaluate(el => el.scrollIntoView({block: 'center'}))
  await button(page, 'Tạm dừng hoạt ảnh Mira').waitFor().catch(async error => {
    console.error('motion', await avatar.evaluate(el => [el.offsetWidth, el.dataset.animated,
      matchMedia('(prefers-reduced-motion: reduce)').matches, document.visibilityState]))
    throw error
  })
  const snapshot = () => canvas.evaluate(n => n.toDataURL())
  const initialFrame = await snapshot()
  await page.waitForFunction(previous =>
    document.querySelector('.mira-guide canvas').toDataURL() !== previous, initialFrame)
  await button(page, 'Tạm dừng hoạt ảnh Mira').click()
  await button(page, 'Tiếp tục hoạt ảnh Mira').waitFor()
  const pausedFrame = await snapshot()
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))
  assert.equal(await snapshot(), pausedFrame)
  await button(page, 'Tiếp tục hoạt ảnh Mira').click()
  await page.waitForFunction(previous =>
    document.querySelector('.mira-guide canvas').toDataURL() !== previous, pausedFrame)
  await page.locator('.mira-panel').screenshot({ path: join(output, 'mira-five-' + role + '.png') })
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await canvas.waitFor({ state: 'hidden' })
  assert(await radios.nth(1).isChecked())
  await radios.first().check()
  await heading(page, 'Rủi ro trung bình')
  await page.route('**' + answerPath, async route => {
    const lost = await route.fetch()
    assert.equal(lost.status(), 200)
    await route.abort('failed')
  }, { times: 1 })
  await click('Xác nhận')
  await click('Thử lại yêu cầu')
  await heading(page, q2)
  assert.equal(seen.length, 2)
  assert.deepEqual(seen[0], seen[1])
  assert(!JSON.stringify(seen).includes('123456') && !JSON.stringify(seen).includes('Có ạ'))
  assert.equal(seen[0].answer, 'YES')
  assert.equal(seen[0].option_code, 'CTX_R01_THREAT')
  await heading(page, 'Rủi ro cao')
  await page.locator('.risk-reason').filter({ hasText: /đe dọa/ }).waitFor()
  assert(await continuous.evaluate(el => el === document.querySelector('.mira-guide canvas')))
  await page.locator('.mira-options small').filter({hasText:'dọa khóa tài khoản'}).waitFor()
  await capture(page, 'risk-raised-' + role)
  // This legacy UI fixture has no managed knowledge document. Inject only the
  // public current-version response. PostgreSQL changes are exercised in M12.
  await page.route('**' + base + '/releases/current', route => route.fulfill({
    json: { release: 'KB13', question_version: 'Q13', published_at: '2026-12-01T00:00:00Z', notice: null },
  }), { times: 1 })
  await page.reload()
  await heading(page, q2)
  const notice = page.locator('.version-notice')
  await notice.waitFor()
  assert.match(await notice.ariaSnapshot(), /Đã có hướng dẫn mới/)
  await heading(page, 'Rủi ro cao')
  assert.equal(seen.length, 2)
  await capture(page, 'm12-version-' + role)
  await page.locator('.past b').getByText('Dọa có hậu quả nếu tôi không làm ngay').waitFor()
  await click('Sửa câu q1')
  await page.getByRole('radio', { name: 'Không hối thúc tôi' }).check()
  await click('Xác nhận sửa')
  await heading(page, q2)
  await heading(page, 'Rủi ro trung bình')
  assert(!/đe dọa/.test(await page.locator('.risk-reason').innerText()))
  assert(!await page.locator('.mira-options small').filter({hasText:'dọa khóa tài khoản'}).count())
  assert.equal(seen[2].answer, 'NO')
  assert(seen[2].replaces_turn_id)
  await page.locator('.past b').getByText('Không hối thúc tôi', { exact: true }).waitFor()
  await capture(page, 'm10-edit-' + role)

  // Advance the same revision in another request on the other worker.
  const lookup = page.waitForRequest(at(base + '/assessments/' + assessment))
  await page.reload()
  await heading(page, q2)
  const token = await (await lookup).headerValue('authorization')
  const concurrent = await page.request.post(origin + answerPath, {
    headers: { authorization: token }, data: { ...seen[2], option_code: undefined, answer: 'UNKNOWN',
      session_version: seen[2].session_version + 1, idempotency_key: crypto.randomUUID() },
  })
  assert.equal(concurrent.status(), 200)
  await page.getByRole('radio', { name: 'Người lạ liên hệ lần đầu' }).check()
  await click('Xác nhận')
  await page.getByText(/Phiên đã thay đổi/).waitFor()
  await page.locator('.past b').getByText('Không rõ', { exact: true }).waitFor()
  await heading(page, q2)
  await link('Tùy chọn').click()
  const switchView = page.getByRole('switch', { name: 'Hiển thị ngắn gọn' })
  await switchView.waitFor()
  // A concurrent preference update must invalidate a stale patch without replaying it.
  const prefs = await page.request.patch(origin + base + '/preferences', {
    headers: { authorization: token },
    data: { expected_revision: 2, idempotency_key: crypto.randomUUID(), remember_presentation: false },
  })
  assert.equal(prefs.status(), 200)
  await switchView.click()
  await page.getByText(/Tùy chọn đã thay đổi/).waitFor()
  assert.equal(await switchView.getAttribute('aria-checked'), 'false')
  await toggle('Cho phép diễn giải bên ngoài')
  await toggle('Mời xác minh')
  await toggle('Hiển thị ngắn gọn')
  await link('Lịch sử').click()
  await captureAfterHistory(page, role)
  await page.locator('a[href="#/assessments/' + assessment + '"]').click()
  await heading(page, q2)
  await page.getByText('Xem bằng chứng và chi tiết').click()
  await click('Bỏ qua')
  await click('Xác nhận bỏ qua')
  await heading(page, 'Đã dừng xác minh')
  assert.equal(await page.locator('.risk-summary h2').innerText(), p1)
  assert(!/p2_shadow|Điểm P2/.test(await body(page)))
  await page.locator('.feedback summary').click()
  await page.getByLabel('Mục cần góp ý').selectOption('E01')
  const feedback = page.waitForRequest(at(base + '/feedback'))
  await click('Gửi góp ý')
  const payload = (await feedback).postDataJSON()
  assert.equal(payload.target, 'E01')
  assert.equal(payload.assessment_id, assessment)
  await page.getByText(/Đã nhận góp ý/).waitFor()
  assert(await button(page, 'Gửi góp ý').isDisabled())
  await capture(page, 'm10-feedback-' + role)
  await click('Xóa phần xác minh')
  await click('Hủy')
  await heading(page, 'Đã dừng xác minh')
  await click('Xóa phần xác minh')
  await click('Xác nhận xóa')
  await page.getByText(/Đã xóa phần xác minh/).waitFor()
  await page.reload()
  await page.getByText(/Phiên xác minh đã đóng/).waitFor()
  assert(!await button(page, 'Bắt đầu xác minh').count())
  assert(!await button(page, 'Tự kiểm tra thêm').count())
  await click('Kiểm tra mới')
  await single(page)
  assert(!await page.getByRole('checkbox').count())
  await click('Kiểm tra')
  await button(page, 'Tự kiểm tra thêm').waitFor()
  assert(!await button(page, 'Bắt đầu xác minh').count())
  await click('Tự kiểm tra thêm')
  await heading(page, q1)
  await page.evaluate(() => scrollTo(0, 0))
  await capture(page, 'mira-before-' + role)
  await page.locator('.risk-summary').evaluate(el => el.scrollIntoView({ block: 'start' }))
  // Record only the synthetic, signed-in verification. No login or account settings.
  const recordMira = role === 'desktop' && process.env.MIRA_RECORD === '1'
  if (recordMira) {
    await page.emulateMedia({ reducedMotion: 'no-preference' })
    await button(page, 'Tạm dừng hoạt ảnh Mira').waitFor()
    await page.screencast.start({ path: join(output, 'mira-verify.webm'), size: page.viewportSize(), fps: 25 })
    await page.waitForTimeout(2200)
  }
  await page.getByRole('radio', { name: 'Giục tôi làm ngay, không đe dọa' }).check()
  if (recordMira) await page.waitForTimeout(1200)
  await click('Xác nhận')
  await heading(page, q2)
  await heading(page, 'Rủi ro trung bình')
  await page.locator('.mira-options small').filter({hasText:'giục tôi làm ngay'}).waitFor()
  if (recordMira) await page.waitForTimeout(2200)
  await page.getByRole('radio', { name: 'Người lạ liên hệ lần đầu' }).check()
  if (recordMira) await page.waitForTimeout(1100)
  await click('Xác nhận')
  await heading(page, 'Kết luận của Mira')
  await heading(page, 'Rủi ro cao')
  await heading(page, 'Để tránh gặp lại')
  assert.equal(await page.locator('.past button').count(), 0)
  assert.equal(await page.locator('.mira-turn').count(), 2)
  assert(!/Điểm P1|E01|Dưới ngưỡng|Thông tin kỹ thuật/.test(await body(page)))
  await page.locator('.safety-steps').filter({ hasText:'Đừng mở liên kết hay chuyển tiền' }).waitFor()
  assert(await page.locator('.safety-recovery').getByText('Nếu bạn đã chuyển tiền').count())
  if (recordMira) {
    await page.waitForTimeout(4400)
    await page.screencast.stop()
    await page.emulateMedia({ reducedMotion: 'reduce' })
  }
  await page.screenshot({path: join(output, 'mira-conclusion-' + role + '.png')})
  await page.evaluate(() => scrollTo(0, 0))
  await capture(page, 'mira-final-' + role)
  await page.getByRole('button', { name: 'Tôi đã chuyển tiền, cần làm gì?' }).click()
  await page.locator('.mc-line .mc-bubble').filter({hasText:'biên lai'}).waitFor()
  await heading(page, 'Rủi ro cao')
  await page.getByRole('button', {name: 'Vì sao có cảnh báo này?'}).click()
  await page.locator('.mc-line .mc-bubble').filter({hasText:'Rủi ro cao'}).waitFor()
  await page.reload()
  await heading(page, 'Rủi ro cao')
  // Restore consent and start expanded. UNCLEAR changes the next report only.
  await link('Tùy chọn').click()
  await toggle('Ghi nhớ cách trình bày')
  await toggle('Hiển thị ngắn gọn')
  await link('Kiểm tra liên kết').click()
  await single(page)
  await click('Kiểm tra')
  await page.locator('.feedback summary').click()
  await page.getByText(/Nếu bạn đã bật/).waitFor()
  await click('Gửi góp ý')
  await page.getByText(/Đã nhận góp ý/).waitFor()
  assert(!await page.getByText('Xem bằng chứng và chi tiết').count())
  await click('Kiểm tra mới')
  await single(page)
  await click('Kiểm tra')
  await page.getByText('Xem bằng chứng và chi tiết').waitFor()
  await capture(page, 'm12-concise-' + role)
  await link('Lịch sử').click()
  await click('Xóa lượt ' + assessment.slice(0, 8))
  await capture(page, 'm10-delete-' + role)
  await page.keyboard.press('Escape')
  await click('Xóa lượt ' + assessment.slice(0, 8))
  await click('Xác nhận xóa')
  await page.getByText('Đã xóa lượt kiểm tra.').waitFor()
  await click('Xóa toàn bộ lịch sử')
  await click('Xác nhận xóa')
  await page.getByText(/Đã nhận yêu cầu xóa/).waitFor()
  await control(page, 'sweep')
  await click('Cập nhật')
  await heading(page, 'Chưa có lượt kiểm tra')
  await page.getByText('Đã xóa lịch sử theo yêu cầu.').waitFor()
  await checkStorage(page)
}

async function captureAfterHistory(page, role) {
  await page.locator('.archive li').first().waitFor()
  await capture(page, 'm10-history-' + role)
}
