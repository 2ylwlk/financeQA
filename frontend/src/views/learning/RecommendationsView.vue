<template>
  <div class="p-8 max-w-4xl mx-auto">
    <!-- Header -->
    <div class="flex items-center justify-between mb-8">
      <div>
        <h1 class="text-3xl font-black text-slate-900 dark:text-white flex items-center gap-3">
          <span class="material-symbols-outlined text-primary text-3xl">auto_stories</span>
          书籍推荐
        </h1>
        <p class="text-slate-500 mt-2">管理你的金融书籍阅读清单</p>
      </div>
      <button
        @click="openAddModal"
        class="px-4 py-2.5 bg-primary text-white font-bold rounded-xl hover:bg-primary/90 transition-all flex items-center gap-2"
      >
        <span class="material-symbols-outlined text-lg">add</span>
        添加书籍
      </button>
    </div>

    <!-- Search -->
    <div class="mb-6">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="搜索书籍..."
        class="w-full px-4 py-3 border border-slate-200 dark:border-navy-700 rounded-xl bg-white dark:bg-navy-900 text-sm focus:border-primary focus:ring-2 focus:ring-primary/10 outline-none transition-all"
      />
    </div>

    <!-- Book List -->
    <div v-if="filteredBooks.length > 0" class="space-y-3">
      <div
        v-for="book in filteredBooks"
        :key="book.id"
        class="flex items-center gap-4 p-5 bg-white dark:bg-navy-900 rounded-xl border border-slate-200 dark:border-navy-700 group hover:border-primary/30 transition-all"
      >
        <!-- Unified Icon -->
        <div class="w-10 h-10 rounded-xl bg-primary/10 flex items-center justify-center flex-shrink-0">
          <span class="material-symbols-outlined text-primary text-xl">menu_book</span>
        </div>

        <!-- Info -->
        <div class="flex-1 min-w-0">
          <h3 class="font-bold text-sm text-slate-900 dark:text-white">{{ book.title }}</h3>
          <p class="text-xs text-slate-500 mt-0.5">{{ book.author }} · {{ book.difficulty }}</p>
          <p v-if="book.summary" class="text-xs text-slate-400 mt-1 line-clamp-1">{{ book.summary }}</p>
        </div>

        <!-- Difficulty Tag -->
        <span class="text-[10px] font-bold px-2 py-1 rounded-full flex-shrink-0"
          :class="book.difficulty === '入门' ? 'bg-green-100 text-green-700' : book.difficulty === '中级' ? 'bg-blue-100 text-blue-700' : 'bg-purple-100 text-purple-700'"
        >
          {{ book.difficulty }}
        </span>

        <!-- Actions -->
        <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-all">
          <button @click="openEditModal(book)" class="p-2 text-slate-400 hover:text-primary rounded-lg hover:bg-primary/5 transition-all" title="编辑">
            <span class="material-symbols-outlined text-lg">edit</span>
          </button>
          <button @click="handleRemoveBook(book.id)" class="p-2 text-slate-400 hover:text-red-500 rounded-lg hover:bg-red-50 transition-all" title="删除">
            <span class="material-symbols-outlined text-lg">delete</span>
          </button>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="text-center py-16">
      <span class="material-symbols-outlined text-5xl text-slate-300 mb-3">menu_book</span>
      <p class="text-slate-400">{{ searchQuery ? '没有找到匹配的书籍' : '暂无书籍，点击右上角添加' }}</p>
    </div>

    <!-- Add/Edit Modal -->
    <Teleport to="body">
      <div v-if="showModal" class="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4" @click.self="closeModal">
        <div class="bg-white dark:bg-navy-900 rounded-2xl shadow-xl w-full max-w-md p-6">
          <h3 class="text-lg font-bold text-slate-900 dark:text-white mb-4">
            {{ editingBook ? '编辑书籍' : '添加书籍' }}
          </h3>
          <div class="space-y-4">
            <div>
              <label class="block text-xs font-bold text-slate-500 mb-1">书名 *</label>
              <input v-model="bookForm.title" type="text" class="w-full px-3 py-2.5 border border-slate-200 dark:border-navy-700 rounded-lg text-sm focus:border-primary outline-none" placeholder="输入书名" />
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-500 mb-1">作者</label>
              <input v-model="bookForm.author" type="text" class="w-full px-3 py-2.5 border border-slate-200 dark:border-navy-700 rounded-lg text-sm focus:border-primary outline-none" placeholder="输入作者" />
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-500 mb-1">难度</label>
              <select v-model="bookForm.difficulty" class="w-full px-3 py-2.5 border border-slate-200 dark:border-navy-700 rounded-lg text-sm focus:border-primary outline-none">
                <option value="入门">入门</option>
                <option value="中级">中级</option>
                <option value="进阶">进阶</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-500 mb-1">简介</label>
              <textarea v-model="bookForm.summary" rows="3" class="w-full px-3 py-2.5 border border-slate-200 dark:border-navy-700 rounded-lg text-sm focus:border-primary outline-none resize-none" placeholder="简要描述这本书"></textarea>
            </div>
          </div>
          <div class="flex justify-end gap-3 mt-6">
            <button @click="closeModal" class="px-4 py-2 text-sm font-medium text-slate-500 hover:text-slate-700 transition-colors">取消</button>
            <button @click="saveBook" :disabled="!bookForm.title.trim()" class="px-5 py-2 bg-primary text-white text-sm font-bold rounded-lg hover:bg-primary/90 transition-all disabled:opacity-50 disabled:cursor-not-allowed">
              {{ editingBook ? '保存' : '添加' }}
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useBooks } from '@/stores/books'
import type { Book } from '@/stores/books'
import { useToast } from '@/stores/toast'

const { books, addBook, updateBook, removeBook: deleteBook } = useBooks()
const { success: toastSuccess } = useToast()

const searchQuery = ref('')
const showModal = ref(false)
const editingBook = ref<Book | null>(null)
const bookForm = ref({ title: '', author: '', difficulty: '入门', summary: '', keyPoints: [] as string[], suitableFor: [] as string[] })

const filteredBooks = computed(() => {
  if (!searchQuery.value.trim()) return books.value
  const q = searchQuery.value.toLowerCase()
  return books.value.filter(b =>
    b.title.toLowerCase().includes(q) ||
    b.author.toLowerCase().includes(q) ||
    b.difficulty.includes(q)
  )
})

const openAddModal = () => {
  editingBook.value = null
  bookForm.value = { title: '', author: '', difficulty: '入门', summary: '', keyPoints: [], suitableFor: [] }
  showModal.value = true
}

const openEditModal = (book: Book) => {
  editingBook.value = book
  bookForm.value = { title: book.title, author: book.author, difficulty: book.difficulty, summary: book.summary, keyPoints: [...(book.keyPoints || [])], suitableFor: [...(book.suitableFor || [])] }
  showModal.value = true
}

const closeModal = () => {
  showModal.value = false
  editingBook.value = null
}

const saveBook = () => {
  if (!bookForm.value.title.trim()) return

  if (editingBook.value) {
    updateBook(editingBook.value.id, { ...bookForm.value, icon: 'menu_book' })
    toastSuccess('已更新')
  } else {
    addBook({ ...bookForm.value, icon: 'menu_book' })
    toastSuccess('已添加')
  }
  closeModal()
}

const handleRemoveBook = (id: number) => {
  deleteBook(id)
  toastSuccess('已删除')
}
</script>
