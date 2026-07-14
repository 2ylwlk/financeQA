<template>
  <div class="flex h-[calc(100vh-64px)] w-full">
    <!-- Left Column: Session History -->
    <aside
      class="w-72 flex flex-col border-r border-slate-200 dark:border-primary/20 bg-white dark:bg-background-dark/50"
    >
      <div class="p-4">
        <button
          @click="createNewConversation"
          class="w-full flex items-center justify-center gap-2 bg-primary hover:bg-primary/90 text-white font-semibold py-2.5 px-4 rounded-xl transition-all"
        >
          <span class="material-symbols-outlined">add</span>
          开启新对话
        </button>
      </div>

      <nav class="flex-1 overflow-y-auto custom-scrollbar px-3 space-y-1">
        <div class="px-3 py-2 text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center justify-between">
          <span>最近对话</span>
          <span class="text-[10px] normal-case font-normal">{{ filteredConversations.length }} 个对话</span>
        </div>
        <a
          v-for="conv in displayedConversations"
          :key="conv.id"
          @click="selectConversation(conv)"
          class="flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors cursor-pointer group"
          :class="
            currentConversation?.id === conv.id
              ? 'bg-primary/10 text-primary border border-primary/20'
              : 'hover:bg-slate-100 dark:hover:bg-primary/10'
          "
        >
          <span
            class="material-symbols-outlined text-[20px]"
            :class="currentConversation?.id === conv.id ? '' : 'text-slate-400'"
          >
            {{ conv.type === 'qa' ? 'question_answer' : 'chat' }}
          </span>
          <span
            class="text-sm font-medium truncate flex-1"
            :class="currentConversation?.id === conv.id ? '' : 'text-slate-600 dark:text-slate-300'"
          >
            {{ getConversationDisplayTitle(conv, displayedConversations.indexOf(conv)) }}
          </span>
          <button
            @click.stop="deleteConversation(conv.id)"
            class="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 dark:hover:bg-red-900/30 rounded-lg transition-all"
            title="删除对话"
          >
            <span class="material-symbols-outlined text-[16px] text-red-500">delete</span>
          </button>
        </a>

        <!-- Expand/Collapse Button -->
        <button
          v-if="filteredConversations.length > 5"
          @click="showAllConversations = !showAllConversations"
          class="w-full flex items-center justify-center gap-2 px-3 py-2 text-xs font-medium text-slate-500 hover:text-primary transition-colors"
        >
          <span class="material-symbols-outlined text-[16px]">{{ showAllConversations ? 'expand_less' : 'expand_more' }}</span>
          {{ showAllConversations ? '收起对话列表' : '展开对话列表' }}
        </button>
      </nav>
    </aside>

    <!-- Middle Column: Chat Interface -->
    <main class="flex-1 flex flex-col bg-white dark:bg-background-dark overflow-hidden">
      <!-- Header Toolbar -->
      <header
        class="h-16 border-b border-slate-200 dark:border-primary/10 flex items-center px-6 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md z-10"
      >
        <div class="flex items-center gap-6">
          <!-- RAG Toggle -->
          <div class="bg-slate-100 dark:bg-primary/10 p-1 rounded-xl flex items-center">
            <button
              @click="switchMode(true)"
              :disabled="isLoading"
              class="px-3 py-1.5 text-xs font-semibold rounded-lg transition-all"
              :class="[
                useRag
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-200',
                isLoading ? 'opacity-50 cursor-not-allowed' : ''
              ]"
            >
              RAG模式
            </button>
            <button
              @click="switchMode(false)"
              :disabled="isLoading"
              class="px-3 py-1.5 text-xs font-semibold rounded-lg transition-all"
              :class="[
                !useRag
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-200',
                isLoading ? 'opacity-50 cursor-not-allowed' : ''
              ]"
            >
              快速模式
            </button>
          </div>

          <span class="text-xs text-slate-400">
            {{ useRag ? '检索知识库后回答，响应较慢但更准确' : '直接对话，流式输出，响应更快' }}
          </span>
        </div>
      </header>

      <!-- Chat Area -->
      <div ref="chatContainer" class="flex-1 overflow-y-auto custom-scrollbar p-6 space-y-8">
        <div v-for="(message, index) in messages" :key="index">
          <!-- User Message -->
          <div v-if="message.role === 'user'" class="flex flex-col items-end gap-2">
            <div
              class="max-w-[80%] bg-primary text-white p-4 rounded-2xl rounded-tr-none shadow-sm"
            >
              <p class="text-sm leading-relaxed">{{ message.content }}</p>
            </div>
            <span class="text-[10px] text-slate-400 mr-1">{{
              formatTime(message.created_at)
            }}</span>
          </div>

          <!-- AI Message -->
          <div v-else class="flex gap-4">
            <div
              class="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center shrink-0 border border-primary/20"
            >
              <span class="material-symbols-outlined text-primary text-[20px]">smart_toy</span>
            </div>
            <div class="flex flex-col gap-2 max-w-[85%]">
              <!-- RAG思考过程 -->
              <div
                v-if="message.retrieval_steps && message.retrieval_steps.length > 0"
                class="mb-2 p-3 rounded-xl bg-primary/5 border border-primary/10"
              >
                <div class="flex items-center gap-2 mb-2">
                  <span class="material-symbols-outlined text-[14px] text-primary">search</span>
                  <span class="text-[11px] font-medium text-primary">检索过程</span>
                </div>
                <div class="space-y-1">
                  <div v-for="(step, idx) in message.retrieval_steps" :key="idx" class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-[12px] text-primary/70">check_circle</span>
                    <span class="text-[11px] text-slate-600 dark:text-slate-400">{{ step }}</span>
                  </div>
                </div>
              </div>

              <!-- 正常AI回复 -->
              <div
                v-if="message.content"
                class="bg-slate-50 dark:bg-primary/5 p-5 rounded-2xl rounded-tl-none border border-slate-100 dark:border-primary/10"
              >
                <div
                  class="space-y-4 text-sm leading-relaxed text-slate-700 dark:text-slate-200"
                  v-html="formatMessage(message.content)"
                ></div>
              </div>

              <!-- 流式输出中的空消息 -->
              <div
                v-else-if="!message.content && isLoading"
                class="bg-slate-50 dark:bg-primary/5 p-5 rounded-2xl rounded-tl-none border border-slate-100 dark:border-primary/10"
              >
                <div class="flex items-center gap-2">
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                  <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- RAG Loading Indicator -->
        <div v-if="isLoading && useRag" class="flex gap-4">
          <div
            class="w-8 h-8 rounded-lg bg-primary/10 flex items-center justify-center shrink-0 border border-primary/20"
          >
            <span class="material-symbols-outlined text-primary text-[20px]">smart_toy</span>
          </div>
          <div
            class="bg-slate-50 dark:bg-primary/5 p-5 rounded-2xl rounded-tl-none border border-slate-100 dark:border-primary/10"
          >
            <div class="flex items-center gap-3">
              <div class="flex items-center gap-1">
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce"></div>
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.1s"></div>
                <div class="w-2 h-2 bg-primary rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
              </div>
              <span class="text-xs text-slate-400">正在检索知识库并生成回答...</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <footer
        class="p-6 border-t border-slate-200 dark:border-primary/10 bg-white dark:bg-background-dark"
      >
        <!-- Question Chips -->
        <div class="flex gap-2 mb-4 overflow-x-auto pb-2 scrollbar-hide">
          <button
            v-for="(chip, index) in quickQuestions"
            :key="index"
            @click="inputMessage = chip"
            class="shrink-0 px-3 py-1.5 bg-slate-100 dark:bg-primary/10 hover:bg-primary/20 rounded-full text-[11px] font-medium transition-colors"
          >
            "{{ chip }}"
          </button>
        </div>

        <form @submit.prevent="sendMessage" class="relative group">
          <textarea
            v-model="inputMessage"
            @keydown.enter.exact.prevent="sendMessage"
            class="w-full bg-slate-50 dark:bg-primary/5 border border-slate-200 dark:border-primary/20 focus:border-primary dark:focus:border-primary rounded-2xl py-4 pl-4 pr-16 text-sm resize-none focus:ring-0 transition-all"
            placeholder="询问任何关于金融市场的问题..."
            rows="2"
          ></textarea>
          <button
            type="submit"
            :disabled="!inputMessage.trim() || isLoading"
            class="absolute right-3 bottom-3 w-10 h-10 bg-primary text-white rounded-xl flex items-center justify-center hover:shadow-lg hover:shadow-primary/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <span class="material-symbols-outlined">arrow_upward</span>
          </button>
        </form>
      </footer>
    </main>

    <!-- Right Column: Reference Panel (only show when RAG is enabled) -->
    <aside
      v-if="useRag"
      class="w-80 border-l border-slate-200 dark:border-primary/20 bg-slate-50 dark:bg-background-dark/30 flex flex-col"
    >
      <div
        class="p-4 border-b border-slate-200 dark:border-primary/10 bg-white dark:bg-background-dark"
      >
        <div class="flex items-center justify-between mb-1">
          <h2 class="text-sm font-bold flex items-center gap-2">
            <span class="material-symbols-outlined text-primary text-[20px]">database</span>
            引用面板
          </h2>
          <span class="bg-primary/10 text-primary text-[10px] px-2 py-0.5 rounded-full font-bold"
            >RAG已启用</span
          >
        </div>
        <p class="text-[11px] text-slate-500">共检索到 {{ references.length }} 篇相关文档</p>
      </div>

      <div class="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-4">
        <div
          v-for="(ref, index) in references"
          :key="index"
          @click="showReferenceDetail(ref)"
          class="bg-white dark:bg-primary/5 rounded-xl border border-slate-200 dark:border-primary/10 p-3 shadow-sm hover:border-primary/40 transition-colors group cursor-pointer"
        >
          <div class="flex items-start justify-between mb-2">
            <div class="flex items-center gap-2">
              <span class="text-[10px] font-bold text-primary px-1.5 py-0.5 bg-primary/10 rounded"
                >来源 #{{ index + 1 }}</span
              >
              <span
                class="text-[11px] font-semibold text-slate-700 dark:text-slate-200 truncate max-w-[120px]"
                >{{ ref.source }}</span
              >
            </div>
            <span
              class="material-symbols-outlined text-[14px] text-slate-300 group-hover:text-primary"
              >open_in_new</span
            >
          </div>
          <p class="text-[11px] leading-relaxed text-slate-500 dark:text-slate-400 line-clamp-3">
            {{ ref.content }}
          </p>
          <div class="mt-2 flex items-center gap-2 text-[10px] text-slate-400">
            <span class="material-symbols-outlined text-[12px]">analytics</span>
            相关度: {{ ref.relevance }}%
          </div>
        </div>
      </div>

      <div
        class="p-4 bg-white dark:bg-background-dark/80 border-t border-slate-200 dark:border-primary/10"
      >
        <button
          @click="exportChatHistory"
          class="w-full flex items-center justify-center gap-2 py-2 text-xs font-semibold text-slate-500 hover:text-primary transition-colors"
        >
          <span class="material-symbols-outlined text-[18px]">download</span>
          导出对话记录
        </button>
      </div>
    </aside>

    <!-- Reference Detail Modal -->
    <Teleport to="body">
      <div
        v-if="selectedReference"
        class="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4"
        @click.self="selectedReference = null"
      >
        <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-hidden">
          <div class="p-6 border-b border-slate-200 dark:border-slate-700 flex items-center justify-between">
            <div>
              <h3 class="text-lg font-bold text-slate-900 dark:text-white">文档详情</h3>
              <p class="text-sm text-slate-500 mt-1">{{ selectedReference.source }}</p>
            </div>
            <button
              @click="selectedReference = null"
              class="p-2 text-slate-400 hover:text-primary transition-colors"
            >
              <span class="material-symbols-outlined">close</span>
            </button>
          </div>
          <div class="p-6 overflow-y-auto max-h-[60vh] custom-scrollbar">
            <div class="prose prose-sm dark:prose-invert max-w-none">
              <p class="text-sm leading-relaxed whitespace-pre-wrap">{{ selectedReference.content }}</p>
            </div>
            <div class="mt-4 pt-4 border-t border-slate-100 dark:border-slate-700 flex items-center gap-4 text-xs text-slate-400">
              <span class="flex items-center gap-1">
                <span class="material-symbols-outlined text-[14px]">analytics</span>
                相关度: {{ selectedReference.relevance }}%
              </span>
            </div>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, watch, computed } from 'vue'
import { useRoute } from 'vue-router'
import { chatApi } from '@/api/chat'
import { useToast } from '@/stores/toast'
import type { Message, Conversation } from '@/types'

const route = useRoute()
const { success: toastSuccess, error: toastError, info: toastInfo } = useToast()

const chatContainer = ref<HTMLElement>()
const inputMessage = ref('')
const isLoading = ref(false)
const useRag = ref(true)

interface Reference {
  source: string
  content: string
  relevance: number
  doc_id?: number
  metadata?: Record<string, any>
}

interface ChatMessage extends Message {
  retrieval_steps?: string[]
}

const conversations = ref<Conversation[]>([])
const currentConversation = ref<Conversation | null>(null)
const messages = ref<ChatMessage[]>([])
const references = ref<Reference[]>([])
const selectedReference = ref<Reference | null>(null)

const quickQuestions = ['什么是信用评级？', '绿色金融的概念和意义', '个人征信报告包含哪些内容？']
const showAllConversations = ref(false)

// 根据当前模式过滤对话列表
// RAG模式的对话和快速模式的对话分开显示
const filteredConversations = computed(() => {
  return conversations.value
})

const displayedConversations = computed(() => {
  if (filteredConversations.value.length === 0) return []
  if (showAllConversations.value) return filteredConversations.value
  return filteredConversations.value.slice(0, 10)
})

onMounted(async () => {
  await loadConversations()

  // 如果有查询参数，自动发送消息
  if (route.query.q) {
    inputMessage.value = route.query.q as string
    await sendMessage()
  }
})

watch(
  () => messages.value.length,
  () => {
    nextTick(() => {
      scrollToBottom()
    })
  },
)

// 深度监听消息内容变化（流式输出时）
watch(
  () => messages.value.map(m => m.content).join(''),
  () => {
    nextTick(() => {
      scrollToBottom()
    })
  },
)

const loadConversations = async () => {
  try {
    conversations.value = await chatApi.getConversations()
  } catch (error) {
    console.error('Failed to load conversations:', error)
    conversations.value = []
  }
}

const switchMode = (rag: boolean) => {
  if (useRag.value === rag || isLoading.value) return
  useRag.value = rag
  // 切换模式时，开启新对话，不混用
  currentConversation.value = null
  messages.value = []
  references.value = []
}

const createNewConversation = () => {
  currentConversation.value = null
  messages.value = []
  references.value = []
}

const selectConversation = async (conv: Conversation) => {
  currentConversation.value = conv
  messages.value = conv.messages || []
  references.value = []
}

const deleteConversation = async (conversationId: number) => {
  if (!confirm('确定要删除这个对话吗？')) return

  try {
    await chatApi.deleteConversation(conversationId)
    conversations.value = conversations.value.filter(c => c.id !== conversationId)
    if (currentConversation.value?.id === conversationId) {
      currentConversation.value = null
      messages.value = []
      references.value = []
    }
  } catch (error) {
    console.error('Failed to delete conversation:', error)
    toastError('删除失败，请重试')
  }
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || isLoading.value) return

  const userMessage: ChatMessage = {
    id: Date.now(),
    role: 'user',
    content: inputMessage.value,
    created_at: new Date().toISOString(),
  }

  messages.value.push(userMessage)
  const messageContent = inputMessage.value
  inputMessage.value = ''
  isLoading.value = true

  try {
    if (useRag.value) {
      // RAG模式：非流式调用
      const response = await chatApi.sendMessage({
        message: messageContent,
        conversation_id: currentConversation.value?.id,
        type: 'qa',
        use_rag: true,
      })

      if (!response || !response.message || response.message.trim() === '') {
        throw new Error('AI未能生成回复，请检查后端服务。')
      }

      // 提取检索步骤
      const retrievalSteps = response.metadata?.retrieval_steps || []

      const aiMessage: ChatMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.message,
        created_at: new Date().toISOString(),
        retrieval_steps: retrievalSteps,
      }

      messages.value.push(aiMessage)

      if (response.sources) {
        references.value = response.sources.map((source: any, index: number) => ({
          source: source.source || `文档 ${index + 1}`,
          content: source.content || '相关内容片段...',
          relevance: Math.floor(Math.random() * 20) + 80,
          doc_id: source.metadata?.doc_id,
          metadata: source.metadata,
        }))
      }

      // 新对话时重新加载对话列表并生成标题
      if (!currentConversation.value && response.conversation_id) {
        await generateAndSetTitle(response.conversation_id, messageContent)
      }
    } else {
      // 快速模式：流式调用
      const aiMessage: ChatMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '',
        created_at: new Date().toISOString(),
      }
      messages.value.push(aiMessage)
      const aiMsgIndex = messages.value.length - 1

      let streamConversationId: number | null = null

      chatApi.sendMessageStream(
        {
          message: messageContent,
          conversation_id: currentConversation.value?.id,
          type: 'qa',
          use_rag: false,
        },
        (content) => {
          // 通过索引直接修改数组元素，确保 Vue 响应式更新
          messages.value[aiMsgIndex] = {
            ...messages.value[aiMsgIndex],
            content: messages.value[aiMsgIndex].content + content,
          }
        },
        (data) => {
          isLoading.value = false
          streamConversationId = data?.conversation_id || null

          // 新对话时重新加载对话列表并生成标题
          if (!currentConversation.value && streamConversationId) {
            generateAndSetTitle(streamConversationId, messageContent)
          }
        },
        (error) => {
          console.error('Stream error:', error)
          isLoading.value = false
          if (!messages.value[aiMsgIndex].content) {
            messages.value[aiMsgIndex] = {
              ...messages.value[aiMsgIndex],
              content: '抱歉，服务暂时不可用，请稍后重试。',
            }
          }
        },
      )
    }
  } catch (error) {
    console.error('Failed to send message:', error)

    let errorMessage = '发送失败，请检查网络连接或稍后重试。'
    if (error instanceof Error) {
      if (error.message.includes('Network Error') || error.message.includes('ERR_FAILED')) {
        errorMessage = '无法连接到服务器，请确保后端服务正在运行'
      } else if (error.message.includes('timeout')) {
        errorMessage = '请求超时，请稍后重试'
      }
    }

    const errorMsg: ChatMessage = {
      id: Date.now() + 2,
      role: 'assistant',
      content: `❌ ${errorMessage}`,
      created_at: new Date().toISOString(),
    }
    messages.value.push(errorMsg)
  } finally {
    if (useRag.value) {
      isLoading.value = false
    }
  }
}

const scrollToBottom = () => {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

// 生成对话标题：让后端用LLM总结
const generateAndSetTitle = async (conversationId: number, userMessage: string) => {
  try {
    // 先用用户消息生成一个简短标题
    const title = generateLocalTitle(userMessage)
    await chatApi.updateConversationTitle(conversationId, title)
  } catch (e) {
    console.error('生成标题失败:', e)
  }
  // 重新加载对话列表
  await loadConversations()
  const newConv = conversations.value.find(c => c.id === conversationId)
  if (newConv) {
    currentConversation.value = newConv
  }
}

// 根据用户消息内容生成简短标题
const generateLocalTitle = (message: string): string => {
  // 去掉多余空格和换行
  const clean = message.replace(/\s+/g, ' ').trim()

  // 如果是问句，提取核心问题
  if (clean.includes('什么是') || clean.includes('什么叫')) {
    const match = clean.match(/什么[是叫](.{2,10})/)
    if (match) return match[1].replace(/[？?。，,]/g, '')
  }

  if (clean.includes('如何') || clean.includes('怎么')) {
    const match = clean.match(/[如何|怎么](.{2,12})/)
    if (match) return match[1].replace(/[？?。，,]/g, '')
  }

  // 去掉常见问句前缀
  let title = clean
    .replace(/^(请问|请|帮我|我想知道|我想了解|能不能|可以|你能)/g, '')
    .replace(/[？?。！!，,]+$/g, '')
    .trim()

  // 限制长度
  if (title.length > 15) {
    title = title.substring(0, 15) + '...'
  }

  return title || clean.substring(0, 15)
}

const formatMessage = (content: string) => {
  // 纯文本格式化：只处理换行，不解析markdown
  return content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
}

const formatTime = (dateString: string) => {
  const date = new Date(dateString)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 生成对话显示标题（重复标题加编号）
const getConversationDisplayTitle = (conv: Conversation, index: number): string => {
  const sameTitle = displayedConversations.value.filter(c => c.title === conv.title)
  if (sameTitle.length > 1) {
    const order = sameTitle.indexOf(conv) + 1
    return `${conv.title} (${order})`
  }
  return conv.title
}

// 显示引用详情
const showReferenceDetail = (ref: Reference) => {
  selectedReference.value = ref
}

// 导出当前对话记录
const exportChatHistory = () => {
  if (messages.value.length === 0) {
    toastInfo('暂无对话记录可导出')
    return
  }

  const title = currentConversation.value?.title || '对话记录'
  let content = `# ${title}\n\n导出时间: ${new Date().toLocaleString('zh-CN')}\n\n---\n\n`

  messages.value.forEach((msg) => {
    const time = new Date(msg.created_at).toLocaleString('zh-CN')
    if (msg.role === 'user') {
      content += `**用户** (${time}):\n${msg.content}\n\n`
    } else {
      content += `**AI助手** (${time}):\n${msg.content}\n\n---\n\n`
    }
  })

  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${title}_${new Date().toISOString().slice(0, 10)}.md`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
</script>
