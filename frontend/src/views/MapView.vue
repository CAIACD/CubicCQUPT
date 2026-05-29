<!-- CubicCQUPT 地图页 — 从站点配置读取地图 URL -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import request from '@/api/request'

const mapUrl = ref('')

onMounted(async () => {
  try {
    const res: any = await request.get('/site/public')
    if (res?.map_url) {
      mapUrl.value = res.map_url
    }
  } catch { /* 无配置时保持空 */ }
})
</script>

<template>
  <div class="map-view w-full h-full">
    <iframe v-if="mapUrl" :src="mapUrl" class="w-full h-full border-0" allowfullscreen />
    <div v-else class="flex items-center justify-center h-full text-gray-400 text-sm">
      请先到后台 → 站点设置 配置地图链接
    </div>
  </div>
</template>
