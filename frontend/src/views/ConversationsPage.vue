<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'

import AppBadge from '../components/AppBadge.vue'
import AppShell from '../components/AppShell.vue'
import { fmtDate } from '../lib/date'
import { listConversations } from '../services/conversations'
import type { Conversation, ConversationStatus } from '../types/api'

const conversations = ref<Conversation[]>([])
const loading = ref(false)
const filters = reactive<{ q: string; status?: ConversationStatus }>({ q: '' })

function statusTone(status: ConversationStatus) {
  if (status === 'resolved') return 'success'
  if (status === 'locked') return 'warning'
  if (status === 'hidden') return 'danger'
  return 'neutral'
}

async function fetchConversations() {
  loading.value = true
  try {
    conversations.value = await listConversations({ q: filters.q || undefined, status: filters.status })
  } finally {
    loading.value = false
  }
}

onMounted(fetchConversations)
</script>

<template>
  <AppShell>
    <section class="panel mb-4 p-4">
      <form class="grid gap-3 sm:grid-cols-[1fr_auto_auto]" @submit.prevent="fetchConversations">
        <input v-model="filters.q" class="field" placeholder="Buscar por titulo ou conteudo" />
        <select v-model="filters.status" class="field sm:w-44">
          <option :value="undefined">Todos os status</option>
          <option value="open">Abertas</option>
          <option value="resolved">Resolvidas</option>
          <option value="locked">Bloqueadas</option>
        </select>
        <button class="btn-primary">Filtrar</button>
      </form>
    </section>

    <section class="space-y-3">
      <article v-for="conversation in conversations" :key="conversation.id" class="panel p-4">
        <div class="mb-3 flex items-center justify-between gap-3">
          <RouterLink
            class="text-lg font-bold text-brand-900 transition hover:text-brand-700"
            :to="`/app/conversations/${conversation.id}`"
          >
            {{ conversation.title }}
          </RouterLink>
          <AppBadge :text="conversation.status" :tone="statusTone(conversation.status)" />
        </div>
        <p class="line-clamp-2 text-sm text-slate-700">{{ conversation.content }}</p>
        <p class="mt-3 text-xs text-slate-500">{{ fmtDate(conversation.created_at) }}</p>
      </article>

      <p v-if="!loading && !conversations.length" class="panel p-6 text-center text-slate-600">
        Nenhuma conversa encontrada.
      </p>
    </section>
  </AppShell>
</template>
