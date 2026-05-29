// ============================================================
// CubicCQ Frontend — API 通用响应类型
// ============================================================

/** 通用 API 响应包装 */
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

/** 分页响应 */
export interface PaginatedResponse<T> {
  total: number
  items: T[]
  page: number
  page_size: number
}
