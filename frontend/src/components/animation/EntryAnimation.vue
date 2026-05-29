<!-- ============================================================
  CubicCQ Frontend — CSS 渐入入场动画
  动画结束后通知 App.vue 切换到主页
  预留 Lottie/GIF 替换接口
============================================================ -->

<script setup lang="ts">
import { onMounted } from 'vue'
import { useAnimation } from '@/composables/useAnimation'

const emit = defineEmits<{
  (e: 'animation-end'): void
}>()

const { isPlaying, endAnimation } = useAnimation(3000, 'css')

/**
 * 动画结束后触发切换
 * CSS 动画持续约 3 秒
 */
onMounted(() => {
  setTimeout(() => {
    endAnimation()
    emit('animation-end')
  }, 3000)
})
</script>

<template>
  <div
    v-if="isPlaying"
    class="entry-animation fixed inset-0 z-50
           flex flex-col items-center justify-center
           bg-black overflow-hidden"
  >
    <!-- 主标题渐入 -->
    <h1
      class="title text-white text-4xl md:text-6xl lg:text-7xl font-bold
             tracking-widest select-none"
    >
      <span class="inline-block animate-title-in">方</span>
      <span class="inline-block animate-title-in" style="animation-delay: 0.1s">块</span>
      <span class="inline-block animate-title-in" style="animation-delay: 0.2s">重</span>
      <span class="inline-block animate-title-in" style="animation-delay: 0.3s">邮</span>
    </h1>

    <!-- 副标题渐入 -->
    <p
      class="subtitle text-white/60 text-lg md:text-xl mt-6
             animate-subtitle-in select-none"
    >
      CubicCQUPT
    </p>

    <!-- 加载指示器 -->
    <div
      class="loading-dot mt-12 flex gap-2 animate-dot-in"
    >
      <span class="w-2 h-2 bg-white/40 rounded-full animate-pulse"></span>
      <span class="w-2 h-2 bg-white/40 rounded-full animate-pulse" style="animation-delay: 0.2s"></span>
      <span class="w-2 h-2 bg-white/40 rounded-full animate-pulse" style="animation-delay: 0.4s"></span>
    </div>
  </div>
</template>

<style scoped>
/** 标题逐字渐入 + 上移 */
@keyframes title-in {
  0% {
    opacity: 0;
    transform: translateY(30px) scale(1.1);
  }
  60% {
    opacity: 1;
    transform: translateY(-5px) scale(1);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.animate-title-in {
  animation: title-in 0.8s ease-out forwards;
  opacity: 0;
}

/** 副标题渐入 */
@keyframes subtitle-in {
  0% {
    opacity: 0;
    transform: translateY(20px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-subtitle-in {
  animation: subtitle-in 1s ease-out 0.5s forwards;
  opacity: 0;
}

/** 加载点渐入 */
@keyframes dot-in {
  0% {
    opacity: 0;
  }
  100% {
    opacity: 1;
  }
}

.animate-dot-in {
  animation: dot-in 0.5s ease-out 1.2s forwards;
  opacity: 0;
}
</style>
