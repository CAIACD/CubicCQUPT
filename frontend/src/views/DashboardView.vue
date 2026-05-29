<!-- CubicCQUPT 管理后台 — Tab 容器 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { adminAPI } from '@/api/admin'
import type { Stats } from '@/types/stats'

import ProfilePanel from '@/components/admin/ProfilePanel.vue'
import DataDashboard from '@/components/admin/DataDashboard.vue'
import UserManager from '@/components/admin/UserManager.vue'
import MediaManager from '@/components/admin/MediaManager.vue'
import MessageManager from '@/components/admin/MessageManager.vue'
import AboutEditor from '@/components/admin/AboutEditor.vue'
import SiteSettings from '@/components/admin/SiteSettings.vue'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(true)
const activeTab = ref('dashboard')
const stats = ref<Stats>({
  total_users: 0, total_media_posts: 0, total_messages: 0, unread_messages: 0,
  total_page_views: 0, popular_posts: [],
})

async function loadStats() {
  try { stats.value = await adminAPI.getStats() } catch { /* */ }
}

onMounted(async () => {
  if (!authStore.user) {
    try { await authStore.fetchUser() } catch { router.push('/login'); return }
  }
  if (!authStore.isAdmin) {
    router.push('/profile')
    return
  }
  loading.value = false
  await loadStats()
})

function handleLogout() {
  authStore.logout(); ElMessage.success('已退出'); router.push('/')
}

function onTabChange() { loadStats() }
</script>

<template>
  <div class="dashboard-view p-8 max-w-6xl mx-auto w-full">
    <h1 class="text-3xl font-bold text-gray-800 mb-6">管理后台</h1>

    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>

    <template v-else>
      <el-tabs v-model="activeTab" type="border-card" @tab-change="onTabChange" class="dashboard-tabs">
        <el-tab-pane label="个人信息" name="profile">
          <div class="py-4"><ProfilePanel @logout="handleLogout" /></div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="数据看板" name="dashboard">
          <div class="py-4"><DataDashboard :stats="stats" /></div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="用户管理" name="users">
          <div class="py-4">
            <div class="text-sm text-gray-500 mb-4">注册用户 <b class="text-gray-800">{{ stats.total_users }}</b></div>
            <UserManager @stats-change="loadStats" />
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="影像资料" name="media">
          <div class="py-4">
            <div class="text-sm text-gray-500 mb-4">文章 <b class="text-gray-800">{{ stats.total_media_posts }}</b></div>
            <MediaManager @stats-change="loadStats" />
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="留言管理" name="messages">
          <div class="py-4">
            <div class="text-sm text-gray-500 mb-4">留言 <b class="text-gray-800">{{ stats.total_messages }}</b> · 未读 <b class="text-red-500">{{ stats.unread_messages }}</b></div>
            <MessageManager @stats-change="loadStats" />
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="关于页面" name="about">
          <div class="py-4"><AboutEditor /></div>
        </el-tab-pane>

        <el-tab-pane v-if="authStore.isAdmin" label="站点设置" name="settings">
          <div class="py-4"><SiteSettings /></div>
        </el-tab-pane>
      </el-tabs>
    </template>
  </div>
</template>

<style scoped>
.dashboard-tabs { min-height: 65vh; }
</style>
