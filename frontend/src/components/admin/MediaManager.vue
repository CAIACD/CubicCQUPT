<!-- CubicCQUPT 影像资料管理 — 含附件嵌入内容 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminAPI } from '@/api/admin'
import { QuillEditor } from '@vueup/vue-quill'
import '@vueup/vue-quill/dist/vue-quill.snow.css'
import type { MediaPost } from '@/types/media'

const emit = defineEmits<{ statsChange: [] }>()

// State
const list = ref<MediaPost[]>([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)

const dialog = ref(false)
const mode = ref<'create' | 'edit'>('create')
const editId = ref<number | null>(null)
const form = ref({ title: '', content: '', cover_url: '', is_published: false })
const coverLoading = ref(false)

const attachments = ref<MediaPost['attachments']>([])
const attachType = ref<'image' | 'video' | 'panorama'>('image')
const attachLoading = ref(false)

let quillInstance: any = null

const fileTypeMap = [
  { label: '图片', value: 'image' as const },
  { label: '视频', value: 'video' as const },
  { label: '全景图', value: 'panorama' as const },
]

const quillToolbar = [
  [{ header: [1, 2, 3, false] }], ['bold', 'italic', 'underline', 'strike'],
  [{ list: 'ordered' }, { list: 'bullet' }], ['blockquote', 'code-block'],
  [{ color: [] }, { background: [] }], [{ align: [] }], ['link', 'image'], ['clean'],
]

onMounted(() => load())

async function load(p = page.value) {
  loading.value = true
  try {
    const res = await adminAPI.getAdminMediaPosts({ page: p, page_size: 20 })
    list.value = res.items; total.value = res.total; page.value = p
  } catch { ElMessage.error('加载失败') }
  finally { loading.value = false }
}

function openCreate() {
  mode.value = 'create'; editId.value = null
  form.value = { title: '', content: '', cover_url: '', is_published: false }
  attachments.value = []; dialog.value = true
}

function onQuillReady(instance: any) {
  quillInstance = instance
}

function openEdit(post: MediaPost) {
  mode.value = 'edit'; editId.value = post.id; quillInstance = null
  form.value = {
    title: post.title,
    content: post.content || '',
    cover_url: post.cover_url || '',
    is_published: post.is_published,
  }
  attachments.value = [...post.attachments]
  dialog.value = true
}

async function submit() {
  if (!form.value.title) { ElMessage.warning('请填写标题'); return }
  try {
    if (mode.value === 'create') {
      await adminAPI.createMediaPost(form.value)
      ElMessage.success('文章已创建'); dialog.value = false
      emit('statsChange'); await load()
    } else {
      await adminAPI.updateMediaPost(editId.value!, form.value)
      ElMessage.success('已保存'); emit('statsChange'); await load()
    }
  } catch { ElMessage.error('操作失败') }
}

// 封面
async function handleCoverUpload(opts: any) {
  coverLoading.value = true
  try {
    const res = await adminAPI.uploadMediaFile(opts.file as File, undefined, 'image')
    form.value.cover_url = res.file_url; ElMessage.success('封面上传成功')
  } catch { ElMessage.error('上传失败') }
  finally { coverLoading.value = false }
}
function removeCover() { form.value.cover_url = '' }

// 附件
async function handleAttachUpload(opts: any) {
  if (!editId.value) { ElMessage.warning('请先保存文章'); return }
  attachLoading.value = true
  try {
    const res = await adminAPI.uploadMediaFile(opts.file as File, editId.value, attachType.value)
    // 直接用返回的 attachment 数据追加到列表，不重新拉取（避免缓存问题）
    if (res.attachment) attachments.value.push(res.attachment as any)
    ElMessage.success('上传成功')
  } catch { ElMessage.error('上传失败') }
  finally { attachLoading.value = false }
}

async function handleAttachDelete(att: any) {
  try { await adminAPI.deleteAttachment(att.id); ElMessage.success('已删除'); attachments.value = attachments.value.filter(a => a.id !== att.id) }
  catch { ElMessage.error('删除失败') }
}

/** 复制短代码到剪贴板 */
async function copyEmbedCode(att: any) {
  const prefix = att.file_type === 'panorama' ? 'panorama' : att.file_type === 'video' ? 'video' : 'image'
  const token = att.embed_token || 'unknown'
  const code = `[[${prefix}:${token}]]`
  try {
    await navigator.clipboard.writeText(code)
    ElMessage.success(`已复制：${code}，粘贴到文章内容中即可`)
  } catch {
    // Fallback for non-HTTPS
    const ta = document.createElement('textarea')
    ta.value = code; document.body.appendChild(ta); ta.select(); document.execCommand('copy')
    document.body.removeChild(ta)
    ElMessage.success(`已复制到剪贴板，粘贴到文章内容中即可`)
  }
}

async function del(post: MediaPost) {
  try { await ElMessageBox.confirm(`确定删除「${post.title}」？`, '', { type: 'warning' }); await adminAPI.deleteMediaPost(post.id); ElMessage.success('已删除'); emit('statsChange'); await load() }
  catch { /* */ }
}

function typeLabel(type: string) {
  if (type === 'panorama') return '全景图'
  if (type === 'video') return '视频'
  return '图片'
}
function typeColor(type: string) {
  if (type === 'panorama') return 'warning'
  if (type === 'video') return 'primary'
  return 'success'
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-4">
      <span class="text-sm text-gray-500">共 <b class="text-gray-800">{{ total }}</b> 篇文章</span>
      <el-button type="primary" @click="openCreate">创建文章</el-button>
    </div>

    <el-table :data="list" v-loading="loading" empty-text="暂无文章" highlight-current-row
      :header-cell-style="{ background:'#f9fafb', color:'#6b7280', fontWeight:500 }">
      <el-table-column prop="id" label="ID" width="50" />
      <el-table-column label="封面" width="80">
        <template #default="{ row }">
          <div v-if="row.cover_url" class="w-16 aspect-[16/9] rounded overflow-hidden border border-gray-100">
            <img :src="row.cover_url" class="w-full h-full object-cover" />
          </div>
          <span v-else class="text-gray-300">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="title" label="标题" min-width="180"><template #default="{ row }"><span class="truncate block max-w-[200px]">{{ row.title }}</span></template></el-table-column>
      <el-table-column prop="view_count" label="浏览" width="60" align="center" />
      <el-table-column prop="is_published" label="发布" width="60">
        <template #default="{ row }"><el-tag :type="row.is_published ? 'success' : 'warning'" size="small" effect="plain">{{ row.is_published ? '是' : '否' }}</el-tag></template>
      </el-table-column>
      <el-table-column label="附件" width="140">
        <template #default="{ row }">
          <div class="flex gap-1 flex-wrap">
            <span v-for="att in row.attachments" :key="att.id" class="text-xs px-1.5 py-0.5 rounded"
              :class="att.file_type === 'panorama' ? 'bg-purple-50 text-purple-600' : att.file_type === 'video' ? 'bg-blue-50 text-blue-600' : 'bg-green-50 text-green-600'">
              {{ att.file_type === 'panorama' ? '全景' : att.file_type === 'video' ? '视频' : '图片' }}
            </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="updated_at" label="更新时间" min-width="130"><template #default="{ row }">{{ new Date(row.updated_at).toLocaleString('zh-CN') }}</template></el-table-column>
      <el-table-column label="操作" width="100" fixed="right">
        <template #default="{ row }"><el-button size="small" link @click="openEdit(row)">编辑</el-button><el-button size="small" link type="danger" @click="del(row)">删除</el-button></template>
      </el-table-column>
    </el-table>
    <div class="flex justify-center mt-4" v-if="total > 20"><el-pagination v-model:current-page="page" :page-size="20" :total="total" layout="prev,pager,next" @current-change="load" /></div>

    <!-- 文章编辑弹窗 -->
    <el-dialog v-model="dialog" width="840px" destroy-on-close @closed="load" class="clean-dialog">
      <template #header><span class="text-lg font-semibold text-gray-800">{{ mode === 'create' ? '创建文章' : '编辑文章' }}</span></template>

      <el-form :model="form" label-position="top" class="pr-1">
        <el-form-item label="标题"><el-input v-model="form.title" placeholder="文章标题" size="large" /></el-form-item>

        <!-- Quill 编辑器 -->
        <el-form-item label="内容">
          <div class="w-full border border-gray-200 rounded-lg overflow-hidden">
            <QuillEditor v-model:content="form.content" content-type="html" theme="snow"
              class="editor-quill"
              @update:content="(v: string) => form.content = v"
              @ready="onQuillReady"
              :options="{ modules: { toolbar: quillToolbar }, placeholder: '输入文章内容...' }" />
          </div>
        </el-form-item>

        <!-- 封面（统一 16:9 裁切） -->
        <el-form-item label="封面图">
          <div class="flex flex-wrap items-center gap-3 w-full">
            <div v-if="form.cover_url" class="relative cover-thumb">
              <img :src="form.cover_url" class="cover-thumb-img" />
              <button class="absolute -top-2 -right-2 w-5 h-5 bg-red-500 text-white rounded-full text-xs flex items-center justify-center hover:bg-red-600" @click="removeCover">&times;</button>
            </div>
            <el-upload :show-file-list="false" :http-request="handleCoverUpload" accept="image/*">
              <el-button :loading="coverLoading">{{ form.cover_url ? '更换封面' : '上传封面' }}</el-button>
            </el-upload>
            <span class="text-xs text-gray-400">或</span>
            <el-input v-model="form.cover_url" placeholder="粘贴图片URL" size="small" style="width:180px" />
          </div>
        </el-form-item>

        <!-- 附件：上传后给短代码，用户自行粘贴到内容中 -->
        <el-form-item :label="mode === 'edit' ? '附件' : '附件'">
          <div class="w-full" v-if="mode === 'edit'">
            <!-- 上传 -->
            <div class="flex items-center gap-2 mb-3">
              <el-select v-model="attachType" size="small" style="width:100px">
                <el-option v-for="o in fileTypeMap" :key="o.value" :label="o.label" :value="o.value" />
              </el-select>
              <el-upload :show-file-list="false" :http-request="handleAttachUpload" accept="*/*">
                <el-button size="small" type="primary" :loading="attachLoading">上传文件</el-button>
              </el-upload>
              <span class="text-xs text-gray-400">上传后复制短代码，粘贴到文章内容对应位置</span>
            </div>
            <!-- 已上传列表 -->
            <div v-if="attachments.length === 0" class="text-sm text-gray-400">暂无附件</div>
            <div v-else class="space-y-2">
              <div v-for="att in attachments" :key="att.id"
                class="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
                <div class="flex items-center gap-2 min-w-0">
                  <el-tag size="small" :type="typeColor(att.file_type)" effect="plain" class="shrink-0">{{ typeLabel(att.file_type) }}</el-tag>
                  <span class="text-sm text-gray-700 truncate max-w-[180px]">{{ att.original_name || att.file_url }}</span>
                </div>
                <div class="flex items-center gap-2 shrink-0">
                  <code class="text-xs bg-gray-200 px-1.5 py-0.5 rounded font-mono select-all whitespace-nowrap">[[{{ att.file_type === 'panorama' ? 'panorama' : att.file_type === 'video' ? 'video' : 'image' }}:{{ att.embed_token || '?' }}]]</code>
                  <el-button size="small" link type="primary" @click="copyEmbedCode(att)">复制</el-button>
                  <el-button size="small" link type="danger" @click="handleAttachDelete(att)">删除</el-button>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="text-sm text-gray-400">先创建文章，编辑时可上传附件</div>
        </el-form-item>

        <el-form-item label="状态"><el-switch v-model="form.is_published" active-text="已发布" inactive-text="草稿" /></el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="primary" @click="submit">{{ mode === 'create' ? '创建' : '保存' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.editor-quill :deep(.ql-container) { height: 260px; overflow-y: auto; }
.editor-quill :deep(.ql-editor) { min-height: 240px; }

/* 封面图统一 16:9 裁切 */
.cover-thumb {
  width: 160px;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}
.cover-thumb-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
</style>
