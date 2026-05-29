<!-- ============================================================
  CubicCQUPT Frontend — 根组件
============================================================ -->

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import EntryAnimation from '@/components/animation/EntryAnimation.vue'
import AppLayout from '@/components/layout/AppLayout.vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()

/**
 * 控制入场动画是否播放完毕
 * 动画结束后切换显示主页
 */
const animationComplete = ref(false)

/** 入场动画结束回调 */
const onAnimationEnd = () => {
  animationComplete.value = true
}

/** 页面加载时从 localStorage 恢复登录状态 */
onMounted(() => {
  authStore.init()
})
</script>

<template>
  <div class="app-root w-screen h-screen overflow-hidden bg-black">
    <!-- 入场动画层 -->
    <Transition name="fade-appear">
      <EntryAnimation
        v-if="!animationComplete"
        @animation-end="onAnimationEnd"
      />
    </Transition>

    <!-- 主页层 -->
    <Transition name="fade-appear">
      <AppLayout v-if="animationComplete" />
    </Transition>
  </div>
</template>

<style scoped>
/* 入场动画过渡 */
.fade-appear-enter-active {
  transition: opacity 0.8s ease-in-out;
}
.fade-appear-leave-active {
  transition: opacity 0.6s ease-in-out;
}
.fade-appear-enter-from,
.fade-appear-leave-to {
  opacity: 0;
}
</style>
