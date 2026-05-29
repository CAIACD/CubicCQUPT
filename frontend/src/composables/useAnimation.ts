// ============================================================
// CubicCQ Frontend — 入场动画逻辑
// 管理动画状态、支持后续替换为 Lottie/GIF
// ============================================================

import { ref, type Ref } from 'vue'

/** 动画类型枚举，预留 Lottie/GIF 扩展 */
export type AnimationType = 'css' | 'lottie' | 'gif'

/**
 * 入场动画组合式函数
 * @param durationMs - CSS 动画持续时长 (ms)
 * @param type - 动画类型（预留扩展）
 * @returns 动画控制接口
 */
export function useAnimation(durationMs: number = 3000, type: AnimationType = 'css') {
  /** 动画是否正在播放 */
  const isPlaying: Ref<boolean> = ref(true)
  /** 动画是否已结束 */
  const isEnded: Ref<boolean> = ref(false)
  /** 当前动画类型 */
  const animationType: Ref<AnimationType> = ref(type)

  /**
   * 结束动画
   * 触发后续页面切换逻辑
   */
  function endAnimation() {
    isPlaying.value = false
    isEnded.value = true
  }

  /**
   * 切换动画类型（预留接口）
   */
  function setAnimationType(newType: AnimationType) {
    animationType.value = newType
  }

  /**
   * 重置动画（预留，可用于重播）
   */
  function reset() {
    isPlaying.value = true
    isEnded.value = false
  }

  return {
    isPlaying,
    isEnded,
    animationType,
    endAnimation,
    setAnimationType,
    reset,
  }
}
