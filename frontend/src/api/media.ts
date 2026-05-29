// ============================================================
// CubicCQ Frontend — 媒体 API（公开接口）
// ============================================================

import request from './request'
import type { PaginatedResponse } from '@/types/api'
import type { MediaPost } from '@/types/media'

/** 公开接口：获取已发布的媒体文章列表 */
export async function getMediaPosts(params?: {
  page?: number
  page_size?: number
  search?: string
}): Promise<PaginatedResponse<MediaPost>> {
  return request.get('/media/posts', { params })
}

/** 公开接口：获取媒体文章详情 */
export async function getMediaPostDetail(id: number): Promise<MediaPost> {
  return request.get(`/media/posts/${id}`)
}

export const mediaAPI = { getMediaPosts, getMediaPostDetail }
