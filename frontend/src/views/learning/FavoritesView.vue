<template>
  <div class="p-8 max-w-4xl mx-auto">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
        <span class="material-symbols-outlined text-red-500 text-3xl">favorite</span>
        我的收藏
      </h1>
      <p class="text-slate-500 mt-2">收藏的问答、概念和新闻内容</p>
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

    <!-- Favorites List -->
    <div v-if="filteredFavorites.length > 0" class="space-y-4">
      <div
        v-for="item in filteredFavorites"
        :key="item.id"
        class="p-5 bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 group hover:border-primary/30 transition-all"
      >
        <div class="flex items-start justify-between">
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-2">
              <span class="text-[10px] font-bold px-2 py-0.5 rounded-full" :class="getTypeTag(item.content_type || item.type)">
                {{ getTypeLabel(item.content_type || item.type) }}
              </span>
              <span class="text-xs text-slate-400">{{ formatDate(item.created_at) }}</span>
            </div>
            <h3 class="font-bold text-sm text-slate-900 dark:text-white">{{ item.title }}</h3>
            <p v-if="item.content" class="text-xs text-slate-500 mt-2 line-clamp-3">{{ item.content }}</p>
          </div>
          <button
            @click="removeFavorite(item.id)"
            class="p-2 text-slate-300 hover:text-red-500 rounded-lg hover:bg-red-50 opacity-0 group-hover:opacity-100 transition-all"
          >
            <span class="material-symbols-outlined text-lg">delete</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-16">
      <span class="material-symbols-outlined text-5xl text-slate-300 mb-3">bookmark_border</span>
      <p class="text-slate-400">暂无收藏内容</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { learningApi } from '@/api/learning'
import { useToast } from '@/stores/toast'

const { success: toastSuccess } = useToast()

const favorites = ref<any[]>([])
const currentFilter = ref('all')

const filters = [
  { key: 'all', label: '全部' },
  { key: 'qa', label: '问答' },
  { key: 'concept', label: '概念' },
  { key: 'news', label: '新闻' },
]

const filteredFavorites = computed(() => {
  if (currentFilter.value === 'all') return favorites.value
  return favorites.value.filter(f => (f.content_type || f.type) === currentFilter.value)
})

const getTypeTag = (type: string) => {
  const map: any = {
    qa: 'text-primary bg-primary/10',
    concept: 'text-blue-500 bg-blue-500/10',
    news: 'text-green-500 bg-green-500/10',
  }
  return map[type] || 'text-slate-500 bg-slate-500/10'
}

const getTypeLabel = (type: string) => {
  const map: any = { qa: '问答', concept: '概念', news: '新闻' }
  return map[type] || '收藏'
}

const formatDate = (dateStr: string) => {
  const d = new Date(dateStr)
  return `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()}`
}

const removeFavorite = async (id: number) => {
  try {
    await learningApi.removeFavorite(id)
    favorites.value = favorites.value.filter(f => f.id !== id)
    toastSuccess('已取消收藏')
  } catch (error) {
    console.error('Failed to remove favorite:', error)
  }
}

onMounted(async () => {
  try {
    favorites.value = await learningApi.getFavorites()
  } catch (error) {
    console.error('Failed to load favorites:', error)
  }
})
</script>
