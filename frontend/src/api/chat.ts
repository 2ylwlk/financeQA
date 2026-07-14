import request from '@/utils/request'
import type {
  ChatRequest,
  ChatResponse,
  Conversation,
  ExportRequest,
  ExportResponse,
} from '@/types'

export const chatApi = {
  // 发送聊天消息（非流式）
  sendMessage(data: ChatRequest) {
    return request.post<any, ChatResponse>('/api/user/chat/', data)
  },

  // 发送聊天消息（流式）
  sendMessageStream(
    data: ChatRequest,
    onChunk: (content: string) => void,
    onDone: (data: any) => void,
    onError: (error: string) => void,
  ) {
    const token = localStorage.getItem('token') || sessionStorage.getItem('token')
    const baseURL = import.meta.env.VITE_API_BASE_URL || ''

    fetch(`${baseURL}/api/user/chat/`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    })
      .then((response) => {
        if (!response.ok) {
          throw new Error('Network response was not ok')
        }

        const reader = response.body?.getReader()
        const decoder = new TextDecoder()

        function read() {
          reader
            ?.read()
            .then(({ done, value }) => {
              if (done) return

              const text = decoder.decode(value)
              const lines = text.split('\n')

              for (const line of lines) {
                if (line.startsWith('data: ')) {
                  try {
                    const data = JSON.parse(line.slice(6))

                    // 更新：token 替代 content，end 替代 done
                    if (data.type === 'token') {
                      onChunk(data.content)
                    } else if (data.type === 'start') {
                      // 流式开始，可以在这里初始化
                      console.log('Stream started:', data.conversation_id)
                    } else if (data.type === 'end') {
                      onDone(data)
                    } else if (data.type === 'error') {
                      onError(data.message)
                    }
                  } catch (e) {
                    console.error('Parse error:', e)
                  }
                }
              }

              read()
            })
            .catch((error) => {
              onError(error.message)
            })
        }

        read()
      })
      .catch((error) => {
        onError(error.message)
      })
  },

  // 获取对话列表
  getConversations() {
    return request.get<any, Conversation[]>('/api/user/chat/conversations')
  },

  // 获取单个对话详情
  getConversation(conversationId: number) {
    return request.get<any, Conversation>(`/api/user/chat/conversations/${conversationId}`)
  },

  // 更新对话标题
  updateConversationTitle(conversationId: number, title: string) {
    return request.put<any, { message: string; conversation_id: number; title: string }>(
      `/api/user/chat/conversations/${conversationId}/title`,
      null,
      { params: { title } }
    )
  },

  // 删除对话
  deleteConversation(conversationId: number) {
    return request.delete<any, { message: string }>(
      `/api/user/chat/conversations/${conversationId}`
    )
  },

  // 导出报告
  exportReport(data: ExportRequest) {
    return request.post<any, ExportResponse>('/api/user/chat/export', data)
  },

  // 下载导出文件
  getDownloadUrl(filename: string) {
    const baseURL = import.meta.env.VITE_API_BASE_URL || ''
    return `${baseURL}/api/user/chat/download/${filename}`
  },
}
