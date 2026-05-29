// ============================================================
// CubicCQ Frontend — 管理员 API
// 用户列表、媒体管理、留言管理、统计数据
// ============================================================

import request from './request'
import type { PaginatedResponse } from '@/types/api'
import type { UserInfo, UserUpdate, UserCreate } from '@/types/user'
import type { MediaPost, MediaPostCreate, MediaPostUpdate } from '@/types/media'
import type { Message } from '@/types/message'
import type { Stats } from '@/types/stats'
import type { AboutContent, AboutContentUpdate } from '@/types/about'

// ==================== 用户管理 ====================

/** 管理员 — 获取用户列表（分页 + 筛选） */
export async function getUsers(params?: {
  page?: number
  page_size?: number
  role?: string
  is_active?: boolean
}): Promise<PaginatedResponse<UserInfo>> {
  return request.get('/admin/users', { params })
}

/** 管理员 — 导出用户数据 (CSV) */
export async function exportUsersCsv(): Promise<Blob> {
  return request.get('/admin/users/export', { responseType: 'blob' })
}

/** 管理员 — 创建用户 */
export async function createUser(data: UserCreate): Promise<UserInfo> {
  return request.post('/admin/users', data)
}

/** 管理员 — 更新用户 */
export async function updateUser(userId: number, data: UserUpdate): Promise<UserInfo> {
  return request.put(`/admin/users/${userId}`, data)
}

/** 管理员 — 删除用户 */
export async function deleteUser(userId: number): Promise<void> {
  return request.delete(`/admin/users/${userId}`)
}

/** 管理员 — 切换用户激活/禁用状态 */
export async function toggleUserActive(userId: number): Promise<UserInfo> {
  return request.patch(`/admin/users/${userId}/toggle-active`)
}

// ==================== 媒体管理 ====================

/** 管理员 — 获取媒体文章列表 */
export async function getAdminMediaPosts(params?: {
  page?: number
  page_size?: number
  search?: string
}): Promise<PaginatedResponse<MediaPost>> {
  return request.get('/admin/media', { params })
}

/** 管理员 — 创建媒体文章 */
export async function createMediaPost(data: MediaPostCreate): Promise<MediaPost> {
  return request.post('/admin/media', data)
}

/** 管理员 — 更新媒体文章 */
export async function updateMediaPost(postId: number, data: MediaPostUpdate): Promise<MediaPost> {
  return request.put(`/admin/media/${postId}`, data)
}

/** 管理员 — 删除媒体文章 */
export async function deleteMediaPost(postId: number): Promise<void> {
  return request.delete(`/admin/media/${postId}`)
}

/** 管理员 — 上传媒体文件 */
export async function uploadMediaFile(
  file: File,
  postId?: number,
  fileType?: string
): Promise<{
  file_url: string
  file_size: number
  original_name: string
  file_type: string
  attachment?: unknown
}> {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/admin/media/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    params: { post_id: postId, file_type: fileType },
  })
}

/** 管理员 — 删除附件 */
export async function deleteAttachment(attachmentId: number): Promise<void> {
  return request.delete(`/admin/media/attachments/${attachmentId}`)
}

// ==================== 留言管理 ====================

/** 管理员 — 获取留言列表 */
export async function getMessages(params?: {
  page?: number
  page_size?: number
  is_read?: boolean
}): Promise<PaginatedResponse<Message>> {
  return request.get('/admin/messages', { params })
}

/** 管理员 — 标记留言已读 */
export async function markMessageRead(messageId: number): Promise<Message> {
  return request.patch(`/admin/messages/${messageId}/read`)
}

/** 管理员 — 删除留言 */
export async function deleteMessage(messageId: number): Promise<void> {
  return request.delete(`/admin/messages/${messageId}`)
}

// ==================== 关于页面管理 ====================

/** 管理员 -- 获取关于页面内容 */
export async function getAdminAboutContent(): Promise<AboutContent> {
  return request.get('/about/admin')
}

/** 管理员 -- 更新关于页面内容 */
export async function updateAdminAboutContent(data: AboutContentUpdate): Promise<AboutContent> {
  return request.put('/about/admin', data)
}

// ==================== 统计 & 清理 ====================

/** 获取后台统计数据 */
export async function getStats(): Promise<Stats> {
  return request.get('/admin/stats')
}

/** 清理未使用的媒体文件 */
export async function cleanupMedia(): Promise<{ cleaned: number; message: string }> {
  return request.post('/admin/cleanup')
}

export const adminAPI = {
  // 用户
  getUsers, exportUsersCsv, createUser, updateUser, deleteUser, toggleUserActive,
  // 媒体
  getAdminMediaPosts, createMediaPost, updateMediaPost, deleteMediaPost,
  uploadMediaFile, deleteAttachment,
  // 留言
  getMessages, markMessageRead, deleteMessage,
  // 关于
  getAdminAboutContent, updateAdminAboutContent,
  // 统计 & 清理
  getStats, cleanupMedia,
  // 站点配置
  getSiteConfig, updateSiteConfig, uploadPanorama,
}

// ==================== 站点配置 ====================

export interface SiteConfig {
  home_panorama: string
  beian_icp: string
  beian_police: string
  beian_police_url: string
  map_url: string
  registration_enabled: string
}

/** 获取站点配置（管理员） */
export async function getSiteConfig(): Promise<Record<string, string>> {
  return request.get('/site/admin')
}

/** 更新站点配置 */
export async function updateSiteConfig(data: Partial<SiteConfig>): Promise<Record<string, string>> {
  return request.put('/site/admin', data)
}

/** 上传全景图 */
export async function uploadPanorama(file: File): Promise<{ url: string }> {
  const fd = new FormData()
  fd.append('file', file)
  return request.post('/site/admin/panorama', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}