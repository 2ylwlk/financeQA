import request from '@/utils/request'
import type { User, KnowledgeDocument, SystemStats } from '@/types'

export const adminApi = {
  // 知识库管理
  knowledge: {
    // 上传知识文档
    upload(file: File, title?: string, category?: string) {
      const formData = new FormData()
      formData.append('file', file)
      if (title) {
        formData.append('title', title)
      }
      if (category) {
        formData.append('category', category)
      }

      return request.post('/api/admin/knowledge/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
    },

    // 获取知识库列表
    getList(category?: string) {
      return request.get<any, KnowledgeDocument[]>('/api/admin/knowledge', {
        params: {
          limit: 500,
          ...(category && category !== 'all' ? { category } : {}),
        },
      })
    },

    // 删除知识文档
    delete(docId: number) {
      return request.delete(`/api/admin/knowledge/${docId}`)
    },

    // 测试搜索
    search(query: string, k: number = 4) {
      return request.get('/api/admin/knowledge/search', {
        params: { q: query, k },
      })
    },

    // 获取分类列表
    getCategories() {
      return request.get<any, { categories: Array<{ key: string; name: string }> }>('/api/admin/knowledge/categories')
    },

    // 更新文档分类
    updateCategory(docId: number, category: string) {
      return request.put(`/api/admin/knowledge/${docId}/category`, null, {
        params: { category },
      })
    },
  },

  // 用户管理
  users: {
    // 获取用户列表
    getList(skip: number = 0, limit: number = 100) {
      return request.get<any, User[]>('/api/admin/users', {
        params: { skip, limit },
      })
    },

    // 修改用户状态
    updateStatus(userId: number, isActive: boolean) {
      return request.put(`/api/admin/users/${userId}/status`, null, {
        params: { is_active: isActive },
      })
    },
  },

  // 系统统计
  getStats() {
    return request.get<any, SystemStats>('/api/admin/stats')
  },
}
