<!-- ============================================================
  CubicCQUPT Frontend — 注册页面
============================================================ -->

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import request from '@/api/request'

const router = useRouter()
const authStore = useAuthStore()

const registrationEnabled = ref(true)

onMounted(async () => {
  try {
    const res: any = await request.get('/site/public')
    registrationEnabled.value = res?.registration_enabled !== 'false'
  } catch { /* 保持默认 */ }
})

/** 注册表单 */
const registerForm = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
})

/** 表单加载状态 */
const loading = ref(false)

/** 注册 */
async function handleRegister() {
  const { username, email, password, confirmPassword } = registerForm.value

  if (!username || !email || !password || !confirmPassword) {
    ElMessage.warning('请填写所有字段')
    return
  }

  if (password !== confirmPassword) {
    ElMessage.warning('两次密码不一致')
    return
  }

  loading.value = true
  try {
    await authStore.register(username, email, password)
    ElMessage.success('注册成功')
    router.push('/dashboard')
  } catch (err: any) {
    // 错误已在拦截器中处理
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="register-view flex items-center justify-center p-8 w-full">
    <div class="bg-white border border-gray-100 rounded-xl p-8 w-full max-w-sm shadow-sm">
      <template v-if="!registrationEnabled">
        <h1 class="text-2xl font-bold text-gray-800 text-center mb-6">注册</h1>
        <div class="text-center py-8">
          <p class="text-gray-400 mb-4">注册功能已关闭</p>
          <router-link to="/login" class="text-blue-500 hover:underline text-sm">已有账号？去登录</router-link>
        </div>
      </template>
      <template v-else>
      <h1 class="text-2xl font-bold text-gray-800 text-center mb-6">注册</h1>

      <form @submit.prevent="handleRegister" class="space-y-5">
        <!-- 用户名 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">用户名</label>
          <input
            v-model="registerForm.username"
            type="text"
            placeholder="2-50 个字符"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <!-- 邮箱 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">邮箱</label>
          <input
            v-model="registerForm.email"
            type="email"
            placeholder="your@email.com"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <!-- 密码 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">密码</label>
          <input
            v-model="registerForm.password"
            type="password"
            placeholder="至少 6 位"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <!-- 确认密码 -->
        <div>
          <label class="block text-gray-700 text-sm mb-2">确认密码</label>
          <input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="再次输入密码"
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
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>

      <!-- 登录链接 -->
      <p class="text-center mt-4 text-gray-500 text-sm">
        已有账号？
        <router-link to="/login" class="text-blue-500 hover:underline">登录</router-link>
      </p>
      </template>
    </div>
  </div>
</template>
