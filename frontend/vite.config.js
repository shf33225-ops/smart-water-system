import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        timeout: 120000,  // 120秒超时（大模型响应慢）
        proxyTimeout: 120000,
        configure: (proxy, options) => {
          proxy.on('proxyReq', (proxyReq, req, res) => {
            console.log('[Vite Proxy]', req.method, req.url, '->', options.target + req.url)
          })
          proxy.on('error', (err, req, res) => {
            console.error('[Vite Proxy Error]', err.message)
          })
        }
      }
    }
  }
})
