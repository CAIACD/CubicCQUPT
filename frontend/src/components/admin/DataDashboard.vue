<!-- CubicCQUPT 数据看板 -->
<script setup lang="ts">
import type { Stats } from '@/types/stats'

defineProps<{ stats: Stats }>()
</script>

<template>
  <div>
    <!-- 统计卡片 -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
      <el-card shadow="never" class="!border-gray-100">
        <p class="text-xs text-gray-400 uppercase tracking-wide mb-1">注册用户</p>
        <p class="text-2xl font-bold text-gray-800">{{ stats.total_users }}</p>
      </el-card>
      <el-card shadow="never" class="!border-gray-100">
        <p class="text-xs text-gray-400 uppercase tracking-wide mb-1">影像文章</p>
        <p class="text-2xl font-bold text-gray-800">{{ stats.total_media_posts }}</p>
      </el-card>
      <el-card shadow="never" class="!border-gray-100">
        <p class="text-xs text-gray-400 uppercase tracking-wide mb-1">留言总数</p>
        <p class="text-2xl font-bold text-gray-800">{{ stats.total_messages }}</p>
      </el-card>
      <el-card shadow="never" class="!border-gray-100">
        <p class="text-xs text-gray-400 uppercase tracking-wide mb-1">未读留言</p>
        <p class="text-2xl font-bold" :class="stats.unread_messages > 0 ? 'text-red-500' : 'text-gray-800'">
          {{ stats.unread_messages }}
        </p>
      </el-card>
    </div>

    <!-- 浏览量概况 -->
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
      <el-card shadow="never" class="!border-gray-100">
        <p class="text-xs text-gray-400 uppercase tracking-wide mb-1">总访问量（页面 PV）</p>
        <p class="text-3xl font-bold text-blue-600">{{ stats.total_page_views }}</p>
      </el-card>
    </div>

    <!-- 热门文章排行 -->
    <el-card shadow="never" class="!border-gray-100">
      <template #header><span class="text-sm font-semibold text-gray-700">热门文章排行</span></template>
      <el-table :data="stats.popular_posts" empty-text="暂无数据" size="small"
        :header-cell-style="{ background:'#f9fafb', color:'#6b7280', fontWeight:500 }">
        <el-table-column label="#" width="50" type="index" />
        <el-table-column label="标题" min-width="200">
          <template #default="{ row }"><span class="truncate block max-w-xs">{{ row.title }}</span></template>
        </el-table-column>
        <el-table-column prop="view_count" label="浏览量" width="90" sortable />
        <el-table-column prop="is_published" label="状态" width="70">
          <template #default="{ row }">
            <el-tag :type="row.is_published ? 'success' : 'warning'" size="small" effect="plain">
              {{ row.is_published ? '已发' : '草稿' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="attachments_count" label="附件" width="60" align="center" />
      </el-table>
    </el-card>
  </div>
</template>
