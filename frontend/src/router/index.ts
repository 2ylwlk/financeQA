import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/dashboard',
    },
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/auth/LoginView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/auth/RegisterView.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      component: () => import('@/layouts/UserLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: 'dashboard',
          name: 'Dashboard',
          component: () => import('@/views/user/DashboardView.vue'),
        },
        {
          path: 'chat',
          name: 'Chat',
          component: () => import('@/views/user/ChatView.vue'),
        },
        {
          path: 'concept',
          name: 'Concept',
          component: () => import('@/views/user/ConceptView.vue'),
        },
        {
          path: 'news',
          name: 'News',
          component: () => import('@/views/user/NewsView.vue'),
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('@/views/user/ProfileView.vue'),
        },
        // Learning Center Routes
        {
          path: 'learning/records',
          name: 'LearningRecords',
          component: () => import('@/views/learning/LearningRecordsView.vue'),
        },
        {
          path: 'learning/study-list',
          name: 'StudyList',
          component: () => import('@/views/learning/StudyListView.vue'),
        },
        {
          path: 'learning/favorites',
          name: 'Favorites',
          component: () => import('@/views/learning/FavoritesView.vue'),
        },
        {
          path: 'learning/recommendations',
          name: 'Recommendations',
          component: () => import('@/views/learning/RecommendationsView.vue'),
        },
        {
          path: 'learning/achievements',
          name: 'Achievements',
          component: () => import('@/views/learning/AchievementsView.vue'),
        },
        {
          path: 'notifications',
          name: 'Notifications',
          component: () => import('@/views/user/NotificationsView.vue'),
        },
        {
          path: 'settings',
          name: 'Settings',
          component: () => import('@/views/user/SettingsView.vue'),
        },
      ],
    },
    {
      path: '/admin',
      component: () => import('@/layouts/AdminLayout.vue'),
      meta: { requiresAuth: true, requiresAdmin: true },
      children: [
        {
          path: '',
          redirect: '/admin/dashboard',
        },
        {
          path: 'dashboard',
          name: 'AdminDashboard',
          component: () => import('@/views/admin/DashboardView.vue'),
        },
        {
          path: 'knowledge',
          name: 'AdminKnowledge',
          component: () => import('@/views/admin/KnowledgeView.vue'),
        },
        {
          path: 'users',
          name: 'AdminUsers',
          component: () => import('@/views/admin/UsersView.vue'),
        },
        {
          path: 'settings',
          name: 'AdminSettings',
          component: () => import('@/views/admin/SettingsView.vue'),
        },
      ],
    },
  ],
})

// 路由守卫
router.beforeEach(async (to, from) => {
  const authStore = useAuthStore()

  // 检查是否有有效token（localStorage 或 sessionStorage）
  const hasToken = !!(authStore.getToken())

  if (to.meta.requiresAuth && !hasToken) {
    return '/login'
  }

  // 如果是管理员页面，且有token但user为null，需要先获取用户信息
  if (to.meta.requiresAdmin && !authStore.isAdmin && hasToken) {
    // 如果loginType不是admin，也需要重新设置
    if (authStore.loginType !== 'admin') {
      authStore.setLoginType('admin')
    }
    if (!authStore.user) {
      try {
        const { authApi } = await import('@/api/auth')
        const user = await authApi.getCurrentAdmin()
        authStore.setUser(user)
      } catch (error) {
        // 获取用户信息失败，清除登录状态
        authStore.logout()
        return '/login'
      }
    }
  }

  if (to.meta.requiresAdmin && !authStore.isAdmin) {
    return '/'
  } else if ((to.path === '/login' || to.path === '/register') && hasToken) {
    if (authStore.isAdmin) {
      return '/admin/dashboard'
    }
    return '/'
  }
  return true
})

export default router
