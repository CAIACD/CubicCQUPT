<!-- ============================================================
  CubicCQUPT Frontend — 底部备案信息
  从站点配置读取，缓存到 localStorage 避免重复请求
============================================================ -->

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import request from '@/api/request'

defineProps<{ dark?: boolean; fixed?: boolean }>()

const CACHE_KEY = 'cubic_beian_cache'

const beianIcp = ref('')
const beianPolice = ref('')
const beianPoliceUrl = ref('')

function loadFromCache() {
  try {
    const cached = localStorage.getItem(CACHE_KEY)
    if (cached) {
      const data = JSON.parse(cached)
      beianIcp.value = data.icp || ''
      beianPolice.value = data.police || ''
      beianPoliceUrl.value = data.policeUrl || ''
      return true
    }
  } catch { /* 缓存损坏，忽略 */ }
  return false
}

function saveToCache(icp: string, police: string, policeUrl: string) {
  try {
    localStorage.setItem(CACHE_KEY, JSON.stringify({ icp, police, policeUrl }))
  } catch { /* localStorage 不可用 */ }
}

onMounted(async () => {
  // 优先从缓存读取
  if (loadFromCache()) return

  // 缓存没有再从 API 拉
  try {
    const res: any = await request.get('/site/public')
    beianIcp.value = res?.beian_icp || ''
    beianPolice.value = res?.beian_police || ''
    beianPoliceUrl.value = res?.beian_police_url || ''
    saveToCache(beianIcp.value, beianPolice.value, beianPoliceUrl.value)
  } catch { /* 保持空 */ }
})
</script>

<template>
  <footer
    class="py-1 footer-bar text-xs flex flex-wrap justify-center items-center gap-x-4 gap-y-1"
    :class="fixed || dark ? 'fixed bottom-0 left-0 right-0 z-30 text-white/50' : 'relative text-gray-400 bg-white'
  ">
    <span>© 2026 CubicCQUPT 方块重邮</span>
    <template v-if="beianIcp">
      <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener" class="hover:underline">{{ beianIcp }}</a>
    </template>
    <template v-if="beianPolice && beianPoliceUrl">
      <a :href="beianPoliceUrl" target="_blank" rel="noopener" class="hover:underline flex items-center gap-0.5">
        <img src="/beian.png" class="w-3.5 h-4" alt="" />
        {{ beianPolice }}
      </a>
    </template>
  </footer>
</template>

<style scoped>
.footer-bar {
  pointer-events: auto;
}
</style>
