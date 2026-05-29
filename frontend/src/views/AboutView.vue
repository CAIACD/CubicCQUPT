<!-- CubicCQUPT 关于页面 — 从后端动态获取 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { aboutAPI } from '@/api/about'
import type { CreditEntry } from '@/types/about'

const overview = ref('')
const credits = ref<CreditEntry[]>([])
const loading = ref(true)
const error = ref(false)

async function loadAbout() {
  loading.value = true; error.value = false
  try {
    const res = await aboutAPI.getAboutContent()
    overview.value = res.overview || ''
    credits.value = res.credits || []
  } catch {
    error.value = true
    overview.value = '<p>「方块重邮」是一个基于 Minecraft 的重庆邮电大学校园重建项目。</p>'
    credits.value = [
      { name: 'HHHHFUR', role: '方块重邮建造者', desc: 'B站UID：647636384' },
      { name: 'GarbageOoze', role: '服务器及网站搭建者、维护者', desc: '' },
      { name: '云鱼', role: '一条云上的鱼，网站的日常运维', desc: '' },
      { name: '小鲨鱼', role: '云鱼的姐姐，服务器的日常运维', desc: '' },
    ]
  } finally { loading.value = false }
}

onMounted(() => loadAbout())
</script>

<template>
  <div class="about-view p-8 max-w-3xl mx-auto w-full">
    <h1 class="text-3xl font-bold text-gray-800 mb-6">关于 CubicCQUPT</h1>

    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>

    <template v-else>
      <el-card shadow="never" class="!border-gray-100 mb-6">
        <template #header><span class="text-base font-semibold text-gray-800">项目介绍</span></template>
        <div class="prose prose-gray max-w-none text-gray-600 leading-relaxed" v-html="overview || '内容加载中...'" />
      </el-card>

      <el-card shadow="never" class="!border-gray-100">
        <template #header><span class="text-base font-semibold text-gray-800">鸣谢</span></template>
        <div v-if="credits.length === 0" class="text-gray-400 text-sm">暂无鸣谢信息</div>
        <div v-else class="space-y-4">
          <div v-for="(item, idx) in credits" :key="idx" class="flex items-start gap-3">
            <template v-if="item.avatar_url">
              <el-avatar :size="40" :src="item.avatar_url" class="shrink-0" />
            </template>
            <span v-else class="w-10 h-10 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center text-sm font-medium shrink-0">
              {{ item.name ? item.name.charAt(0).toUpperCase() : '?' }}
            </span>
            <div>
              <p class="text-gray-800 font-medium">{{ item.name }}</p>
              <p class="text-sm text-gray-500">{{ item.role }}</p>
              <p v-if="item.desc" class="text-xs text-gray-400 mt-0.5">{{ item.desc }}</p>
            </div>
          </div>
        </div>
      </el-card>

      <div v-if="error" class="mt-4 text-center text-xs text-gray-400">数据加载失败，已显示默认内容</div>
    </template>
  </div>
</template>

<style scoped>
.about-view { min-height: 80vh; }
</style>
<style>
.prose a { color: #3b82f6; text-decoration: underline; }
.prose img { max-width: 100%; border-radius: 8px; margin: 1rem 0; }
.prose h2 { font-size: 1.25rem; font-weight: 600; margin: 1rem 0 0.5rem; color: #1f2937; }
.prose p { margin: 0.5rem 0; }
</style>
