<template>
  <main class="flex-1 max-w-7xl mx-auto w-full px-4 lg:px-10 py-8 space-y-8">
    <!-- Global Search Section -->
    <section class="max-w-3xl mx-auto w-full text-center space-y-6 py-4">
      <div class="space-y-2">
        <h1 class="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">今天你想学习什么？</h1>
        <p class="text-slate-500 dark:text-slate-400">输入任何金融问题或探索市场概念</p>
      </div>
      <div class="relative group">
        <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
          <span class="material-symbols-outlined text-slate-400 group-focus-within:text-primary transition-colors">search</span>
        </div>
        <input
          v-model="searchQuery"
          @keyup.enter="handleSearch"
          class="block w-full pl-12 pr-4 py-4 bg-white dark:bg-navy-900 border-2 border-slate-200 dark:border-navy-700 rounded-2xl text-lg focus:ring-4 focus:ring-primary/10 focus:border-primary transition-all outline-none placeholder:text-slate-400"
          placeholder="例如：量化宽松如何影响通货膨胀？"
          type="text"
        />
        <div class="absolute inset-y-2 right-2 flex items-center">
          <button
            @click="handleSearch"
            class="bg-primary text-white px-6 py-2 rounded-xl font-bold hover:bg-primary/90 transition-colors shadow-lg shadow-primary/20"
          >
            AI 提问
          </button>
        </div>
      </div>
    </section>

    <!-- Quick Action Row -->
    <section class="grid grid-cols-1 sm:grid-cols-3 gap-4">
      <button
        @click="router.push('/chat')"
        class="flex items-center gap-4 p-4 bg-white dark:bg-navy-900 border border-slate-200 dark:border-navy-700 rounded-2xl hover:border-primary/50 transition-all group shadow-sm"
      >
        <div class="size-12 rounded-xl bg-primary/10 flex items-center justify-center text-primary group-hover:bg-primary group-hover:text-white transition-all">
          <span class="material-symbols-outlined">smart_toy</span>
        </div>
        <div class="text-left">
          <p class="font-bold text-slate-900 dark:text-white">智能问答</p>
          <p class="text-xs text-slate-500">即时专家见解</p>
        </div>
      </button>

      <button
        @click="router.push('/concept')"
        class="flex items-center gap-4 p-4 bg-white dark:bg-navy-900 border border-slate-200 dark:border-navy-700 rounded-2xl hover:border-primary/50 transition-all group shadow-sm"
      >
        <div class="size-12 rounded-xl bg-blue-500/10 flex items-center justify-center text-blue-500 group-hover:bg-blue-500 group-hover:text-white transition-all">
          <span class="material-symbols-outlined">analytics</span>
        </div>
        <div class="text-left">
          <p class="font-bold text-slate-900 dark:text-white">概念辨析</p>
          <p class="text-xs text-slate-500">深度解析金融术语</p>
        </div>
      </button>

      <button
        @click="router.push('/news')"
        class="flex items-center gap-4 p-4 bg-white dark:bg-navy-900 border border-slate-200 dark:border-navy-700 rounded-2xl hover:border-primary/50 transition-all group shadow-sm"
      >
        <div class="size-12 rounded-xl bg-green-500/10 flex items-center justify-center text-green-500 group-hover:bg-green-500 group-hover:text-white transition-all">
          <span class="material-symbols-outlined">newspaper</span>
        </div>
        <div class="text-left">
          <p class="font-bold text-slate-900 dark:text-white">政策新闻</p>
          <p class="text-xs text-slate-500">最新监管动态</p>
        </div>
      </button>
    </section>

    <!-- Middle Content: Timeline & Stats -->
    <section class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- Recent Learning Timeline -->
      <div class="lg:col-span-2 bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 p-6 shadow-sm">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-xl font-bold flex items-center gap-2">
            <span class="material-symbols-outlined text-primary">history</span>
            最近学习时间线
          </h2>
          <button @click="router.push('/learning/records')" class="text-primary text-sm font-semibold hover:underline">查看全部</button>
        </div>
        <div v-if="recentActivities.length > 0" class="space-y-6 relative before:absolute before:inset-0 before:ml-4 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-slate-200 dark:before:via-navy-700 before:to-transparent">
          <!-- 有记录时显示时间线 -->
          <template v-if="recentActivities.length > 0">
            <div v-for="(item, index) in recentActivities" :key="index" class="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group">
              <div class="flex items-center justify-center w-8 h-8 rounded-full border border-white dark:border-navy-900 shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2"
                :class="item.bgColor"
              >
                <span class="material-symbols-outlined text-[16px]">{{ item.icon }}</span>
              </div>
              <div class="w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-4 rounded-xl border border-slate-100 dark:border-navy-800 bg-slate-50 dark:bg-navy-800/50 hover:bg-white dark:hover:bg-navy-800 transition-all">
                <div class="flex items-center justify-between mb-1">
                  <span class="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded"
                    :class="item.tagClass"
                  >
                    {{ item.type }}
                  </span>
                  <time class="text-xs text-slate-400 font-medium">{{ item.time }}</time>
                </div>
                <h3 class="font-bold text-slate-900 dark:text-white truncate">{{ item.title }}</h3>
              </div>
            </div>
          </template>
        </div>
        <!-- 无记录时显示空状态 -->
        <div v-else class="text-center py-12">
          <span class="material-symbols-outlined text-5xl text-slate-300 dark:text-slate-600 mb-3">schedule</span>
          <p class="text-slate-400 dark:text-slate-500 text-sm">暂无学习记录</p>
        </div>
      </div>

      <!-- Learning Progress Cards -->
      <div class="space-y-6">
        <div class="grid grid-cols-2 gap-4">
          <div class="bg-white dark:bg-navy-900 p-5 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm">
            <span class="material-symbols-outlined text-primary mb-2">forum</span>
            <p class="text-2xl font-bold text-slate-900 dark:text-white">{{ stats.questions }}</p>
            <p class="text-xs text-slate-500 font-medium uppercase tracking-tight">已提问题</p>
          </div>
          <div class="bg-white dark:bg-navy-900 p-5 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm">
            <span class="material-symbols-outlined text-blue-500 mb-2">timer</span>
            <p class="text-2xl font-bold text-slate-900 dark:text-white">{{ stats.hours }}h</p>
            <p class="text-xs text-slate-500 font-medium uppercase tracking-tight">学习时长</p>
          </div>
          <div class="bg-white dark:bg-navy-900 p-5 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm">
            <span class="material-symbols-outlined text-green-500 mb-2">verified_user</span>
            <p class="text-2xl font-bold text-slate-900 dark:text-white">{{ stats.concepts }}</p>
            <p class="text-xs text-slate-500 font-medium uppercase tracking-tight">掌握概念</p>
          </div>
          <div class="bg-white dark:bg-navy-900 p-5 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm">
            <span class="material-symbols-outlined text-orange-500 mb-2">local_fire_department</span>
            <p class="text-2xl font-bold text-slate-900 dark:text-white">{{ learningStreak.current_streak }}</p>
            <p class="text-xs text-slate-500 font-medium uppercase tracking-tight">连续天数</p>
          </div>
        </div>

        <div class="bg-white dark:bg-navy-900 p-6 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm space-y-4">
          <div class="flex items-center justify-between">
            <h3 class="font-bold text-slate-900 dark:text-white">每周活跃度</h3>
            <span class="text-xs text-slate-500">目标：5小时</span>
          </div>
          <div class="space-y-3">
            <div v-for="day in weeklyActivity" :key="day.name" class="flex items-center gap-3">
              <span class="text-xs font-bold text-slate-400 w-8">{{ day.name }}</span>
              <div class="flex-1 h-3 bg-slate-100 dark:bg-navy-800 rounded-full overflow-hidden">
                <div class="h-full bg-primary" :style="{ width: day.progress + '%' }"></div>
              </div>
            </div>
          </div>
        </div>

        <!-- 学习提醒 -->
        <div v-if="reminders.length > 0" class="bg-white dark:bg-navy-900 p-6 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm">
          <h3 class="font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
            <span class="material-symbols-outlined text-yellow-500">notifications</span>
            学习提醒
          </h3>
          <div class="space-y-3">
            <div v-for="reminder in reminders.slice(0, 3)" :key="reminder.type"
              class="p-3 rounded-lg border border-slate-100 dark:border-slate-700 bg-slate-50 dark:bg-slate-800/50">
              <h4 class="font-medium text-slate-900 dark:text-white text-sm">{{ reminder.title }}</h4>
              <p class="text-xs text-slate-600 dark:text-slate-400 mt-1">{{ reminder.message }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 书籍推荐 -->
    <section>
      <BookRecommendations />
    </section>

    <!-- 最新成就 -->
    <section v-if="recentAchievements.length > 0" class="space-y-6">
      <div class="flex items-center justify-between">
        <h2 class="text-xl font-bold flex items-center gap-2">
          <span class="material-symbols-outlined text-yellow-500">emoji_events</span>
          最新成就
        </h2>
        <button @click="router.push('/profile')" class="text-primary text-sm font-semibold hover:underline">
          查看全部
        </button>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <AchievementBadge
          v-for="achievement in recentAchievements.slice(0, 4)"
          :key="achievement.id"
          :achievement="achievement.achievement"
          :show-unlock-animation="false"
        />
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { learningApi } from '@/api/learning'
import type { LearningStats } from '@/types'
import BookRecommendations from '@/components/BookRecommendations.vue'
import AchievementBadge from '@/components/AchievementBadge.vue'

const router = useRouter()
const searchQuery = ref('')
const loadingStats = ref(false)

const stats = ref({
  questions: 0,
  hours: 0,
  concepts: 0,
  accuracy: 0,
})

const learningStreak = ref({
  current_streak: 0,
  longest_streak: 0
})

const reminders = ref<any[]>([])
const recentAchievements = ref<any[]>([])

const weeklyActivity = ref([
  { name: '一', progress: 0 },
  { name: '二', progress: 0 },
  { name: '三', progress: 0 },
  { name: '四', progress: 0 },
  { name: '五', progress: 0 },
  { name: '六', progress: 0 },
  { name: '日', progress: 0 },
])

const recentActivities = ref<any[]>([])

onMounted(() => {
  loadUserStats()
  loadLearningStreak()
  loadReminders()
  loadRecentAchievements()
  loadRecentActivities()
})

const loadUserStats = async () => {
  loadingStats.value = true
  try {
    const data = await learningApi.getUserStats()
    stats.value = {
      questions: data.questions_count || 0,
      hours: Math.round((data.study_hours || 0) * 10) / 10,
      concepts: data.concepts_mastered || 0,
      accuracy: 85, // 默认值
    }

    // 更新周活跃度
    if (data.weekly_activity && data.weekly_activity.length > 0) {
      const dayMap: Record<string, string> = {
        '周一': '一', '周二': '二', '周三': '三', '周四': '四',
        '周五': '五', '周六': '六', '周日': '日',
        '星期一': '一', '星期二': '二', '星期三': '三', '星期四': '四',
        '星期五': '五', '星期六': '六', '星期日': '日',
      }

      weeklyActivity.value = data.weekly_activity.map((item: any) => ({
        name: dayMap[item.day] || item.day,
        progress: Math.min((item.hours || 0) * 20, 100), // 假设5小时为100%
      }))
    }
  } catch (error) {
    console.error('Failed to load user stats:', error)
  } finally {
    loadingStats.value = false
  }
}

const loadLearningStreak = async () => {
  try {
    const data = await learningApi.getLearningStreak()
    learningStreak.value = {
      current_streak: data.current_streak,
      longest_streak: data.longest_streak
    }
  } catch (error) {
    console.error('Failed to load learning streak:', error)
  }
}

const loadReminders = async () => {
  try {
    const data = await learningApi.getReminders()
    reminders.value = data.reminders || []
  } catch (error) {
    console.error('Failed to load reminders:', error)
  }
}

const loadRecentAchievements = async () => {
  try {
    const data = await learningApi.getUserAchievements()
    recentAchievements.value = (data || []).slice(0, 4) // 最新4个成就
  } catch (error) {
    console.error('Failed to load achievements:', error)
  }
}

const loadRecentActivities = async () => {
  try {
    const records = await learningApi.getLearningRecords()
    // 映射学习记录到时间线格式（只统计三个模块：问答、概念、新闻）
    const typeMap: Record<string, { icon: string; bgColor: string; tagClass: string }> = {
      qa: { icon: 'question_answer', bgColor: 'bg-primary text-white', tagClass: 'text-primary bg-primary/10' },
      concept: { icon: 'menu_book', bgColor: 'bg-blue-500 text-white', tagClass: 'text-blue-500 bg-blue-500/10' },
      news: { icon: 'article', bgColor: 'bg-green-500 text-white', tagClass: 'text-green-500 bg-green-500/10' },
    }
    const typeNameMap: Record<string, string> = {
      qa: '问答',
      concept: '概念',
      news: '新闻',
    }

    // 只保留三个模块的记录
    const filteredRecords = records.filter((record: any) =>
      ['qa', 'concept', 'news'].includes(record.type)
    )

    recentActivities.value = filteredRecords.slice(0, 10).map((record: any) => {
      const typeInfo = typeMap[record.type]
      return {
        type: typeNameMap[record.type] || '学习',
        title: record.title,
        time: formatTime(record.created_at),
        icon: typeInfo.icon,
        bgColor: typeInfo.bgColor,
        tagClass: typeInfo.tagClass,
      }
    })
  } catch (error) {
    console.error('Failed to load recent activities:', error)
    recentActivities.value = []
  }
}

const formatTime = (dateString: string): string => {
  const now = new Date()
  // 后端存储的是 UTC 时间，需要当作 UTC 解析
  const date = new Date(dateString.endsWith('Z') ? dateString : dateString + 'Z')
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return '刚刚'
  if (diffMins < 60) return `${diffMins}分钟前`
  if (diffHours < 24) return `${diffHours}小时前`
  if (diffDays < 3) return `${diffDays}天前`

  // 超过3天显示具体日期
  const month = date.getMonth() + 1
  const day = date.getDate()
  const hours = date.getHours().toString().padStart(2, '0')
  const minutes = date.getMinutes().toString().padStart(2, '0')

  // 同年不显示年份
  if (date.getFullYear() === now.getFullYear()) {
    return `${month}/${day} ${hours}:${minutes}`
  }
  return `${date.getFullYear()}/${month}/${day} ${hours}:${minutes}`
}

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    router.push({ path: '/chat', query: { q: searchQuery.value } })
  }
}
</script>
