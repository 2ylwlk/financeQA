<template>
  <div class="min-h-screen bg-background-light dark:bg-background-dark flex items-center justify-center p-4">
    <div class="w-full max-w-md">
      <div class="bg-white dark:bg-navy-900 rounded-2xl shadow-xl p-8 border border-slate-200 dark:border-navy-700">
        <!-- Logo -->
        <div class="flex flex-col items-center mb-8">
          <div class="size-16 flex items-center justify-center bg-primary/10 rounded-2xl mb-4">
            <span class="material-symbols-outlined text-primary text-4xl">account_balance</span>
          </div>
          <h1 class="text-2xl font-bold text-slate-900 dark:text-white">金融智学平台</h1>
          <p class="text-sm text-slate-500 dark:text-slate-400 mt-1">登录您的账户</p>
        </div>

        <!-- Login Form -->
        <form @submit.prevent="handleLogin" class="space-y-6">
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

          <div class="flex items-center justify-between">
            <label class="flex items-center">
              <input v-model="remember" type="checkbox" class="rounded border-slate-300 text-primary focus:ring-primary" />
              <span class="ml-2 text-sm text-slate-600 dark:text-slate-400">记住我</span>
            </label>
            <button @click="showForgotModal = true" type="button" class="text-sm text-primary hover:underline">忘记密码？</button>
          </div>

          <button
            type="submit"
            :disabled="loading"
            class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-3 rounded-xl transition-all shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </form>

        <!-- Register Link -->
        <div class="mt-6 text-center">
          <p class="text-sm text-slate-600 dark:text-slate-400">
            还没有账户？
            <router-link to="/register" class="text-primary font-semibold hover:underline">
              立即注册
            </router-link>
          </p>
        </div>

        <!-- Admin Login -->
        <div class="mt-4 text-center">
          <button
            @click="isAdminLogin = !isAdminLogin"
            class="text-xs text-slate-500 hover:text-primary transition-colors"
          >
            {{ isAdminLogin ? '切换到用户登录' : '管理员登录' }}
          </button>
        </div>

        <!-- Error Message -->
        <div v-if="error" class="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl">
          <p class="text-sm text-red-600 dark:text-red-400">{{ error }}</p>
        </div>
      </div>
    </div>

    <!-- 忘记密码 Modal -->
    <div v-if="showForgotModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" @click.self="closeForgotModal">
      <div class="bg-white dark:bg-navy-900 rounded-2xl shadow-2xl w-full max-w-md p-6">
        <div class="flex items-center justify-between mb-6">
          <h2 class="text-xl font-bold text-slate-900 dark:text-white">找回密码</h2>
          <button @click="closeForgotModal" class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-300">
            <span class="material-symbols-outlined">close</span>
          </button>
        </div>

        <!-- Step 1: 输入邮箱 -->
        <div v-if="resetStep === 1" class="space-y-4">
          <p class="text-sm text-slate-600 dark:text-slate-400">请输入您注册时使用的QQ邮箱地址</p>
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              QQ邮箱
            </label>
            <input
              v-model="resetForm.email"
              type="email"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入QQ邮箱"
            />
          </div>
          <button
            @click="handleSendCode"
            :disabled="sendCodeLoading || countdown > 0"
            class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-3 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ countdown > 0 ? `${countdown}秒后可重新发送` : (sendCodeLoading ? '发送中...' : '发送验证码') }}
          </button>
        </div>

        <!-- Step 2: 输入验证码和新密码 -->
        <div v-else-if="resetStep === 2" class="space-y-4">
          <p class="text-sm text-slate-600 dark:text-slate-400">
            验证码已发送至：{{ resetForm.email }}
          </p>
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              验证码
            </label>
            <input
              v-model="resetForm.code"
              type="text"
              maxlength="6"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入6位验证码"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              新密码
            </label>
            <input
              v-model="resetForm.newPassword"
              type="password"
              required
              minlength="6"
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请输入新密码（至少6位）"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
              确认新密码
            </label>
            <input
              v-model="resetForm.confirmPassword"
              type="password"
              required
              class="w-full px-4 py-3 bg-slate-50 dark:bg-navy-800 border border-slate-200 dark:border-navy-700 rounded-xl focus:ring-2 focus:ring-primary/50 focus:border-primary transition-all outline-none"
              placeholder="请再次输入新密码"
            />
          </div>
          <button
            @click="handleResetPassword"
            :disabled="resetLoading"
            class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-3 rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {{ resetLoading ? '重置中...' : '重置密码' }}
          </button>
          <p class="text-center">
            <button @click="resetStep = 1" class="text-sm text-primary hover:underline">返回重新输入邮箱</button>
          </p>
        </div>

        <!-- Step 3: 成功 -->
        <div v-else-if="resetStep === 3" class="text-center py-8">
          <div class="size-16 mx-auto mb-4 bg-green-100 dark:bg-green-900/30 rounded-full flex items-center justify-center">
            <span class="material-symbols-outlined text-green-600 dark:text-green-400 text-4xl">check_circle</span>
          </div>
          <h3 class="text-xl font-bold text-slate-900 dark:text-white mb-2">密码重置成功</h3>
          <p class="text-slate-600 dark:text-slate-400 mb-6">请使用新密码登录您的账户</p>
          <button
            @click="closeForgotModal"
            class="w-full bg-primary hover:bg-primary/90 text-white font-bold py-3 rounded-xl transition-all"
          >
            返回登录
          </button>
        </div>

        <!-- Error Message -->
        <div v-if="resetError" class="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl">
          <p class="text-sm text-red-600 dark:text-red-400">{{ resetError }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { authApi } from '@/api/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
  username: '',
  password: '',
})

const loading = ref(false)
const error = ref('')
const isAdminLogin = ref(false)
const remember = ref(false)

// 忘记密码弹窗状态
const showForgotModal = ref(false)
const resetStep = ref(1) // 1: 输入邮箱, 2: 输入验证码, 3: 成功
const resetForm = ref({
  email: '',
  code: '',
  newPassword: '',
  confirmPassword: '',
})
const sendCodeLoading = ref(false)
const resetLoading = ref(false)
const resetError = ref('')
const countdown = ref(0)

let countdownTimer: ReturnType<typeof setInterval> | null = null

const handleLogin = async () => {
  loading.value = true
  error.value = ''

  try {
    const loginFn = isAdminLogin.value ? authApi.adminLogin : authApi.login
    const getUserFn = isAdminLogin.value ? authApi.getCurrentAdmin : authApi.getCurrentUser

    const authResponse = await loginFn(form.value)

    // 管理员登录不支持"记住我"，使用 sessionStorage
    const rememberFlag = isAdminLogin.value ? false : remember.value
    authStore.setToken(authResponse.access_token, rememberFlag)
    authStore.setLoginType(isAdminLogin.value ? 'admin' : 'user')

    const user = await getUserFn()
    authStore.setUser(user)

    if (isAdminLogin.value) {
      router.push('/admin/dashboard')
    } else {
      router.push('/dashboard')
    }
  } catch (err: any) {
    error.value = err.response?.data?.detail || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}

const closeForgotModal = () => {
  showForgotModal.value = false
  resetStep.value = 1
  resetForm.value = { email: '', code: '', newPassword: '', confirmPassword: '' }
  resetError.value = ''
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
  }
  countdown.value = 0
}

const handleSendCode = async () => {
  if (!resetForm.value.email) {
    resetError.value = '请输入邮箱地址'
    return
  }
  if (!resetForm.value.email.endsWith('@qq.com')) {
    resetError.value = '请输入QQ邮箱地址'
    return
  }

  sendCodeLoading.value = true
  resetError.value = ''

  try {
    await authApi.sendResetCode(resetForm.value.email)
    resetStep.value = 2
    countdown.value = 60
    countdownTimer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) {
        if (countdownTimer) clearInterval(countdownTimer)
      }
    }, 1000)
  } catch (err: any) {
    resetError.value = err.response?.data?.detail || '发送验证码失败，请稍后重试'
  } finally {
    sendCodeLoading.value = false
  }
}

const handleResetPassword = async () => {
  resetError.value = ''

  if (!resetForm.value.code || resetForm.value.code.length !== 6) {
    resetError.value = '请输入6位验证码'
    return
  }
  if (!resetForm.value.newPassword || resetForm.value.newPassword.length < 6) {
    resetError.value = '密码长度至少6位'
    return
  }
  if (resetForm.value.newPassword !== resetForm.value.confirmPassword) {
    resetError.value = '两次输入的密码不一致'
    return
  }

  resetLoading.value = true

  try {
    await authApi.resetPassword(
      resetForm.value.email,
      resetForm.value.code,
      resetForm.value.newPassword
    )
    resetStep.value = 3
  } catch (err: any) {
    resetError.value = err.response?.data?.detail || '重置密码失败，请稍后重试'
  } finally {
    resetLoading.value = false
  }
}
</script>
