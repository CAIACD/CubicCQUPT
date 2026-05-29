// ============================================================
// CubicCQ Frontend — 媒体类型定义
// ============================================================

/** 媒体附件 */
export interface MediaAttachment {
  id: number
  media_post_id: number
  file_type: 'image' | 'video' | 'panorama'
  file_url: string
  original_name?: string | null
  file_size?: number | null
  embed_token?: string | null
  sort_order: number
  created_at: string
}

/** 媒体文章 */
export interface MediaPost {
  id: number
  title: string
  content?: string | null
  cover_url?: string | null
  is_published: boolean
  view_count: number
  created_at: string
  updated_at: string
  attachments: MediaAttachment[]
}

/** 创建媒体文章请求 */
export interface MediaPostCreate {
  title: string
  content?: string
  cover_url?: string
  is_published?: boolean
}

/** 更新媒体文章请求 */
export interface MediaPostUpdate {
  title?: string
  content?: string
  cover_url?: string
  is_published?: boolean
}
