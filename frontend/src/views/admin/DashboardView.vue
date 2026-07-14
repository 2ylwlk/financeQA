<template>
  <div class="p-8">
    <!-- Header -->
    <header class="mb-8">
      <div>
        <h2 class="text-3xl font-black tracking-tight">管理概览</h2>
        <p class="text-slate-500 dark:text-slate-400">平台级统计数据和管理工具。</p>
      </div>
    </header>

    <!-- Stats Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
      <div v-for="stat in stats" :key="stat.label" class="bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700">
        <p class="text-sm font-medium text-slate-500 mb-1">{{ stat.label }}</p>
        <div class="flex items-end justify-between">
          <h3 class="text-2xl font-bold">{{ stat.value }}</h3>
          <span class="text-emerald-500 text-sm font-medium flex items-center">
            <span class="material-symbols-outlined text-sm">trending_up</span>
            {{ stat.change }}
          </span>
        </div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700">
        <div class="flex items-center gap-3 mb-4">
          <span class="material-symbols-outlined text-primary text-3xl">database</span>
          <h3 class="text-xl font-bold">知识库管理</h3>
        </div>
        <p class="text-sm text-slate-500 mb-4">管理和维护系统知识库文档</p>
        <button
          @click="router.push('/admin/knowledge')"
          class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-2 rounded-xl transition-all"
        >
          进入管理
        </button>
      </div>

      <div class="bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700">
        <div class="flex items-center gap-3 mb-4">
          <span class="material-symbols-outlined text-primary text-3xl">group</span>
          <h3 class="text-xl font-bold">用户管理</h3>
        </div>
        <p class="text-sm text-slate-500 mb-4">查看和管理平台用户</p>
        <button
          @click="router.push('/admin/users')"
          class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-2 rounded-xl transition-all"
        >
          进入管理
        </button>
      </div>

      <div class="bg-white dark:bg-slate-800 p-6 rounded-xl border border-slate-200 dark:border-slate-700">
        <div class="flex items-center gap-3 mb-4">
          <span class="material-symbols-outlined text-primary text-3xl">settings</span>
          <h3 class="text-xl font-bold">系统设置</h3>
        </div>
        <p class="text-sm text-slate-500 mb-4">配置系统参数和选项</p>
        <button
          @click="router.push('/admin/settings')"
          class="w-full bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-bold py-2 rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all"
        >
          进入设置
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { adminApi } from '@/api/admin'

const router = useRouter()

const stats = ref([
  { label: '知识资产总数', value: '0', change: '+0%' },
  { label: '日活用户', value: '0', change: '+0%' },
  { label: '向量化任务', value: '0 活跃', change: '0%' },
  { label: '已处理查询', value: '0', change: '+0%' },
])

onMounted(async () => {
  try {
    const systemStats = await adminApi.getStats()
    stats.value = [
      { label: '知识资产总数', value: systemStats.knowledge_documents.toString(), change: '+8.2%' },
      { label: '日活用户', value: systemStats.users.active.toString(), change: '+12.5%' },
      { label: '向量化任务', value: '24 活跃', change: '98%' },
      { label: '已处理查询', value: systemStats.conversations.toString(), change: '+18%' },
    ]
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
})
</script>
