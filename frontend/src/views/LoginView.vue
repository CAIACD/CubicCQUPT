<!-- ============================================================
  CubicCQUPT Frontend — 登录页面
============================================================ -->

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

/** 登录表单 */
const loginForm = ref({
  username: '',
  password: '',
})

/** 表单加载状态 */
const loading = ref(false)

/** 登录 */
async function handleLogin() {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('请填写用户名和密码')
    return
  }

  loading.value = true
  try {
    await authStore.login(loginForm.value.username, loginForm.value.password)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch (err: any) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-view flex items-center justify-center p-8 w-full">
    <div class="bg-white border border-gray-100 rounded-xl p-8 w-full max-w-sm shadow-sm">
      <h1 class="text-2xl font-bold text-gray-800 text-center mb-6">登录</h1>

      <form @submit.prevent="handleLogin" class="space-y-5">
        <!-- 用户名 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">用户名</label>
          <input
            v-model="loginForm.username"
            type="text"
            placeholder="请输入用户名"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <!-- 密码 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">密码</label>
          <input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <!-- 提交 -->
        <button
          type="submit"
          :disabled="loading"
          class="w-full py-3 bg-blue-500 text-white rounded-lg
                 hover:bg-blue-600 transition-all duration-300
                 font-medium disabled:opacity-50"
        >
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>

      <!-- 注册链接 -->
      <p class="text-center mt-4 text-gray-500 text-sm">
        还没有账号？
        <router-link to="/register" class="text-blue-500 hover:underline">立即注册</router-link>
      </p>
    </div>
  </div>
</template>
