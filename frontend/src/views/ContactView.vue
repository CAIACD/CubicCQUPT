<!-- ============================================================
  CubicCQUPT Frontend — 联系页面
  提交留言调用后端 API
============================================================ -->

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { messageAPI } from '@/api/message'

/** 联系表单数据 */
const form = ref({
  name: '',
  email: '',
  message: '',
})

/** 提交中 */
const submitting = ref(false)

/** 提交联系信息 */
async function submitForm() {
  if (!form.value.name || !form.value.message) {
    ElMessage.warning('请填写昵称和留言内容')
    return
  }
  submitting.value = true
  try {
    await messageAPI.submitMessage({
      name: form.value.name,
      email: form.value.email || undefined,
      content: form.value.message,
    })
    ElMessage.success('感谢您的反馈！我们会尽快回复。')
    form.value = { name: '', email: '', message: '' }
  } catch {
    ElMessage.error('提交失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="contact-view p-8 max-w-2xl mx-auto w-full">
    <h1 class="text-3xl font-bold text-gray-800 mb-2">联系我们</h1>
    <p class="text-gray-500 mb-8">有任何问题或建议？欢迎留言</p>

    <div class="bg-white border border-gray-100 rounded-xl p-8 shadow-sm">
      <!-- 反馈表单 -->
      <form @submit.prevent="submitForm" class="space-y-5">
        <div>
          <label class="block text-gray-700 text-sm mb-2">昵称</label>
          <input
            v-model="form.name"
            type="text"
            placeholder="您的称呼"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <div>
          <label class="block text-gray-700 text-sm mb-2">邮箱（选填）</label>
          <input
            v-model="form.email"
            type="email"
            placeholder="您的邮箱"
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors"
          />
        </div>

        <div>
          <label class="block text-gray-700 text-sm mb-2">留言</label>
          <textarea
            v-model="form.message"
            rows="5"
            placeholder="请写下您的建议或问题..."
            class="w-full px-4 py-2.5 border border-gray-200 rounded-lg
                   text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
                   transition-colors resize-none"
          ></textarea>
        </div>

        <button
          type="submit"
          :disabled="submitting"
          class="w-full py-3 bg-blue-500 text-white rounded-lg
                 hover:bg-blue-600 disabled:bg-blue-300 disabled:cursor-not-allowed
                 transition-all duration-300 font-medium"
        >
          {{ submitting ? '提交中...' : '发送留言' }}
        </button>
      </form>
    </div>

    <!-- 联系邮箱 -->
    <div class="mt-6 bg-white border border-gray-100 rounded-xl p-6 shadow-sm text-center">
      <p class="text-gray-700">
        联系邮箱：
        <a
          href="mailto:cute_shark@yeah.net"
          class="text-blue-500 hover:text-blue-600 font-medium"
        >cute_shark@yeah.net</a>
      </p>
    </div>
  </div>
</template>
