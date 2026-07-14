import { ref } from 'vue'

export interface ToastItem {
  id: number
  message: string
  type: 'success' | 'error' | 'info' | 'warning' | 'achievement'
  duration?: number
  icon?: string
}

const toasts = ref<ToastItem[]>([])
let nextId = 0

export function useToast() {
  const show = (message: string, type: ToastItem['type'] = 'success', duration = 3000, icon?: string) => {
    const id = nextId++
    toasts.value.push({ id, message, type, duration, icon })
    if (duration > 0) {
      setTimeout(() => remove(id), duration)
    }
  }

  const remove = (id: number) => {
    toasts.value = toasts.value.filter(t => t.id !== id)
  }

  const success = (message: string) => show(message, 'success')
  const error = (message: string) => show(message, 'error')
  const info = (message: string) => show(message, 'info')
  const warning = (message: string) => show(message, 'warning')
  const achievement = (message: string) => show(message, 'achievement', 5000, 'emoji_events')

  return { toasts, show, remove, success, error, info, warning, achievement }
}
