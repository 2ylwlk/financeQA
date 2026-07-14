// 用户相关类型
export interface User {
  id: number
  username: string
  email: string
  is_active: boolean
  is_admin: boolean
  created_at: string
}

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
}

// 对话相关类型
export interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface Conversation {
  id: number
  title: string
  type: 'qa' | 'concept' | 'analysis'
  created_at: string
  messages: Message[]
}

export interface ChatRequest {
  message: string
  conversation_id?: number | null
  type: 'qa' | 'concept' | 'analysis'
  output_mode?: 'text' | 'table' | 'visual' | 'graph'
  use_rag?: boolean
}

export interface ChatResponse {
  conversation_id: number
  message: string
  sources?: Array<{
    content: string
    metadata: {
      source: string
      [key: string]: any
    }
  }> | null
  metadata?: any | null
  output_mode: string
  status: string
  concept_type?: string
  table_data?: TableData
  chart_data?: ChartData
  graph_data?: GraphData
  validation?: {
    is_financial: boolean
    concepts?: string[]
    reason?: string
  }
  suggestion?: string | null
}

export interface GraphNode {
  id: string
  name: string
  category: number
  symbolSize: number
  itemStyle: { color: string }
  label?: { show?: boolean; fontSize?: number; fontWeight?: string }
}

export interface GraphEdge {
  source: string
  target: string
  label: string
  lineStyle: { color: string; type?: string; width?: number; opacity?: number }
}

export interface GraphData {
  nodes: GraphNode[]
  edges: GraphEdge[]
  categories: Array<{ name: string }>
  comparability_score?: number
  common_ancestors?: string[]
}

export interface ComparisonItem {
  dimension: string
  values: string[]
}

export interface TableData {
  concepts: string[]
  comparison: ComparisonItem[]
  summary: string
  html_report?: string
  recommendations?: Array<{
    title: string
    description: string
  }>
}

export interface CoreFeature {
  title: string
  description: string
}

export interface Characteristic {
  dimension: string
  score: number
  explanation: string
}

export interface RelatedConcept {
  name: string
  relationship: string
}

export interface ProsAndCons {
  advantages?: string[]
  disadvantages?: string[]
}

export interface ChartData {
  conceptName: string
  category: string
  definition: string
  coreFeatures: CoreFeature[]
  characteristics: Characteristic[]
  prosAndCons?: ProsAndCons
  relatedConcepts: RelatedConcept[]
  html_report?: string
  applications?: Array<{
    scenario: string
    description: string
  }>
  risks?: Array<{
    type: string
    level: 'high' | 'medium' | 'low'
    description: string
    mitigation: string
  }>
  examples?: Array<{
    title: string
    description: string
    insight: string
  }>
}

// 流式响应类型
export interface StreamMessage {
  type: 'start' | 'token' | 'end' | 'error'
  conversation_id?: number
  chat_type?: string
  content?: string
  message?: string
  output_mode?: string
  status?: string
}

// 知识库相关类型
export interface KnowledgeDocument {
  id: number
  title: string
  source: string
  doc_type: string
  category?: string
  status?: 'pending' | 'sliced' | 'vectorized'
  content?: string
  vector_ids?: number[]
  chunk_count?: number
  created_at: string
  updated_at?: string
}

// 统计数据类型
export interface SystemStats {
  users: {
    total: number
    active: number
  }
  conversations: number
  knowledge_documents: number
}

// 导出相关类型
export interface ExportRequest {
  data: TableData | ChartData
  export_type: 'excel' | 'html'
  filename?: string
}

export interface ExportResponse {
  success: boolean
  filepath: string
  download_url: string
  message: string
}

// 新闻相关类型
export interface NewsItem {
  id: string | number
  title: string
  content: string
  summary?: string
  source: string
  source_url?: string
  image_url?: string
  category: string
  published_at: string
  view_count?: number
  is_analyzed?: boolean
  tags: string[]
}

export interface NewsAnalysis {
  id: string | number
  news_id: string | number
  summary: string
  concepts: string[]
  policy_goal: string
  market_impact: string
  personal_impact: string
  risk_warning: string
  investment_advice?: string
  sentiment_score?: string
  importance_level?: string
  time_sensitivity?: string
  analysis_content?: string
  knowledge_chain?: KnowledgeChain
  created_at: string
}

// 知识链类型
export interface KnowledgeChainNode {
  id: string
  label: string
  type: 'core' | 'concept' | 'impact' | 'action'
  description: string
}

export interface KnowledgeChainEdge {
  source: string
  target: string
  label: string
}

export interface KnowledgeChainExtension {
  type: 'cause' | 'effect' | 'example' | 'related' | 'tip'
  title: string
  content: string
}

export interface KnowledgeChainItem {
  keyword: string
  definition: string
  context: string
  extensions: KnowledgeChainExtension[]
  related: string[]
}

export interface KnowledgeChain {
  keywords: string[]
  chains: KnowledgeChainItem[]
  // legacy support
  nodes?: KnowledgeChainNode[]
  edges?: KnowledgeChainEdge[]
}

// 学习记录类型
export interface LearningRecord {
  id: number
  type: 'qa' | 'concept' | 'news'
  title: string
  content: string
  created_at: string
}

// 学习清单类型
export interface StudyListItem {
  id: number
  content_id: number
  content_type: string
  title: string
  status: 'pending' | 'in_progress' | 'completed'
  progress: number
  created_at: string
  updated_at: string
}

// 收藏类型
export interface FavoriteItem {
  id: number
  content_id: number
  type: 'qa' | 'concept' | 'news'
  title: string
  content: string
  created_at: string
}

// 学习统计类型
export interface LearningStats {
  questions_count: number
  study_hours: number
  concepts_mastered: number
  favorites_count: number
  weekly_activity: {
    day: string
    hours: number
  }[]
  concept_mastery: {
    category: string
    score: number
  }[]
}
