<!-- ============================================================
  CubicCQUPT Frontend — 左侧导航栏
  导航顺序：首页 / 地图 / 影像资料 / 关于 / 联系 / 登录（面板）
============================================================ -->

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const props = withDefaults(defineProps<{
  home?: boolean
}>(), {
  home: true,
})

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

/** 非首页时导航栏使用白色背景 */
const navClass = computed(() =>
  props.home
    ? 'glass text-white'
    : 'bg-white border-r border-gray-100 text-gray-700 shadow-sm'
)

/** 非首页时图标和文字颜色 */
const textColorClass = computed(() =>
  props.home ? 'text-white' : 'text-gray-700'
)

/** 当前项高亮样式 */
const activeClass = (path: string) =>
  route.path === path
    ? props.home ? 'bg-white/10' : 'bg-blue-50 text-blue-600'
    : ''

/** 移动端菜单是否展开 */
const mobileMenuOpen = ref(false)

/** 导航项定义 */
interface NavItem {
  name: string
  label: string
  icon: string
  path: string
  requiresAuth?: boolean
}

/** 导航项列表（响应式，根据登录状态动态更新） */
const navItems = computed<NavItem[]>(() => [
  { name: 'Home', label: '首页', icon: 'HomeFilled', path: '/' },
  { name: 'Map', label: '地图', icon: 'MapLocation', path: '/map' },
  { name: 'Media', label: '影像资料', icon: 'Picture', path: '/media' },
  { name: 'About', label: '关于', icon: 'InfoFilled', path: '/about' },
  { name: 'Contact', label: '联系', icon: 'Message', path: '/contact' },
  {
    name: 'Profile',
    label: authStore.isLoggedIn
      ? (authStore.isAdmin ? '后台' : '个人中心')
      : '登录',
    icon: 'User',
    path: authStore.isLoggedIn
      ? (authStore.isAdmin ? '/dashboard' : '/profile')
      : '/login',
  },
])

/** 导航到目标页面 */
function navigateTo(item: NavItem) {
  if (item.requiresAuth && !authStore.isLoggedIn) {
    router.push('/login')
  } else {
    router.push(item.path)
  }
  mobileMenuOpen.value = false
}
</script>

<template>
  <nav
    class="side-nav fixed left-0 top-0 h-full z-20
           flex flex-col items-center py-8 px-3
           transition-all duration-300"
    :class="[
      navClass,
      { 'w-16': !mobileMenuOpen, 'w-48': mobileMenuOpen }
    ]"
  >
    <!-- Logo 区域 预留 -->
    <div
      class="text-xl font-bold mb-12 cursor-pointer hover:scale-110 transition-transform"
      :class="textColorClass"
    >
      <!-- Logo -->
    </div>

    <!-- 移动端汉堡菜单按钮 -->
    <button
      class="md:hidden mb-4 hover:scale-110 transition-transform"
      :class="textColorClass"
      @click="mobileMenuOpen = !mobileMenuOpen"
    >
      <el-icon :size="24">
        <component :is="mobileMenuOpen ? 'CloseBold' : 'MoreFilled'" />
      </el-icon>
    </button>

    <!-- 导航项列表 -->
    <ul class="flex flex-col gap-2 w-full">
      <li
        v-for="item in navItems"
        :key="item.name"
        class="nav-item group relative cursor-pointer
               flex items-center gap-3 px-3 py-3 rounded-lg
               transition-all duration-300 hover:scale-110"
        :class="activeClass(item.path)"
        @click="navigateTo(item)"
      >
        <!-- 图标 -->
        <el-icon :size="22" class="flex-shrink-0" :class="textColorClass">
          <component :is="item.icon" />
        </el-icon>

        <!-- 文字（桌面端默认不显示，hover 或移动端展开时显示） -->
        <span
          class="text-sm whitespace-nowrap transition-all duration-300"
          :class="[
            textColorClass,
            {
              'opacity-0 w-0 overflow-hidden md:group-hover:opacity-100 md:group-hover:w-auto': !mobileMenuOpen,
              'opacity-100 w-auto': mobileMenuOpen,
            }
          ]"
        >
          {{ item.label }}
        </span>

        <!-- hover 右侧指示线 -->
        <span
          class="absolute right-0 top-1/2 -translate-y-1/2 w-0.5 h-0
                 rounded-full transition-all duration-300
                 group-hover:h-8 opacity-0 group-hover:opacity-100"
          :class="home ? 'bg-white' : 'bg-blue-500'"
        ></span>
      </li>
    </ul>
  </nav>
</template>

<style scoped>
.side-nav {
  /* 毛玻璃效果由 .glass 类提供 */
}
</style>
