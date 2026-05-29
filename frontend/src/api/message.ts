// ============================================================
// CubicCQ Frontend — 留言 API（公开接口）
// ============================================================

import request from './request'
import type { Message, MessageCreate } from '@/types/message'

/** 公开接口：提交留言 */
export async function submitMessage(data: MessageCreate): Promise<Message> {
  return request.post('/message/submit', data)
}

export const messageAPI = { submitMessage }
