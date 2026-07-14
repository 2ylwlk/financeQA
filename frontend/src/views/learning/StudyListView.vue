<template>
  <div class="p-8 max-w-3xl mx-auto">
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
          <span class="material-symbols-outlined text-primary text-3xl">checklist</span>
          学习清单
        </h1>
        <p class="text-slate-500 mt-2">管理你的学习计划，逐步完成目标</p>
      </div>
      <div class="text-sm text-slate-400">
        {{ completedCount }}/{{ items.length }} 已完成
      </div>
    </div>

    <!-- Add New Item -->
    <div class="mb-6">
      <form @submit.prevent="addItem" class="flex gap-3">
        <input
          v-model="newItemTitle"
          type="text"
          placeholder="添加新的学习计划..."
          class="flex-1 px-4 py-3 border border-slate-200 dark:border-navy-700 rounded-xl bg-white dark:bg-navy-900 text-sm focus:border-primary focus:ring-2 focus:ring-primary/10 outline-none transition-all"
        />
        <button
          type="submit"
          :disabled="!newItemTitle.trim()"
          class="px-5 py-3 bg-primary text-white font-bold rounded-xl hover:bg-primary/90 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span class="material-symbols-outlined">add</span>
        </button>
      </form>
    </div>

    <!-- Filter Tabs -->
    <div class="flex gap-2 mb-6">
      <button
        v-for="f in filters"
        :key="f.key"
        @click="filter = f.key"
        class="px-4 py-2 text-xs font-bold rounded-lg transition-all"
        :class="filter === f.key ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-navy-800 text-slate-500 hover:text-primary'"
      >
        {{ f.label }} ({{ f.count }})
      </button>
    </div>

    <!-- Todo List -->
    <div v-if="filteredItems.length > 0" class="space-y-3">
      <div
        v-for="item in filteredItems"
        :key="item.id"
        class="flex items-center gap-4 p-4 bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 group hover:border-primary/30 transition-all"
        :class="item.status === 'completed' ? 'opacity-60' : ''"
      >
        <!-- Checkbox -->
        <button
          @click="toggleItem(item)"
          class="w-6 h-6 rounded-full border-2 flex items-center justify-center flex-shrink-0 transition-all"
          :class="item.status === 'completed' ? 'border-green-500 bg-green-500' : 'border-slate-300 hover:border-primary'"
        >
          <span v-if="item.status === 'completed'" class="material-symbols-outlined text-white text-sm">check</span>
        </button>

        <!-- Content -->
        <div class="flex-1 min-w-0">
          <p class="text-sm font-medium text-slate-900 dark:text-white truncate" :class="item.status === 'completed' ? 'line-through text-slate-400' : ''">
            {{ item.title }}
          </p>
          <p class="text-xs text-slate-400 mt-0.5">{{ formatDate(item.created_at) }}</p>
        </div>

        <!-- Delete -->
        <button
          @click="removeItem(item.id)"
          class="p-1.5 rounded-lg text-slate-300 hover:text-red-500 hover:bg-red-50 opacity-0 group-hover:opacity-100 transition-all"
        >
          <span class="material-symbols-outlined text-lg">delete</span>
        </button>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-16">
      <span class="material-symbols-outlined text-5xl text-slate-300 mb-3">task_alt</span>
      <p class="text-slate-400">{{ filter === 'all' ? '暂无学习计划，添加一个吧' : '该分类下暂无内容' }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useToast } from '@/stores/toast'

const { success: toastSuccess } = useToast()

interface TodoItem {
  id: number
  title: string
  status: 'pending' | 'completed'
  created_at: string
}

const items = ref<TodoItem[]>([])
const newItemTitle = ref('')
const filter = ref<'all' | 'pending' | 'completed'>('all')

const completedCount = computed(() => items.value.filter(i => i.status === 'completed').length)

const filters = computed(() => [
  { key: 'all' as const, label: '全部', count: items.value.length },
  { key: 'pending' as const, label: '待完成', count: items.value.filter(i => i.status === 'pending').length },
  { key: 'completed' as const, label: '已完成', count: completedCount.value },
])

const filteredItems = computed(() => {
  if (filter.value === 'all') return items.value
  return items.value.filter(i => i.status === filter.value)
})

onMounted(() => {
  loadItems()
})

const loadItems = () => {
  const stored = localStorage.getItem('study_list')
  if (stored) {
    items.value = JSON.parse(stored)
  }
}

const saveItems = () => {
  localStorage.setItem('study_list', JSON.stringify(items.value))
}

const addItem = () => {
  if (!newItemTitle.value.trim()) return
  items.value.unshift({
    id: Date.now(),
    title: newItemTitle.value.trim(),
    status: 'pending',
    created_at: new Date().toISOString(),
  })
  newItemTitle.value = ''
  saveItems()
  toastSuccess('已添加到学习清单')
}

const toggleItem = (item: TodoItem) => {
  item.status = item.status === 'completed' ? 'pending' : 'completed'
  saveItems()
}

const removeItem = (id: number) => {
  items.value = items.value.filter(i => i.id !== id)
  saveItems()
}

const formatDate = (dateStr: string) => {
  const d = new Date(dateStr)
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, '0')}:${d.getMinutes().toString().padStart(2, '0')}`
}
</script>
