<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

const menu = computed(() => {
  const items = [
    { to: '/app/conversations', label: 'Conversas' },
    { to: '/app/new', label: 'Nova duvida' },
  ]
  if (auth.canModerate) {
    items.push({ to: '/app/moderation', label: 'Moderacao' })
  }
  return items
})

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <div class="mx-auto min-h-screen w-full max-w-6xl px-4 py-6 sm:px-6">
    <header class="panel mb-6 flex flex-col gap-4 p-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <p class="text-xs uppercase tracking-[0.18em] text-brand-700">Escola Molusco</p>
        <h1 class="text-2xl font-extrabold text-brand-900">Forum de Duvidas</h1>
      </div>
      <div class="flex items-center gap-3">
        <div class="text-right">
          <p class="text-sm font-semibold text-slate-700">{{ auth.user?.full_name }}</p>
          <p class="text-xs text-slate-500">{{ auth.user?.role }}</p>
        </div>
        <button class="btn-muted" @click="logout">Sair</button>
      </div>
    </header>

    <nav class="mb-6 flex flex-wrap gap-2">
      <RouterLink
        v-for="item in menu"
        :key="item.to"
        :to="item.to"
        class="btn-muted"
        active-class="!bg-brand-600 !text-white !border-brand-600"
      >
        {{ item.label }}
      </RouterLink>
    </nav>

    <main>
      <slot />
    </main>
  </div>
</template>
