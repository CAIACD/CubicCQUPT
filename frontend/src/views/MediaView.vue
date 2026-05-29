<!-- ============================================================
  CubicCQUPT Frontend — 影像资料展示页
  卡片网格展示媒体文章，支持搜索和详情查看
============================================================ -->

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { mediaAPI } from '@/api/media'
import type { MediaPost } from '@/types/media'

const router = useRouter()

/** 媒体文章列表 */
const posts = ref<MediaPost[]>([])
/** 总文章数 */
const total = ref(0)
/** 当前页码 */
const currentPage = ref(1)
/** 每页数量 */
const pageSize = ref(12)
/** 加载中 */
const loading = ref(false)
/** 搜索关键词 */
const searchQuery = ref('')

/** 加载媒体文章列表 */
async function loadPosts(page = 1) {
  loading.value = true
  try {
    const res = await mediaAPI.getMediaPosts({
      page,
      page_size: pageSize.value,
      search: searchQuery.value || undefined,
    })
    posts.value = res.items
    total.value = res.total
    currentPage.value = page
  } catch {
    ElMessage.error('加载影像资料失败')
  } finally {
    loading.value = false
  }
}

/** 搜索 */
function handleSearch() {
  loadPosts(1)
}

/** 跳转到详情页 */
function goToDetail(post: MediaPost) {
  router.push(`/media/${post.id}`)
}

/** 获取文章附件的媒体类型图标（去重） */
function getMediaTypeIcons(post: MediaPost): string[] {
  if (!post.attachments || post.attachments.length === 0) return []
  const types = new Set<string>()
  post.attachments.forEach(att => {
    if (att.file_type === 'image') types.add('🖼️')
    else if (att.file_type === 'video') types.add('🎬')
    else if (att.file_type === 'panorama') types.add('🌐')
  })
  return Array.from(types)
}

onMounted(() => {
  loadPosts()
})
</script>

<template>
  <div class="media-view p-8 max-w-6xl mx-auto w-full">
    <h1 class="text-3xl font-bold text-gray-800 mb-2">影像资料</h1>
    <p class="text-gray-500 mb-6">探索方块重邮的影像记录</p>

    <!-- 搜索框 -->
    <div class="mb-6 flex gap-3">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="搜索文章标题..."
        class="flex-1 max-w-md px-4 py-2.5 border border-gray-200 rounded-lg
               text-gray-800 placeholder-gray-400 focus:outline-none focus:border-blue-400
               transition-colors"
        @keyup.enter="handleSearch"
      />
      <button
        class="px-5 py-2.5 bg-blue-500 text-white rounded-lg
               hover:bg-blue-600 transition-all duration-300 font-medium"
        @click="handleSearch"
      >
        搜索
      </button>
    </div>

    <!-- 加载中 -->
    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>

    <!-- 空状态 -->
    <div
      v-else-if="posts.length === 0"
      class="text-center text-gray-400 py-12"
    >
      暂无影像资料
    </div>

    <!-- 文章卡片网格 -->
    <div
      v-else
      class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6"
    >
      <div
        v-for="post in posts"
        :key="post.id"
        class="bg-white border border-gray-100 rounded-xl overflow-hidden
               shadow-sm hover:shadow-md transition-all duration-300
               cursor-pointer hover:scale-[1.02]"
        @click="goToDetail(post)"
      >
        <!-- 封面图 -->
        <div class="h-48 bg-gray-100 flex items-center justify-center overflow-hidden relative">
          <img
            v-if="post.cover_url"
            :src="post.cover_url"
            :alt="post.title"
            class="w-full h-full object-cover"
          />
          <span v-else class="text-5xl text-gray-300">📷</span>
          <!-- 媒体类型图标角标 -->
          <div
            v-if="getMediaTypeIcons(post).length > 0"
            class="absolute top-2 right-2 flex gap-1"
          >
            <span
              v-for="(icon, idx) in getMediaTypeIcons(post)"
              :key="idx"
              class="w-7 h-7 rounded-full bg-black/40 backdrop-blur-sm
                     flex items-center justify-center text-sm"
            >{{ icon }}</span>
          </div>
        </div>
        <!-- 文章信息 -->
        <div class="p-5">
          <h3 class="text-lg font-semibold text-gray-800 mb-2 truncate">
            {{ post.title }}
          </h3>
          <p class="text-sm text-gray-400">
            {{ new Date(post.created_at).toLocaleDateString('zh-CN') }}
          </p>
          <div class="mt-3 flex gap-2">
            <span
              v-for="att in post.attachments.slice(0, 3)"
              :key="att.id"
              class="text-xs px-2 py-0.5 bg-gray-100 text-gray-500 rounded"
            >
              {{ att.file_type === 'image' ? '📷 图片' : att.file_type === 'video' ? '🎬 视频' : '🌐 全景' }}
            </span>
            <span
              v-if="post.attachments.length > 3"
              class="text-xs px-2 py-0.5 bg-gray-100 text-gray-500 rounded"
            >
              +{{ post.attachments.length - 3 }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div class="flex justify-center mt-8" v-if="total > pageSize">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="loadPosts"
      />
    </div>
  </div>
</template>

<style scoped>
.media-view {
  min-height: 80vh;
}
</style>
