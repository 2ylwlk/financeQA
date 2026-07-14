<template>
  <Teleport to="body">
    <div class="fixed top-6 right-6 z-[9999] space-y-3 pointer-events-none">
      <TransitionGroup name="toast">
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="pointer-events-auto flex items-center gap-3 px-5 py-3.5 rounded-xl shadow-xl border backdrop-blur-sm min-w-[280px] max-w-[400px]"
          :class="toastClass(toast.type)"
        >
          <span class="material-symbols-outlined text-xl flex-shrink-0" :class="iconClass(toast.type)">
            {{ toastIcon(toast) }}
          </span>
          <p class="text-sm font-medium flex-1">{{ toast.message }}</p>
          <button @click="remove(toast.id)" class="flex-shrink-0 p-1 rounded-lg hover:bg-black/5 transition-colors">
            <span class="material-symbols-outlined text-sm text-slate-400">close</span>
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { useToast } from '@/stores/toast'

const { toasts, remove } = useToast()

const toastClass = (type: string) => {
  switch (type) {
    case 'success': return 'bg-white border-green-200 text-slate-800'
    case 'error': return 'bg-white border-red-200 text-slate-800'
    case 'warning': return 'bg-white border-yellow-200 text-slate-800'
    case 'achievement': return 'bg-gradient-to-r from-amber-50 to-orange-50 border-amber-300 text-slate-800'
    default: return 'bg-white border-slate-200 text-slate-800'
  }
}

const iconClass = (type: string) => {
  switch (type) {
    case 'success': return 'text-green-500'
    case 'error': return 'text-red-500'
    case 'warning': return 'text-yellow-500'
    case 'achievement': return 'text-amber-500'
    default: return 'text-primary'
  }
}

const toastIcon = (toast: any) => {
  if (toast.icon) return toast.icon
  switch (toast.type) {
    case 'success': return 'check_circle'
    case 'error': return 'error'
    case 'warning': return 'warning'
    case 'achievement': return 'emoji_events'
    default: return 'info'
  }
}
</script>

<style scoped>
.toast-enter-active {
  transition: all 0.3s ease-out;
}
.toast-leave-active {
  transition: all 0.2s ease-in;
}
.toast-enter-from {
  transform: translateX(100%);
  opacity: 0;
}
.toast-leave-to {
  transform: translateX(100%);
  opacity: 0;
}
.toast-move {
  transition: transform 0.3s ease;
}
</style>
