<!-- ============================================================
  CubicCQUPT Frontend — 首页
  全景背景从站点配置动态读取，无配置时回落默认图
============================================================ -->

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { usePanorama } from '@/composables/usePanorama'
import request from '@/api/request'

const FALLBACK = '/panorama/default.jpg'

onMounted(async () => {
  let imagePath = FALLBACK

  try {
    const res: any = await request.get('/site/public')
    if (res?.home_panorama) {
      imagePath = res.home_panorama
    }
  } catch { /* 保持默认 */ }

  await nextTick()
  try {
    const panorama = usePanorama('panorama-container', imagePath)
    panorama.init()
  } catch (e: any) {
    console.error('Panorama init error:', e.message)
  }
})
</script>

<template>
  <div class="home-view flex flex-col items-center justify-center text-center px-6 pointer-events-none">
    <!-- 主标题 -->
    <h1 class="text-4xl md:text-6xl lg:text-7xl font-bold text-white text-shadow mb-6 pointer-events-none select-none">
      方块重邮
    </h1>

    <!-- 副标题 -->
    <p class="text-lg md:text-xl text-white/70 text-shadow mb-8 pointer-events-none select-none">
      CubicCQUPT — 探索重邮的方块世界
    </p>

    <!-- 探索按钮 -->
    <router-link
      to="/map"
      class="inline-block px-8 py-3 glass text-white rounded-full
             hover:bg-white/15 transition-all duration-300
             text-lg font-medium pointer-events-auto"
    >
      开始探索 →
    </router-link>
  </div>
</template>

<style scoped>
.home-view {
  min-height: calc(100vh - 36px);
}
</style>
