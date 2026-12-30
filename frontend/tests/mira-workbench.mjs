// Run against the isolated demo server with node tests/mira-workbench.mjs [origin].
import assert from 'node:assert/strict'
import { chromium } from 'playwright'

const origin = process.argv[2] ?? 'http://127.0.0.1:5174'
const url = new URL('/ENG02_Workbench_Demo_2026-12-17.html', origin)
const browser = await chromium.launch()
try {
  for (const width of [1280, 360]) {
    const page = await browser.newPage({ viewport: { width, height: 850 }, reducedMotion: 'reduce' })
    page.setDefaultTimeout(5000)
    const errors = []
    page.on('pageerror', e => errors.push(e.message))
    const button = name => page.getByRole('button', { name, exact: true })
    const pose = async name => {
      await page.locator('.mira[data-pose="' + name + '"]:visible').waitFor()
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), name)
    }
    const image = page.waitForResponse(r => r.url().endsWith('/mira.webp') && r.ok())
    await page.goto(url.href)
    await image
    await pose('idle')
    assert.equal(await page.locator('.mira-signature b').innerText(), 'Mira')
    await page.locator('#url').fill('invalid')
    await page.locator('#url').press('Enter')
    await page.locator('#url[aria-invalid=true]').waitFor()
    await pose('idle')
    const cases = ['explaining', 'warning', 'warning', 'explaining', 'insufficient', 'warning']
    for (const [index, state] of cases.entries()) {
      await page.locator('.tile').nth(index).click()
      if (index === 0) await pose('processing')
      await pose(state)
      assert.equal(await page.locator('.mira-identity:visible strong').innerText(), 'Mira · Trợ lý AI')
      await button('Xem căn cứ').click()
      await page.locator('.result-evidence-detail[open] summary:focus').waitFor()
      if (index === 1) {
        assert.equal(await button('Xem cách xác minh').count(), 0)
        await button('Xem lời khuyên').click()
        await page.locator('.todo').first().waitFor()
        await pose('warning')
      }
      if (index === 0) {
        const verdict = await page.locator('.result-risk-status').innerText()
        await button('Xem cách xác minh').click()
        await pose('clarifying')
        await button('Trả lời câu hỏi').click()
        await button('Không rõ').click()
        await button('Sửa').click()
        await button('Không').click()
        await button('Bỏ qua và xem lời khuyên').click()
        await pose('completed')
        assert.equal(await page.locator('.result-risk-status').innerText(), verdict)
      }
      await button('Kiểm tra mới').click()
      await pose('idle')
    }
    await page.locator('#url').fill('https://unrated.example/')
    await page.locator('#url').press('Enter')
    await pose('insufficient')
    await page.locator('.result-unrated').waitFor()
    assert.deepEqual(errors, [])
    await page.close()
    console.log('Mira passed at', width, 'px')
  }
} finally {
  await browser.close()
}
