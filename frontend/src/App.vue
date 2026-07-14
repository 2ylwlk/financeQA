<script setup lang="ts">
import { RouterView } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import GlobalToast from '@/components/GlobalToast.vue'

const authStore = useAuthStore()
</script>

<template>
  <RouterView />
  <GlobalToast />
</template>

<style>
#app {
  min-height: 100vh;
}
</style>
