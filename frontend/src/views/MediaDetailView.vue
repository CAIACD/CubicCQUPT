<!-- CubicCQUPT 影像详情 — 全新全景实现 -->
<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { mediaAPI } from '@/api/media'
import type { MediaPost } from '@/types/media'

const route = useRoute()
const router = useRouter()

const post = ref<MediaPost | null>(null)
const loading = ref(true)

// 全景全屏
const showFull = ref(false)
const fullUrl = ref('')
const panoError = ref('')
let viewer: any = null

/** 替换嵌入标记为 HTML */
const renderedContent = computed(() => {
  if (!post.value?.content) return ''
  let html = post.value.content
  const allAtts = post.value.attachments

  html = html.replace(/\[\[(panorama|video|image):([a-f0-9]+)\]\]/g, (_full, type: string, token: string) => {
    const att = allAtts.find(a => a.embed_token === token)
    if (!att) return _full

    if (type === 'panorama') {
      return `<div class="pano-trigger" data-url="${att.file_url}"
        style="width:100%;height:200px;background:#f3f4f6;border-radius:8px;overflow:hidden;cursor:pointer;position:relative;border:1px solid #e5e7eb;">
        <img src="${att.file_url}" style="width:100%;height:100%;object-fit:cover;opacity:0.7;" loading="lazy" />
        <div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none;">
          <span style="background:rgba(0,0,0,0.5);color:#fff;padding:6px 18px;border-radius:20px;font-size:14px;pointer-events:none;">360° 全景</span>
        </div>
      </div>`
    }
    if (type === 'video') {
      return `<div style="margin:16px 0;"><video src="${att.file_url}" controls style="width:100%;max-height:480px;border-radius:8px;background:#000;"></video></div>`
    }
    if (type === 'image') {
      return `<div style="margin:8px 0;"><img src="${att.file_url}" style="max-width:100%;max-height:500px;border-radius:8px;" /></div>`
    }
    return _full
  })
  return html
})

// 未嵌入附件（底部）
const unattached = computed(() => {
  if (!post.value) return []
  const set = new Set<string>()
  post.value.content?.replace(/\[\[(panorama|video|image):([a-f0-9]+)\]\]/g, (_m, _t, t) => { set.add(t); return '' })
  return post.value.attachments.filter(a => a.embed_token && !set.has(a.embed_token))
})

onMounted(() => loadDetail())

// 事件委托：捕获 v-html 中的 .pano-trigger 点击
function onContentClick(e: MouseEvent) {
  const target = (e.target as HTMLElement).closest('.pano-trigger') as HTMLElement
  if (target) {
    const url = target.getAttribute('data-url')
    if (url) openPanorama(url)
  }
}

async function loadDetail() {
  const id = Number(route.params.id)
  if (!id) { router.push('/media'); return }
  loading.value = true
  try {
    post.value = await mediaAPI.getMediaPostDetail(id)
  } catch { ElMessage.error('加载失败'); router.push('/media') }
  finally { loading.value = false }
}

// ========== 全景：预览缩略图 → 全屏查看 ==========
function openPanorama(url: string) {
  fullUrl.value = url
  panoError.value = ''
  showFull.value = true
  nextTick(() => initPano())
}

function initPano() {
  const el = document.getElementById('pano-stage')
  if (!el) { panoError.value = '容器未渲染'; return }
  el.innerHTML = ''
  if (viewer) { try { (viewer as any).destroy() } catch {}; viewer = null }
  // 直接使用 window.pannellum（由 index.html 的 script 标签加载）
  const P = (window as any).pannellum
  if (!P || !P.viewer) { panoError.value = 'Pannellum 未加载'; return }
  try {
    viewer = P.viewer(el, {
      type: 'equirectangular',
      panorama: fullUrl.value,
      autoLoad: true,
      compass: false,
      showZoomCtrl: true,
      mouseZoom: true,
      showFullscreenCtrl: true,
    })
  } catch (e: any) {
    panoError.value = e?.message || String(e)
    console.error('pano viewer:', e)
  }
}

function closePanorama() {
  if (viewer) { try { (viewer as any).destroy() } catch {}; viewer = null }
  showFull.value = false
}
</script>

<template>
  <div class="detail-view p-8 max-w-4xl mx-auto w-full">
    <button class="mb-5 text-sm text-gray-500 hover:text-blue-500 transition-colors" @click="router.push('/media')">← 返回</button>

    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>

    <template v-else-if="post">
      <!-- 封面图 -->
      <div v-if="post.cover_url && !post.content?.includes(post.cover_url)" class="mb-6 rounded-xl overflow-hidden">
        <img :src="post.cover_url" class="w-full max-h-80 object-cover" />
      </div>

      <h1 class="text-3xl font-bold text-gray-800 mb-2">{{ post.title }}</h1>
      <p class="text-sm text-gray-400 mb-6">{{ new Date(post.created_at).toLocaleString('zh-CN') }} · {{ post.view_count }} 次浏览</p>

      <!-- 正文（含嵌入的全景/视频/图片） -->
      <div class="prose prose-gray max-w-none mb-8" @click="onContentClick" v-html="renderedContent"></div>

      <!-- 底部未嵌入附件 -->
      <div v-if="unattached.length > 0" class="border-t border-gray-100 pt-6 mt-8">
        <h2 class="text-lg font-semibold text-gray-800 mb-4">附件</h2>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-4">
          <div v-for="att in unattached" :key="att.id" class="rounded-lg overflow-hidden border border-gray-100">
            <div v-if="att.file_type === 'panorama'"
              class="h-36 bg-gray-100 flex items-center justify-center cursor-pointer hover:bg-gray-200 transition"
              @click="openPanorama(att.file_url)">
              <span class="text-sm text-gray-500">360° 全景</span>
            </div>
            <img v-else-if="att.file_type === 'image'" :src="att.file_url" class="w-full h-36 object-cover" />
            <video v-else-if="att.file_type === 'video'" :src="att.file_url" controls class="w-full h-36 object-cover" />
            <p class="text-xs text-gray-500 px-3 py-2 truncate bg-white">{{ att.original_name || att.file_url }}</p>
          </div>
        </div>
      </div>
    </template>
    </div>

    <teleport to="body">
    <div v-if="showFull" style="position:fixed;top:0;left:0;right:0;bottom:0;z-index:99999;background:#000;display:flex;flex-direction:column;">
      <div style="display:flex;justify-content:space-between;align-items:center;padding:8px 16px;z-index:1;">
        <span style="color:rgba(255,255,255,0.5);font-size:13px;">360° 全景</span>
        <button @click="closePanorama"
          style="color:#fff;background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:6px;padding:4px 14px;cursor:pointer;font-size:13px;">
          关闭
        </button>
      </div>
      <div id="pano-stage" style="flex:1;width:100%;"></div>
      <!-- 错误信息显示在容器外部，不会被 innerHTML 清掉 -->
      <p v-if="panoError" style="color:#999;text-align:center;padding:10px;font-size:13px;white-space:pre-wrap;">
        {{ panoError }}
      </p>
    </div>
    </teleport>
</template>

<style scoped>
.detail-view { min-height: 80vh; }
/* 全景缩略图鼠标悬停效果 */
:global(.pano-trigger:hover) { border-color: #3b82f6 !important; }
:global(.pano-trigger:hover img) { opacity: 1 !important; }
</style>
