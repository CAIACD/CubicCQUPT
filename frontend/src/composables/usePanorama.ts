// ============================================================
// CubicCQ Frontend — 全景交互封装
// Pannellum 360° 全景：初始化、自动旋转、暂停/恢复
// ============================================================
// Pannellum 通过 index.html 中的 <script> 标签加载，暴露 window.pannellum.viewer()

import { ref, onUnmounted, type Ref } from 'vue'

/**
 * 全景交互组合式函数
 * @param containerId - 全景容器元素的 ID
 * @param imagePath - 全景图路径（相对 public）
 * @returns 全景控制接口
 */
export function usePanorama(containerId: string, imagePath: string) {
  /** Pannellum 视图实例引用 */
  const viewer: Ref<any> = ref(null)

  /** 是否处于鼠标拖拽状态 */
  const isDragging = ref(false)
  /** 拖拽结束后的计时器 ID */
  let resumeTimer: ReturnType<typeof setTimeout> | null = null

  /**
   * 初始化全景
   * - 创建 Pannellum 实例
   * - 开启 0.5°/s 自动旋转
   * - 绑定鼠标/触摸事件
   */
  function init() {
    try {
      // 如果已存在实例，先销毁
      if (viewer.value) {
        viewer.value.destroy()
      }

      const pano = (window as any).pannellum
      if (typeof pano.viewer !== 'function') {
        console.error('usePanorama: window.pannellum.viewer is not a function')
        return
      }

      viewer.value = pano.viewer(containerId, {
        type: 'equirectangular',
        panorama: imagePath,
        autoLoad: true,
        autoRotate: 0.5,
        compass: false,
        showZoomCtrl: false,
        showFullscreenCtrl: false,
        mouseZoom: true,
        draggable: true,
        hotSpotDebug: false,
        hfov: 100,
        pitch: 0,
        yaw: 0,
      })

      // 绑定用户交互事件
      const container = document.getElementById(containerId)
      if (container) {
        container.addEventListener('mousedown', onDragStart)
        container.addEventListener('touchstart', onDragStart)
        container.addEventListener('mouseup', onDragEnd)
        container.addEventListener('touchend', onDragEnd)
      }
    } catch (e) {
      console.error('usePanorama init error:', e)
    }
  }

  /** 拖拽开始：暂停自动旋转 */
  function onDragStart() {
    isDragging.value = true
    if (viewer.value) {
      viewer.value.stopAutoRotate()
    }
    if (resumeTimer) {
      clearTimeout(resumeTimer)
      resumeTimer = null
    }
  }

  /** 拖拽结束：5 秒后恢复自动旋转 */
  function onDragEnd() {
    isDragging.value = false
    resumeTimer = setTimeout(() => {
      if (viewer.value && !isDragging.value) {
        viewer.value.startAutoRotate()
      }
      resumeTimer = null
    }, 5000)
  }

  /** 暂停自动旋转 */
  function pauseAutoRotate() {
    if (viewer.value) {
      viewer.value.stopAutoRotate()
    }
  }

  /** 恢复自动旋转 */
  function resumeAutoRotate() {
    if (viewer.value) {
      viewer.value.startAutoRotate()
    }
  }

  /** 销毁实例 */
  function destroy() {
    if (resumeTimer) {
      clearTimeout(resumeTimer)
      resumeTimer = null
    }
    if (viewer.value) {
      viewer.value.destroy()
      viewer.value = null
    }
  }

  // 组件卸载时自动清理
  onUnmounted(() => {
    destroy()
  })

  return {
    viewer,
    isDragging,
    init,
    destroy,
    pauseAutoRotate,
    resumeAutoRotate,
  }
}
