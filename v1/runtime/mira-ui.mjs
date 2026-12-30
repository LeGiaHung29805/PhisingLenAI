// Switch only the static client of an installed V1 stack, without touching API workers or data.
import { build } from '../../artifacts/runs/app/frontend/node_modules/vite/dist/node/index.js'
import { fileURLToPath } from 'node:url'
import { join, extname } from 'node:path'
import { copyFileSync, readFileSync, existsSync, readdirSync } from 'node:fs'
import assert from 'node:assert/strict'

const front = fileURLToPath(new URL('../../artifacts/runs/app/frontend/', import.meta.url))
const home = join(process.env.LOCALAPPDATA, 'PhisingLenAI', 'v1-stack')
const ui = join(home, 'ui')
const index = join(ui, 'index.html')
const backup = join(home, 'before-mira.html')
let entry
const { origin, issuer, client } = JSON.parse(readFileSync(join(home, 'public.json')))
assert.equal(origin, 'https://127.0.0.1:18443')
assert.equal(issuer, 'https://127.0.0.1:18444')
assert.equal(client, 'pla-web')

if (process.argv[2] === 'restore') {
  entry = backup
} else {
  assert.equal(process.argv[2], 'install', 'Use install or restore')
  assert(existsSync(join(ui, 'local-agent', 'engine.json')), 'The V1 stack must already be installed')
  process.chdir(front)
  Object.assign(process.env, {
    VITE_OIDC_AUTHORITY: issuer, VITE_OIDC_CLIENT_ID: client,
    VITE_OIDC_SCOPE: 'openid assessment', VITE_LOCAL_AGENT: '1',
  })
  // Older running V1 gateways only serve the original asset extensions.
  await build({ envDir: false, build: {
    outDir: 'dist-mira',
    assetsInlineLimit: path => path.endsWith('mira.webp') ? true : undefined,
  } })
  for (const asset of readdirSync('dist-mira/assets')) {
    assert(['.js', '.css', '.woff2'].includes(extname(asset)))
    const dest = join(ui, 'assets', asset)
    const src = join('dist-mira', 'assets', asset)
    if (existsSync(dest)) assert(readFileSync(src).equals(readFileSync(dest)))
    else copyFileSync(src, dest)
  }
  if (!existsSync(backup)) copyFileSync(index, backup)
  entry = 'dist-mira/index.html'
}
// Publish last, retaining the previous hashed bundles for open tabs.
copyFileSync(entry, index)
assert(readFileSync(index).equals(readFileSync(entry)))
console.log(process.argv[2], origin)
