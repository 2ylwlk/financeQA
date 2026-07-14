<template>
  <div class="min-h-screen bg-background-light dark:bg-background-dark">
    <!-- Header -->
    <header
      class="sticky top-0 z-50 flex items-center justify-between whitespace-nowrap border-b border-solid border-slate-200 dark:border-navy-700 bg-white dark:bg-navy-900 px-6 lg:px-10 py-3"
    >
      <div class="flex items-center gap-8">
        <div
          class="flex items-center gap-3 text-primary cursor-pointer"
          @click="router.push('/dashboard')"
        >
          <div class="size-8 flex items-center justify-center bg-primary/10 rounded-lg">
            <span class="material-symbols-outlined text-primary">account_balance</span>
          </div>
          <h2 class="text-slate-900 dark:text-white text-xl font-bold leading-tight tracking-tight">
            金融智学平台
          </h2>
        </div>
        <nav class="hidden md:flex items-center gap-6">
          <router-link
            to="/dashboard"
            class="text-sm font-medium transition-colors"
            :class="
              route.path === '/dashboard'
                ? 'text-primary font-semibold'
                : 'text-slate-600 dark:text-slate-300 hover:text-primary'
            "
          >
            工作台
          </router-link>
          <router-link
            to="/chat"
            class="text-sm font-medium transition-colors"
            :class="
              route.path === '/chat'
                ? 'text-primary font-semibold'
                : 'text-slate-600 dark:text-slate-300 hover:text-primary'
            "
          >
            智能问答
          </router-link>
          <router-link
            to="/concept"
            class="text-sm font-medium transition-colors"
            :class="
              route.path === '/concept'
                ? 'text-primary font-semibold'
                : 'text-slate-600 dark:text-slate-300 hover:text-primary'
            "
          >
            概念辨析
          </router-link>
          <router-link
            to="/news"
            class="text-sm font-medium transition-colors"
            :class="
              route.path === '/news'
                ? 'text-primary font-semibold'
                : 'text-slate-600 dark:text-slate-300 hover:text-primary'
            "
          >
            政策新闻
          </router-link>
          <!-- Learning Center Dropdown -->
          <div class="relative">
            <button
              @click="showLearningMenu = !showLearningMenu"
              class="flex items-center gap-1 text-sm font-medium transition-colors"
              :class="
                route.path.startsWith('/learning')
                  ? 'text-primary font-semibold'
                  : 'text-slate-600 dark:text-slate-300 hover:text-primary'
              "
            >
              学习中心
              <span class="material-symbols-outlined text-xs">expand_more</span>
            </button>
            <!-- Learning Center Dropdown Menu -->
            <div
              v-if="showLearningMenu"
              class="absolute top-full left-0 mt-2 w-48 bg-white dark:bg-navy-800 rounded-xl shadow-lg border border-slate-200 dark:border-navy-700 py-2 z-50"
            >
              <router-link
                to="/learning/records"
                @click="showLearningMenu = false"
                class="flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
              >
                <span class="material-symbols-outlined text-[20px]">history_edu</span>
                <span>学习记录</span>
              </router-link>
              <router-link
                to="/learning/study-list"
                @click="showLearningMenu = false"
                class="flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
              >
                <span class="material-symbols-outlined text-[20px]">list_alt</span>
                <span>学习清单</span>
              </router-link>
              <router-link
                to="/learning/favorites"
                @click="showLearningMenu = false"
                class="flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
              >
                <span class="material-symbols-outlined text-[20px]">star</span>
                <span>收藏内容</span>
              </router-link>
              <router-link
                to="/learning/recommendations"
                @click="showLearningMenu = false"
                class="flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
              >
                <span class="material-symbols-outlined text-[20px]">recommend</span>
                <span>个性化推荐</span>
              </router-link>
              <router-link
                to="/learning/achievements"
                @click="showLearningMenu = false"
                class="flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
              >
                <span class="material-symbols-outlined text-[20px]">emoji_events</span>
                <span>学习成就</span>
              </router-link>
            </div>
          </div>
        </nav>
      </div>
      <div class="flex items-center gap-4">
        <div class="flex gap-2">
          <button
            @click="handleNotifications"
            class="flex size-10 cursor-pointer items-center justify-center rounded-xl bg-slate-100 dark:bg-navy-800 text-slate-600 dark:text-white hover:bg-slate-200 dark:hover:bg-navy-700 transition-all"
          >
            <span class="material-symbols-outlined text-[20px]">notifications</span>
          </button>
          <button
            @click="handleSettings"
            class="flex size-10 cursor-pointer items-center justify-center rounded-xl bg-slate-100 dark:bg-navy-800 text-slate-600 dark:text-white hover:bg-slate-200 dark:hover:bg-navy-700 transition-all"
          >
            <span class="material-symbols-outlined text-[20px]">settings</span>
          </button>
        </div>
        <div class="relative">
          <div
            class="h-10 w-10 rounded-full bg-slate-200 dark:bg-navy-700 overflow-hidden border-2 border-primary/20 cursor-pointer"
            @click="showUserMenu = !showUserMenu"
          >
            <div class="w-full h-full flex items-center justify-center text-primary font-bold">
              {{ userInitial }}
            </div>
          </div>
          <!-- User Menu Dropdown -->
          <div
            v-if="showUserMenu"
            class="absolute right-0 mt-2 w-48 bg-white dark:bg-navy-800 rounded-xl shadow-lg border border-slate-200 dark:border-navy-700 py-2 z-50"
          >
            <div class="px-4 py-2 border-b border-slate-200 dark:border-navy-700">
              <p class="text-sm font-semibold text-slate-900 dark:text-white">
                {{ authStore.user?.username }}
              </p>
              <p class="text-xs text-slate-500 dark:text-slate-400">{{ authStore.user?.email }}</p>
            </div>
            <button
              @click="router.push('/profile')"
              class="w-full flex items-center gap-3 px-4 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-navy-700 transition-colors"
            >
              <span class="material-symbols-outlined text-[20px]">person</span>
              <span>个人中心</span>
            </button>
            <button
              @click="handleLogout"
              class="w-full flex items-center gap-3 px-4 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
            >
              <span class="material-symbols-outlined text-[20px]">logout</span>
              <span>退出登录</span>
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="flex-1">
      <RouterView />
    </main>

    <!-- Footer -->
    <footer
      class="border-t border-slate-200 dark:border-navy-700 bg-white dark:bg-navy-900 py-6 px-6 lg:px-10 mt-12"
    >
      <div class="max-w-7xl mx-auto flex justify-center items-center">
        <div class="flex items-center gap-2 text-primary opacity-60">
          <span class="material-symbols-outlined">account_balance</span>
          <span class="font-bold">金融智学平台</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const showUserMenu = ref(false)
const showLearningMenu = ref(false)

const userInitial = computed(() => {
  return authStore.user?.username?.charAt(0).toUpperCase() || 'U'
})

const handleLogout = async () => {
  showUserMenu.value = false

  try {
    // 调用后端登出接口
    const token = localStorage.getItem('token')
    if (token) {
      await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/user/auth/logout`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      })
    }
  } catch (error) {
    console.error('Logout API error:', error)
  } finally {
    // 无论API调用是否成功，都清除本地状态
    authStore.logout()
    router.push('/login')
  }
}

const handleNotifications = () => {
  router.push('/notifications')
}

const handleSettings = () => {
  router.push('/settings')
}

// Close menu when clicking outside
const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.relative')) {
    showUserMenu.value = false
    showLearningMenu.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>
