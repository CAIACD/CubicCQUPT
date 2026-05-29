// ============================================================
// CubicCQ Frontend — 认证状态管理 (Pinia)
// 管理登录状态、用户信息、Token
// ============================================================

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { UserInfo } from '@/types/user'
import { authAPI } from '@/api/auth'
import { userAPI } from '@/api/user'

export const useAuthStore = defineStore('auth', () => {
  // ========== State ==========
  /** JWT Token */
  const token = ref<string | null>(localStorage.getItem('token'))
  /** 当前用户信息 */
  const user = ref<UserInfo | null>(null)
  /** 是否已加载用户信息 */
  const initialized = ref(false)

  // ========== Getters ==========
  /** 是否已登录 */
  const isLoggedIn = computed(() => !!token.value)
  /** 是否为管理员 */
  const isAdmin = computed(() => user.value?.role === 'admin')

  // ========== Actions ==========

  /** 登录 */
  async function login(username: string, password: string) {
    const res = await authAPI.login({ username, password })
    token.value = res.access_token
    user.value = res.user
    localStorage.setItem('token', res.access_token)
  }

  /** 注册 */
  async function register(username: string, email: string, password: string) {
    const res = await authAPI.register({ username, email, password })
    token.value = res.access_token
    user.value = res.user
    localStorage.setItem('token', res.access_token)
  }

  /** 获取当前用户信息 */
  async function fetchUser() {
    if (!token.value) return
    try {
      const res = await userAPI.getMe()
      user.value = res
    } catch {
      // Token 过期，清除登录状态
      logout()
    }
  }

  /** 初始化（刷新页面时从 localStorage 恢复并获取用户信息） */
  async function init() {
    if (token.value) {
      await fetchUser()
    }
    initialized.value = true
  }

  /** 登出 */
  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
  }

  return {
    // State
    token,
    user,
    initialized,
    // Getters
    isLoggedIn,
    isAdmin,
    // Actions
    login,
    register,
    fetchUser,
    init,
    logout,
  }
})
