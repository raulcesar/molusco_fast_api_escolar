import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import ConversationDetailPage from '../views/ConversationDetailPage.vue'
import ConversationsPage from '../views/ConversationsPage.vue'
import LoginPage from '../views/LoginPage.vue'
import ModerationPage from '../views/ModerationPage.vue'
import NewConversationPage from '../views/NewConversationPage.vue'
import RegisterPage from '../views/RegisterPage.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/app/conversations' },
    { path: '/login', component: LoginPage, meta: { guestOnly: true } },
    { path: '/register', component: RegisterPage, meta: { guestOnly: true } },
    { path: '/app/conversations', component: ConversationsPage, meta: { requiresAuth: true } },
    { path: '/app/new', component: NewConversationPage, meta: { requiresAuth: true } },
    { path: '/app/conversations/:id', component: ConversationDetailPage, meta: { requiresAuth: true } },
    {
      path: '/app/moderation',
      component: ModerationPage,
      meta: { requiresAuth: true, requiresModeration: true },
    },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (auth.token && !auth.user) {
    await auth.bootstrap()
  }

  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return '/login'
  }

  if (to.meta.guestOnly && auth.isAuthenticated) {
    return '/app/conversations'
  }

  if (to.meta.requiresModeration && !auth.canModerate) {
    return '/app/conversations'
  }

  return true
})
