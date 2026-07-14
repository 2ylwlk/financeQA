<template>
  <div class="max-w-4xl mx-auto px-4 lg:px-10 py-8">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black tracking-tight text-slate-900 dark:text-white">通知中心</h1>
      <p class="text-slate-500 dark:text-slate-400 mt-2">查看系统通知和消息提醒</p>
    </div>

    <!-- Filter Tabs -->
    <div class="flex items-center gap-2 mb-6">
      <button
        v-for="tab in tabs"
        :key="tab.value"
        @click="activeTab = tab.value"
        class="px-4 py-2 rounded-lg text-sm font-medium transition-colors"
        :class="activeTab === tab.value ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-200'"
      >
        {{ tab.label }}
        <span v-if="tab.count > 0" class="ml-2 px-2 py-0.5 bg-white/20 rounded-full text-xs">{{ tab.count }}</span>
      </button>
    </div>

    <!-- Notifications List -->
    <div class="space-y-4">
      <div v-if="loading" class="flex justify-center py-12">
        <div class="flex items-center gap-2">
          <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
          <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
          <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
        </div>
      </div>

      <div v-else-if="filteredNotifications.length === 0" class="text-center py-12 text-slate-500">
        <span class="material-symbols-outlined text-4xl mb-2">notifications_off</span>
        <p>暂无通知</p>
      </div>

      <div
        v-else
        v-for="notification in filteredNotifications"
        :key="notification.id"
        class="bg-white dark:bg-zinc-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm hover:shadow-md transition-all cursor-pointer"
        :class="{ 'bg-primary/5': !notification.read }"
        @click="markAsRead(notification.id)"
      >
        <div class="flex items-start gap-4">
          <div class="w-10 h-10 rounded-lg flex items-center justify-center shrink-0" :class="getIconBg(notification.type)">
            <span class="material-symbols-outlined" :class="getIconColor(notification.type)">{{ getIcon(notification.type) }}</span>
          </div>
          <div class="flex-1">
            <div class="flex items-start justify-between mb-2">
              <h3 class="font-bold text-slate-900 dark:text-white">{{ notification.title }}</h3>
              <span class="text-xs text-slate-400">{{ formatTime(notification.created_at) }}</span>
            </div>
            <p class="text-sm text-slate-600 dark:text-slate-400">{{ notification.content }}</p>
            <div v-if="!notification.read" class="mt-3">
              <span class="inline-flex items-center gap-1 text-xs text-primary font-medium">
                <span class="w-2 h-2 bg-primary rounded-full"></span>
                未读
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mark All as Read -->
    <div v-if="unreadCount > 0" class="mt-6 text-center">
      <button
        @click="markAllAsRead"
        class="px-6 py-2 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
      >
        全部标记为已读
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

interface Notification {
  id: number
  type: 'system' | 'learning' | 'achievement' | 'reminder'
  title: string
  content: string
  read: boolean
  created_at: string
}

const loading = ref(false)
const activeTab = ref('all')
const notifications = ref<Notification[]>([
  {
    id: 1,
    type: 'system',
    title: '系统更新',
    content: '平台已更新至最新版本，新增了多项功能优化',
    read: false,
    created_at: new Date().toISOString(),
  },
  {
    id: 2,
    type: 'learning',
    title: '学习提醒',
    content: '您有3个待完成的学习任务',
    read: false,
    created_at: new Date(Date.now() - 3600000).toISOString(),
  },
  {
    id: 3,
    type: 'achievement',
    title: '成就解锁',
    content: '恭喜您解锁"金融入门"成就！',
    read: true,
    created_at: new Date(Date.now() - 86400000).toISOString(),
  },
])

const tabs = computed(() => [
  { label: '全部', value: 'all', count: notifications.value.length },
  { label: '未读', value: 'unread', count: unreadCount.value },
  { label: '系统', value: 'system', count: notifications.value.filter(n => n.type === 'system').length },
  { label: '学习', value: 'learning', count: notifications.value.filter(n => n.type === 'learning').length },
])

const unreadCount = computed(() => notifications.value.filter(n => !n.read).length)

const filteredNotifications = computed(() => {
  if (activeTab.value === 'all') return notifications.value
  if (activeTab.value === 'unread') return notifications.value.filter(n => !n.read)
  return notifications.value.filter(n => n.type === activeTab.value)
})

const markAsRead = (id: number) => {
  const notification = notifications.value.find(n => n.id === id)
  if (notification) {
    notification.read = true
  }
}

const markAllAsRead = () => {
  notifications.value.forEach(n => n.read = true)
}

const getIcon = (type: string) => {
  const icons: Record<string, string> = {
    system: 'info',
    learning: 'school',
    achievement: 'emoji_events',
    reminder: 'alarm',
  }
  return icons[type] || 'notifications'
}

const getIconBg = (type: string) => {
  const bgs: Record<string, string> = {
    system: 'bg-blue-100 dark:bg-blue-900/20',
    learning: 'bg-green-100 dark:bg-green-900/20',
    achievement: 'bg-yellow-100 dark:bg-yellow-900/20',
    reminder: 'bg-purple-100 dark:bg-purple-900/20',
  }
  return bgs[type] || 'bg-slate-100'
}

const getIconColor = (type: string) => {
  const colors: Record<string, string> = {
    system: 'text-blue-600',
    learning: 'text-green-600',
    achievement: 'text-yellow-600',
    reminder: 'text-purple-600',
  }
  return colors[type] || 'text-slate-600'
}

const formatTime = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)

  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  return date.toLocaleDateString('zh-CN')
}
</script>
