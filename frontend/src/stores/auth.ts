import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import type { User, UserRole } from '../types/api'

import { clearToken, getToken, setToken } from '../lib/token'
import { getMe, login, register } from '../services/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(getToken())
  const user = ref<User | null>(null)
  const loading = ref(false)

  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const role = computed<UserRole | null>(() => user.value?.role ?? null)
  const canModerate = computed(() => role.value === 'teacher' || role.value === 'admin')

  async function bootstrap() {
    if (!token.value) {
      return
    }
    try {
      user.value = await getMe()
    } catch {
      logout()
    }
  }

  async function doLogin(payload: { email: string; password: string }) {
    loading.value = true
    try {
      const data = await login(payload)
      token.value = data.access_token
      setToken(data.access_token)
      user.value = await getMe()
    } finally {
      loading.value = false
    }
  }

  async function doRegister(payload: { full_name: string; email: string; password: string }) {
    loading.value = true
    try {
      await register(payload)
      await doLogin({ email: payload.email, password: payload.password })
    } finally {
      loading.value = false
    }
  }

  function logout() {
    token.value = null
    user.value = null
    clearToken()
  }

  return {
    token,
    user,
    loading,
    role,
    canModerate,
    isAuthenticated,
    bootstrap,
    doLogin,
    doRegister,
    logout,
  }
})
