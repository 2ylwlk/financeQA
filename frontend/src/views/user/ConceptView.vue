<template>
  <div class="flex h-[calc(100vh-4rem)]">
    <!-- Left Panel - Controls -->
    <div class="w-[420px] border-r border-slate-200 dark:border-slate-700 bg-white dark:bg-navy-900 flex flex-col">
      <div class="p-6 flex-1 overflow-y-auto">
        <!-- Header -->
        <div class="mb-8">
          <h1 class="text-2xl font-black tracking-tight text-slate-900 dark:text-white flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
              <span class="material-symbols-outlined text-primary">hub</span>
            </div>
            概念辨析
          </h1>
          <p class="text-sm text-slate-500 dark:text-slate-400 mt-2 ml-[52px]">知识图谱解析金融术语，理解核心概念</p>
        </div>

        <!-- Mode Tabs -->
        <div class="flex items-center gap-2 p-1.5 bg-slate-100 dark:bg-navy-800 rounded-2xl mb-6">
          <button
            @click="switchTab('single')"
            :disabled="loading"
            class="flex-1 px-4 py-3 text-sm font-bold rounded-xl transition-all flex items-center justify-center gap-2"
            :class="[activeTab === 'single' ? 'bg-white dark:bg-navy-900 shadow-md text-primary' : 'text-slate-500 hover:text-primary', loading ? 'opacity-50 cursor-not-allowed' : '']"
          >
            <span class="material-symbols-outlined text-lg">hub</span>
            单概念图谱
          </button>
          <button
            @click="switchTab('multi')"
            :disabled="loading"
            class="flex-1 px-4 py-3 text-sm font-bold rounded-xl transition-all flex items-center justify-center gap-2"
            :class="[activeTab === 'multi' ? 'bg-white dark:bg-navy-900 shadow-md text-primary' : 'text-slate-500 hover:text-primary', loading ? 'opacity-50 cursor-not-allowed' : '']"
          >
            <span class="material-symbols-outlined text-lg">compare_arrows</span>
            概念对比
          </button>
        </div>

        <!-- Single Concept Selection -->
        <div v-if="activeTab === 'single'" class="mb-6">
          <div class="flex items-center justify-between mb-3">
            <label class="text-xs font-bold text-slate-400 uppercase tracking-wider">选择概念</label>
            <button @click="shuffleSingleConcepts" :disabled="loading" class="text-xs font-semibold text-primary hover:text-primary/80 transition-colors flex items-center gap-1" :class="loading ? 'opacity-50 cursor-not-allowed' : ''">
              <span class="material-symbols-outlined text-sm">refresh</span>
              换一批
            </button>
          </div>

          <div class="grid grid-cols-2 gap-2.5">
            <button
              v-for="concept in displayedSingleConcepts"
              :key="concept"
              @click="selectSingleConcept(concept)"
              :disabled="loading"
              class="relative p-4 rounded-xl border-2 transition-all text-center"
              :class="[selectedSingleConcept === concept ? 'border-primary bg-primary/5 shadow-lg shadow-primary/10 scale-[1.02]' : 'border-slate-200 dark:border-navy-700 hover:border-primary/40 hover:shadow-md hover:-translate-y-0.5', loading ? 'opacity-50 cursor-not-allowed' : '']"
            >
              <span class="text-sm font-bold" :class="selectedSingleConcept === concept ? 'text-primary' : 'text-slate-700 dark:text-slate-300'">{{ concept }}</span>
              <div v-if="selectedSingleConcept === concept" class="absolute top-1.5 right-1.5">
                <div class="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                  <span class="material-symbols-outlined text-white text-xs">check</span>
                </div>
              </div>
            </button>
          </div>
        </div>

        <!-- Multi Concept Selection (pre-defined pairs) -->
        <div v-else class="mb-6">
          <div class="flex items-center justify-between mb-3">
            <label class="text-xs font-bold text-slate-400 uppercase tracking-wider">选择对比组</label>
            <button @click="shuffleMultiPairs" :disabled="loading" class="text-xs font-semibold text-primary hover:text-primary/80 transition-colors flex items-center gap-1" :class="loading ? 'opacity-50 cursor-not-allowed' : ''">
              <span class="material-symbols-outlined text-sm">refresh</span>
              换一批
            </button>
          </div>

          <div class="space-y-2.5">
            <button
              v-for="(pair, idx) in displayedPairs"
              :key="idx"
              @click="selectPair(pair)"
              :disabled="loading"
              class="relative w-full p-4 rounded-xl border-2 transition-all flex items-center justify-center gap-3"
              :class="[selectedPair === pair ? 'border-primary bg-primary/5 shadow-lg shadow-primary/10' : 'border-slate-200 dark:border-navy-700 hover:border-primary/40 hover:shadow-md', loading ? 'opacity-50 cursor-not-allowed' : '']"
            >
              <span class="text-sm font-bold" :class="selectedPair === pair ? 'text-primary' : 'text-slate-700 dark:text-slate-300'">{{ pair[0] }}</span>
              <span class="text-xs text-slate-400 font-bold">VS</span>
              <span class="text-sm font-bold" :class="selectedPair === pair ? 'text-primary' : 'text-slate-700 dark:text-slate-300'">{{ pair[1] }}</span>
              <div v-if="selectedPair === pair" class="absolute top-2 right-2">
                <div class="w-5 h-5 rounded-full bg-primary flex items-center justify-center">
                  <span class="material-symbols-outlined text-white text-xs">check</span>
                </div>
              </div>
            </button>
          </div>
        </div>

        <!-- Selection Status -->
        <div v-if="hasSelection" class="p-3 bg-primary/5 rounded-xl border border-primary/20">
          <p class="text-sm text-slate-600 dark:text-slate-400">
            已选择：<span class="font-bold text-primary">{{ selectionText }}</span>
          </p>
        </div>
      </div>

      <!-- Action Button -->
      <div class="p-6 border-t border-slate-100 dark:border-navy-800">
        <button
          v-if="!loading"
          @click="startAnalysis"
          :disabled="!hasSelection"
          class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-4 rounded-xl transition-all shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none flex items-center justify-center gap-2 text-base"
        >
          <span class="material-symbols-outlined text-xl">auto_awesome</span>
          开始分析
        </button>
        <button
          v-else
          @click="cancelAnalysis"
          class="w-full bg-red-500 hover:bg-red-600 text-white font-bold py-4 rounded-xl transition-all shadow-lg shadow-red-500/20 flex items-center justify-center gap-2 text-base"
        >
          <span class="material-symbols-outlined text-xl">cancel</span>
          取消分析
        </button>
      </div>
    </div>

    <!-- Right Panel - Results -->
    <div class="flex-1 bg-slate-50 dark:bg-background-dark overflow-y-auto">
      <div class="p-8 max-w-5xl mx-auto">
        <!-- Empty State -->
        <div v-if="!hasResult && !loading" class="flex flex-col items-center justify-center min-h-[60vh]">
          <div class="text-center">
            <div class="inline-flex items-center justify-center w-24 h-24 rounded-full bg-gradient-to-br from-primary/10 to-primary/5 mb-6">
              <span class="material-symbols-outlined text-primary text-5xl">psychology</span>
            </div>
            <h2 class="text-2xl font-bold text-slate-900 dark:text-white mb-3">选择概念开始分析</h2>
            <p class="text-slate-500 dark:text-slate-400 max-w-md mx-auto">
              {{ activeTab === 'single' ? '选择一个概念，查看其知识图谱关系网络' : '选择一组对比概念，查看详细对比表格' }}
            </p>
          </div>
        </div>

        <!-- Loading State -->
        <div v-else-if="loading" class="flex flex-col items-center justify-center min-h-[60vh]">
          <div class="relative inline-flex items-center justify-center w-20 h-20 mb-6">
            <div class="absolute inset-0 rounded-full border-4 border-primary/20"></div>
            <div class="absolute inset-0 rounded-full border-4 border-transparent border-t-primary animate-spin"></div>
            <span class="material-symbols-outlined text-primary text-3xl">auto_awesome</span>
          </div>
          <h3 class="text-lg font-bold text-slate-900 dark:text-white mb-2">正在分析中</h3>
          <p class="text-sm text-slate-500">AI 正在生成分析结果...</p>
        </div>

        <!-- Single Concept: Knowledge Graph -->
        <div v-else-if="activeTab === 'single' && graphData">
          <div class="space-y-6">
            <!-- Title -->
            <div class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm p-6">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
                  <span class="material-symbols-outlined text-primary text-xl">hub</span>
                </div>
                <div>
                  <h2 class="text-xl font-bold text-slate-900 dark:text-white">{{ selectedSingleConcept }}</h2>
                  <p class="text-xs text-slate-400">知识图谱 · 概念关系网络</p>
                </div>
              </div>
            </div>

            <!-- Graph Chart -->
            <div class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm overflow-hidden">
              <div class="px-6 py-4 border-b border-slate-100 dark:border-navy-800 flex items-center justify-between">
                <h3 class="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="material-symbols-outlined text-primary text-lg">account_tree</span>
                  关系网络图
                </h3>
                <div class="flex items-center gap-3 flex-wrap">
                  <div v-for="cat in graphData.categories" :key="cat.name" class="flex items-center gap-1.5">
                    <div class="w-3 h-3 rounded-full" :style="{ backgroundColor: getCategoryColor(graphData.categories.indexOf(cat)) }"></div>
                    <span class="text-xs text-slate-500">{{ cat.name }}</span>
                  </div>
                </div>
              </div>
              <div ref="graphChartRef" class="w-full h-[680px]"></div>
            </div>

            <!-- AI Summary -->
            <div v-if="graphTextSummary" class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm p-6">
              <h3 class="text-sm font-bold text-slate-900 dark:text-white mb-3 flex items-center gap-2">
                <span class="material-symbols-outlined text-primary text-lg">auto_awesome</span>
                概念解析
              </h3>
              <div class="text-sm leading-relaxed text-slate-700 dark:text-slate-300 whitespace-pre-line">{{ graphTextSummary }}</div>
            </div>
          </div>
        </div>

        <!-- Multi Concept: Table Comparison -->
        <div v-else-if="activeTab === 'multi' && tableData">
          <div class="space-y-6">
            <!-- Title -->
            <div class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm p-6">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center">
                  <span class="material-symbols-outlined text-primary text-xl">compare_arrows</span>
                </div>
                <div>
                  <h2 class="text-xl font-bold text-slate-900 dark:text-white">{{ tableData.concepts?.join(' vs ') }}</h2>
                  <p class="text-xs text-slate-400">概念对比分析</p>
                </div>
              </div>
              <p class="text-sm text-slate-600 dark:text-slate-300 leading-relaxed">{{ tableData.summary }}</p>
            </div>

            <!-- Comparison Table -->
            <div class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm overflow-hidden">
              <div class="px-6 py-4 border-b border-slate-100 dark:border-navy-800">
                <h3 class="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="material-symbols-outlined text-primary text-lg">grid_on</span>
                  详细对比表格
                </h3>
              </div>
              <div class="overflow-x-auto">
                <table class="w-full text-sm">
                  <thead>
                    <tr class="bg-slate-50 dark:bg-navy-800">
                      <th class="px-6 py-3 text-left text-xs font-bold text-slate-500 uppercase tracking-wider">对比维度</th>
                      <th v-for="concept in tableData.concepts" :key="concept" class="px-6 py-3 text-left text-xs font-bold text-primary uppercase tracking-wider">{{ concept }}</th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-slate-100 dark:divide-navy-800">
                    <tr v-for="(row, idx) in tableData.comparison" :key="idx" class="hover:bg-slate-50 dark:hover:bg-navy-800/50 transition-colors">
                      <td class="px-6 py-4 font-bold text-slate-700 dark:text-slate-300 whitespace-nowrap">{{ row.dimension }}</td>
                      <td v-for="(val, vIdx) in row.values" :key="vIdx" class="px-6 py-4 text-slate-600 dark:text-slate-400">{{ val }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <!-- Recommendations -->
            <div v-if="tableData.recommendations && tableData.recommendations.length > 0" class="bg-white dark:bg-navy-900 rounded-2xl border border-slate-200 dark:border-navy-700 shadow-sm p-6">
              <h3 class="text-sm font-bold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
                <span class="material-symbols-outlined text-primary text-lg">tips_and_updates</span>
                选择建议
              </h3>
              <div class="grid grid-cols-2 gap-4">
                <div v-for="(rec, idx) in tableData.recommendations" :key="idx" class="p-4 rounded-xl bg-primary/5 border border-primary/10">
                  <h4 class="font-bold text-sm text-primary mb-1">{{ rec.title }}</h4>
                  <p class="text-xs text-slate-600 dark:text-slate-400">{{ rec.description }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { chatApi } from '@/api/chat'
import * as echarts from 'echarts'

const activeTab = ref<'single' | 'multi'>('single')
const loading = ref(false)

// Chart refs
const graphChartRef = ref<HTMLElement>()

// === Single concept data ===
const allSingleConcepts = [
  '股票', '债券', '基金', '期货', '期权', 'ETF',
  '信托', '私募基金', '公募基金', '货币基金', '指数基金',
  '股票基金', '债券基金', '混合基金', '对冲基金',
  '市盈率', '市净率', 'ROE', '活期存款', '定期存款',
  '大额存单', '融资', '融券', '降准', '降息',
  '通货膨胀', '量化宽松', '商业银行', '投资银行'
]

const displayedSingleConcepts = ref<string[]>([])
const selectedSingleConcept = ref('')

// === Multi concept data (pre-defined pairs) ===
const allPairs: [string, string][] = [
  ['股票', '债券'],
  ['公募基金', '私募基金'],
  ['主动基金', '被动基金'],
  ['股票基金', '债券基金'],
  ['期货', '期权'],
  ['融资', '融券'],
  ['做多', '做空'],
  ['牛市', '熊市'],
  ['通货膨胀', '通货紧缩'],
  ['降准', '降息'],
  ['商业银行', '投资银行'],
  ['市盈率', '市净率'],
  ['A股', '港股'],
  ['活期存款', '定期存款'],
]

const displayedPairs = ref<[string, string][]>([])
const selectedPair = ref<[string, string] | null>(null)

// === Results ===
const graphData = ref<any>(null)
const graphTextSummary = ref('')
const tableData = ref<any>(null)

// === Computed ===
const hasSelection = computed(() => {
  if (activeTab.value === 'single') return !!selectedSingleConcept.value
  return !!selectedPair.value
})

const selectionText = computed(() => {
  if (activeTab.value === 'single') return selectedSingleConcept.value
  if (selectedPair.value) return `${selectedPair.value[0]} vs ${selectedPair.value[1]}`
  return ''
})

const hasResult = computed(() => {
  if (activeTab.value === 'single') return !!graphData.value
  return !!tableData.value
})

// === Methods ===
onMounted(() => {
  shuffleSingleConcepts()
  shuffleMultiPairs()
})

const shuffleSingleConcepts = () => {
  const shuffled = [...allSingleConcepts].sort(() => Math.random() - 0.5)
  displayedSingleConcepts.value = shuffled.slice(0, 8)
}

const shuffleMultiPairs = () => {
  const shuffled = [...allPairs].sort(() => Math.random() - 0.5)
  displayedPairs.value = shuffled.slice(0, 4)
}

const switchTab = (tab: 'single' | 'multi') => {
  if (loading.value) return
  activeTab.value = tab
  clearResults()
}

const clearResults = () => {
  graphData.value = null
  graphTextSummary.value = ''
  tableData.value = null
}

const selectSingleConcept = (concept: string) => {
  if (loading.value) return
  selectedSingleConcept.value = concept
  clearResults()
}

const selectPair = (pair: [string, string]) => {
  if (loading.value) return
  selectedPair.value = pair
  clearResults()
}

const cancelAnalysis = () => {
  loading.value = false
}

const startAnalysis = async () => {
  if (!hasSelection.value || loading.value) return
  loading.value = true
  clearResults()

  try {
    if (activeTab.value === 'single') {
      // Single concept → knowledge graph mode
      const response = await chatApi.sendMessage({
        message: selectedSingleConcept.value,
        type: 'concept',
        use_rag: true,
        output_mode: 'graph',
      })

      graphData.value = response.graph_data || { nodes: [], edges: [], categories: [] }
      graphTextSummary.value = response.message || ''
      await nextTick()
      renderGraphChart()
    } else {
      // Multi concept → table mode
      const pair = selectedPair.value!
      const response = await chatApi.sendMessage({
        message: `${pair[0]}和${pair[1]}`,
        type: 'concept',
        use_rag: true,
        output_mode: 'table',
      })

      tableData.value = response.table_data || null
    }
  } catch (error: any) {
    console.error('Analysis failed:', error)
  } finally {
    loading.value = false
  }
}

// === Graph rendering ===
const graphCategoryColors = ['#f97316', '#8b5cf6', '#06b6d4', '#10b981', '#ef4444', '#3b82f6', '#f59e0b']

const getCategoryColor = (index: number) => {
  return graphCategoryColors[index % graphCategoryColors.length]
}

const renderGraphChart = () => {
  if (!graphChartRef.value || !graphData.value) return

  const existing = echarts.getInstanceByDom(graphChartRef.value)
  if (existing) existing.dispose()

  const chart = echarts.init(graphChartRef.value)
  const data = graphData.value

  const nodes = (data.nodes || []).map((node: any) => ({
    id: node.id,
    name: node.name,
    symbolSize: node.symbolSize || 30,
    category: node.category,
    itemStyle: node.itemStyle || {},
    label: {
      show: true,
      fontSize: node.symbolSize > 50 ? 14 : 12,
      fontWeight: node.symbolSize > 50 ? 'bold' : 'normal',
      color: '#374151',
    },
  }))

  const edges = (data.edges || []).map((edge: any) => ({
    source: edge.source,
    target: edge.target,
    label: {
      show: true,
      formatter: edge.label || '',
      fontSize: 10,
      color: '#9ca3af',
    },
    lineStyle: {
      color: edge.lineStyle?.color || '#d1d5db',
      type: edge.lineStyle?.type || 'solid',
      width: edge.lineStyle?.width || 2,
      opacity: edge.lineStyle?.opacity || 0.7,
      curveness: 0.2,
    },
  }))

  const categories = (data.categories || []).map((cat: any, idx: number) => ({
    name: cat.name,
    itemStyle: { color: graphCategoryColors[idx % graphCategoryColors.length] },
  }))

  chart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        if (params.dataType === 'node') {
          const node = data.nodes.find((n: any) => n.id === params.data.id)
          if (node?.itemStyle) {
            return `<b>${params.data.name}</b>`
          }
          return `<b>${params.data.name}</b>`
        }
        return ''
      },
    },
    animationDuration: 1200,
    animationEasingUpdate: 'quinticInOut',
    series: [{
      type: 'graph',
      layout: 'force',
      data: nodes,
      links: edges,
      categories: categories,
      roam: true,
      draggable: true,
      force: {
        repulsion: 800,
        edgeLength: [130, 300],
        gravity: 0.02,
        friction: 0.6,
      },
      label: {
        show: true,
        position: 'bottom',
        fontSize: 12,
        color: '#374151',
        distance: 5,
      },
      edgeLabel: {
        show: true,
        fontSize: 9,
        color: '#9ca3af',
        formatter: (params: any) => params.data?.label?.formatter || '',
      },
      lineStyle: {
        curveness: 0.2,
      },
      emphasis: {
        focus: 'adjacency',
        lineStyle: { width: 4 },
        itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.2)' },
      },
    }],
  })

  // Resize handling
  const resizeObserver = new ResizeObserver(() => chart.resize())
  resizeObserver.observe(graphChartRef.value)
}

watch(graphData, () => {
  if (graphData.value) {
    setTimeout(() => renderGraphChart(), 150)
  }
})
</script>
