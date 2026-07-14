<template>
  <div class="p-8 max-w-5xl mx-auto">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
        <span class="material-symbols-outlined text-amber-500 text-3xl">emoji_events</span>
        成就馆
      </h1>
      <p class="text-slate-500 mt-2">记录你的学习里程碑，解锁更多成就</p>
    </div>

    <!-- Stats Summary -->
    <div class="grid grid-cols-3 gap-4 mb-8">
      <div class="bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 p-5 text-center">
        <p class="text-3xl font-black text-primary">{{ unlockedCount }}</p>
        <p class="text-xs text-slate-500 mt-1">已解锁</p>
      </div>
      <div class="bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 p-5 text-center">
        <p class="text-3xl font-black text-slate-300">{{ lockedCount }}</p>
        <p class="text-xs text-slate-500 mt-1">未解锁</p>
      </div>
      <div class="bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 p-5 text-center">
        <p class="text-3xl font-black text-amber-500">{{ totalPoints }}</p>
        <p class="text-xs text-slate-500 mt-1">总积分</p>
      </div>
    </div>

    <!-- Achievement Groups -->
    <div v-for="group in groupedAchievements" :key="group.label" class="mb-8">
      <h2 class="text-lg font-bold mb-4 flex items-center gap-2" :class="group.color">
        <span class="material-symbols-outlined">{{ group.label.includes('入门') ? 'star_half' : group.label.includes('进阶') ? 'star' : group.label.includes('高阶') ? 'auto_awesome' : 'diamond' }}</span>
        {{ group.label }}
      </h2>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div
          v-for="achievement in group.items"
          :key="achievement.id"
          class="relative bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 p-5 transition-all"
          :class="isUnlocked(achievement.id) ? 'shadow-md border-amber-200 dark:border-amber-800' : 'opacity-60'"
        >
          <!-- Unlocked Badge -->
          <div v-if="isUnlocked(achievement.id)" class="absolute top-3 right-3">
            <span class="material-symbols-outlined text-amber-500 text-lg">verified</span>
          </div>

          <!-- Icon -->
          <div
            class="w-12 h-12 rounded-xl flex items-center justify-center mb-3"
            :class="isUnlocked(achievement.id) ? getBadgeColorClass(achievement.badge_color) : 'bg-slate-100 dark:bg-navy-800'"
          >
            <span class="material-symbols-outlined text-2xl" :class="isUnlocked(achievement.id) ? 'text-white' : 'text-slate-400'">
              {{ achievement.icon || 'emoji_events' }}
            </span>
          </div>

          <!-- Info -->
          <h3 class="font-bold text-slate-900 dark:text-white mb-1">{{ achievement.name }}</h3>
          <p class="text-xs text-slate-500 mb-3">{{ achievement.description }}</p>

          <!-- Footer -->
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-amber-500">+{{ achievement.points }} 积分</span>
            <span v-if="isUnlocked(achievement.id)" class="text-[10px] text-green-500 font-medium">
              {{ getUnlockDate(achievement.id) }}
            </span>
            <span v-else class="text-[10px] text-slate-400 flex items-center gap-1">
              <span class="material-symbols-outlined text-xs">lock</span>
              未解锁
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-if="allAchievements.length === 0" class="text-center py-16">
      <span class="material-symbols-outlined text-5xl text-slate-300 mb-3">emoji_events</span>
      <p class="text-slate-400">成就系统加载中...</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { learningApi } from '@/api/learning'

interface Achievement {
  id: number
  name: string
  description: string
  icon: string
  points: number
  badge_color: string
  type: string
  requirement: number
}

interface UserAchievement {
  id: number
  achievement_id: number
  unlocked_at: string
  achievement?: Achievement
}

const allAchievements = ref<Achievement[]>([])
const userAchievements = ref<UserAchievement[]>([])

const unlockedIds = computed(() => new Set(userAchievements.value.map(ua => ua.achievement_id)))
const unlockedCount = computed(() => unlockedIds.value.size)
const lockedCount = computed(() => allAchievements.value.length - unlockedCount.value)
const totalPoints = computed(() => {
  return allAchievements.value
    .filter(a => unlockedIds.value.has(a.id))
    .reduce((sum, a) => sum + (a.points || 0), 0)
})

const isUnlocked = (id: number) => unlockedIds.value.has(id)

const getUnlockDate = (id: number) => {
  const ua = userAchievements.value.find(u => u.achievement_id === id)
  if (!ua) return ''
  const d = new Date(ua.unlocked_at)
  return `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()} 解锁`
}

const getBadgeColorClass = (color: string) => {
  const map: Record<string, string> = {
    blue: 'bg-blue-500',
    green: 'bg-green-500',
    purple: 'bg-purple-500',
    gold: 'bg-amber-500',
    yellow: 'bg-yellow-500',
    orange: 'bg-orange-500',
    pink: 'bg-pink-500',
    indigo: 'bg-indigo-500',
    rainbow: 'bg-gradient-to-r from-red-500 via-yellow-500 to-blue-500',
    primary: 'bg-primary',
  }
  return map[color] || 'bg-slate-500'
}

// 按难度分组
const groupedAchievements = computed(() => {
  const groups = [
    { label: '入门成就', color: 'text-green-500', items: [] as Achievement[] },
    { label: '进阶成就', color: 'text-blue-500', items: [] as Achievement[] },
    { label: '高阶成就', color: 'text-purple-500', items: [] as Achievement[] },
    { label: '特殊成就', color: 'text-amber-500', items: [] as Achievement[] },
  ]
  
  for (const a of allAchievements.value) {
    if (a.type === 'special') {
      groups[3].items.push(a)
    } else if (a.points <= 30) {
      groups[0].items.push(a)
    } else if (a.points <= 100) {
      groups[1].items.push(a)
    } else {
      groups[2].items.push(a)
    }
  }
  
  return groups.filter(g => g.items.length > 0)
})

onMounted(async () => {
  try {
    const [achievements, userAch] = await Promise.all([
      learningApi.getAllAchievements(),
      learningApi.getUserAchievements(),
    ])
    allAchievements.value = achievements || []
    userAchievements.value = userAch || []
  } catch (error) {
    console.error('Failed to load achievements:', error)
  }
})
</script>
