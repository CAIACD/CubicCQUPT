<!-- CubicCQUPT 留言管理 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminAPI } from '@/api/admin'
import type { Message } from '@/types/message'

const emit = defineEmits<{ statsChange: [] }>()

const list = ref<Message[]>([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)

onMounted(() => load())

async function load(p = page.value) {
  loading.value = true
  try {
    const res = await adminAPI.getMessages({ page: p, page_size: 20 })
    list.value = res.items; total.value = res.total; page.value = p
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

async function markRead(m: Message) {
  try { await adminAPI.markMessageRead(m.id); ElMessage.success('已标记为已读'); await load(); emit('statsChange') }
  catch { ElMessage.error('操作失败') }
}

async function del(m: Message) {
  try { await ElMessageBox.confirm('确定删除该留言？', '', { type: 'warning' }); await adminAPI.deleteMessage(m.id); ElMessage.success('已删除'); await load(); emit('statsChange') }
  catch { /* */ }
}
</script>

<template>
  <div>
    <div class="flex items-center gap-2 mb-4">
      <el-button size="small" @click="load">刷新</el-button>
    </div>

    <el-table :data="list" v-loading="loading" empty-text="暂无留言" highlight-current-row
      :header-cell-style="{ background:'#f9fafb', color:'#6b7280', fontWeight:500}">
      <el-table-column prop="name" label="留言者" width="100" />
      <el-table-column prop="email" label="邮箱" min-width="150"><template #default="{ row }">{{ row.email || '-' }}</template></el-table-column>
      <el-table-column prop="content" label="内容" min-width="280"><template #default="{ row }"><span class="truncate block max-w-sm">{{ row.content }}</span></template></el-table-column>
      <el-table-column prop="is_read" label="状态" width="70">
        <template #default="{ row }"><el-tag :type="row.is_read ? 'info' : 'danger'" size="small" effect="plain">{{ row.is_read ? '已读' : '未读' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="时间" min-width="150"><template #default="{ row }">{{ new Date(row.created_at).toLocaleString('zh-CN') }}</template></el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button size="small" link :disabled="row.is_read" @click="markRead(row)">标为已读</el-button>
          <el-button size="small" link type="danger" @click="del(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="flex justify-center mt-4" v-if="total > 20"><el-pagination v-model:current-page="page" :page-size="20" :total="total" layout="prev,pager,next" @current-change="load" /></div>
  </div>
</template>
