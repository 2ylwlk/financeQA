import request from '@/utils/request'
import type { NewsItem, NewsAnalysis } from '@/types'

export interface NewsListParams {
  category?: string
  skip?: number
  limit?: number
}

export interface NewsSearchResult {
  id?: number
  title: string
  content: string
  summary?: string
  source?: string
  published_at: string
  is_local: boolean
  url?: string
}

export interface ShareRequest {
  share_type: 'link' | 'pdf' | 'image'
}

export interface ShareResponse {
  success: boolean
  message: string
  share_url: string
}

export interface FavoriteResponse {
  success: boolean
  message: string
  favorite_id?: number
}

export interface AnalysisResponse {
  success: boolean
  message: string
  analysis: {
    summary: string
    concepts: string[]
    policy_goal: string
    market_impact: string
    personal_impact: string
    risk_warning: string
    investment_advice: string
    sentiment_score: string
    importance_level: string
    time_sensitivity: string
    knowledge_chain?: {
      keywords: string[]
      chains: Array<{
        keyword: string
        definition: string
        context: string
        extensions: Array<{ type: string; title: string; content: string }>
        related: string[]
      }>
    }
  }
  pdf_path: string
  download_url: string
}

export const newsApi = {
  // 获取最新新闻
  getLatestNews(category: string = 'policy', limit: number = 20) {
    return request.get<any, NewsSearchResult[]>('/api/user/news/latest', {
      params: { category, limit }
    })
  },

  // 搜索新闻
  searchNews(query: string, category: string = 'policy', limit: number = 10) {
    return request.get<any, NewsSearchResult[]>('/api/user/news/search', {
      params: { query, category, limit }
    })
  },

  // AI分析新闻
  analyzeNews(title: string, content: string, source?: string, url?: string) {
    return request.post<any, AnalysisResponse>('/api/user/news/analyze', {
      title,
      content,
      source,
      url
    })
  },

  // 收藏新闻
  favoriteNews(newsId: number, title: string, content: string, source?: string, url?: string) {
    return request.post<any, FavoriteResponse>(`/api/user/news/favorite/${newsId}`, {
      title,
      content,
      source,
      url
    })
  },

  // 取消收藏
  unfavoriteNews(newsId: number) {
    return request.delete<any, FavoriteResponse>(`/api/user/news/favorite/${newsId}`)
  },

  // 获取收藏列表
  getFavorites() {
    return request.get<any, Array<{
      id: number
      news_id: string
      title: string
      content: string
      source: string
      url: string
      created_at: string
    }>>('/api/user/news/favorites')
  },

  // 分享新闻
  shareNews(newsId: number, title: string, shareType: string = 'link') {
    return request.post<any, ShareResponse>('/api/user/news/share', {
      news_id: newsId,
      title,
      share_type: shareType
    })
  },

  // 下载报告
  downloadReport(filename: string) {
    return `/api/user/news/download/${filename}`
  },

  // 获取新闻分类
  getCategories() {
    return request.get<any, { categories: Array<{ key: string; name: string }> }>('/api/user/news/categories')
  },

  // 获取新闻来源
  getSources() {
    return request.get<any, { sources: Array<{ key: string; name: string }> }>('/api/user/news/sources')
  },

  // 兼容旧接口的方法
  getNewsList(params?: NewsListParams) {
    return this.getLatestNews(params?.category || 'policy', params?.limit || 20).then(results => ({
      results: results.map(item => ({
        id: item.id || Math.random().toString(),
        title: item.title,
        content: item.content,
        summary: item.summary,
        source: item.source,
        published_at: item.published_at,
        category: params?.category || 'policy',
        url: item.url
      })),
      total: results.length,
      category: params?.category || 'policy'
    }))
  },

  refreshNews(category: string = 'policy') {
    // 刷新新闻实际上就是重新获取最新新闻
    return this.getLatestNews(category).then(() => ({
      message: '新闻已刷新',
      category,
      sources: ['新华财经', '人民网财经', '央行', '证监会'],
      timestamp: new Date().toISOString()
    }))
  }
}
