import request from '@/utils/request'
import type { LoginRequest, RegisterRequest, AuthResponse, User } from '@/types'

export const authApi = {
  // 用户登录
  login(data: LoginRequest) {
    return request.post<any, AuthResponse>('/api/user/auth/login', data)
  },

  // 用户注册
  register(data: RegisterRequest) {
    return request.post<any, User>('/api/user/auth/register', data)
  },

  // 获取当前用户信息
  getCurrentUser() {
    return request.get<any, User>('/api/user/auth/me')
  },

  // 管理员登录
  adminLogin(data: LoginRequest) {
    return request.post<any, AuthResponse>('/api/admin/auth/login', data)
  },

  // 获取当前管理员信息
  getCurrentAdmin() {
    return request.get<any, User>('/api/admin/auth/me')
  },

  // 发送密码重置验证码
  sendResetCode(email: string) {
    return request.post<any, { success: boolean; message: string }>('/api/user/auth/send-reset-code', { email })
  },

  // 验证重置验证码
  verifyResetCode(email: string, code: string) {
    return request.post<any, { valid: boolean; message: string }>('/api/user/auth/verify-reset-code', { email, code })
  },

  // 重置密码
  resetPassword(email: string, code: string, newPassword: string) {
    return request.post<any, { success: boolean; message: string }>('/api/user/auth/reset-password', {
      email,
      code,
      new_password: newPassword,
    })
  },
}
