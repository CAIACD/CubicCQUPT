import request from './request'
import type { AboutContent } from '@/types/about'

/** 公开接口：获取关于页面内容 */
export async function getAboutContent(): Promise<AboutContent> {
  return request.get('/about/public')
}

export const aboutAPI = { getAboutContent }
