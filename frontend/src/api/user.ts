// ============================================================
// CubicCQ Frontend — 用户 API
// 获取用户信息、更新资料、修改密码、上传头像
// ============================================================

import request from './request'
import type { UserInfo, UserUpdate } from '@/types/user'

/** 获取当前用户信息 */
export async function getMe(): Promise<UserInfo> {
  return request.get('/user/me')
}

/** 更新当前用户信息 */
export async function updateMe(data: UserUpdate): Promise<UserInfo> {
  return request.put('/user/me', data)
}

/** 修改密码 */
export async function changePassword(
  oldPassword: string,
  newPassword: string,
): Promise<{ message: string }> {
  return request.put('/user/password', {
    old_password: oldPassword,
    new_password: newPassword,
  })
}

/** 上传头像 */
export async function uploadAvatar(file: File): Promise<UserInfo> {
  const formData = new FormData()
  formData.append('file', file)
  return request.post('/user/avatar', formData)
}

export const userAPI = { getMe, updateMe, changePassword, uploadAvatar }
