<!-- ============================================================
  CubicCQUPT Frontend -- 主页布局组件
  全景背景 + 左侧导航 + 底部备案 + 子页面路由视图
============================================================ -->

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import SideNav from './SideNav.vue'
import FooterBar from './FooterBar.vue'

const route = useRoute()
const isHome = computed(() => route.path === '/')
const isMap = computed(() => route.path === '/map')
const showFooter = computed(() => !isMap.value)
</script>

<template>
  <div
    class="app-layout relative w-screen h-screen"
    :class="isHome ? 'overflow-hidden' : 'overflow-y-auto overflow-x-hidden bg-white light-scroll'"
  >
    <!-- 全景背景容器（只在首页显示） -->
    <div
      v-show="isHome"
      id="panorama-container"
      class="absolute inset-0 z-0"
    ></div>

    <!-- 左侧导航栏 -->
    <SideNav :home="isHome" />

    <!-- 主内容区 -->
    <main
      class="relative ml-16 flex items-start justify-center"
      :class="isHome
        ? 'h-full items-center pointer-events-none z-10'
        : isMap
          ? 'h-full z-10'
          : 'min-h-[calc(100vh-40px)] pb-10 z-10'"
    >
      <router-view />
    </main>

    <!-- 底部备案信息（地图页不显示） -->
    <FooterBar v-if="showFooter" :dark="isHome" />
  </div>
</template>

<style>
/* 非首页白色滚轮 — 作用于 .light-scroll 自身及其子元素 */
.light-scroll::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.light-scroll::-webkit-scrollbar-track {
  background: transparent;
}
.light-scroll::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.15);
  border-radius: 3px;
}
.light-scroll::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.25);
}
</style>
