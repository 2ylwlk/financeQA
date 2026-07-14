<template>
  <div class="max-w-4xl mx-auto px-4 lg:px-10 py-8">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-black tracking-tight text-slate-900 dark:text-white">系统设置</h1>
      <p class="text-slate-500 dark:text-slate-400 mt-2">个性化您的学习体验</p>
    </div>

    <!-- Settings Sections -->
    <div class="space-y-6">
      <!-- Appearance -->
      <div class="bg-white dark:bg-zinc-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm">
        <h2 class="text-xl font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
          <span class="material-symbols-outlined text-primary">palette</span>
          外观设置
        </h2>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">主题模式</p>
              <p class="text-sm text-slate-500">选择浅色或深色主题</p>
            </div>
            <select
              v-model="settings.theme"
              @change="saveSettings"
              class="px-4 py-2 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
            >
              <option value="light">浅色</option>
              <option value="dark">深色</option>
              <option value="auto">跟随系统</option>
            </select>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">字体大小</p>
              <p class="text-sm text-slate-500">调整界面字体大小</p>
            </div>
            <select
              v-model="settings.fontSize"
              @change="saveSettings"
              class="px-4 py-2 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
            >
              <option value="small">小</option>
              <option value="medium">中</option>
              <option value="large">大</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Learning Preferences -->
      <div class="bg-white dark:bg-zinc-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm">
        <h2 class="text-xl font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
          <span class="material-symbols-outlined text-primary">school</span>
          学习偏好
        </h2>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">默认难度</p>
              <p class="text-sm text-slate-500">设置问答的默认难度级别</p>
            </div>
            <select
              v-model="settings.defaultDifficulty"
              @change="saveSettings"
              class="px-4 py-2 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
            >
              <option value="beginner">入门级</option>
              <option value="expert">专家级</option>
            </select>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">输出风格</p>
              <p class="text-sm text-slate-500">设置回答的详细程度</p>
            </div>
            <select
              v-model="settings.outputStyle"
              @change="saveSettings"
              class="px-4 py-2 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
            >
              <option value="detailed">详细输出</option>
              <option value="concise">简洁输出</option>
            </select>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">默认启用RAG</p>
              <p class="text-sm text-slate-500">使用知识库增强回答质量</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                v-model="settings.useRagByDefault"
                @change="saveSettings"
                class="sr-only peer"
              />
              <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-slate-600 peer-checked:bg-primary"></div>
            </label>
          </div>
        </div>
      </div>

      <!-- Notifications -->
      <div class="bg-white dark:bg-zinc-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm">
        <h2 class="text-xl font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
          <span class="material-symbols-outlined text-primary">notifications</span>
          通知设置
        </h2>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">学习提醒</p>
              <p class="text-sm text-slate-500">接收学习任务提醒</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                v-model="settings.learningReminders"
                @change="saveSettings"
                class="sr-only peer"
              />
              <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-slate-600 peer-checked:bg-primary"></div>
            </label>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">系统通知</p>
              <p class="text-sm text-slate-500">接收系统更新和公告</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                v-model="settings.systemNotifications"
                @change="saveSettings"
                class="sr-only peer"
              />
              <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-slate-600 peer-checked:bg-primary"></div>
            </label>
          </div>
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">邮件通知</p>
              <p class="text-sm text-slate-500">通过邮件接收重要通知</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                v-model="settings.emailNotifications"
                @change="saveSettings"
                class="sr-only peer"
              />
              <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-slate-600 peer-checked:bg-primary"></div>
            </label>
          </div>
        </div>
      </div>

      <!-- Privacy & Security -->
      <div class="bg-white dark:bg-zinc-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-sm">
        <h2 class="text-xl font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
          <span class="material-symbols-outlined text-primary">security</span>
          隐私与安全
        </h2>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <p class="font-medium text-slate-700 dark:text-slate-300">学习数据分析</p>
              <p class="text-sm text-slate-500">允许系统分析学习数据以提供个性化建议</p>
            </div>
            <label class="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                v-model="settings.dataAnalytics"
                @change="saveSettings"
                class="sr-only peer"
              />
              <div class="w-11 h-6 bg-slate-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary/20 rounded-full peer dark:bg-slate-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-slate-600 peer-checked:bg-primary"></div>
            </label>
          </div>
          <button
            @click="clearCache"
            class="w-full px-4 py-3 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors text-left"
          >
            <p class="font-medium">清除缓存</p>
            <p class="text-sm text-slate-500">清除本地缓存数据</p>
          </button>
        </div>
      </div>

      <!-- Save Button -->
      <div class="flex justify-end">
        <button
          @click="saveSettings"
          class="px-6 py-3 bg-primary text-white rounded-xl hover:bg-primary/90 transition-colors font-semibold"
        >
          保存设置
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface Settings {
  theme: 'light' | 'dark' | 'auto'
  fontSize: 'small' | 'medium' | 'large'
  defaultDifficulty: 'beginner' | 'expert'
  outputStyle: 'detailed' | 'concise'
  useRagByDefault: boolean
  learningReminders: boolean
  systemNotifications: boolean
  emailNotifications: boolean
  dataAnalytics: boolean
}

const settings = ref<Settings>({
  theme: 'auto',
  fontSize: 'medium',
  defaultDifficulty: 'beginner',
  outputStyle: 'detailed',
  useRagByDefault: true,
  learningReminders: true,
  systemNotifications: true,
  emailNotifications: false,
  dataAnalytics: true,
})

onMounted(() => {
  loadSettings()
})

const loadSettings = () => {
  const saved = localStorage.getItem('userSettings')
  if (saved) {
    settings.value = { ...settings.value, ...JSON.parse(saved) }
  }
}

const saveSettings = () => {
  localStorage.setItem('userSettings', JSON.stringify(settings.value))
  alert('设置已保存')
}

const clearCache = () => {
  if (confirm('确定要清除缓存吗？这将删除所有本地存储的数据。')) {
    // 保留token和settings
    const token = localStorage.getItem('token')
    const userSettings = localStorage.getItem('userSettings')

    localStorage.clear()

    if (token) localStorage.setItem('token', token)
    if (userSettings) localStorage.setItem('userSettings', userSettings)

    alert('缓存已清除')
  }
}
</script>
