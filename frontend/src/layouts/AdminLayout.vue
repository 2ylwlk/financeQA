<template>
  <div class="flex h-screen overflow-hidden">
    <!-- Sidebar -->
    <aside class="w-72 bg-white dark:bg-background-dark border-r border-slate-200 dark:border-slate-800 flex flex-col">
      <div class="p-6 flex items-center gap-3">
        <div class="bg-primary rounded-lg p-2 text-white">
          <span class="material-symbols-outlined text-2xl">account_balance</span>
        </div>
        <div>
          <h1 class="text-lg font-bold leading-none">金融智学平台</h1>
          <p class="text-xs text-slate-500 dark:text-slate-400">管理端后台</p>
        </div>
      </div>

      <nav class="flex-1 px-4 py-4 space-y-1">
        <router-link
          to="/admin/dashboard"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors"
          :class="route.path === '/admin/dashboard' ? 'bg-primary text-white font-semibold' : 'text-slate-600 dark:text-slate-400 hover:bg-primary/10 hover:text-primary'"
        >
          <span class="material-symbols-outlined">dashboard</span>
          <span>仪表盘</span>
        </router-link>

        <router-link
          to="/admin/knowledge"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors"
          :class="route.path === '/admin/knowledge' ? 'bg-primary text-white font-semibold' : 'text-slate-600 dark:text-slate-400 hover:bg-primary/10 hover:text-primary'"
        >
          <span class="material-symbols-outlined">database</span>
          <span>知识库管理</span>
        </router-link>

        <router-link
          to="/admin/users"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors"
          :class="route.path === '/admin/users' ? 'bg-primary text-white font-semibold' : 'text-slate-600 dark:text-slate-400 hover:bg-primary/10 hover:text-primary'"
        >
          <span class="material-symbols-outlined">group</span>
          <span>用户管理</span>
        </router-link>

        <router-link
          to="/admin/settings"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors"
          :class="route.path === '/admin/settings' ? 'bg-primary text-white font-semibold' : 'text-slate-600 dark:text-slate-400 hover:bg-primary/10 hover:text-primary'"
        >
          <span class="material-symbols-outlined">settings</span>
          <span>系统设置</span>
        </router-link>
      </nav>

      <div class="p-4 border-t border-slate-200 dark:border-slate-800">
        <div class="flex items-center gap-3 p-2 rounded-xl bg-slate-100 dark:bg-slate-800/50">
          <div class="h-10 w-10 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold">
            {{ userInitial }}
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold truncate">{{ authStore.user?.username }}</p>
            <p class="text-xs text-slate-500 truncate">管理员</p>
          </div>
          <button
            class="text-slate-400 hover:text-slate-600"
            @click="handleLogout"
          >
            <span class="material-symbols-outlined">logout</span>
          </button>
        </div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 overflow-y-auto bg-background-light dark:bg-background-dark">
      <RouterView />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const userInitial = computed(() => {
  return authStore.user?.username?.charAt(0).toUpperCase() || 'A'
})

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}
</script>
