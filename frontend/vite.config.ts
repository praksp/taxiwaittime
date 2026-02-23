import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// VITE_PROXY_TARGET: backend URL for API proxy (e.g. http://backend:8080 in Docker)
const proxyTarget = process.env.VITE_PROXY_TARGET || 'http://localhost:8080'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    proxy: {
      '/api': {
        target: proxyTarget,
        changeOrigin: true,
      },
    },
  },
})
