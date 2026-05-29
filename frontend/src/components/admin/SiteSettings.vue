<!-- CubicCQUPT 站点设置 — 全景图 + 备案信息 + 地图链接 -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminAPI, type SiteConfig } from '@/api/admin'

const loading = ref(false)
const config = ref<SiteConfig>({
  home_panorama: '',
  beian_icp: '',
  beian_police: '',
  beian_police_url: '',
  map_url: '',
  registration_enabled: 'true',
})

onMounted(() => load())

async function load() {
  loading.value = true
  try {
    const raw = await adminAPI.getSiteConfig()
    config.value = {
      home_panorama: raw.home_panorama || '',
      beian_icp: raw.beian_icp || '',
      beian_police: raw.beian_police || '',
      beian_police_url: raw.beian_police_url || '',
      map_url: raw.map_url || '',
      registration_enabled: raw.registration_enabled || 'true',
    }
  } catch { ElMessage.error('加载配置失败') }
  finally { loading.value = false }
}

async function handlePanoramaUpload(opts: { file: File }) {
  try {
    const res = await adminAPI.uploadPanorama(opts.file)
    config.value.home_panorama = res.url
    ElMessage.success('全景图已更新')
  } catch { ElMessage.error('上传失败') }
}

async function saveConfig() {
  try {
    await adminAPI.updateSiteConfig({
      home_panorama: config.value.home_panorama,
      beian_icp: config.value.beian_icp,
      beian_police: config.value.beian_police,
      beian_police_url: config.value.beian_police_url,
      map_url: config.value.map_url,
      registration_enabled: config.value.registration_enabled,
    })
    ElMessage.success('配置已保存')
  } catch { ElMessage.error('保存失败') }
}
</script>

<template>
  <div class="max-w-2xl">
    <div v-if="loading" class="text-center text-gray-400 py-12">加载中...</div>

    <template v-else>
      <!-- 首页全景图 -->
      <el-card shadow="never" class="!border-gray-100 mb-4">
        <template #header><span class="text-sm font-semibold text-gray-700">首页全景图</span></template>
        <div class="flex items-center gap-4">
          <div class="relative shrink-0 w-32 h-20 bg-gray-100 rounded-lg overflow-hidden border border-gray-200 flex items-center justify-center text-gray-400 text-xs">
            <img v-if="config.home_panorama" :src="config.home_panorama" class="w-full h-full object-cover" />
            <span v-else>暂无全景图</span>
          </div>
          <div class="flex flex-col gap-2">
            <el-upload
              :show-file-list="false"
              :http-request="handlePanoramaUpload"
              accept="image/jpeg,image/png,image/webp"
            >
              <el-button size="small" type="primary">上传新全景图</el-button>
            </el-upload>
            <span class="text-xs text-gray-400">推荐: JPEG/PNG, 尺寸 8192×4096 或等比例</span>
          </div>
        </div>
      </el-card>

      <!-- 地图链接 -->
      <el-card shadow="never" class="!border-gray-100 mb-4">
        <template #header><span class="text-sm font-semibold text-gray-700">地图链接</span></template>
        <el-form label-position="top" class="max-w-lg">
          <el-form-item label="地图页面嵌入 URL">
            <el-input v-model="config.map_url" placeholder="例：http://101.133.131.125:8100/#cqupt" clearable />
            <div class="text-xs text-gray-400 mt-1">地图页 iframe 指向的地址</div>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 注册开关 -->
      <el-card shadow="never" class="!border-gray-100 mb-4">
        <template #header><span class="text-sm font-semibold text-gray-700">注册功能</span></template>
        <div class="flex items-center gap-3">
          <el-switch
            v-model="config.registration_enabled"
            active-value="true"
            inactive-value="false"
            active-text="允许新用户注册"
            inactive-text="关闭注册"
          />
        </div>
      </el-card>

      <!-- 备案信息 -->
      <el-card shadow="never" class="!border-gray-100 mb-4">
        <template #header><span class="text-sm font-semibold text-gray-700">备案信息</span></template>
        <el-form label-position="top" class="max-w-lg">
          <el-form-item label="工信部备案号">
            <el-input v-model="config.beian_icp" placeholder="例：渝ICP备2025XXXXXX号" clearable />
            <div class="text-xs text-gray-400 mt-1">链接自动指向 https://beian.miit.gov.cn/</div>
          </el-form-item>
          <el-form-item label="公安备案号">
            <el-input v-model="config.beian_police" placeholder="例：渝公网安备 50000000000000号" clearable />
          </el-form-item>
          <el-form-item label="公安备案查询链接">
            <el-input v-model="config.beian_police_url" placeholder="公安提供的独立查询 URL" clearable />
            <div class="text-xs text-gray-400 mt-1">填完备案号后去公安网站获取此链接</div>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 底部预览 -->
      <el-card shadow="never" class="!border-gray-100 mb-4">
        <template #header><span class="text-sm font-semibold text-gray-700">网站底部预览</span></template>
        <div class="text-center text-xs text-gray-400 py-3 bg-gray-50 rounded-lg leading-loose">
          <p v-if="config.beian_icp">
            <a href="https://beian.miit.gov.cn/" target="_blank" class="hover:text-blue-500">{{ config.beian_icp }}</a>
          </p>
          <p v-if="config.beian_police && config.beian_police_url">
            <a :href="config.beian_police_url" target="_blank" class="hover:text-blue-500">{{ config.beian_police }}</a>
          </p>
          <p v-if="!config.beian_icp && !config.beian_police" class="text-gray-300">（未填写备案信息）</p>
        </div>
      </el-card>

      <!-- 保存按钮 -->
      <el-button type="primary" @click="saveConfig">保存配置</el-button>
    </template>
  </div>
</template>
