import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Conversation, Message } from '@/types'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<Conversation[]>([])
  const currentConversation = ref<Conversation | null>(null)
  const isStreaming = ref(false)

  function setConversations(newConversations: Conversation[]) {
    conversations.value = newConversations
  }

  function setCurrentConversation(conversation: Conversation | null) {
    currentConversation.value = conversation
  }

  function addMessage(message: Message) {
    if (currentConversation.value) {
      currentConversation.value.messages.push(message)
    }
  }

  function updateLastMessage(content: string) {
    if (currentConversation.value && currentConversation.value.messages.length > 0) {
      const lastMessage = currentConversation.value.messages[currentConversation.value.messages.length - 1]
      lastMessage.content = content
    }
  }

  function setStreaming(streaming: boolean) {
    isStreaming.value = streaming
  }

  return {
    conversations,
    currentConversation,
    isStreaming,
    setConversations,
    setCurrentConversation,
    addMessage,
    updateLastMessage,
    setStreaming,
  }
})
