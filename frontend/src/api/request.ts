// ============================================================
// CubicCQ Frontend — Axios 实例与拦截器
// 自动附加 JWT Token、统一错误处理
// ============================================================

import axios, { type AxiosInstance, type AxiosResponse, type InternalAxiosRequestConfig } from 'axios'
import { ElMessage } from 'element-plus'

/** 创建 Axios 实例 */
const request: AxiosInstance = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

/**
 * 请求拦截器
 * 自动从 localStorage 读取 Token 并附加到 Authorization Header
 */
request.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('token')
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器
 * 统一错误提示，401 自动跳转登录
 */
request.interceptors.response.use(
  (response: AxiosResponse) => {
    return response.data
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response

      switch (status) {
        case 401:
          // 登录接口返回 401 是「用户名或密码错误」，不是 Token 过期
          if (error.config?.url?.includes('/auth/login')) {
            ElMessage.error(data?.detail || '用户名或密码错误')
          } else {
            // Token 过期/无效，清除登录状态
            localStorage.removeItem('token')
            ElMessage.error('登录已过期，请重新登录')
            window.location.href = '/login'
          }
          break
        case 403:
          ElMessage.error('权限不足')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 422:
          ElMessage.error(data?.detail?.[0]?.msg || '数据验证失败')
          break
        default:
          ElMessage.error(data?.detail || '服务器错误，请稍后重试')
      }
    } else {
      ElMessage.error('网络错误，请检查连接')
    }
    return Promise.reject(error)
  }
)

export default request
