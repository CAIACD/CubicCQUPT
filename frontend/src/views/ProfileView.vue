<!-- CubicCQUPT 个人中心 — 普通用户个人主页 -->
<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import ProfilePanel from '@/components/admin/ProfilePanel.vue'

const router = useRouter()
const authStore = useAuthStore()

function handleLogout() {
  authStore.logout()
  ElMessage.success('已退出')
  router.push('/')
}
</script>

<template>
  <div class="profile-view p-8 max-w-6xl mx-auto w-full">
    <h1 class="text-3xl font-bold text-gray-800 mb-6">个人中心</h1>
    <ProfilePanel @logout="handleLogout" />
  </div>
</template>

<style scoped>
.profile-view { min-height: calc(100vh - 60px); }
</style>
