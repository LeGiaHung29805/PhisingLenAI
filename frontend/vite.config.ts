import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ command, isPreview, mode }) => {
  if (command === 'serve' && !isPreview && mode === 'demo') {
    // Isolate the static Workbench from the React client, OIDC settings and API proxy.
    return {
      root: '../docs/specs/v4.1', cacheDir: '../../../frontend/node_modules/.vite-demo', publicDir: false, envDir: false, appType: 'mpa',
      server: { host: '127.0.0.1', port: 5174, strictPort: true },
    }
  }
  const { API_PROXY_TARGET } = loadEnv(mode, '.', 'API_PROXY_TARGET')
  return {
    plugins: [react()],
    publicDir: false,
    server: {
      strictPort: true,
      fs: { allow: ['.', '../docs/specs/v4.1/mira.css', '../docs/specs/v4.1/mira.webp'] },
      proxy: { '/api': API_PROXY_TARGET || 'http://127.0.0.1:8000' },
    },
  }
})
