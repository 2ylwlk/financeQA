<template>
  <main class="max-w-7xl mx-auto px-4 md:px-10 py-6">
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- Left Column: News Feed -->
      <div class="lg:col-span-5 space-y-6">
        <!-- Filters Section -->
        <div class="bg-white dark:bg-slate-900 p-4 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <div class="flex flex-wrap gap-2 items-center justify-between">
            <div class="flex flex-wrap gap-2 items-center">
              <button
                v-for="category in categories"
                :key="category.value"
                @click="selectCategory(category.value)"
                class="px-4 py-1.5 rounded-full text-xs font-medium transition-colors"
                :class="selectedCategory === category.value ? 'bg-primary text-white font-bold' : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700'"
              >
                {{ category.label }}
              </button>
            </div>
            <button
              @click="refreshNews"
              :disabled="refreshing"
              class="flex items-center gap-1 px-3 py-1.5 bg-primary text-white rounded-full text-xs font-medium hover:bg-primary/90 transition-colors disabled:opacity-50"
            >
              <span class="material-symbols-outlined text-sm" :class="{ 'animate-spin': refreshing }">refresh</span>
              {{ refreshing ? '刷新中...' : '刷新' }}
            </button>
          </div>
        </div>

        <!-- Loading State -->
        <div v-if="loadingNews" class="flex justify-center py-12">
          <div class="flex items-center gap-2">
            <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
            <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
            <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
          </div>
        </div>

        <!-- News List -->
        <div v-else class="space-y-3">
          <div
            v-for="news in newsList"
            :key="news.id"
            @click="selectNews(news)"
            class="group relative bg-white dark:bg-slate-900 p-4 rounded-xl border transition-all cursor-pointer shadow-sm"
            :class="selectedNews?.id === news.id ? 'border-2 border-primary shadow-md' : 'border border-slate-200 dark:border-slate-800 hover:border-primary/50'"
          >
            <div class="flex justify-between items-start mb-1.5">
              <span class="text-[10px] font-bold px-2 py-0.5 rounded uppercase"
                :class="getCategoryClass(news.category)"
              >
                {{ getCategoryLabel(news.category) }}
              </span>
              <span class="text-[10px] text-slate-400">{{ formatTime(news.published_at) }}</span>
            </div>
            <h3 class="text-sm font-bold text-slate-900 dark:text-white leading-snug mb-1.5 group-hover:text-primary transition-colors line-clamp-2">
              {{ news.title }}
            </h3>
            <p class="text-xs text-slate-500 dark:text-slate-400 line-clamp-2">
              {{ news.summary || news.content.substring(0, 80) + '...' }}
            </p>
          </div>
        </div>
      </div>

      <!-- Right Column: AI Analysis Panel -->
      <div class="lg:col-span-7">
        <div class="sticky top-20 max-h-[calc(100vh-6rem)] overflow-y-auto scrollbar-thin">
          <!-- 已选新闻并有分析结果 -->
          <div v-if="selectedNews && analysis" class="space-y-5">
            <!-- 新闻标题 -->
            <div class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-5">
              <div class="flex items-start justify-between gap-3">
                <div>
                  <h2 class="text-base font-bold text-slate-900 dark:text-white leading-snug mb-2">{{ selectedNews.title }}</h2>
                  <div class="flex items-center gap-3 text-xs text-slate-400">
                    <span>{{ selectedNews.source || '未知来源' }}</span>
                    <span>{{ formatTime(selectedNews.published_at) }}</span>
                  </div>
                </div>
                <div class="flex gap-2 flex-shrink-0">
                  <button
                    @click="favoriteNews"
                    :disabled="favoriting"
                    class="p-2 rounded-lg bg-amber-50 dark:bg-amber-900/20 text-amber-500 hover:bg-amber-100 transition-colors disabled:opacity-50"
                    title="收藏"
                  >
                    <span class="material-symbols-outlined text-lg">{{ favoriting ? 'hourglass_empty' : 'star' }}</span>
                  </button>
                  <button
                    @click="exportReport"
                    :disabled="downloadingPdf"
                    class="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:bg-slate-200 transition-colors disabled:opacity-50"
                    title="下载PDF报告"
                  >
                    <span class="material-symbols-outlined text-lg" :class="{ 'animate-spin': downloadingPdf }">{{ downloadingPdf ? 'progress_activity' : 'download' }}</span>
                  </button>
                </div>
              </div>
            </div>

            <!-- 一句话概要 -->
            <div class="bg-gradient-to-r from-primary/5 to-blue-50 dark:from-primary/10 dark:to-blue-900/10 rounded-xl p-4 border border-primary/10">
              <div class="flex items-start gap-2">
                <span class="material-symbols-outlined text-primary text-lg mt-0.5">auto_awesome</span>
                <p class="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">{{ analysis.summary }}</p>
              </div>
            </div>

            <!-- 关键词提取 -->
            <div class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-5">
              <h3 class="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-3 flex items-center gap-1.5">
                <span class="material-symbols-outlined text-sm text-primary">key</span>
                关键知识点
              </h3>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="(keyword, idx) in analysis.knowledge_chain?.keywords || analysis.concepts"
                  :key="idx"
                  @click="expandKeyword(idx)"
                  class="px-3 py-1.5 rounded-lg text-xs font-medium transition-all border"
                  :class="expandedKeyword === idx
                    ? 'bg-primary text-white border-primary shadow-sm'
                    : 'bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:border-primary/50 hover:text-primary'"
                >
                  {{ keyword }}
                </button>
              </div>
            </div>

            <!-- 知识链发散 -->
            <div v-if="analysis.knowledge_chain && analysis.knowledge_chain.chains" class="space-y-4">
              <div
                v-for="(chain, idx) in analysis.knowledge_chain.chains"
                :key="idx"
                class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden transition-all"
                :class="{ 'ring-2 ring-primary/30': expandedKeyword === idx }"
              >
                <!-- 知识点标题 -->
                <div
                  @click="expandKeyword(idx)"
                  class="flex items-center gap-3 p-4 cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors"
                >
                  <span class="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold flex-shrink-0" :class="getChainColor(idx)">
                    {{ idx + 1 }}
                  </span>
                  <div class="flex-1 min-w-0">
                    <h4 class="text-sm font-bold text-slate-800 dark:text-white">{{ chain.keyword }}</h4>
                    <p class="text-xs text-slate-500 dark:text-slate-400 truncate">{{ chain.definition }}</p>
                  </div>
                  <span class="material-symbols-outlined text-slate-400 transition-transform" :class="{ 'rotate-180': expandedKeyword === idx }">
                    expand_more
                  </span>
                </div>

                <!-- 展开内容 -->
                <div v-if="expandedKeyword === idx" class="border-t border-slate-100 dark:border-slate-800 p-4 space-y-4 animate-slide-down">
                  <div>
                    <p class="text-[10px] font-bold text-slate-400 uppercase mb-1">是什么</p>
                    <p class="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">{{ chain.definition }}</p>
                  </div>
                  <div>
                    <p class="text-[10px] font-bold text-slate-400 uppercase mb-1">在本文中</p>
                    <p class="text-sm text-slate-700 dark:text-slate-300 leading-relaxed">{{ chain.context }}</p>
                  </div>
                  <div>
                    <p class="text-[10px] font-bold text-slate-400 uppercase mb-2">延伸知识</p>
                    <div class="space-y-2">
                      <div
                        v-for="(ext, eidx) in chain.extensions"
                        :key="eidx"
                        class="flex items-start gap-2 p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/50"
                      >
                        <span class="material-symbols-outlined text-sm mt-0.5" :class="getExtensionIconColor(ext.type)">{{ getExtensionIcon(ext.type) }}</span>
                        <div>
                          <span class="text-xs font-bold text-slate-700 dark:text-slate-300">{{ ext.title }}</span>
                          <p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">{{ ext.content }}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div v-if="chain.related && chain.related.length">
                    <p class="text-[10px] font-bold text-slate-400 uppercase mb-1.5">关联知识点</p>
                    <div class="flex flex-wrap gap-1.5">
                      <span
                        v-for="rel in chain.related"
                        :key="rel"
                        @click="goToConcept(rel)"
                        class="text-[11px] px-2 py-1 rounded-full bg-primary/5 text-primary border border-primary/10 cursor-pointer hover:bg-primary/10 transition-colors"
                      >
                        {{ rel }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 影响总结 -->
            <div class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-5">
              <h3 class="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-3 flex items-center gap-1.5">
                <span class="material-symbols-outlined text-sm text-amber-500">lightbulb</span>
                要点总结
              </h3>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div class="p-3 bg-blue-50 dark:bg-blue-900/10 rounded-lg">
                  <p class="text-[10px] font-bold text-blue-500 mb-1">📌 核心要义</p>
                  <p class="text-xs text-slate-700 dark:text-slate-300">{{ analysis.policy_goal }}</p>
                </div>
                <div class="p-3 bg-emerald-50 dark:bg-emerald-900/10 rounded-lg">
                  <p class="text-[10px] font-bold text-emerald-500 mb-1">📊 市场影响</p>
                  <p class="text-xs text-slate-700 dark:text-slate-300">{{ analysis.market_impact }}</p>
                </div>
                <div class="p-3 bg-purple-50 dark:bg-purple-900/10 rounded-lg">
                  <p class="text-[10px] font-bold text-purple-500 mb-1">👤 与你相关</p>
                  <p class="text-xs text-slate-700 dark:text-slate-300">{{ analysis.personal_impact }}</p>
                </div>
                <div class="p-3 bg-amber-50 dark:bg-amber-900/10 rounded-lg">
                  <p class="text-[10px] font-bold text-amber-500 mb-1">⚠️ 注意事项</p>
                  <p class="text-xs text-slate-700 dark:text-slate-300">{{ analysis.risk_warning }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- 已选新闻但未分析 -->
          <div v-else-if="selectedNews && !analysis" class="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden">
            <div class="p-5">
              <h3 class="text-base font-bold text-slate-900 dark:text-white mb-2 line-clamp-2">{{ selectedNews.title }}</h3>
              <p class="text-xs text-slate-500 mb-5 line-clamp-3">{{ selectedNews.content.substring(0, 150) }}...</p>
              <button
                @click="generateAnalysis"
                :disabled="analyzing"
                class="mx-auto bg-primary hover:bg-primary/90 text-white font-medium py-2 px-8 rounded-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-1.5 text-sm"
              >
                <span v-if="analyzing" class="material-symbols-outlined text-base animate-spin">progress_activity</span>
                {{ analyzing ? '分析中...' : '点击分析' }}
              </button>
            </div>
          </div>

          <!-- Placeholder -->
          <div v-else class="bg-primary/5 dark:bg-primary/10 border-2 border-dashed border-primary/20 rounded-xl p-12 text-center">
            <span class="material-symbols-outlined text-primary/30 text-5xl mb-3">school</span>
            <p class="text-sm font-medium text-slate-500 dark:text-slate-400 mb-1">选择一条新闻</p>
            <p class="text-xs text-slate-400">AI 将提取关键词并生成知识链路，帮你快速理解新闻</p>
          </div>
        </div>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { newsApi } from '@/api/news'
import { learningApi } from '@/api/learning'
import { useAuthStore } from '@/stores/auth'
import { useToast } from '@/stores/toast'
import type { NewsItem, NewsAnalysis } from '@/types'

const router = useRouter()
const authStore = useAuthStore()
const toast = useToast()

const isAuthenticated = computed(() => authStore.isAuthenticated)

const categories = [
  { label: '国家政策', value: 'policy' },
  { label: '新闻快讯', value: 'telegraph' },
]
const selectedCategory = ref('policy')
const selectedNews = ref<NewsItem | null>(null)
const analysis = ref<NewsAnalysis | null>(null)
const analyzing = ref(false)
const favoriting = ref(false)
const loadingNews = ref(false)
const refreshing = ref(false)
const downloadingPdf = ref(false)
const expandedKeyword = ref<number | null>(0)

const newsList = ref<NewsItem[]>([])

onMounted(() => {
  loadNews()
})

// 切换分类不自动刷新，只切换筛选标记
const selectCategory = (value: string) => {
  if (selectedCategory.value === value) return
  selectedCategory.value = value
  loadNews()
}

const loadNews = async () => {
  loadingNews.value = true
  try {
    const params = { category: selectedCategory.value, limit: 20 }
    const response = await newsApi.getNewsList(params)
    newsList.value = response.results || []
  } catch (error) {
    console.error('Failed to load news:', error)
    newsList.value = []
  } finally {
    loadingNews.value = false
  }
}

const refreshNews = async () => {
  refreshing.value = true
  try {
    await newsApi.refreshNews(selectedCategory.value)
    await loadNews()
    toast.success('新闻已刷新')
  } catch (error) {
    console.error('Failed to refresh news:', error)
    toast.error('刷新新闻失败，请稍后再试')
  } finally {
    refreshing.value = false
  }
}

const getCategoryClass = (category: string) => {
  const map: Record<string, string> = {
    'policy': 'bg-primary/10 text-primary',
    'telegraph': 'bg-green-500/10 text-green-500',
    'other': 'bg-slate-100 dark:bg-slate-800 text-slate-500',
  }
  return map[category] || map['other']
}

const getCategoryLabel = (category: string) => {
  const map: Record<string, string> = {
    'policy': '政策',
    'telegraph': '快讯',
    'other': '其他',
  }
  return map[category] || '其他'
}

const formatTime = (dateString: string) => {
  const date = new Date(dateString)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  const hours = Math.floor(diff / (1000 * 60 * 60))
  if (hours < 1) {
    const minutes = Math.floor(diff / (1000 * 60))
    return minutes < 1 ? '刚刚' : `${minutes}分钟前`
  } else if (hours < 24) {
    return `${hours}小时前`
  } else {
    return `${Math.floor(hours / 24)}天前`
  }
}

const selectNews = (news: NewsItem) => {
  selectedNews.value = news
  analysis.value = null
  expandedKeyword.value = 0
}

const expandKeyword = (idx: number) => {
  expandedKeyword.value = expandedKeyword.value === idx ? null : idx
}

const getChainColor = (idx: number) => {
  const colors = ['bg-primary', 'bg-blue-500', 'bg-emerald-500', 'bg-purple-500', 'bg-amber-500', 'bg-rose-500']
  return colors[idx % colors.length]
}

const getExtensionIcon = (type: string) => {
  const map: Record<string, string> = {
    'cause': 'history',
    'effect': 'trending_up',
    'example': 'menu_book',
    'related': 'hub',
    'tip': 'tips_and_updates',
  }
  return map[type] || 'info'
}

const getExtensionIconColor = (type: string) => {
  const map: Record<string, string> = {
    'cause': 'text-blue-500',
    'effect': 'text-emerald-500',
    'example': 'text-purple-500',
    'related': 'text-amber-500',
    'tip': 'text-rose-500',
  }
  return map[type] || 'text-slate-400'
}

const generateAnalysis = async () => {
  if (!selectedNews.value) return

  analyzing.value = true
  try {
    const response = await newsApi.analyzeNews(
      selectedNews.value.title,
      selectedNews.value.content,
      selectedNews.value.source,
      selectedNews.value.url
    )

    let concepts = response.analysis.concepts
    if (typeof concepts === 'string') {
      try { concepts = JSON.parse(concepts) } catch { concepts = concepts.split(/[,，、]/).map((c: string) => c.trim()).filter((c: string) => c) }
    }
    if (!Array.isArray(concepts)) concepts = []

    analysis.value = {
      id: Math.random(),
      news_id: selectedNews.value.id || 0,
      summary: response.analysis.summary || '暂无摘要',
      concepts: concepts,
      policy_goal: response.analysis.policy_goal || '待分析',
      market_impact: response.analysis.market_impact || '待分析',
      personal_impact: response.analysis.personal_impact || '待分析',
      risk_warning: response.analysis.risk_warning || '请谨慎决策',
      investment_advice: response.analysis.investment_advice || '建议咨询专业投资顾问',
      knowledge_chain: response.analysis.knowledge_chain || undefined,
      created_at: new Date().toISOString(),
    }

    expandedKeyword.value = 0

    // 创建学习记录
    if (isAuthenticated.value) {
      try {
        await learningApi.createLearningRecord({
          type: 'news',
          title: selectedNews.value.title,
          content: response.analysis.summary,
        })
      } catch (learningError: any) {
        console.warn('保存学习记录失败:', learningError)
      }
    }
  } catch (error: any) {
    console.error('Failed to analyze news:', error)
    toast.error('分析失败，请稍后再试')
  } finally {
    analyzing.value = false
  }
}

const goToConcept = (concept: string) => {
  router.push({ path: '/concept', query: { q: concept } })
}

const favoriteNews = async () => {
  if (!selectedNews.value) return

  if (!isAuthenticated.value) {
    toast.error('请先登录后再收藏')
    return
  }

  favoriting.value = true
  try {
    // 用标题hash生成一个稳定的content_id
    const hashCode = (s: string) => Math.abs(s.split('').reduce((a, b) => { a = ((a << 5) - a) + b.charCodeAt(0); return a & a }, 0))
    await learningApi.addFavorite({
      content_id: hashCode(selectedNews.value.title),
      content_type: 'news',
      title: selectedNews.value.title,
      content: analysis.value?.summary || selectedNews.value.content.substring(0, 200),
    })
    toast.success('已收藏到学习中心')
  } catch (error: any) {
    if (error?.response?.status === 400) {
      toast.warning('该新闻已收藏')
    } else {
      toast.error('收藏失败，请稍后再试')
    }
  } finally {
    favoriting.value = false
  }
}

const exportReport = async () => {
  if (!analysis.value || !selectedNews.value) return

  downloadingPdf.value = true
  toast.info('正在生成PDF报告，请稍候...')

  try {
    const response = await newsApi.analyzeNews(
      selectedNews.value.title,
      selectedNews.value.content,
      selectedNews.value.source,
      selectedNews.value.url
    )

    if (response.download_url && response.pdf_path.endsWith('.pdf')) {
      const link = document.createElement('a')
      link.href = response.download_url
      link.download = `新闻解读_${selectedNews.value.title.substring(0, 20)}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      toast.success('PDF报告下载完成')
    } else {
      toast.error('PDF生成失败，请稍后重试')
    }
  } catch (error) {
    toast.error('报告生成失败，请稍后再试')
  } finally {
    downloadingPdf.value = false
  }
}
</script>

<style scoped>
.scrollbar-thin::-webkit-scrollbar {
  width: 4px;
}
.scrollbar-thin::-webkit-scrollbar-track {
  background: transparent;
}
.scrollbar-thin::-webkit-scrollbar-thumb {
  background-color: #e2e8f0;
  border-radius: 2px;
}
.animate-slide-down {
  animation: slideDown 0.25s ease-out;
}
@keyframes slideDown {
  from { opacity: 0; max-height: 0; }
  to { opacity: 1; max-height: 1000px; }
}
</style>
