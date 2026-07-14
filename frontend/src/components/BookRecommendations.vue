<template>
  <div class="book-recommendations">
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-xl font-bold text-slate-900 dark:text-white">
        <span class="material-symbols-outlined mr-2">auto_stories</span>
        今日推荐
      </h3>
      <span class="text-xs text-slate-400">每日凌晨刷新</span>
    </div>

    <!-- Book Grid - 2 books -->
    <div class="grid grid-cols-2 gap-6 max-w-xl">
      <div
        v-for="book in displayedBooks"
        :key="book.id"
        class="book-card group relative cursor-pointer"
        @mouseenter="handleHover(book)"
        @mouseleave="handleLeave"
      >
        <!-- Book Cover -->
        <div class="relative aspect-[3/4] rounded-lg overflow-hidden bg-gradient-to-br from-primary/20 to-blue-500/20 dark:from-primary/10 dark:to-blue-500/10 shadow-md group-hover:shadow-lg transition-shadow">
          <img
            v-if="book.coverUrl"
            :src="book.coverUrl"
            :alt="book.title"
            class="w-full h-full object-cover"
            @error="book.coverUrl = ''"
          />
          <div v-else class="w-full h-full flex flex-col items-center justify-center p-2">
            <span class="material-symbols-outlined text-4xl text-primary/60 mb-1">{{ book.icon }}</span>
            <span class="text-xs text-center text-slate-600 dark:text-slate-400 line-clamp-2">{{ book.title }}</span>
          </div>

          <!-- Difficulty Badge -->
          <span class="absolute top-2 right-2 text-[10px] px-1.5 py-0.5 rounded-full bg-white/90 text-slate-700 font-medium">
            {{ book.difficulty }}
          </span>

          <!-- Hover Overlay -->
          <transition name="slide-fade">
            <div
              v-if="hoveredBook && hoveredBook.id === book.id"
              class="absolute inset-0 bg-gradient-to-br from-slate-900/98 to-slate-800/98 backdrop-blur-sm p-4 flex flex-col overflow-hidden"
            >
              <!-- Header with book info -->
              <div class="flex items-start gap-3 pb-3 border-b border-white/10">
                <div class="w-12 h-16 rounded overflow-hidden flex-shrink-0 bg-primary/20">
                  <img
                    v-if="book.coverUrl"
                    :src="book.coverUrl"
                    :alt="book.title"
                    class="w-full h-full object-cover"
                  />
                  <div v-else class="w-full h-full flex items-center justify-center">
                    <span class="material-symbols-outlined text-lg text-primary">{{ book.icon }}</span>
                  </div>
                </div>
                <div class="flex-1 min-w-0">
                  <h4 class="font-bold text-sm text-white line-clamp-2 leading-tight">{{ book.title }}</h4>
                  <p class="text-xs text-white/60 mt-1">{{ book.author }}</p>
                  <span class="inline-block mt-1.5 text-[10px] px-1.5 py-0.5 rounded-full bg-primary/30 text-primary">
                    {{ book.difficulty }}
                  </span>
                </div>
                <button
                  @click.stop="handleLeave"
                  class="p-1 rounded-full hover:bg-white/10 transition-colors"
                >
                  <span class="material-symbols-outlined text-sm text-white/60">close</span>
                </button>
              </div>

              <!-- Tab Navigation -->
              <div class="flex items-center gap-1 mt-3 pb-2 border-b border-white/10">
                <button
                  v-for="tab in tabs"
                  :key="tab.key"
                  @click="activeTab = tab.key"
                  class="px-2.5 py-1 text-[11px] font-medium rounded-full transition-all whitespace-nowrap"
                  :class="activeTab === tab.key
                    ? 'bg-primary text-white'
                    : 'text-white/60 hover:text-white hover:bg-white/10'"
                >
                  {{ tab.label }}
                </button>
              </div>

              <!-- Content Area -->
              <div class="flex-1 overflow-y-auto mt-3 scrollbar-thin">
                <!-- Summary Tab -->
                <div v-if="activeTab === 'summary'" class="space-y-3">
                  <div class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-sm text-primary">auto_stories</span>
                    <span class="text-xs text-primary font-medium">书籍简介</span>
                  </div>
                  <p class="text-xs text-white/90 leading-relaxed whitespace-pre-line">
                    {{ book.summary }}
                  </p>
                </div>

                <!-- Key Points Tab -->
                <div v-else-if="activeTab === 'points'" class="space-y-2">
                  <div class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-sm text-primary">lightbulb</span>
                    <span class="text-xs text-primary font-medium">核心要点</span>
                  </div>
                  <div class="space-y-2">
                    <div
                      v-for="(point, idx) in book.keyPoints"
                      :key="idx"
                      class="p-2 rounded-lg bg-white/5 border border-white/5"
                    >
                      <div class="flex items-start gap-2">
                        <span class="w-5 h-5 rounded-full bg-primary/20 flex items-center justify-center flex-shrink-0 mt-0.5">
                          <span class="text-[10px] text-primary font-bold">{{ idx + 1 }}</span>
                        </span>
                        <p class="text-xs text-white/80 leading-relaxed">{{ point }}</p>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- Suitable For Tab -->
                <div v-else-if="activeTab === 'suitable'" class="space-y-3">
                  <div class="flex items-center gap-2">
                    <span class="material-symbols-outlined text-sm text-primary">group</span>
                    <span class="text-xs text-primary font-medium">适合人群</span>
                  </div>
                  <div class="flex flex-wrap gap-2">
                    <span
                      v-for="(tag, idx) in book.suitableFor"
                      :key="idx"
                      class="px-3 py-1.5 rounded-full bg-gradient-to-r from-primary/20 to-blue-500/20 border border-primary/30 text-xs text-white/90"
                    >
                      {{ tag }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Action Bar -->
              <div class="mt-3 pt-3 border-t border-white/10">
                <div class="flex items-center gap-1">
                  <button
                    @click.stop="toggleFavorite(book)"
                    class="p-2 rounded-full hover:bg-white/10 transition-colors"
                    :title="book.isFavorited ? '取消收藏' : '添加收藏'"
                  >
                    <span class="material-symbols-outlined text-base" :class="book.isFavorited ? 'text-yellow-400' : 'text-white/60'">
                      {{ book.isFavorited ? 'star' : 'star_border' }}
                    </span>
                  </button>
                  <button
                    @click.stop="addToStudyList(book)"
                    class="p-2 rounded-full hover:bg-white/10 transition-colors"
                    title="加入学习清单"
                  >
                    <span class="material-symbols-outlined text-base text-white/60">playlist_add</span>
                  </button>
                </div>
              </div>
            </div>
          </transition>
        </div>

        <!-- Book Info -->
        <div class="mt-2">
          <h4 class="font-bold text-sm text-slate-900 dark:text-white line-clamp-1 group-hover:text-primary transition-colors">
            {{ book.title }}
          </h4>
          <p class="text-xs text-slate-500 line-clamp-1">{{ book.author }}</p>
        </div>
      </div>
    </div>

    <!-- Toast Notification -->
    <transition name="toast">
      <div
        v-if="toast.show"
        class="fixed bottom-6 left-1/2 -translate-x-1/2 px-4 py-2 bg-slate-800 text-white text-sm rounded-full shadow-lg flex items-center gap-2 z-50"
      >
        <span class="material-symbols-outlined text-sm" :class="toast.type === 'success' ? 'text-green-400' : 'text-white/60'">
          {{ toast.type === 'success' ? 'check_circle' : 'info' }}
        </span>
        {{ toast.message }}
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useBooks } from '@/stores/books'
import type { Book } from '@/stores/books'

const { books: allBooks } = useBooks()

const hoveredBook = ref<(Book & { isFavorited: boolean }) | null>(null)
const activeTab = ref('summary')
const toast = ref({ show: false, message: '', type: 'success' })

const tabs = [
  { key: 'summary', label: '简介' },
  { key: 'points', label: '要点' },
  { key: 'suitable', label: '适合人群' },
]

// 每天随机选2本，当天固定
const getDailySeeds = (): number[] => {
  const today = new Date().toDateString()
  const stored = localStorage.getItem('book_daily_date')
  const storedBooks = localStorage.getItem('book_daily_books')

  if (stored === today && storedBooks) {
    return JSON.parse(storedBooks)
  }

  const indices = [...Array(allBooks.value.length).keys()]
  const selected: number[] = []
  for (let i = 0; i < 2; i++) {
    const randIndex = Math.floor(Math.random() * indices.length)
    selected.push(indices.splice(randIndex, 1)[0])
  }

  localStorage.setItem('book_daily_date', today)
  localStorage.setItem('book_daily_books', JSON.stringify(selected))
  return selected
}

const dailyBookIds = ref<number[]>(getDailySeeds())

const displayedBooks = computed(() => {
  return dailyBookIds.value.map(idx => allBooks.value[idx]).filter(Boolean)
})

const showToast = (message: string, type: 'success' | 'info' = 'success') => {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 2500)
}

const handleHover = (book: Book) => {
  hoveredBook.value = book
  activeTab.value = 'summary'
}

const handleLeave = () => {
  hoveredBook.value = null
}

const toggleFavorite = (book: Book) => {
  book.isFavorited = !book.isFavorited
  showToast(book.isFavorited ? `已收藏《${book.title}》` : `已取消收藏《${book.title}》`)
}

const addToStudyList = (book: Book) => {
  try {
    const studyList = JSON.parse(localStorage.getItem('study_list') || '[]')
    const exists = studyList.some((s: any) => s.title === book.title)
    if (exists) {
      showToast('该书籍已在学习清单中', 'info')
      return
    }

    studyList.push({
      id: Date.now(),
      title: book.title,
      content_type: 'book',
      author: book.author,
      status: 'pending',
      progress: 0,
      created_at: new Date().toISOString()
    })

    localStorage.setItem('study_list', JSON.stringify(studyList))
    showToast(`《${book.title}》已加入学习清单`)
  } catch (error) {
    console.error('Failed to add to study list:', error)
    showToast('添加失败', 'info')
  }
}

onMounted(() => {
  dailyBookIds.value = getDailySeeds()
})
</script>

<style scoped>
.book-card {
  @apply transition-transform hover:scale-105;
}

.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.slide-fade-enter-active {
  transition: all 0.25s ease-out;
}

.slide-fade-leave-active {
  transition: all 0.15s ease-in;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  transform: translateY(10px);
  opacity: 0;
}

.scrollbar-thin::-webkit-scrollbar {
  width: 4px;
}

.scrollbar-thin::-webkit-scrollbar-track {
  background: transparent;
}

.scrollbar-thin::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
}

.scrollbar-thin::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.3);
}

.toast-enter-active {
  transition: all 0.3s ease-out;
}

.toast-leave-active {
  transition: all 0.2s ease-in;
}

.toast-enter-from,
.toast-leave-to {
  transform: translateY(20px);
  opacity: 0;
}
</style>
