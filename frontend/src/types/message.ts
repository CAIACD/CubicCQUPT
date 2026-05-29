// ============================================================
// CubicCQ Frontend — 留言类型定义
// ============================================================

/** 留言 */
export interface Message {
  id: number
  name: string
  email?: string | null
  content: string
  is_read: boolean
  created_at: string
}

/** 创建留言请求 */
export interface MessageCreate {
  name: string
  email?: string
  content: string
}
