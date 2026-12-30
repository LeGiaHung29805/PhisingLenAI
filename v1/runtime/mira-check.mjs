// Exercise the installed client, local issuer, API, replay models and history through the browser.
import { chromium } from '../../artifacts/runs/app/frontend/node_modules/playwright/index.mjs'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import assert from 'node:assert/strict'

const home = join(process.env.LOCALAPPDATA, 'PhisingLenAI', 'v1-stack')
const read = name => JSON.parse(readFileSync(join(home, name)))
const { origin, issuer, pin } = read('public.json')
assert.equal(origin, 'https://127.0.0.1:18443')
assert.equal(issuer, 'https://127.0.0.1:18444')
assert.match(pin, /^[A-Za-z0-9+/]{43}=$/)
const samples = read('models/reference.json')
const show = process.argv[2] === 'open'
const browser = await chromium.launch({ headless: !show, args: ['--ignore-certificate-errors-spki-list=' + pin] })
const page = await browser.newPage({ locale: 'vi-VN', viewport: show ? null : { width: 1280, height: 900 } })
page.setDefaultTimeout(12000)
const path = '/api/v1/phishing'
const button = name => page.getByRole('button', { name, exact: true })
const click = name => button(name).click()
const field = page.locator('#address')
let requests = 0
const errors = []
page.on('pageerror', e => errors.push(e.name))
page.on('request', req => {
  if (req.url() === origin + path + '/analyze') requests++
})
async function capture(route, action, expected = 200) {
  const [response] = await Promise.all([
    page.waitForResponse(r => r.url() === origin + path + route, { timeout: 40000 }),
    action(),
  ])
  assert.equal(response.status(), expected)
  return response.json()
}

async function enter() {
  await page.goto(origin)
  await page.locator('.mira-signature').waitFor()
  await page.locator('.status.connected').waitFor()
  await click('Đăng nhập để tiếp tục')
  await page.locator('input[name=login]').waitFor()
  assert(page.url().startsWith(issuer + '/session/'))
  await page.locator('input[name=login]').fill('member')
  await page.locator('input[name=password]').fill(read('logins.json').member)
  await page.locator('form button').click()
  await field.waitFor()
  assert.equal(new URL(page.url()).origin, origin)
  await page.locator('.mira-hero .mira[data-pose=idle]').waitFor()
  await page.locator('.status.connected').waitFor()
  console.log('PASS member login, OIDC and API readiness')
}

async function scan(ref, mode, withHtml = mode === 'B3') {
  await field.fill(ref.url)
  if (withHtml) {
    await page.getByText('HTML', { exact: true }).click()
    await page.locator('#extra').fill(ref.html)
  }
  const start = performance.now()
  const result = await capture('/analyze', () => click('Kiểm tra'))
  assert.equal(result.mode, mode)
  assert(Math.abs(result.p1.score - ref[mode.toLowerCase()]) < 1e-6)
  await page.locator('.mira-guide').waitFor()
  const score = await page.locator('.gauge strong').innerText()
  assert(String(result.p1.score).replace('.', ',').startsWith(score.replace('…', '')))
  console.log('PASS', mode, result.p1.level, score, result.route, result.status,
    result.evidence.length, 'evidence,', Math.round(performance.now() - start), 'ms')
  return result
}

async function checkContext(item) {
  const edits = [
    ['Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.', 'PART_PAID', false],
    ['Đính chính, tôi chưa chuyển tiền cọc.', 'UNPAID', false],
    ['Xin xóa phần tiền đặt cọc đã chuyển.', 'UNPAID', true],
  ]
  for (const [revision, [line, code, retract]] of edits.entries()) {
    await page.locator('.supplement summary').click()
    await page.getByLabel('Nhóm tình huống').selectOption('JOB')
    await page.getByLabel('Câu bổ sung hoặc đính chính').fill(line)
    const proposal = page.waitForResponse(r => r.url().endsWith('/context/proposals'), { timeout: 35000 })
    await click('Tìm mã và xem trước')
    const reply = await proposal
    assert.equal(reply.status(), 201)
    const body = reply.request().postDataJSON()
    assert.deepEqual(Object.keys(body).sort(), ['code','idempotency_key','object_key','retract','revision','topic'])
    assert.equal(body.code, code)
    assert.equal(body.retract, retract)
    assert.equal(body.revision, item.session.session_version + revision)
    const next = await capture('/assessments/' + item.assessment_id, () => click('Xác nhận dữ kiện'))
    assert.deepEqual(next.p1, item.p1)
    assert.equal(next.session.session_version, body.revision + 1)
    await page.locator('details.supplement:not([open])').waitFor()
    console.log('PASS local Vietnamese', code, retract ? 'withdrawn' : 'confirmed')
  }
}

async function checkFlows() {
  await field.fill('invalid')
  await click('Kiểm tra')
  await page.locator('#field-error').waitFor()
  assert.equal(requests, 0)
  console.log('PASS invalid address rejected before POST')
  const item = await scan(samples[11], 'B1')
  const score = await page.locator('.gauge strong').innerText()
  await page.locator('.mira-guide button').click()
  const proof = await page.locator('.findings details[open] summary:focus .tag').innerText()
  assert(item.evidence.some(row => row.id === proof))
  console.log('PASS evidence', proof)
  assert.equal(item.route, 'VERIFY')
  const session = await capture('/verify/start', () => page.locator('.invite button').first().click())
  assert.equal(session.state, 'ACTIVE')
  await page.locator('[data-pose=clarifying]').waitFor()
  await click('Không')
  const updated = await capture('/verify/answer', () => page.locator('.question button.primary').click())
  assert(updated.session_version > session.session_version)
  await page.getByRole('link', { name: 'Lịch sử' }).click()
  const original = page.locator('a[href="#/assessments/' + item.assessment_id + '"]')
  const saved = await capture('/assessments/' + item.assessment_id, () => original.click())
  assert.deepEqual(saved.p1, item.p1)
  assert.equal(saved.session.session_id, session.session_id)
  assert.equal(saved.session.session_version, updated.session_version)
  assert.equal(await page.locator('.gauge strong').innerText(), score)
  assert.equal(requests, 1)
  console.log('PASS answer and resume from history without reanalysis')
  assert.equal(updated.state, 'ACTIVE')
  await checkContext(saved)
  await page.locator('[data-guidance="v1-withdrawn"]').waitFor()
  assert.equal(await button('Không rõ').count(), 0)
  const end = await capture('/verify/answer', () => click('Hoàn tất tư vấn'))
  assert.notEqual(end.state, 'ACTIVE')
  await page.locator('.advice').waitFor()
  assert.equal(await page.locator('.gauge strong').innerText(), score)
  console.log('PASS advice, original score preserved')
  await click('Kiểm tra mới')
  await page.setViewportSize({ width: 390, height: 844 })
  await field.waitFor()
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  // Sparse text is URL-only on the coverage-aware backend. Keep a separate
  // password form as a positive control even though it is only 36 bytes.
  const fragment = await scan(samples[0], 'B1', true)
  assert.equal(fragment.coverage.reason, 'HTML_INSUFFICIENT')
  assert.equal(fragment.status, 'DEGRADED')
  assert.equal(fragment.coverage.source, 'HTML')
  assert(fragment.evidence.every(e => e.source === 'URL'))
  await page.getByText('HTML chưa đủ', { exact: true }).waitFor()
  await page.getByText(/Đoạn HTML chưa đủ cấu trúc/).first().waitFor()
  assert.equal(await page.locator('.mira-guide [data-pose=warning]').count(), 0)
  console.log('PASS limited HTML, URL-only explanation')
  await click('Kiểm tra mới')
  const html = await scan(samples[1], 'B3')
  assert(html.coverage.dom || html.coverage.text)
  await page.locator('.mira-guide [data-pose=warning]').waitFor()
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  assert.equal(requests, 3)
  assert.deepEqual(errors, [])
  console.log('PASS mobile HTML and warning')
  await click('Kiểm tra mới')
  await click('Danh sách')
  const batch = [samples[0], samples[7]]
  await field.fill(batch.map(r => r.url).join('\n'))
  const { results } = await capture('/analyze/batch', () => click('Kiểm tra danh sách'))
  assert.equal(results.length, batch.length)
  assert.deepEqual(results[0].result.p1, fragment.p1)
  results.forEach(({ index, result }, i) => {
    assert.equal(index, i)
    assert(Math.abs(result.p1.score - batch[i].b1) < 1e-6)
  })
  await page.getByText('2/2 liên kết có kết quả').waitFor()
  await click('Đăng xuất')
  await button('Đăng nhập để tiếp tục').waitFor()
  assert.equal(await page.locator('.batch, .gauge, #address').count(), 0)
  assert.deepEqual(errors, [])
  console.log('PASS ordered batch and logout')
}

try {
  await enter()
  if (show) await page.waitForEvent('close', { timeout: 0 })
  else await checkFlows()
} finally {
  await browser.close()
}
