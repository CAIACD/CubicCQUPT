// ============================================================
// CubicCQ Frontend — Vite 构建配置
// 配置 @ 别名、Vue 插件、代理
// ============================================================

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

// 安全说明：
//   dev server 默认只绑 127.0.0.1。Vite 5.x 有多条 2026 年 dev server
//   相关 CVE（CVE-2026-112945 等），把开发服务器暴露到 0.0.0.0 会把这些
//   问题带到局域网。确实需要用手机/其它设备调试时，显式设置
//   VITE_DEV_HOST=0.0.0.0 npm run dev，并确认当前网络可信。
const devHost = process.env.VITE_DEV_HOST || '127.0.0.1'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
    },
  },
  server: {
    host: devHost,
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/uploads': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
