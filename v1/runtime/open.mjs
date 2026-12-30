// Disposable browser profile. Only the workstation certificate's public key is pinned.
import { chromium } from '../../artifacts/runs/app/frontend/node_modules/playwright/index.mjs'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
const { origin, pin } = JSON.parse(readFileSync(join(process.env.PLA_HOME, 'public.json')))
if (origin !== (process.env.PLA_MIRA_STACK === '1' ? 'https://127.0.0.1:20443' : process.env.PLA_V1_JOB_STACK === '1' ? 'https://127.0.0.1:19443' : 'https://127.0.0.1:18443') || !/^[A-Za-z0-9+/]{43}=$/.test(pin))
  throw Error('Invalid local profile')
const browser = await chromium.launch({
  headless: process.env.PLA_OPEN_CHECK === '1',
  args: ['--ignore-certificate-errors-spki-list=' + pin],
})
try {
  const page = await browser.newPage({ locale: 'vi-VN', viewport: null })
  await page.goto(origin + '/' + (process.argv.includes('--admin') ? '#/admin' : ''))
  await page.getByRole('button', { name: 'Đăng nhập để tiếp tục' }).waitFor()
  if (process.env.PLA_OPEN_CHECK !== '1') await page.waitForEvent('close', { timeout: 0 })
} finally {
  await browser.close()
}
