<template>
  <div class="p-8">
    <section>
      <div class="flex items-center justify-between mb-6">
        <div class="flex items-center gap-3">
          <span class="material-symbols-outlined text-primary text-3xl">group</span>
          <h3 class="text-xl font-bold">用户管理</h3>
        </div>
        <div class="flex gap-2">
          <button
            @click="showFilterDialog = true"
            class="px-4 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl text-sm font-semibold hover:bg-slate-50 transition-colors flex items-center gap-2"
          >
            <span class="material-symbols-outlined text-sm">filter_list</span>
            筛选
          </button>
          <button
            @click="exportToCSV"
            class="px-4 py-2 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl text-sm font-semibold hover:bg-slate-50 transition-colors flex items-center gap-2"
          >
            <span class="material-symbols-outlined text-sm">download</span>
            导出 CSV
          </button>
        </div>
      </div>

      <div class="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 overflow-hidden">
        <div class="overflow-x-auto">
          <table class="w-full text-left">
            <thead class="bg-slate-50 dark:bg-slate-900/50 border-b border-slate-200 dark:border-slate-700">
              <tr>
                <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-wider">用户名</th>
                <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-wider">邮箱</th>
                <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-wider">注册日期</th>
                <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-wider">状态</th>
                <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-wider text-right">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-200 dark:divide-slate-700">
              <tr v-for="user in filteredUsers" :key="user.id" class="hover:bg-slate-50/50 dark:hover:bg-slate-700/20 transition-colors">
                <td class="px-6 py-4">
                  <div class="flex items-center gap-3">
                    <div class="size-8 rounded-full bg-slate-200 flex items-center justify-center font-bold text-xs">
                      {{ user.username.charAt(0).toUpperCase() }}
                    </div>
                    <span class="font-medium">{{ user.username }}</span>
                  </div>
                </td>
                <td class="px-6 py-4 text-sm text-slate-500">{{ user.email }}</td>
                <td class="px-6 py-4 text-sm text-slate-500">{{ formatDate(user.created_at) }}</td>
                <td class="px-6 py-4">
                  <span
                    class="px-2.5 py-1 text-xs font-bold rounded-full"
                    :class="user.is_active ? 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400' : 'bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400'"
                  >
                    {{ user.is_active ? '激活' : '已禁用' }}
                  </span>
                </td>
                <td class="px-6 py-4 text-right">
                  <div class="flex items-center justify-end gap-2">
                    <button
                      @click="toggleUserStatus(user)"
                      class="p-1.5 rounded-lg text-slate-500 transition-colors"
                      :class="user.is_active ? 'hover:bg-red-50 dark:hover:bg-red-900/20 hover:text-red-500' : 'hover:bg-emerald-50 dark:hover:bg-emerald-900/20 hover:text-emerald-500'"
                      :title="user.is_active ? '禁用用户' : '启用用户'"
                    >
                      <span class="material-symbols-outlined text-xl">
                        {{ user.is_active ? 'block' : 'check_circle' }}
                      </span>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="px-6 py-4 bg-slate-50 dark:bg-slate-900/50 border-t border-slate-200 dark:border-slate-700 flex items-center justify-between">
          <p class="text-sm text-slate-500">显示 {{ filteredUsers.length }} 名用户</p>
          <div class="flex gap-2">
            <button class="p-2 border border-slate-200 dark:border-slate-700 rounded-lg hover:bg-white dark:hover:bg-slate-800 transition-colors disabled:opacity-50" disabled>
              <span class="material-symbols-outlined text-sm">chevron_left</span>
            </button>
            <button class="p-2 border border-slate-200 dark:border-slate-700 rounded-lg hover:bg-white dark:hover:bg-slate-800 transition-colors">
              <span class="material-symbols-outlined text-sm">chevron_right</span>
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Filter Dialog -->
    <div v-if="showFilterDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showFilterDialog = false">
      <div class="bg-white dark:bg-slate-800 rounded-2xl p-8 max-w-md w-full mx-4">
        <h3 class="text-2xl font-bold mb-6">筛选用户</h3>

        <div class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              用户状态
            </label>
            <select
              v-model="filterStatus"
              class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
            >
              <option value="all">全部</option>
              <option value="active">激活</option>
              <option value="inactive">已禁用</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              搜索用户名或邮箱
            </label>
            <input
              v-model="filterSearch"
              type="text"
              class="w-full px-4 py-3 bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="输入关键词"
            />
          </div>
        </div>

        <div class="flex gap-3 mt-6">
          <button
            @click="resetFilter"
            class="flex-1 py-3 bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-bold rounded-xl hover:bg-slate-200 dark:hover:bg-slate-600 transition-all"
          >
            重置
          </button>
          <button
            @click="applyFilter"
            class="flex-1 py-3 bg-primary hover:bg-primary/90 text-white font-bold rounded-xl transition-all"
          >
            应用
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import type { User } from '@/types'

const users = ref<User[]>([])
const showFilterDialog = ref(false)
const filterStatus = ref('all')
const filterSearch = ref('')

const filteredUsers = computed(() => {
  let result = users.value

  // Filter by status
  if (filterStatus.value === 'active') {
    result = result.filter(u => u.is_active)
  } else if (filterStatus.value === 'inactive') {
    result = result.filter(u => !u.is_active)
  }

  // Filter by search
  if (filterSearch.value.trim()) {
    const search = filterSearch.value.toLowerCase()
    result = result.filter(u =>
      u.username.toLowerCase().includes(search) ||
      u.email.toLowerCase().includes(search)
    )
  }

  return result
})

onMounted(async () => {
  await loadUsers()
})

const loadUsers = async () => {
  try {
    users.value = await adminApi.users.getList()
  } catch (error) {
    console.error('Failed to load users:', error)
  }
}

const toggleUserStatus = async (user: User) => {
  const action = user.is_active ? '禁用' : '启用'
  if (!confirm(`确定要${action}用户 ${user.username} 吗？`)) return

  try {
    await adminApi.users.updateStatus(user.id, !user.is_active)
    await loadUsers()
  } catch (error) {
    console.error('Failed to update user status:', error)
    alert('操作失败，请重试')
  }
}

const applyFilter = () => {
  showFilterDialog.value = false
}

const resetFilter = () => {
  filterStatus.value = 'all'
  filterSearch.value = ''
}

const exportToCSV = () => {
  const headers = ['用户名', '邮箱', '注册日期', '状态', '管理员']
  const rows = filteredUsers.value.map(user => [
    user.username,
    user.email,
    formatDate(user.created_at),
    user.is_active ? '激活' : '已禁用',
    user.is_admin ? '是' : '否'
  ])

  let csvContent = '\uFEFF' // UTF-8 BOM
  csvContent += headers.join(',') + '\n'
  rows.forEach(row => {
    csvContent += row.map(cell => `"${cell}"`).join(',') + '\n'
  })

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `用户列表_${new Date().toISOString().split('T')[0]}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

const formatDate = (dateString: string) => {
  return new Date(dateString).toLocaleDateString('zh-CN')
}
</script>
