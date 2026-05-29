// ============================================================
// CubicCQ Frontend — TypeScript 声明文件
// 为 Vue 单文件组件和环境变量提供类型声明
// ============================================================

/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

// Vite 环境变量类型扩展（预留）
interface ImportMeta {
  readonly env: ImportMetaEnv
}
