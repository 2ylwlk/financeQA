<template>
  <div class="flex min-h-screen">
    <!-- Sidebar Navigation -->
    <aside class="w-72 border-r border-primary/10 bg-white dark:bg-zinc-900 flex flex-col fixed h-full z-20">
      <div class="p-6 flex items-center gap-3">
        <div class="size-8 bg-primary rounded-lg flex items-center justify-center text-white">
          <span class="material-symbols-outlined">account_balance_wallet</span>
        </div>
        <h2 class="text-xl font-bold tracking-tight text-slate-900 dark:text-white">个人中心</h2>
      </div>

      <nav class="flex-1 px-4 py-2 space-y-1">
        <a
          v-for="item in menuItems"
          :key="item.path"
          @click="activeSection = item.path"
          class="flex items-center gap-3 px-4 py-3 rounded-xl transition-colors cursor-pointer"
          :class="activeSection === item.path ? 'bg-primary/10 text-primary font-semibold' : 'text-slate-600 dark:text-slate-400 hover:bg-primary/5 hover:text-primary'"
        >
          <span class="material-symbols-outlined" :class="activeSection === item.path ? 'fill-1' : ''">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </a>
      </nav>
    </aside>

    <!-- Main Content Area -->
    <main class="flex-1 ml-72">
      <!-- Overview Section -->
      <div v-if="activeSection === 'overview'" class="p-8 space-y-8">
        <section>
          <div class="flex justify-between items-end mb-6">
            <div>
              <h1 class="text-3xl font-black text-slate-900 dark:text-white">学习概览</h1>
              <p class="text-slate-500 mt-1">追踪您的金融知识增长与里程碑。</p>
            </div>
            <div class="text-sm font-medium text-slate-400">最后更新：今天 {{ new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) }}</div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div v-for="stat in stats" :key="stat.label" class="bg-white dark:bg-zinc-900 p-6 rounded-2xl border border-primary/5 shadow-sm">
              <div class="flex justify-between items-start mb-4">
                <span class="material-symbols-outlined bg-primary/10 p-2 rounded-lg" :class="stat.iconColor">{{ stat.icon }}</span>
                <span class="text-emerald-500 text-sm font-bold flex items-center">
                  {{ stat.change }}
                  <span class="material-symbols-outlined text-xs">trending_up</span>
                </span>
              </div>
              <p class="text-slate-500 text-sm font-medium">{{ stat.label }}</p>
              <p class="text-3xl font-black mt-1">{{ stat.value }}</p>
            </div>
          </div>
        </section>

        <!-- Mastery Chart & Recent Activity -->
        <section class="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div class="lg:col-span-2 bg-white dark:bg-zinc-900 p-8 rounded-2xl border border-primary/5 shadow-sm">
            <h2 class="text-xl font-bold mb-8">概念掌握度</h2>
            <div class="h-[300px]">
              <div v-if="loadingStats" class="flex items-center justify-center h-full">
                <div class="flex items-center gap-2">
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
              </div>
              <div v-else class="space-y-4">
                <div v-for="item in conceptMastery" :key="item.category" class="flex items-center gap-4">
                  <span class="text-sm font-medium w-24">{{ item.category }}</span>
                  <div class="flex-1 h-3 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div class="h-full bg-primary rounded-full transition-all duration-500" :style="{ width: item.score + '%' }"></div>
                  </div>
                  <span class="text-sm font-bold w-12 text-right">{{ item.score }}%</span>
                </div>
              </div>
            </div>
          </div>

          <div class="bg-white dark:bg-zinc-900 p-8 rounded-2xl border border-primary/5 shadow-sm flex flex-col">
            <h2 class="text-xl font-bold mb-6">每周活跃</h2>
            <div v-if="loadingStats" class="flex items-center justify-center flex-1">
              <div class="flex items-center gap-2">
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
              </div>
            </div>
            <div v-else class="space-y-4 flex-1">
              <div v-for="day in weeklyActivity" :key="day.day" class="flex items-center gap-4">
                <span class="text-sm font-medium w-8">{{ day.day }}</span>
                <div class="flex-1 h-3 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                  <div class="h-full bg-primary/70 rounded-full" :style="{ width: Math.min(day.hours * 20, 100) + '%' }"></div>
                </div>
                <span class="text-xs text-slate-500 w-12 text-right">{{ day.hours }}h</span>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- Settings Section -->
      <div v-if="activeSection === 'settings'" class="p-8">
        <h1 class="text-3xl font-black text-slate-900 dark:text-white mb-6">账户设置</h1>
        <div class="bg-white dark:bg-zinc-900 rounded-2xl border border-primary/5 shadow-sm p-6">
          <div class="space-y-6 max-w-md">
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">用户名</label>
              <input
                type="text"
                :value="authStore.user?.username"
                disabled
                class="w-full px-4 py-3 bg-slate-50 dark:bg-zinc-800 border border-slate-200 dark:border-zinc-700 rounded-xl"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">邮箱</label>
              <input
                type="email"
                :value="authStore.user?.email"
                disabled
                class="w-full px-4 py-3 bg-slate-50 dark:bg-zinc-800 border border-slate-200 dark:border-zinc-700 rounded-xl"
              />
            </div>
            <div>
              <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">注册时间</label>
              <input
                type="text"
                :value="formatDate(authStore.user?.created_at)"
                disabled
                class="w-full px-4 py-3 bg-slate-50 dark:bg-zinc-800 border border-slate-200 dark:border-zinc-700 rounded-xl"
              />
            </div>
            <div class="pt-4 border-t border-slate-100 dark:border-slate-800">
              <button
                @click="handleLogout"
                class="px-6 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
              >
                退出登录
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { learningApi } from '@/api/learning'

const router = useRouter()
const authStore = useAuthStore()
const activeSection = ref('overview')

const menuItems = [
  { path: 'overview', label: '概览', icon: 'dashboard' },
  { path: 'settings', label: '账户设置', icon: 'settings' },
]

// Stats
const stats = ref([
  { label: '提问次数', value: '0', change: '+0%', icon: 'quiz', iconColor: 'text-primary' },
  { label: '学习时长', value: '0h', change: '+0%', icon: 'schedule', iconColor: 'text-primary' },
  { label: '掌握概念', value: '0', change: '+0%', icon: 'lightbulb', iconColor: 'text-primary' },
  { label: '收藏总数', value: '0', change: '+0%', icon: 'favorite', iconColor: 'text-primary' },
])

const conceptMastery = ref<{ category: string; score: number }[]>([])
const weeklyActivity = ref<{ day: string; hours: number }[]>([])
const loadingStats = ref(false)

onMounted(() => {
  loadUserStats()
})

const loadUserStats = async () => {
  loadingStats.value = true
  try {
    // 从 localStorage 计算统计数据
    const learningRecords = JSON.parse(localStorage.getItem('learning_records') || '[]')
    const favorites = [
      ...JSON.parse(localStorage.getItem('news_favorites') || '[]'),
      ...JSON.parse(localStorage.getItem('qa_favorites') || '[]'),
      ...JSON.parse(localStorage.getItem('concept_favorites') || '[]')
    ]
    const studyList = JSON.parse(localStorage.getItem('study_list') || '[]')

    // 计算统计数据
    const questionsCount = learningRecords.filter((r: any) => r.type === 'qa').length
    const conceptsCount = learningRecords.filter((r: any) => r.type === 'concept').length
    const newsCount = learningRecords.filter((r: any) => r.type === 'news').length
    const studyHours = Math.round((learningRecords.length * 0.5) * 10) / 10 // 假设每个记录0.5小时

    stats.value = [
      { label: '提问次数', value: questionsCount.toString(), change: '+0%', icon: 'quiz', iconColor: 'text-primary' },
      { label: '学习时长', value: studyHours + 'h', change: '+0%', icon: 'schedule', iconColor: 'text-primary' },
      { label: '掌握概念', value: conceptsCount.toString(), change: '+0%', icon: 'lightbulb', iconColor: 'text-primary' },
      { label: '收藏总数', value: favorites.length.toString(), change: '+0%', icon: 'favorite', iconColor: 'text-primary' },
    ]

    // 生成概念掌握度数据
    conceptMastery.value = [
      { category: '投资理财', score: Math.min(90, conceptsCount * 10) },
      { category: '风险管理', score: Math.min(85, questionsCount * 8) },
      { category: '金融政策', score: Math.min(80, newsCount * 15) },
      { category: '市场分析', score: Math.min(75, studyList.length * 12) },
    ]

    // 生成周活跃度数据
    const today = new Date()
    weeklyActivity.value = Array.from({ length: 7 }, (_, i) => {
      const date = new Date(today)
      date.setDate(date.getDate() - (6 - i))
      const dayRecords = learningRecords.filter((r: any) => {
        const recordDate = new Date(r.created_at)
        return recordDate.toDateString() === date.toDateString()
      })
      return {
        day: ['日', '一', '二', '三', '四', '五', '六'][date.getDay()],
        hours: dayRecords.length * 0.5
      }
    })

  } catch (error) {
    console.error('Failed to load user stats:', error)
  } finally {
    loadingStats.value = false
  }
}

const formatDate = (dateString?: string) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))

  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days} 天前`
  return date.toLocaleDateString('zh-CN')
}

const handleLogout = async () => {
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
</script>
