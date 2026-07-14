import request from '@/utils/request'
import type {
  LearningRecord,
  StudyListItem,
  FavoriteItem,
  LearningStats,
} from '@/types'

export const learningApi = {
  // ==================== 学习记录 ====================
  // 获取学习记录列表
  getLearningRecords(type?: 'qa' | 'concept' | 'news') {
    return request.get<any, LearningRecord[]>('/api/user/learning/records', {
      params: type ? { type } : undefined,
    })
  },

  // 创建学习记录
  createLearningRecord(data: {
    type: 'qa' | 'concept' | 'news'
    title: string
    content?: string
    source_id?: number
    source_type?: string
  }) {
    return request.post<any, LearningRecord>('/api/user/learning/records', data)
  },

  // ==================== 学习清单 ====================
  // 获取学习清单
  getStudyList(status?: 'pending' | 'in_progress' | 'completed') {
    return request.get<any, StudyListItem[]>('/api/user/learning/list', {
      params: status ? { status } : undefined,
    })
  },

  // 添加学习项
  addToStudyList(data: {
    content_id: number
    content_type: string
    title: string
    status?: 'pending' | 'in_progress' | 'completed'
    progress?: number
  }) {
    return request.post<any, StudyListItem>('/api/user/learning/list', data)
  },

  // 更新学习项状态
  updateStudyItemStatus(
    id: number,
    data: {
      status?: 'pending' | 'in_progress' | 'completed'
      progress?: number
    },
  ) {
    return request.put<any, StudyListItem>(`/api/user/learning/list/${id}/status`, data)
  },

  // 删除学习项
  removeFromStudyList(id: number) {
    return request.delete<any, { message: string }>(`/api/user/learning/list/${id}`)
  },

  // ==================== 收藏 ====================
  // 获取收藏列表
  getFavorites(type?: 'qa' | 'concept' | 'news') {
    return request.get<any, FavoriteItem[]>('/api/user/learning/favorites', {
      params: type ? { type } : undefined,
    })
  },

  // 添加收藏
  addFavorite(data: {
    content_id: number
    content_type: 'qa' | 'concept' | 'news'
    title: string
    content?: string
  }) {
    return request.post<any, FavoriteItem>('/api/user/learning/favorites', data)
  },

  // 取消收藏
  removeFavorite(id: number) {
    return request.delete<any, { message: string }>(`/api/user/learning/favorites/${id}`)
  },

  // ==================== 用户统计 ====================
  // 获取用户统计
  getUserStats() {
    return request.get<any, LearningStats>('/api/user/learning/stats/dashboard')
  },

  // ==================== 学习推荐 ====================
  // 获取学习推荐
  getRecommendations(limit: number = 10) {
    return request.get<any, { recommendations: any[] }>(`/api/user/learning/recommendations?limit=${limit}`)
  },

  // 获取学习路径
  getLearningPath(concept: string) {
    return request.get<any, { path: any[], target_concept: string }>(`/api/user/learning/learning-path/${encodeURIComponent(concept)}`)
  },

  // ==================== 成就系统 ====================
  // 获取用户成就
  getUserAchievements() {
    return request.get<any, any[]>('/api/user/learning/achievements/user')
  },

  // 获取所有成就
  getAllAchievements() {
    return request.get<any, any[]>('/api/user/learning/achievements')
  },

  // 标记成就为已查看
  markAchievementViewed(achievementId: number) {
    return request.put<any, { message: string }>(`/api/user/learning/achievements/${achievementId}/view`)
  },

  // 获取学习连续天数
  getLearningStreak() {
    return request.get<any, { current_streak: number, longest_streak: number }>('/api/user/learning/streak')
  },

  // ==================== 学习提醒 ====================
  // 获取学习提醒
  getReminders() {
    return request.get<any, { reminders: any[] }>('/api/user/learning/reminders')
  },

  // 标记提醒为已读
  markReminderRead(reminderType: string) {
    return request.post<any, { success: boolean }>(`/api/user/learning/reminders/${reminderType}/read`)
  },

  // ==================== 导出 ====================
  // 导出数据
  exportData(data: {
    type: string
    comparison?: any[]
    concepts?: string[]
    summary?: string
    export_type: 'excel' | 'html'
    filename?: string
  }) {
    return request.post<any, { success: boolean; filename: string; download_url: string }>(
      '/api/user/learning/export',
      data,
    )
  },
}
