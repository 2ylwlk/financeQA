import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User } from '@/types'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem('token'))
  // 从 localStorage 恢复 user 数据
  const storedUser = localStorage.getItem('user')
  const user = ref<User | null>(storedUser ? JSON.parse(storedUser) : null)
  // 标记当前登录类型：'user' | 'admin' | null
  const loginType = ref<'user' | 'admin' | null>(localStorage.getItem('loginType') as 'user' | 'admin' | null)

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin || false)

  function setToken(newToken: string, remember: boolean = true) {
    token.value = newToken
    if (remember) {
      localStorage.setItem('token', newToken)
    } else {
      sessionStorage.setItem('token', newToken)
      localStorage.removeItem('token')
    }
  }

  function setLoginType(type: 'user' | 'admin' | null) {
    loginType.value = type
    if (type) {
      localStorage.setItem('loginType', type)
    } else {
      localStorage.removeItem('loginType')
    }
  }

  function setUser(newUser: User) {
    user.value = newUser
    // 同时持久化到 localStorage
    localStorage.setItem('user', JSON.stringify(newUser))
  }

  function logout() {
    token.value = null
    user.value = null
    loginType.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('loginType')
    localStorage.removeItem('user')
    sessionStorage.removeItem('token')
  }

  // 获取token（兼容sessionStorage）
  function getToken() {
    return localStorage.getItem('token') || sessionStorage.getItem('token')
  }

  return {
    token,
    user,
    loginType,
    isAuthenticated,
    isAdmin,
    setToken,
    setLoginType,
    setUser,
    logout,
    getToken,
  }
})
