// ============================================================
// CubicCQ Frontend — 用户类型定义
// ============================================================

/** 用户信息 */
export interface UserInfo {
  id: number
  username: string
  email: string
  avatar_url?: string | null
  role: string
  is_active: boolean
  is_verified: boolean
  created_at: string
  updated_at: string
}

/** 登录请求 */
export interface LoginRequest {
  username: string
  password: string
}

/** 注册请求 */
export interface RegisterRequest {
  username: string
  email: string
  password: string
}

/** Token 响应 */
export interface TokenResponse {
  access_token: string
  token_type: string
  user: UserInfo
}

/** 用户信息更新 */
export interface UserUpdate {
  username?: string
  email?: string
  role?: string
  is_active?: boolean
}

/** 管理员创建用户请求 */
export interface UserCreate {
  username: string
  email: string
  password: string
  role?: string
  is_active?: boolean
}
