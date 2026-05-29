/** 关于页面内容 */
export interface AboutContent {
  id: number
  overview: string
  credits: CreditEntry[]
  updated_at: string
}

/** 鸣谢条目 */
export interface CreditEntry {
  name: string
  role: string
  desc?: string
  avatar_url?: string | null
}

/** 更新关于页面内容请求 */
export interface AboutContentUpdate {
  overview?: string
  credits?: string
}
