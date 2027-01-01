// Exercise the installed client, local issuer, API, replay models and history through the browser.
import { chromium } from '../../artifacts/runs/app/frontend/node_modules/playwright/index.mjs'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import assert from 'node:assert/strict'

const mira = process.env.PLA_MIRA_STACK === '1'
const isolated = process.env.PLA_V1_JOB_STACK === '1'
const home = join(process.env.LOCALAPPDATA, 'PhisingLenAI', mira ? 'mira-chat' : isolated ? 'v1-job' : 'v1-stack')
const read = name => JSON.parse(readFileSync(join(home, name)))
const { origin, issuer, pin } = read('public.json')
assert.equal(origin, mira ? 'https://127.0.0.1:20443' : isolated ? 'https://127.0.0.1:19443' : 'https://127.0.0.1:18443')
assert.equal(issuer, mira ? 'https://127.0.0.1:20444' : isolated ? 'https://127.0.0.1:19444' : 'https://127.0.0.1:18444')
assert.match(pin, /^[A-Za-z0-9+/]{43}=$/)
const samples = read('models/reference.json')
const show = ['open', 'open-chat', 'open-example'].includes(process.argv[2])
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
  await page.locator('.risk-summary h2').waitFor()
  const score = await page.locator('.risk-summary h2').innerText()
  assert.equal(score, 'Rủi ro ' + ({LOW:'thấp',MEDIUM:'trung bình',HIGH:'cao',CRITICAL:'rất cao'})[result.p1.level])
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
    const proposal = page.waitForResponse(r => r.url().endsWith('/context/proposals'), { timeout: 35000 })
    if (!revision) {
      const composer = page.getByLabel('Trả lời Mira')
      await composer.fill(line)
      await composer.press('Enter')
    } else {
      await page.locator('.supplement summary').click()
      await page.getByLabel('Nhóm tình huống').selectOption('JOB')
      await page.getByLabel('Câu bổ sung hoặc đính chính').fill(line)
      await click('Xem lại cách Mira hiểu')
    }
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

async function loginTab(role, route, apiPath) {
  const tab = await browser.newPage({ locale: 'vi-VN' })
  tab.setDefaultTimeout(18000)
  tab.on('pageerror', e => errors.push(e.name))
  tab.on('request', req => {
    if (![origin, issuer].includes(new URL(req.url()).origin)) errors.push('unexpected origin')
  })
  await tab.goto(origin + '/#/' + route)
  await tab.getByRole('button', { name: 'Đăng nhập để tiếp tục' }).click()
  await tab.locator('input[name=login]').waitFor()
  assert(tab.url().startsWith(issuer + '/session/'))
  await tab.locator('input[name=login]').fill(role)
  await tab.locator('input[name=password]').fill(read('logins.json')[role])
  const pending = apiPath && tab.waitForResponse(r => new URL(r.url()).pathname === '/api/v1/' + apiPath)
  await tab.locator('form button').click()
  if (pending) assert.equal((await pending).status(), 200)
  return tab
}

async function staff(role, section, apiPath) {
  const tab = await loginTab(role, 'admin/' + section, apiPath)
  await tab.locator('a[href="#/admin/' + section + '"]').waitFor()
  return tab
}

async function editDuringDelete(saved) {
  const other = await loginTab('member', 'assessments/' + saved.assessment_id)
  const buttonOnOther = name => other.getByRole('button', { name, exact: true })
  await buttonOnOther('Xóa phần xác minh').click()
  await checkContext(saved)
  const [stale] = await Promise.all([
    other.waitForResponse(r => r.request().method() === 'DELETE' && r.url().endsWith('/context')),
    buttonOnOther('Xác nhận xóa').click(),
  ])
  assert.equal(stale.status(), 409)
  await other.getByText(/Chưa xóa dữ kiện/).waitFor()
  await other.locator('[data-guidance="v1-withdrawn"]').waitFor()
  assert.equal(await other.locator('.risk-summary h2').innerText(), await page.locator('.risk-summary h2').innerText())
  await other.close()
  console.log('PASS stale deletion rejected, latest revision and score restored')
}

async function feedbackAndRemoval(item, end) {
  const aid = item.assessment_id
  await page.locator('.feedback summary').click()
  await page.getByLabel('Mục cần góp ý').selectOption(item.evidence[0].id)
  await page.getByLabel('Loại góp ý').selectOption('FALSE_POSITIVE')
  const feedback = await capture('/feedback', () => click('Gửi góp ý'), 202)
  assert.equal(feedback.state, 'PENDING')
  await page.getByText(/Đã nhận góp ý/).waitFor()
  const support = await staff('support', 'feedback', 'admin/feedback')
  const row = support.locator('li').filter({ has: support.locator('code', { hasText: feedback.feedback_id }) })
  await row.getByRole('button', { name: 'Đã xem xét' }).click()
  const dialog = support.getByRole('dialog', { name: 'Đã xem xét' })
  await dialog.getByLabel('Lý do').selectOption('REVIEWED')
  const [review] = await Promise.all([
    support.waitForResponse(r => r.url() === origin + '/api/v1/admin/feedback/' + feedback.feedback_id + '/review'),
    dialog.getByRole('button', { name: 'Xác nhận' }).click(),
  ])
  assert(review.ok())
  await support.getByLabel('Trạng thái phản hồi').selectOption('REVIEWED')
  await row.waitFor()
  await support.close()
  console.log('PASS evidence feedback, support queue and reviewed state')

  const remove = () => click('Xóa phần xác minh')
  await remove()
  await page.getByRole('dialog').getByRole('button', { name: 'Hủy' }).click()
  await page.locator('.advice').waitFor()
  await remove()
  const [deleted] = await Promise.all([
    page.waitForResponse(r => r.request().method() === 'DELETE' &&
      r.url() === origin + path + '/assessments/' + aid + '/sessions/' + end.session_id + '/context'),
    click('Xác nhận xóa'),
  ])
  assert.equal(deleted.status(), 200)
  assert.equal(deleted.request().postDataJSON().revision, end.session_version)
  assert.equal((await deleted.json()).revision, end.session_version + 1)
  await page.getByText(/Đã xóa phần xác minh/).waitFor()
  await page.getByRole('link', { name: 'Lịch sử' }).click()
  const current = await capture('/assessments/' + aid, () => page.locator('a[href="#/assessments/' + aid + '"]').click())
  assert.equal(current.verification_closed, true)
  assert(!current.session)
  assert.deepEqual(current.p1, item.p1)
  assert.deepEqual(current.evidence, item.evidence)
  await page.getByRole('link', { name: 'Lịch sử' }).click()
  await click('Xóa lượt ' + aid.slice(0, 8))
  const [erased] = await Promise.all([
    page.waitForResponse(r => r.request().method() === 'DELETE' && r.url() === origin + path + '/assessments/' + aid),
    click('Xác nhận xóa'),
  ])
  assert.equal(erased.status(), 204)
  await page.getByText('Đã xóa lượt kiểm tra.').waitFor()
  const [gone] = await Promise.all([
    page.waitForResponse(r => r.url() === origin + path + '/assessments/' + aid),
    page.goto(origin + '/#/assessments/' + aid),
  ])
  assert([404,410].includes(gone.status()))
  assert.equal(await page.locator('.risk-summary').count(), 0)
  console.log('PASS cancel, erase context with revision, keep P1 and evidence, delete only test assessment')
  await page.goto(origin + '/#/')
  await field.waitFor()
}

async function editorial() {
  const review = await staff('review', 'cards', 'context/cards')
  await review.getByText('Duyệt mẫu tổng hợp', { exact: true }).waitFor()
  await review.locator('.ops-rows, .ops-empty').first().waitFor()
  assert.equal(await review.locator('a[href="#/admin/jobs"]').count(), 0)
  await review.close()
  const release = await staff('release', 'jobs', 'admin/collection/jobs')
  await release.locator('.ops-rows, .ops-empty').first().waitFor()
  await release.close()
  console.log('PASS context cards and source schedule by role')
}

async function checkChat() {
  const box = page.getByRole('region', { name: 'Cùng Mira kiểm chứng' })
  const press = name => box.getByRole('button', {name, exact:true}).click()
  async function stage(title) {
    await page.locator('.mira-steps [aria-current=step]').filter({hasText:title}).waitFor()
    assert.equal(await page.locator('dialog[open], .mc-launch').count(), 0)
    assert.equal(await page.locator('.mira-panel').count(),1)
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  const input = box.getByLabel('Nhắn Mira')
  const seen = []
  page.on('request', r => {
    const url = new URL(r.url())
    if (![issuer,origin].includes(url.origin)) errors.push('outside app')
    if (decodeURIComponent(r.url()).includes('private-marker') || r.postData()?.includes('private-marker'))
      errors.push('raw chat transmitted')
    if (url.pathname.endsWith('/mira/chat')) seen.push(url)
  })
  async function ask(text, intent) {
    const count = await box.locator('.mc-attribution').count()
    await input.fill(text)
    const [result] = await Promise.all([
      page.waitForResponse(r => new URL(r.url()).pathname === path + '/mira/chat'),
      input.press('Enter'),
    ])
    assert.equal(result.status(), 200, intent)
    assert.equal(seen.at(-1).searchParams.get('intent'),intent)
    const data = await result.json()
    await box.locator('.mc-attribution').nth(count).waitFor()
    return data
  }
  await stage('Kiểm tra')
  await page.evaluate(() => document.fonts.ready)
  await page.screenshot({path:join(home,'chat-desktop.png')})
  assert.equal(await input.count(),0)
  const item=await scan(samples[11],'B1')
  await stage('Đối chiếu')
  const kb = await ask('private-marker Nhà tuyển dụng đòi tiền cọc thì sao?', 'JOB')
  assert.equal(kb.source, 'RAG')
  assert(kb.references[0].endsWith(':context-JOB-UNPAID'))
  assert.equal(seen[0].searchParams.size,2)
  assert.equal((await ask('Nếu họ hỏi mã OTP?', 'OTP')).source,'LOCAL')
  await ask('Tôi lỡ đọc rồi thì sao?', 'LEAK')
  assert.equal(await box.locator('.mc-mine').count(),3)
  await press('Xóa trao đổi trong thẻ')
  assert.equal(await box.locator('.mc-mine').count(),0)
  await page.route('**/mira/chat?*', route => route.abort(), {times:1})
  await input.fill('OTP là gì?')
  await input.press('Enter')
  await press('Thử lại')
  await box.locator('.mc-attribution').waitFor()
  assert.equal(await box.locator('.mc-mine').count(),1)
  console.log('PASS retry after disconnect')
  console.log('PASS chat, conditional JOB retrieval, privacy, follow-up and history')
  seen.length=0
  assert.equal(await box.locator('.mc-mine').count(),1)
  await press('Xóa trao đổi trong thẻ')
  const score = await ask('Vì sao có cảnh báo này?', 'SCORE')
  assert.equal(score.source,'ASSESSMENT')
  assert.equal(seen[0].searchParams.get('assessment_id'),item.assessment_id)
  assert(score.evidence.length)
  await box.locator('.mc-proof').first().click()
  await page.locator('.risk-why[open] summary:focus').waitFor()
  assert(!/E01|Điểm|%/.test(score.message))
  await page.setViewportSize({width:390,height:844})
  await ask('Xem căn cứ ' + score.evidence[0], 'EVIDENCE')
  assert.equal(seen.at(-1).searchParams.get('evidence_id'),score.evidence[0])
  await press('Xóa trao đổi trong thẻ')
  const start=await capture('/verify/start',()=>press('Bắt đầu xác minh'))
  await stage('Xác minh')
  const reply = box.getByLabel('Trả lời Mira')
  await reply.waitFor()
  await box.evaluate(el => el.scrollIntoView({block:'start'}))
  await page.screenshot({path:join(home,'chat-mobile.png')})
  await page.setViewportSize({width:1280,height:900})
  await page.evaluate(()=>window.scrollTo(0,0))
  await page.screenshot({path:join(home,'chat-case.png')})
  await page.setViewportSize({width:360,height:800})
  let s=start
  for(let i=0;i<3 && s.state==='ACTIVE';i++) {
    await reply.fill('có')
    await reply.press('Enter')
    assert(await box.locator('.question button.primary').evaluate(el=>el===document.activeElement))
    const next=await capture('/verify/answer',()=>box.locator('.question button.primary').click())
    assert(next.session_version>s.session_version)
    s=next
  }
  assert.notEqual(s.state,'ACTIVE')
  assert(s.advice)
  await stage('Hướng dẫn')
  const guide=await ask('Bước tiếp theo?', 'NEXT')
  assert.equal(requests,1)
  assert.equal(await box.evaluate(el=>el.scrollWidth<=el.clientWidth),true)
  assert(await page.evaluate(()=> !localStorage.length && !sessionStorage.length))
  console.log('PASS evidence, immutable score, mobile verification, advice',s.advice_mode,guide.source)
  await click('Đăng xuất')
  await button('Đăng nhập để tiếp tục').waitFor()
  assert.equal(await box.count(),0)
  assert.deepEqual(errors,[])
  console.log('PASS logout and no off-origin calls')
}

async function checkFlows() {
  await field.fill('invalid')
  await click('Kiểm tra')
  await page.locator('#field-error').waitFor()
  assert.equal(requests, 0)
  console.log('PASS invalid address rejected before POST')
  const item = await scan(samples[11], 'B1')
  const score = await page.locator('.risk-summary h2').innerText()
  await page.locator('.mira-guide button.secondary').click()
  await page.locator('.risk-why[open] summary:focus').waitFor()
  assert(!/E01|Điểm P1/.test(await page.locator('.risk-summary').innerText()))
  assert.equal(item.route, 'VERIFY')
  const session = await capture('/verify/start', () => page.locator('.invite button').first().click())
  assert.equal(session.state, 'ACTIVE')
  await page.locator('.mira-guide [data-pose=clarifying]').waitFor()
  assert.equal(session.options.length, 5)
  await page.getByRole('radio', { name: session.options.find(o => o.answer === 'NO').label }).check()
  const updated = await capture('/verify/answer', () => page.locator('.question button.primary').click())
  assert(updated.session_version > session.session_version)
  await page.getByRole('link', { name: 'Lịch sử' }).click()
  const original = page.locator('a[href="#/assessments/' + item.assessment_id + '"]')
  const saved = await capture('/assessments/' + item.assessment_id, () => original.click())
  assert.deepEqual(saved.p1, item.p1)
  assert.equal(saved.session.session_id, session.session_id)
  assert.equal(saved.session.session_version, updated.session_version)
  assert.equal(await page.locator('.risk-summary h2').innerText(), score)
  assert.equal(requests, 1)
  console.log('PASS answer and resume from history without reanalysis')
  assert.equal(updated.state, 'ACTIVE')
  await editDuringDelete(saved)
  await page.locator('[data-guidance="v1-withdrawn"]').waitFor()
  assert.equal(await button('Không rõ').count(), 0)
  const end = await capture('/verify/answer', () => click('Hoàn tất tư vấn'))
  assert.notEqual(end.state, 'ACTIVE')
  await page.locator('.advice').waitFor()
  assert.equal(await page.locator('.risk-summary h2').innerText(), score)
  console.log('PASS advice, original score preserved')
  await page.locator('.replay-note').waitFor()
  await feedbackAndRemoval(item, end)
  await editorial()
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
  await page.locator('.risk-limit').filter({hasText:'Bản chụp chưa đủ'}).waitFor()
  assert.equal(await page.locator('.mira-guide [data-pose=warning]').count(), 0)
  console.log('PASS limited HTML, URL-only explanation')
  await click('Kiểm tra mới')
  const navigation = await scan({ ...samples[0], html: '<html><head><title>Example</title></head><body><main><p>News</p><a href="/">Home</a></main><footer>Example</footer></body></html>' }, 'B1', true)
  assert.deepEqual(navigation.p1, fragment.p1)
  assert.equal(navigation.coverage.reason, 'HTML_INSUFFICIENT')
  await click('Kiểm tra mới')
  const html = await scan(samples[1], 'B3')
  assert(html.coverage.dom || html.coverage.text)
  await page.locator('.mira-guide [data-pose=warning]').waitFor()
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  assert.equal(requests, 4)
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
  assert.equal(await page.locator('.batch, .risk-summary, #address').count(), 0)
  assert.deepEqual(errors, [])
  console.log('PASS ordered batch and logout')
}

try {
  await enter()
  if (process.argv[2] === 'open-chat') await page.locator('.mira-entry .mira-panel').waitFor()
  if (process.argv[2] === 'open-example') {
    assert(mira, 'Example requires the dedicated Mira replay stack')
    await scan(samples[11], 'B1')
    await capture('/verify/start', () => click('Bắt đầu xác minh'))
    await page.getByLabel('Trả lời Mira').waitFor()
    await page.locator('.mira-steps').evaluate(el => el.scrollIntoView({block:'start'}))
    console.log('Mira example ready for the user')
  }
  if (show) await page.waitForEvent('close', { timeout: 0 })
  else if (process.argv[2] === 'chat') await checkChat()
  else await checkFlows()
} finally {
  await browser.close()
}
