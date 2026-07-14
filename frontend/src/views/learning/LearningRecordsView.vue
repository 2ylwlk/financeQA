<template>
  <div class="p-8 max-w-4xl mx-auto">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
        <span class="material-symbols-outlined text-primary text-3xl">history</span>
        学习记录
      </h1>
      <p class="text-slate-500 mt-2">你的学习足迹，记录每一次探索</p>
    </div>

    <!-- Filter -->
    <div class="flex gap-2 mb-6">
      <button
        v-for="f in filters"
        :key="f.key"
        @click="currentFilter = f.key"
        class="px-4 py-2 text-xs font-bold rounded-lg transition-all"
        :class="currentFilter === f.key ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-navy-800 text-slate-500 hover:text-primary'"
      >
        {{ f.label }}
      </button>
    </div>

    <!-- Timeline -->
    <div v-if="filteredRecords.length > 0" class="space-y-4">
      <div
        v-for="record in filteredRecords"
        :key="record.id"
        class="flex items-start gap-4 p-5 bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 hover:border-primary/30 transition-all"
      >
        <!-- Icon -->
        <div
          class="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0"
          :class="getTypeStyle(record.type).bg"
        >
          <span class="material-symbols-outlined text-white text-lg">{{ getTypeStyle(record.type).icon }}</span>
        </div>

        <!-- Content -->
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-2 mb-1">
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full" :class="getTypeStyle(record.type).tag">
              {{ getTypeLabel(record.type) }}
            </span>
            <span class="text-xs text-slate-400">{{ formatTime(record.created_at) }}</span>
          </div>
          <h3 class="font-bold text-sm text-slate-900 dark:text-white truncate">{{ record.title }}</h3>
          <p v-if="record.content" class="text-xs text-slate-500 mt-1 line-clamp-2">{{ record.content }}</p>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-16">
      <span class="material-symbols-outlined text-5xl text-slate-300 mb-3">schedule</span>
      <p class="text-slate-400">暂无学习记录</p>
      <p class="text-xs text-slate-300 mt-1">使用智能问答、概念辨析或政策新闻模块后，记录会自动出现</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { learningApi } from '@/api/learning'

interface Record {
  id: number
  type: string
  title: string
  content?: string
  created_at: string
}

const records = ref<Record[]>([])
const currentFilter = ref('all')

const filters = [
  { key: 'all', label: '全部' },
  { key: 'qa', label: '问答' },
  { key: 'concept', label: '概念' },
  { key: 'news', label: '新闻' },
]

const filteredRecords = computed(() => {
  if (currentFilter.value === 'all') return records.value
  return records.value.filter(r => r.type === currentFilter.value)
})

const getTypeStyle = (type: string) => {
  const map: any = {
    qa: { icon: 'question_answer', bg: 'bg-primary', tag: 'text-primary bg-primary/10' },
    concept: { icon: 'menu_book', bg: 'bg-blue-500', tag: 'text-blue-500 bg-blue-500/10' },
    news: { icon: 'article', bg: 'bg-green-500', tag: 'text-green-500 bg-green-500/10' },
  }
  return map[type] || { icon: 'school', bg: 'bg-slate-500', tag: 'text-slate-500 bg-slate-500/10' }
}

const getTypeLabel = (type: string) => {
  const map: any = { qa: '问答', concept: '概念', news: '新闻' }
  return map[type] || '学习'
}

const formatTime = (dateStr: string) => {
  const now = new Date()
  const d = new Date(dateStr.endsWith('Z') ? dateStr : dateStr + 'Z')
  const diff = now.getTime() - d.getTime()
  const mins = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 3) return `${days}天前`

  const month = d.getMonth() + 1
  const day = d.getDate()
  const h = d.getHours().toString().padStart(2, '0')
  const m = d.getMinutes().toString().padStart(2, '0')
  return d.getFullYear() === now.getFullYear() ? `${month}/${day} ${h}:${m}` : `${d.getFullYear()}/${month}/${day}`
}

onMounted(async () => {
  try {
    const data = await learningApi.getLearningRecords()
    records.value = data.filter((r: any) => ['qa', 'concept', 'news'].includes(r.type))
  } catch (error) {
    console.error('Failed to load records:', error)
  }
})
</script>
