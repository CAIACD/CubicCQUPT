<!-- CubicCQUPT 用户管理 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminAPI } from '@/api/admin'
import { useAuthStore } from '@/stores/auth'
import type { UserInfo } from '@/types/user'

const authStore = useAuthStore()
const emit = defineEmits<{ statsChange: [] }>()

const users = ref<UserInfo[]>([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const search = ref('')
const showCreate = ref(false)
const createForm = ref({ username: '', email: '', password: '', role: 'user' as const, is_active: true })
const editDialog = ref(false)
const editForm = ref({ id: 0, username: '', email: '', role: 'user', is_active: true })

onMounted(() => load())

async function load(p = page.value) {
  loading.value = true
  try {
    const res = await adminAPI.getUsers({ page: p, page_size: 20, ...(search.value ? { role: search.value } : {}) })
    users.value = res.items; total.value = res.total; page.value = p
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}
function onSearch() { load(1) }

function openEdit(u: UserInfo) {
  editForm.value = { id: u.id, username: u.username, email: u.email, role: u.role as 'user' | 'admin', is_active: u.is_active }
  editDialog.value = true
}
async function submitEdit() {
  try { await adminAPI.updateUser(editForm.value.id, editForm.value); ElMessage.success('已更新'); editDialog.value = false; await load(); emit('statsChange') }
  catch { ElMessage.error('更新失败') }
}

async function submitCreate() {
  if (!createForm.value.username || !createForm.value.email || !createForm.value.password) { ElMessage.warning('请填写完整'); return }
  if (createForm.value.password.length < 6) { ElMessage.warning('密码至少6位'); return }
  try { await adminAPI.createUser(createForm.value as any); ElMessage.success('创建成功'); showCreate.value = false; await load(); emit('statsChange') }
  catch { ElMessage.error('创建失败') }
}

async function del(u: UserInfo) {
  try { await ElMessageBox.confirm(`确定删除「${u.username}」？`, '', { type: 'warning' }); await adminAPI.deleteUser(u.id); ElMessage.success('已删除'); await load(); emit('statsChange') }
  catch { /* */ }
}
async function toggleActive(u: UserInfo) {
  try { const r = await adminAPI.toggleUserActive(u.id); ElMessage.success(r.is_active ? '已启用' : '已禁用'); await load() }
  catch { ElMessage.error('操作失败') }
}
async function exportCsv() {
  try { const blob = await adminAPI.exportUsersCsv(); const url = window.URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'users_export.csv'; a.click(); window.URL.revokeObjectURL(url); ElMessage.success('已导出') }
  catch { ElMessage.error('导出失败') }
}
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-2 mb-4">
      <el-input v-model="search" placeholder="搜索用户名..." clearable class="w-48" @keyup.enter="onSearch" @clear="onSearch" />
      <el-button @click="onSearch">搜索</el-button>
      <el-button type="primary" @click="showCreate = true; createForm = { username: '', email: '', password: '', role: 'user', is_active: true }" v-if="!showCreate">创建用户</el-button>
      <el-button @click="exportCsv">导出 CSV</el-button>
    </div>

    <div v-if="showCreate" class="mb-4 p-4 bg-gray-50 rounded-lg border border-gray-100">
      <el-form :model="createForm" inline size="default">
        <el-form-item label="用户名"><el-input v-model="createForm.username" class="w-36" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="createForm.email" class="w-48" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="createForm.password" type="password" show-password class="w-36" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.role" class="w-20"><el-option label="用户" value="user" /><el-option label="管理员" value="admin" /></el-select>
        </el-form-item>
        <el-form-item><el-button type="primary" @click="submitCreate">确认</el-button><el-button @click="showCreate = false">取消</el-button></el-form-item>
      </el-form>
    </div>

    <el-table :data="users" v-loading="loading" empty-text="暂无用户" highlight-current-row
      :header-cell-style="{ background:'#f9fafb', color:'#6b7280', fontWeight:500 }">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" min-width="120" />
      <el-table-column prop="email" label="邮箱" min-width="180" />
      <el-table-column prop="role" label="角色" width="90">
        <template #default="{ row }"><el-tag :type="row.role === 'admin' ? 'danger' : 'info'" size="small" effect="plain">{{ row.role === 'admin' ? '管理员' : '用户' }}</el-tag></template>
      </el-table-column>
      <el-table-column prop="is_active" label="启用" width="70">
        <template #default="{ row }"><el-switch :model-value="row.is_active" :disabled="row.id === authStore.user?.id || row.id === 1" size="small" @change="() => toggleActive(row)" /></template>
      </el-table-column>
      <el-table-column label="注册时间" min-width="150"><template #default="{ row }">{{ new Date(row.created_at).toLocaleString('zh-CN') }}</template></el-table-column>
      <el-table-column label="操作" width="110" fixed="right">
        <template #default="{ row }">
          <el-button size="small" link @click="openEdit(row)">编辑</el-button>
          <el-button size="small" link type="danger" :disabled="row.id === authStore.user?.id || row.id === 1" @click="del(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="flex justify-center mt-4" v-if="total > 20"><el-pagination v-model:current-page="page" :page-size="20" :total="total" layout="prev,pager,next" @current-change="load" /></div>

    <el-dialog v-model="editDialog" width="450px" destroy-on-close class="clean-dialog">
      <template #header><span class="text-lg font-semibold text-gray-800">编辑用户</span></template>
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="用户名"><el-input v-model="editForm.username" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="editForm.email" /></el-form-item>
        <el-form-item label="角色"><el-select v-model="editForm.role"><el-option label="用户" value="user" /><el-option label="管理员" value="admin" /></el-select></el-form-item>
        <el-form-item label="激活"><el-switch v-model="editForm.is_active" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="editDialog = false">取消</el-button><el-button type="primary" @click="submitEdit">保存</el-button></template>
    </el-dialog>
  </div>
</template>
