<!-- CubicCQUPT 关于页面管理 — el-table 可视化编辑鸣谢 -->
<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminAPI } from '@/api/admin'
import { QuillEditor } from '@vueup/vue-quill'
import '@vueup/vue-quill/dist/vue-quill.snow.css'
import type { CreditEntry } from '@/types/about'

const loading = ref(false)
const dialog = ref(false)
const overview = ref('')
const credits = ref<CreditEntry[]>([])
const updatedAt = ref('')

const quillToolbar = [
  [{ header: [1, 2, 3, false] }], ['bold', 'italic', 'underline', 'strike'],
  [{ list: 'ordered' }, { list: 'bullet' }], ['blockquote', 'code-block'],
  [{ color: [] }, { background: [] }], [{ align: [] }], ['link', 'image'], ['clean'],
]

onMounted(() => load())

async function load() {
  loading.value = true
  try {
    const res = await adminAPI.getAdminAboutContent()
    overview.value = res.overview || ''
    credits.value = res.credits || []
    updatedAt.value = res.updated_at || ''
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}
function openEdit() { dialog.value = true }
async function submitEdit() {
  try {
    // 保存前剥离 avatar_url（后端自动从用户表匹配）
    const clean = credits.value.map(({ avatar_url, ...rest }) => rest)
    await adminAPI.updateAdminAboutContent({ overview: overview.value, credits: JSON.stringify(clean) })
    ElMessage.success('已更新'); dialog.value = false; await load()
  } catch { ElMessage.error('更新失败') }
}
function addRow() { credits.value.push({ name: '', role: '', desc: '' }) }
function removeRow(idx: number) { credits.value.splice(idx, 1) }
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-4">
      <span class="text-sm text-gray-500">内容管理<span v-if="updatedAt" class="ml-2 text-gray-400">上次更新：{{ new Date(updatedAt).toLocaleString('zh-CN') }}</span></span>
      <el-button type="primary" @click="openEdit" :disabled="loading">编辑</el-button>
    </div>

    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>
    <div v-else class="grid gap-4 sm:grid-cols-2">
      <el-card shadow="never" class="!border-gray-100">
        <template #header><span class="text-sm font-semibold text-gray-700">项目概览</span></template>
        <div class="prose prose-sm max-w-none text-gray-600" v-html="overview || '（未填写）'" />
      </el-card>
      <el-card shadow="never" class="!border-gray-100">
        <template #header><span class="text-sm font-semibold text-gray-700">鸣谢列表 ({{ credits.length }})</span></template>
        <div v-if="credits.length === 0" class="text-gray-400 text-sm">（未填写）</div>
        <div v-else class="space-y-2">
          <div v-for="(e, i) in credits" :key="i" class="flex items-center gap-2 text-sm">
            <template v-if="e.avatar_url">
              <el-avatar :size="28" :src="e.avatar_url" class="shrink-0" />
            </template>
            <span v-else class="w-7 h-7 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center text-xs font-medium shrink-0">{{ e.name?.charAt(0)?.toUpperCase() || '?' }}</span>
            <span class="text-gray-800 font-medium">{{ e.name }}</span>
            <span class="text-gray-400">{{ e.role }}</span>
            <span v-if="e.desc" class="text-gray-300 text-xs">{{ e.desc }}</span>
          </div>
        </div>
      </el-card>
    </div>

    <el-dialog v-model="dialog" width="800px" destroy-on-close class="clean-dialog">
      <template #header><span class="text-lg font-semibold text-gray-800">编辑关于页面</span></template>
      <el-form label-position="top" class="pr-1">
        <el-form-item label="项目概览">
          <div class="w-full border border-gray-200 rounded-lg overflow-hidden">
            <QuillEditor v-model:content="overview" content-type="html" theme="snow" class="about-quill"
              :options="{ modules: { toolbar: quillToolbar }, placeholder: '项目介绍（支持富文本）' }" />
          </div>
        </el-form-item>
        <el-form-item label="鸣谢列表">
          <div class="w-full">
            <div class="flex items-center justify-between mb-3">
              <span class="text-xs text-gray-400">共 {{ credits.length }} 条</span>
              <el-button size="small" @click="addRow">添加条目</el-button>
            </div>
            <el-table :data="credits" empty-text="暂无条目，点击「添加条目」新增" size="small" border
              :header-cell-style="{ background:'#f9fafb', color:'#6b7280', fontWeight:500 }">
              <el-table-column label="头像" width="60" align="center">
                <template #default="{ row }">
                  <div class="flex justify-center">
                    <el-avatar v-if="row.avatar_url" :size="28" :src="row.avatar_url" class="shrink-0" />
                    <span v-else class="w-7 h-7 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center text-xs font-medium">
                      {{ row.name?.charAt(0)?.toUpperCase() || '?' }}
                    </span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="姓名" min-width="140">
                <template #default="{ row }"><el-input v-model="row.name" size="small" placeholder="姓名" clearable /></template>
              </el-table-column>
              <el-table-column label="角色" min-width="200">
                <template #default="{ row }"><el-input v-model="row.role" size="small" placeholder="角色描述" clearable /></template>
              </el-table-column>
              <el-table-column label="补充" min-width="200">
                <template #default="{ row }"><el-input v-model="row.desc" size="small" placeholder="可选" clearable /></template>
              </el-table-column>
              <el-table-column label="操作" width="60" align="center">
                <template #default="{ $index }"><el-button size="small" link type="danger" @click="removeRow($index)">删除</el-button></template>
              </el-table-column>
            </el-table>
          </div>
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="dialog = false">取消</el-button><el-button type="primary" @click="submitEdit">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<style scoped>
.about-quill :deep(.ql-container) { height: 260px; overflow-y: auto; }
.about-quill :deep(.ql-editor) { min-height: 240px; }
</style>
