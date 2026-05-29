// ============================================================
// CubicCQ Frontend — Tailwind CSS 配置
// 极简白主题配置
// ============================================================

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // 极简白主题色系
        'pure-white': '#ffffff',
        'off-white': '#f8f9fa',
        'light-gray': '#e9ecef',
        'mid-gray': '#adb5bd',
        'dark-gray': '#495057',
        'near-black': '#212529',
      },
      fontFamily: {
        sans: [
          '"Noto Sans SC"',
          '"PingFang SC"',
          '"Microsoft YaHei"',
          'sans-serif',
        ],
      },
      backdropBlur: {
        'glass': '12px',
      },
    },
  },
  plugins: [],
}
