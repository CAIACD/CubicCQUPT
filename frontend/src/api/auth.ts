// ============================================================
// CubicCQ Frontend — 认证 API
// 登录、注册、刷新 Token
// ============================================================

import request from './request'
import type { LoginRequest, RegisterRequest, TokenResponse } from '@/types/user'

/** 登录 */
export async function login(data: LoginRequest): Promise<TokenResponse> {
  return request.post('/auth/login', data)
}

/** 注册 */
export async function register(data: RegisterRequest): Promise<TokenResponse> {
  return request.post('/auth/register', data)
}

export const authAPI = { login, register }
