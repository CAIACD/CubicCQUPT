/** 后台统计数据 */
export interface PopularPost {
  id: number
  title: string
  view_count: number
  cover_url: string | null
  is_published: boolean
  attachments_count: number
}

export interface Stats {
  total_users: number
  total_media_posts: number
  total_messages: number
  unread_messages: number
  total_page_views: number
  popular_posts: PopularPost[]
}
