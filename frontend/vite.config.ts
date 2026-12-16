import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const { API_PROXY_TARGET } = loadEnv(mode, '.', 'API_PROXY_TARGET')
  return {
    plugins: [react()],
    publicDir: '../docs/specs/v4.1',
    server: { proxy: { '/api': API_PROXY_TARGET || 'http://127.0.0.1:8000' } },
  }
})
