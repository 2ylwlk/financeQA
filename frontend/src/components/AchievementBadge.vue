<template>
  <div class="achievement-badge" :class="badgeClass">
    <div class="badge-icon">
      <span class="material-symbols-outlined">{{ achievement.icon || 'emoji_events' }}</span>
    </div>
    <div class="badge-content">
      <h4 class="badge-title">{{ achievement.name }}</h4>
      <p class="badge-description">{{ achievement.description }}</p>
      <div class="badge-points">+{{ achievement.points }} 积分</div>
    </div>
    <div v-if="showUnlockAnimation" class="unlock-animation">
      <span class="material-symbols-outlined">stars</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Achievement {
  id: number
  name: string
  description: string
  icon?: string
  points: number
  badge_color: string
  unlocked_at?: string
}

interface Props {
  achievement: Achievement
  showUnlockAnimation?: boolean
}

const props = defineProps<Props>()

const badgeClass = computed(() => {
  const baseClass = 'achievement-badge'
  const colorClass = `badge-${props.achievement.badge_color}`
  const animationClass = props.showUnlockAnimation ? 'unlocking' : ''

  return `${baseClass} ${colorClass} ${animationClass}`
})
</script>

<style scoped>
.achievement-badge {
  @apply relative flex items-center gap-4 p-4 rounded-xl border-2 transition-all duration-300;
  @apply bg-white dark:bg-slate-800 shadow-sm hover:shadow-md;
}

.badge-blue {
  @apply border-blue-200 hover:border-blue-300;
}

.badge-green {
  @apply border-green-200 hover:border-green-300;
}

.badge-purple {
  @apply border-purple-200 hover:border-purple-300;
}

.badge-gold {
  @apply border-yellow-200 hover:border-yellow-300;
}

.badge-pink {
  @apply border-pink-200 hover:border-pink-300;
}

.badge-indigo {
  @apply border-indigo-200 hover:border-indigo-300;
}

.badge-yellow {
  @apply border-yellow-200 hover:border-yellow-300;
}

.badge-orange {
  @apply border-orange-200 hover:border-orange-300;
}

.badge-icon {
  @apply flex-shrink-0 w-12 h-12 rounded-full flex items-center justify-center;
  @apply bg-gradient-to-br from-primary/20 to-primary/10 text-primary;
}

.badge-blue .badge-icon {
  @apply from-blue-500/20 to-blue-500/10 text-blue-500;
}

.badge-green .badge-icon {
  @apply from-green-500/20 to-green-500/10 text-green-500;
}

.badge-purple .badge-icon {
  @apply from-purple-500/20 to-purple-500/10 text-purple-500;
}

.badge-gold .badge-icon {
  @apply from-yellow-500/20 to-yellow-500/10 text-yellow-500;
}

.badge-content {
  @apply flex-1;
}

.badge-title {
  @apply font-bold text-slate-900 dark:text-white mb-1;
}

.badge-description {
  @apply text-sm text-slate-600 dark:text-slate-400 mb-2;
}

.badge-points {
  @apply text-xs font-bold text-primary bg-primary/10 px-2 py-1 rounded-full inline-block;
}

.unlock-animation {
  @apply absolute -top-2 -right-2 w-8 h-8 rounded-full bg-yellow-400 text-white;
  @apply flex items-center justify-center animate-bounce;
}

.unlocking {
  @apply ring-4 ring-yellow-400/50 animate-pulse;
}
</style>
