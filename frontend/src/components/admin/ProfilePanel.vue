<!-- CubicCQUPT 个人信息面板 -->
<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { userAPI } from '@/api/user'
import { ElMessage } from 'element-plus'
import { ref } from 'vue'

const authStore = useAuthStore()
const emit = defineEmits<{ logout: [] }>()

const pwdDialog = ref(false)
const pwdForm = ref({ old_password: '', new_password: '', confirm_password: '' })

const usernameDialog = ref(false)
const usernameForm = ref({ username: authStore.user?.username || '' })

async function handleAvatarUpload(opts: { file: File }) {
  try {
    const u = await userAPI.uploadAvatar(opts.file)
    authStore.user = u
    ElMessage.success('头像已更新')
  } catch {
    ElMessage.error('上传失败')
  }
}

async function submitUsername() {
  const newName = usernameForm.value.username.trim()
  if (!newName || newName.length < 2) { ElMessage.warning('用户名至少2个字符'); return }
  if (newName === authStore.user?.username) { usernameDialog.value = false; return }
  try {
    const u = await userAPI.updateMe({ username: newName })
    authStore.user = u
    ElMessage.success('用户名已更新')
    usernameDialog.value = false
  } catch { ElMessage.error('更新失败，用户名可能已被占用') }
}

async function submitPwd() {
  if (!pwdForm.value.old_password) { ElMessage.warning('请输入当前密码'); return }
  if (!pwdForm.value.new_password || pwdForm.value.new_password.length < 8) { ElMessage.warning('新密码至少8位'); return }
  if (pwdForm.value.new_password !== pwdForm.value.confirm_password) { ElMessage.warning('两次密码不一致'); return }
  try {
    await userAPI.changePassword(pwdForm.value.old_password, pwdForm.value.new_password)
    ElMessage.success('已修改')
    pwdDialog.value = false
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '修改失败')
  }
}
</script>

<template>
  <div class="max-w-xl">
    <el-card shadow="never" class="!border-gray-100 mb-4">
      <div class="flex items-center gap-5">
        <el-upload
          :show-file-list="false"
          :http-request="handleAvatarUpload"
          accept="image/*"
          class="shrink-0"
        >
          <div class="relative cursor-pointer group" style="width:80px;height:80px">
            <el-avatar :size="80" :src="authStore.user?.avatar_url || undefined" class="!bg-gray-200 !text-gray-500 !text-2xl">
              {{ authStore.user?.username?.charAt(0)?.toUpperCase() || '?' }}
            </el-avatar>
            <div class="absolute inset-0 rounded-full bg-black/30 flex items-center justify-center text-white text-xs transition pointer-events-none opacity-0 group-hover:opacity-100">
              更换头像
            </div>
          </div>
        </el-upload>
        <div>
          <p class="text-lg font-semibold text-gray-800">{{ authStore.user?.username }}</p>
          <p class="text-sm text-gray-500">{{ authStore.user?.email }}</p>
          <div class="mt-1.5 flex gap-1.5">
            <el-tag :type="authStore.isAdmin ? 'danger' : 'info'" size="small" effect="plain">{{ authStore.isAdmin ? '管理员' : '用户' }}</el-tag>
            <el-tag :type="authStore.user?.is_active ? 'success' : 'danger'" size="small" effect="plain">{{ authStore.user?.is_active ? '已激活' : '未激活' }}</el-tag>
          </div>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" class="!border-gray-100 mb-4">
      <template #header><span class="text-sm font-semibold text-gray-700">账号信息</span></template>
      <el-descriptions :column="1" border size="small">
        <el-descriptions-item label="用户名">
          <div class="flex items-center gap-2">
            <span>{{ authStore.user?.username }}</span>
            <el-button size="small" text type="primary" @click="usernameForm.username = authStore.user?.username || ''; usernameDialog = true">修改</el-button>
          </div>
        </el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ authStore.user?.email }}</el-descriptions-item>
        <el-descriptions-item label="角色">{{ authStore.isAdmin ? '管理员' : '普通用户' }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ authStore.user?.is_active ? '已激活' : '未激活' }}</el-descriptions-item>
        <el-descriptions-item label="注册时间">{{ authStore.user?.created_at ? new Date(authStore.user.created_at).toLocaleString('zh-CN') : '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-card>

    <div class="flex gap-2">
      <el-button type="primary" @click="pwdDialog = true">修改密码</el-button>
      <el-button @click="emit('logout')">退出登录</el-button>
    </div>

    <el-dialog v-model="pwdDialog" width="400px" destroy-on-close class="clean-dialog">
      <template #header><span class="text-lg font-semibold text-gray-800">修改密码</span></template>
      <el-form :model="pwdForm" label-width="80px">
        <el-form-item label="当前密码"><el-input v-model="pwdForm.old_password" type="password" show-password /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="pwdForm.new_password" type="password" show-password /></el-form-item>
        <el-form-item label="确认密码"><el-input v-model="pwdForm.confirm_password" type="password" show-password /></el-form-item>
      </el-form>
      <template #footer><el-button @click="pwdDialog = false">取消</el-button><el-button type="primary" @click="submitPwd">修改</el-button></template>
    </el-dialog>

    <el-dialog v-model="usernameDialog" width="360px" destroy-on-close class="clean-dialog">
      <template #header><span class="text-lg font-semibold text-gray-800">修改用户名</span></template>
      <el-form :model="usernameForm" label-width="0">
        <el-form-item>
          <el-input v-model="usernameForm.username" placeholder="输入新用户名" maxlength="50" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="usernameDialog = false">取消</el-button>
        <el-button type="primary" @click="submitUsername">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>
