<template>
  <div class="p-8">
    <section class="mb-12">
      <div class="flex items-center justify-between mb-6">
        <div class="flex items-center gap-3">
          <span class="material-symbols-outlined text-primary text-3xl">database</span>
          <h3 class="text-xl font-bold">知识库管理</h3>
        </div>
        <button
          @click="showUploadDialog = true"
          class="flex items-center gap-2 bg-primary hover:bg-primary/90 text-white px-5 py-2.5 rounded-xl font-bold transition-all shadow-lg shadow-primary/20"
        >
          <span class="material-symbols-outlined">upload_file</span>
          上传文档
        </button>
      </div>

      <!-- 分类筛选 - 分组下拉 -->
      <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-4 mb-6">
        <div class="flex flex-wrap gap-2 items-center">
          <span class="text-sm font-medium text-slate-600 dark:text-slate-400 mr-2">分类筛选：</span>
          <!-- 全部 -->
          <button
            @click="filterCategory = 'all'"
            class="px-3 py-1.5 rounded-full text-xs font-medium transition-colors"
            :class="filterCategory === 'all' ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-200'"
          >
            全部 <span class="ml-1 text-[10px] opacity-70">({{ documents.length }})</span>
          </button>

          <!-- 分隔线 -->
          <div class="w-px h-5 bg-slate-300 dark:bg-slate-600 mx-1"></div>

          <!-- 智能问答组 -->
          <div class="relative" ref="qaDropdownRef">
            <button
              @click="toggleQaDropdown"
              class="px-3 py-1.5 rounded-full text-xs font-medium transition-colors flex items-center gap-1"
              :class="isQaGroupActive ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-200'"
            >
              <span class="material-symbols-outlined text-sm">smart_toy</span>
              智能问答
              <span class="text-[10px] opacity-70">({{ qaCount }})</span>
              <span class="material-symbols-outlined text-sm">expand_more</span>
            </button>
            <div v-if="showQaDropdown" class="absolute top-full left-0 mt-1 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-lg z-10 min-w-[140px] py-1">
              <button
                v-for="cat in qaCategories"
                :key="cat.key"
                @click="selectFilter(cat.key)"
                class="w-full px-4 py-2 text-left text-xs font-medium transition-colors hover:bg-slate-50 dark:hover:bg-slate-700 flex items-center justify-between"
                :class="filterCategory === cat.key ? 'text-primary' : 'text-slate-600 dark:text-slate-400'"
              >
                {{ cat.name }}
                <span class="text-[10px] opacity-60">({{ getCategoryCount(cat.key) }})</span>
              </button>
            </div>
          </div>

          <!-- 概念辨析组 -->
          <div class="relative" ref="conceptDropdownRef">
            <button
              @click="toggleConceptDropdown"
              class="px-3 py-1.5 rounded-full text-xs font-medium transition-colors flex items-center gap-1"
              :class="filterCategory === 'knowledge_graph' ? 'bg-primary text-white' : 'bg-slate-100 dark:bg-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-200'"
            >
              <span class="material-symbols-outlined text-sm">hub</span>
              概念辨析
              <span class="text-[10px] opacity-70">({{ getCategoryCount('knowledge_graph') }})</span>
              <span class="material-symbols-outlined text-sm">expand_more</span>
            </button>
            <div v-if="showConceptDropdown" class="absolute top-full left-0 mt-1 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-lg z-10 min-w-[140px] py-1">
              <button
                @click="selectFilter('knowledge_graph')"
                class="w-full px-4 py-2 text-left text-xs font-medium transition-colors hover:bg-slate-50 dark:hover:bg-slate-700 flex items-center justify-between"
                :class="filterCategory === 'knowledge_graph' ? 'text-primary' : 'text-slate-600 dark:text-slate-400'"
              >
                知识图谱
                <span class="text-[10px] opacity-60">({{ getCategoryCount('knowledge_graph') }})</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 文档图标列表 -->
      <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 p-6 mb-6">
        <div v-if="filteredDocuments.length === 0" class="text-center py-12">
          <div class="w-16 h-16 mx-auto mb-4 rounded-full bg-slate-100 dark:bg-slate-700 flex items-center justify-center">
            <span class="material-symbols-outlined text-3xl text-slate-400">folder_open</span>
          </div>
          <p class="text-slate-500 dark:text-slate-400">
            {{ filterCategory === 'all' ? '暂无文档，请上传知识文档' : '该分类暂无文档' }}
          </p>
        </div>

        <div v-else class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-6">
          <div
            v-for="doc in filteredDocuments"
            :key="doc.id"
            class="group flex flex-col items-center cursor-pointer"
            @click="viewDocument(doc)"
          >
            <div class="relative w-20 h-24 mb-2">
              <svg class="absolute inset-0 w-full h-full" viewBox="0 0 80 96" fill="none">
                <path d="M4 8C4 4.68629 6.68629 2 10 2H54L70 18V88C70 91.3137 67.3137 94 64 94H10C6.68629 94 4 91.3137 4 88V8Z" :fill="getFileIconBg(doc.source)" />
                <path d="M54 2L70 18H64C60.6863 18 58 15.3137 58 12V2H54Z" fill="#b8b8b8" />
              </svg>
              <div class="absolute inset-0 flex items-center justify-center">
                <div class="mt-4" :class="getFileIconInner(doc.source)">
                  <span class="text-2xl font-bold text-white">{{ getFileExtension(doc.source) }}</span>
                </div>
              </div>
              <span
                class="absolute -bottom-1 left-1/2 -translate-x-1/2 text-[9px] px-1.5 py-0.5 rounded-full font-medium whitespace-nowrap"
                :class="getCategoryBadgeClass(doc.category)"
              >
                {{ getCategoryName(doc.category) }}
              </span>
              <div class="absolute inset-0 bg-black/0 group-hover:bg-black/10 rounded-lg transition-all"></div>
              <button
                @click.stop="deleteDocument(doc.id)"
                class="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity shadow-lg"
              >
                <span class="material-symbols-outlined text-sm">close</span>
              </button>
            </div>
            <p class="text-sm text-center text-slate-700 dark:text-slate-300 truncate w-full px-1 group-hover:text-primary transition-colors" :title="doc.title">
              {{ doc.title }}
            </p>
          </div>
        </div>
      </div>

      <!-- Search Test Tool -->
      <div class="bg-primary/5 border border-primary/20 p-6 rounded-xl">
        <div class="flex items-center gap-2 mb-4">
          <span class="material-symbols-outlined text-primary">science</span>
          <h4 class="text-lg font-bold">搜索测试工具</h4>
        </div>
        <div class="flex gap-4">
          <input
            v-model="testQuery"
            @keyup.enter="testSearch"
            class="flex-1 px-4 py-3 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary focus:border-transparent outline-none transition-all"
            placeholder="输入查询以测试向量检索..."
            type="text"
          />
          <button
            @click="testSearch"
            :disabled="searching"
            class="bg-primary hover:bg-primary/90 text-white px-8 py-3 rounded-xl font-bold transition-all disabled:opacity-50"
          >
            {{ searching ? '搜索中...' : '测试查询' }}
          </button>
        </div>
        <p class="mt-3 text-xs text-slate-500">测试 RAG 系统如何从当前知识库中检索信息。</p>

        <div v-if="searchResults.length > 0" class="mt-4 space-y-3">
          <div v-for="(result, index) in searchResults" :key="index" class="p-4 bg-white dark:bg-slate-800 rounded-xl">
            <p class="text-sm font-medium text-primary mb-2">结果 {{ index + 1 }}</p>
            <p class="text-sm text-slate-700 dark:text-slate-300 whitespace-pre-wrap">{{ result.content }}</p>
            <p class="text-xs text-slate-500 mt-2">来源: {{ result.metadata?.source || '未知' }} | 分类: {{ getCategoryName(result.metadata?.category) }}</p>
          </div>
        </div>
        <div v-else-if="searchError" class="mt-4 p-4 bg-red-50 dark:bg-red-900/20 rounded-xl">
          <p class="text-sm text-red-600 dark:text-red-400">{{ searchError }}</p>
        </div>
      </div>
    </section>

    <!-- Upload Dialog -->
    <div v-if="showUploadDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="closeUploadDialog">
      <div class="bg-white dark:bg-slate-800 rounded-2xl p-8 max-w-lg w-full mx-4">
        <h3 class="text-2xl font-bold mb-6">上传知识文档</h3>

        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">文档标题（可选）</label>
            <input
              v-model="uploadTitle"
              type="text"
              class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="输入文档标题"
            />
          </div>

          <!-- 分组下拉框选择分类 -->
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">文档分类</label>
            <select
              v-model="uploadCategory"
              class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none text-sm"
            >
              <optgroup label="智能问答">
                <option value="basic">基础知识</option>
                <option value="policy">政策法规</option>
                <option value="investment">投资理财</option>
                <option value="risk">风险防范</option>
              </optgroup>
              <optgroup label="概念辨析">
                <option value="knowledge_graph">知识图谱</option>
              </optgroup>
            </select>
          </div>

          <!-- 拖拽上传区域 -->
          <div
            @dragover.prevent="isDragOver = true"
            @dragleave.prevent="isDragOver = false"
            @drop.prevent="handleDrop"
            :class="[
              'relative border-2 border-dashed rounded-xl p-8 text-center transition-all cursor-pointer',
              isDragOver ? 'border-primary bg-primary/5' : 'border-slate-300 dark:border-slate-600 hover:border-primary/50 hover:bg-slate-50 dark:hover:bg-slate-900/50',
              selectedFile ? 'border-emerald-400 bg-emerald-50/50 dark:bg-emerald-900/10' : ''
            ]"
            @click="triggerFileInput"
          >
            <input ref="fileInputRef" type="file" @change="handleFileSelect" accept=".txt,.md,.pdf,.docx" class="hidden" />

            <div v-if="selectedFile" class="flex flex-col items-center">
              <div class="relative w-16 h-20 mb-3">
                <svg class="absolute inset-0 w-full h-full" viewBox="0 0 64 80" fill="none">
                  <path d="M4 6C4 3.23858 6.23858 1 9 1H43L56 14V74C56 76.7614 53.7614 79 51 79H9C6.23858 79 4 76.7614 4 74V6Z" :fill="getFileIconBg(selectedFile.name)" />
                  <path d="M43 1L56 14H51C48.2386 14 46 11.7614 46 9V1H43Z" fill="#b8b8b8" />
                </svg>
                <div class="absolute inset-0 flex items-center justify-center">
                  <span class="text-xl font-bold text-white" :class="getFileIconInner(selectedFile.name)">{{ getFileExtension(selectedFile.name) }}</span>
                </div>
              </div>
              <p class="text-sm font-medium text-slate-700 dark:text-slate-300">{{ selectedFile.name }}</p>
              <p class="text-xs text-slate-500 mt-1">{{ formatFileSize(selectedFile.size) }}</p>
              <button @click.stop="clearSelectedFile" class="mt-3 text-xs text-red-500 hover:text-red-600 flex items-center gap-1">
                <span class="material-symbols-outlined text-sm">close</span>
                移除文件
              </button>
            </div>

            <div v-else class="flex flex-col items-center">
              <div class="w-14 h-14 rounded-full bg-slate-100 dark:bg-slate-700 flex items-center justify-center mb-4">
                <span class="material-symbols-outlined text-2xl text-slate-400">upload_file</span>
              </div>
              <p class="text-sm font-medium text-slate-700 dark:text-slate-300 mb-1">
                拖拽文件到此处，或<span class="text-primary">点击选择文件</span>
              </p>
              <p class="text-xs text-slate-500">支持 .md, .txt, .pdf, .docx 格式</p>
            </div>
          </div>
        </div>

        <div class="flex gap-3 mt-6">
          <button @click="closeUploadDialog" class="flex-1 py-3 bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-bold rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all">
            取消
          </button>
          <button
            @click="uploadDocument"
            :disabled="!selectedFile || uploading"
            class="flex-1 py-3 bg-primary hover:bg-primary/90 text-white font-bold rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ uploading ? '上传中...' : '上传' }}
          </button>
        </div>
      </div>
    </div>

    <!-- View Document Dialog -->
    <div v-if="showViewDialog && selectedDocument" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showViewDialog = false">
      <div class="bg-white dark:bg-slate-800 rounded-2xl p-8 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-2xl font-bold">{{ selectedDocument.title }}</h3>
          <button @click="showViewDialog = false" class="text-slate-400 hover:text-slate-600">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>

        <div class="space-y-4">
          <div class="grid grid-cols-2 gap-4">
            <div>
              <p class="text-sm font-medium text-slate-500 mb-1">文档类型</p>
              <p class="text-slate-700 dark:text-slate-300">{{ selectedDocument.doc_type }}</p>
            </div>
            <div>
              <p class="text-sm font-medium text-slate-500 mb-1">状态</p>
              <span class="px-2.5 py-1 text-xs font-bold rounded-full" :class="getStatusClass(selectedDocument.status)">
                {{ getStatusLabel(selectedDocument.status) }}
              </span>
            </div>
            <div>
              <p class="text-sm font-medium text-slate-500 mb-1">切片数量</p>
              <p class="text-slate-700 dark:text-slate-300">{{ selectedDocument.chunk_count || 0 }}</p>
            </div>
            <div>
              <p class="text-sm font-medium text-slate-500 mb-1">创建时间</p>
              <p class="text-slate-700 dark:text-slate-300">{{ formatDate(selectedDocument.created_at) }}</p>
            </div>
          </div>

          <!-- 文档分类管理 - 分组下拉 -->
          <div>
            <p class="text-sm font-medium text-slate-500 mb-2">文档分类</p>
            <select
              :value="selectedDocument.category"
              @change="changeDocCategory(selectedDocument, ($event.target as HTMLSelectElement).value)"
              class="px-4 py-2 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl text-sm outline-none focus:ring-2 focus:ring-primary/50"
            >
              <optgroup label="智能问答">
                <option value="basic">基础知识</option>
                <option value="policy">政策法规</option>
                <option value="investment">投资理财</option>
                <option value="risk">风险防范</option>
              </optgroup>
              <optgroup label="概念辨析">
                <option value="knowledge_graph">知识图谱</option>
              </optgroup>
            </select>
          </div>

          <div>
            <p class="text-sm font-medium text-slate-500 mb-1">来源</p>
            <p class="text-slate-700 dark:text-slate-300 text-sm break-all">{{ selectedDocument.source }}</p>
          </div>

          <div v-if="selectedDocument.content">
            <p class="text-sm font-medium text-slate-500 mb-2">内容预览</p>
            <div class="p-4 bg-slate-50 dark:bg-slate-900 rounded-xl text-sm text-slate-700 dark:text-slate-300 max-h-60 overflow-y-auto whitespace-pre-wrap">
              {{ selectedDocument.content }}
            </div>
          </div>
        </div>

        <div class="flex gap-3 mt-6">
          <button @click="showViewDialog = false" class="flex-1 py-3 bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-bold rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all">
            关闭
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { adminApi } from '@/api/admin'
import type { KnowledgeDocument } from '@/types'

const documents = ref<KnowledgeDocument[]>([])
const testQuery = ref('')
const showUploadDialog = ref(false)
const showViewDialog = ref(false)
const selectedDocument = ref<KnowledgeDocument | null>(null)
const uploadTitle = ref('')
const uploadCategory = ref('basic')
const filterCategory = ref('all')
const selectedFile = ref<File | null>(null)
const uploading = ref(false)
const searching = ref(false)
const searchResults = ref<any[]>([])
const searchError = ref('')
const isDragOver = ref(false)
const fileInputRef = ref<HTMLInputElement | null>(null)
const showQaDropdown = ref(false)
const showConceptDropdown = ref(false)
const qaDropdownRef = ref<HTMLElement | null>(null)
const conceptDropdownRef = ref<HTMLElement | null>(null)

// 分类定义
const qaCategories = [
  { key: 'basic', name: '基础知识' },
  { key: 'policy', name: '政策法规' },
  { key: 'investment', name: '投资理财' },
  { key: 'risk', name: '风险防范' },
]

const allDocCategories = [
  ...qaCategories,
  { key: 'knowledge_graph', name: '知识图谱' },
]

// 智能问答组是否激活
const isQaGroupActive = computed(() => {
  return qaCategories.some(c => c.key === filterCategory.value)
})

const qaCount = computed(() => {
  return documents.value.filter(d => qaCategories.some(c => c.key === (d.category || 'basic'))).length
})

const filteredDocuments = computed(() => {
  if (filterCategory.value === 'all') return documents.value
  if (filterCategory.value === 'knowledge_graph') {
    return documents.value.filter(d => d.category === 'knowledge_graph')
  }
  return documents.value.filter(d => (d.category || 'basic') === filterCategory.value)
})

const getCategoryCount = (key: string) => {
  return documents.value.filter(d => (d.category || 'basic') === key).length
}

const getCategoryName = (category?: string) => {
  const cat = allDocCategories.find(c => c.key === (category || 'basic'))
  return cat?.name || '基础知识'
}

const getCategoryBadgeClass = (category?: string) => {
  const map: Record<string, string> = {
    basic: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400',
    policy: 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400',
    investment: 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-400',
    risk: 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-400',
    knowledge_graph: 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400',
  }
  return map[category || 'basic'] || map['basic']
}

// Dropdown logic
const toggleQaDropdown = () => {
  showQaDropdown.value = !showQaDropdown.value
  showConceptDropdown.value = false
}

const toggleConceptDropdown = () => {
  showConceptDropdown.value = !showConceptDropdown.value
  showQaDropdown.value = false
}

const selectFilter = (key: string) => {
  filterCategory.value = key
  showQaDropdown.value = false
  showConceptDropdown.value = false
}

const handleClickOutside = (e: MouseEvent) => {
  if (qaDropdownRef.value && !qaDropdownRef.value.contains(e.target as Node)) {
    showQaDropdown.value = false
  }
  if (conceptDropdownRef.value && !conceptDropdownRef.value.contains(e.target as Node)) {
    showConceptDropdown.value = false
  }
}

onMounted(async () => {
  document.addEventListener('click', handleClickOutside)
  await loadDocuments()
})

onBeforeUnmount(() => {
  document.removeEventListener('click', handleClickOutside)
})

const loadDocuments = async () => {
  try {
    documents.value = await adminApi.knowledge.getList()
    const kgDocs = documents.value.filter(d => d.category === 'knowledge_graph')
    console.log('[KnowledgeView] loaded documents:', documents.value.length, 
      'knowledge_graph count:', kgDocs.length,
      'sample kg doc:', kgDocs[0])
  } catch (error) {
    console.error('Failed to load documents:', error)
  }
}

const handleFileSelect = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files.length > 0) {
    selectedFile.value = target.files[0] || null
  }
}

const handleDrop = (event: DragEvent) => {
  isDragOver.value = false
  if (event.dataTransfer?.files && event.dataTransfer.files.length > 0) {
    const file = event.dataTransfer.files[0]
    const ext = file.name.split('.').pop()?.toLowerCase()
    if (['txt', 'pdf', 'docx', 'md'].includes(ext || '')) {
      selectedFile.value = file
    }
  }
}

const triggerFileInput = () => { fileInputRef.value?.click() }
const clearSelectedFile = () => {
  selectedFile.value = null
  if (fileInputRef.value) fileInputRef.value.value = ''
}

const closeUploadDialog = () => {
  showUploadDialog.value = false
  clearSelectedFile()
  uploadTitle.value = ''
  uploadCategory.value = 'basic'
}

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const getFileExtension = (filename: string) => {
  const ext = filename.split('.').pop()?.toLowerCase() || ''
  return { txt: 'TXT', pdf: 'PDF', docx: 'W', doc: 'W', md: 'MD' }[ext] || 'DOC'
}

const getFileIconBg = (filename: string) => {
  const ext = filename.split('.').pop()?.toLowerCase() || ''
  return { txt: '#e5e5e5', pdf: '#fee2e2', docx: '#dbeafe', doc: '#dbeafe', md: '#d1fae5' }[ext] || '#e5e5e5'
}

const getFileIconInner = (filename: string) => {
  const ext = filename.split('.').pop()?.toLowerCase() || ''
  return { txt: 'bg-slate-400', pdf: 'bg-red-500', docx: 'bg-blue-500', doc: 'bg-blue-500', md: 'bg-emerald-500' }[ext] || 'bg-slate-400'
}

const uploadDocument = async () => {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const response = await adminApi.knowledge.upload(selectedFile.value, uploadTitle.value, uploadCategory.value)
    closeUploadDialog()
    // 先刷新列表，再弹提示（alert会阻塞JS执行）
    await loadDocuments()
    if (response.chunks) {
      alert(`上传成功！文档已切分为 ${response.chunks} 个片段并完成向量化`)
    } else {
      alert('上传成功')
    }
  } catch (error: any) {
    const errorMsg = error.response?.data?.detail || error.message || '上传失败'
    alert(`上传失败：${errorMsg}`)
  } finally {
    uploading.value = false
  }
}

const viewDocument = (doc: KnowledgeDocument) => {
  selectedDocument.value = doc
  showViewDialog.value = true
}

const changeDocCategory = async (doc: KnowledgeDocument, category: string) => {
  try {
    await adminApi.knowledge.updateCategory(doc.id, category)
    doc.category = category
    const idx = documents.value.findIndex(d => d.id === doc.id)
    if (idx !== -1) documents.value[idx].category = category
  } catch (error: any) {
    alert('分类更新失败')
  }
}

const deleteDocument = async (docId: number) => {
  if (!confirm('确定要删除这个文档吗？')) return
  try {
    await adminApi.knowledge.delete(docId)
    await loadDocuments()
    alert('删除成功')
  } catch (error) {
    alert('删除失败，请重试')
  }
}

const testSearch = async () => {
  if (!testQuery.value.trim()) return
  searching.value = true
  searchError.value = ''
  searchResults.value = []
  try {
    const response = await adminApi.knowledge.search(testQuery.value)
    searchResults.value = response.results || []
  } catch (error: any) {
    searchError.value = error.response?.data?.detail || error.message || '搜索失败'
  } finally {
    searching.value = false
  }
}

const formatDate = (dateString: string) => new Date(dateString).toLocaleString('zh-CN')

const getStatusClass = (status?: string) => {
  return { pending: 'bg-yellow-100 text-yellow-600', sliced: 'bg-blue-100 text-blue-600', vectorized: 'bg-emerald-100 text-emerald-600' }[status || 'pending'] || 'bg-yellow-100 text-yellow-600'
}

const getStatusLabel = (status?: string) => {
  return { pending: '未切片', sliced: '已切片', vectorized: '已向量化' }[status || 'pending'] || '未切片'
}
</script>
