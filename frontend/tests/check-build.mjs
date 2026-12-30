import assert from 'node:assert/strict'
import { readFile, readdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { resolveConfig } from 'vite'

process.chdir(resolve(import.meta.dirname, '..'))
const demo = await resolveConfig({ mode: 'demo' }, 'serve')
assert.equal(demo.root, resolve('../docs/specs/v4.1').replaceAll('\\', '/'))
assert.equal(demo.server.port, 5174)
assert.equal(demo.server.proxy, undefined)
assert.equal(demo.envDir, false)
for (const name of ['ENG02_Workbench_Demo_2026-12-17.html', 'ENG02_Admin_Dashboard_2026-12-17.html', 'phishlens-theme.css', 'mira.css', 'mira.webp']) {
  assert((await readFile(resolve(demo.root, name))).length)
}
for (const [command, mode] of [['serve', 'development'], ['build', 'production'], ['build', 'demo']]) {
  const config = await resolveConfig({ mode }, command)
  assert.equal(config.publicDir, '')
  assert.notEqual(config.root, demo.root)
}
assert.deepEqual((await readdir('dist')).sort(), ['assets', 'index.html'])
let miraFound = false
for (const name of await readdir('dist', { recursive: true })) {
  if (name === 'assets') continue
  if (/^assets[/\\]mira-[\w-]+\.webp$/.test(name)) {
    miraFound = true
    const asset = await readFile(resolve('dist', name))
    assert(asset.equals(await readFile(resolve(demo.root, 'mira.webp'))))
    continue
  }
  assert(name === 'index.html' || /^assets[/\\][\w.-]+\.(js|css|woff2)$/.test(name), name)
  if (!name.endsWith('.woff2')) {
    const content = await readFile(resolve('dist', name), 'utf8')
    assert(!/http-equiv=.refresh|Workbench_Demo|Admin_Dashboard|ENG02_|fixture-b1|parcel\.example|\/_lab\//i.test(content), name)
  }
}
assert(miraFound, 'Mira artwork is missing from the build')
console.log('React build and isolated demo verified.')
