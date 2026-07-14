<template>
  <div class="min-h-screen bg-background-light dark:bg-background-dark flex items-center justify-center p-4">
    <div class="w-full max-w-md">
      <div class="bg-white dark:bg-navy-900 rounded-2xl shadow-xl p-8 border border-slate-200 dark:border-navy-700">
        <div class="flex flex-col items-center mb-8">
          <div class="size-16 flex items-center justify-center bg-primary/10 rounded-2xl mb-4">
            <span class="material-symbols-outlined text-primary text-4xl">account_balance</span>
          </div>
          <h1 class="text-2xl font-bold text-slate-900 dark:text-white">金融智学平台</h1>
          <p class="text-sm text-slate-500 dark:text-slate-400 mt-1">创建新账户</p>
        </div>

        <form @submit.prevent="handleRegister" class="space-y-6">
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              用户名
            </label>
            <input
              v-model="form.username"
              type="text"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入用户名"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              QQ邮箱
            </label>
            <input
              v-model="form.email"
              type="email"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入QQ邮箱"
            />
            <p class="mt-1 text-xs text-slate-500 dark:text-slate-400">请使用QQ邮箱注册，如：example@qq.com</p>
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              密码
            </label>
            <input
              v-model="form.password"
              type="password"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入密码"
            />
          </div>

          <button
            type="submit"
            :disabled="loading"
            class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-3 rounded-xl transition-all shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ loading ? '注册中...' : '注册' }}
          </button>
        </form>

        <div class="mt-6 text-center">
          <p class="text-sm text-slate-600 dark:text-slate-400">
            已有账户？
            <router-link to="/login" class="text-primary font-semibold hover:underline">
              立即登录
            </router-link>
          </p>
        </div>

        <div v-if="error" class="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl">
          <p class="text-sm text-red-600 dark:text-red-400">{{ error }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { authApi } from '@/api/auth'

const router = useRouter()

const form = ref({
  username: '',
  email: '',
  password: '',
})

const loading = ref(false)
const error = ref('')

const handleRegister = async () => {
  loading.value = true
  error.value = ''

  // 前端验证QQ邮箱
  if (!form.value.email.endsWith('@qq.com')) {
    error.value = '请使用QQ邮箱注册'
    loading.value = false
    return
  }

  try {
    await authApi.register(form.value)
    alert('注册成功！请使用账号密码登录。')
    router.push('/login')
  } catch (err: any) {
    error.value = err.response?.data?.detail || '注册失败，请重试'
  } finally {
    loading.value = false
  }
}
</script>
