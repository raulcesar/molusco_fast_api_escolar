<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'

import AppBadge from '../components/AppBadge.vue'
import AppShell from '../components/AppShell.vue'
import { fmtDate } from '../lib/date'
import { createAnswer, hideAnswer, listAnswers, markSolution, unhideAnswer, unmarkSolution } from '../services/answers'
import { getConversation, hideConversation, unhideConversation, updateConversationStatus } from '../services/conversations'
import { useAuthStore } from '../stores/auth'
import type { Answer, ConversationStatus } from '../types/api'

const auth = useAuthStore()
const route = useRoute()
const conversation = ref<Awaited<ReturnType<typeof getConversation>> | null>(null)
const answers = ref<Answer[]>([])
const loading = ref(false)

const answerForm = reactive({ content: '' })
const moderationReason = ref('')
const error = ref('')

const canMarkSolution = computed(() => {
  if (!conversation.value || !auth.user) return false
  return auth.canModerate || conversation.value.author_id === auth.user.id
})

async function fetchAll() {
  loading.value = true
  const conversationId = Number(route.params.id)
  try {
    const [c, a] = await Promise.all([getConversation(conversationId), listAnswers(conversationId)])
    conversation.value = c
    answers.value = a
  } finally {
    loading.value = false
  }
}

async function submitAnswer() {
  if (!conversation.value) return
  error.value = ''
  try {
    await createAnswer(conversation.value.id, answerForm)
    answerForm.content = ''
    await fetchAll()
  } catch {
    error.value = 'Nao foi possivel enviar a resposta.'
  }
}

async function setStatus(status: ConversationStatus) {
  if (!conversation.value) return
  await updateConversationStatus(conversation.value.id, status)
  await fetchAll()
}

async function toggleConversationVisibility(hidden: boolean) {
  if (!conversation.value) return
  if (hidden) await hideConversation(conversation.value.id, moderationReason.value)
  else await unhideConversation(conversation.value.id, moderationReason.value)
  moderationReason.value = ''
  await fetchAll()
}

async function toggleAnswerVisibility(answer: Answer) {
  if (answer.is_hidden) await unhideAnswer(answer.id, moderationReason.value)
  else await hideAnswer(answer.id, moderationReason.value)
  moderationReason.value = ''
  await fetchAll()
}

async function toggleSolution(answer: Answer) {
  if (answer.is_solution) await unmarkSolution(answer.id)
  else await markSolution(answer.id)
  await fetchAll()
}

onMounted(fetchAll)
</script>

<template>
  <AppShell>
    <section v-if="conversation" class="space-y-4">
      <article class="panel p-5">
        <div class="mb-3 flex flex-wrap items-start justify-between gap-3">
          <h2 class="text-2xl font-extrabold text-brand-900">{{ conversation.title }}</h2>
          <AppBadge :text="conversation.status" />
        </div>
        <p class="whitespace-pre-wrap text-slate-700">{{ conversation.content }}</p>
        <p class="mt-3 text-xs text-slate-500">Criada em {{ fmtDate(conversation.created_at) }}</p>

        <div v-if="auth.canModerate" class="mt-4 space-y-3 border-t border-brand-100 pt-4">
          <div class="flex flex-wrap gap-2">
            <button class="btn-muted" @click="setStatus('open')">Aberta</button>
            <button class="btn-muted" @click="setStatus('resolved')">Resolvida</button>
            <button class="btn-muted" @click="setStatus('locked')">Bloqueada</button>
          </div>
          <div class="flex flex-wrap gap-2">
            <input v-model="moderationReason" class="field max-w-sm" placeholder="Motivo da moderacao" />
            <button
              class="btn-muted"
              @click="toggleConversationVisibility(conversation.status !== 'hidden')"
            >
              {{ conversation.status === 'hidden' ? 'Reexibir conversa' : 'Ocultar conversa' }}
            </button>
          </div>
        </div>
      </article>

      <section class="panel p-5">
        <h3 class="mb-3 text-lg font-bold text-brand-900">Responder</h3>
        <form class="space-y-3" @submit.prevent="submitAnswer">
          <textarea v-model="answerForm.content" class="field min-h-28" required placeholder="Sua resposta" />
          <p v-if="error" class="text-sm text-rose-600">{{ error }}</p>
          <button class="btn-primary" :disabled="conversation.status === 'locked'">Enviar resposta</button>
        </form>
      </section>

      <section class="space-y-3">
        <article v-for="answer in answers" :key="answer.id" class="panel p-4">
          <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <AppBadge v-if="answer.is_solution" text="solucao" tone="success" />
              <AppBadge v-if="answer.is_hidden" text="oculta" tone="danger" />
            </div>
            <p class="text-xs text-slate-500">{{ fmtDate(answer.created_at) }}</p>
          </div>
          <p class="whitespace-pre-wrap text-sm text-slate-700">{{ answer.content }}</p>
          <div class="mt-3 flex flex-wrap gap-2">
            <button v-if="canMarkSolution" class="btn-muted" @click="toggleSolution(answer)">
              {{ answer.is_solution ? 'Desmarcar solucao' : 'Marcar solucao' }}
            </button>
            <button v-if="auth.canModerate" class="btn-muted" @click="toggleAnswerVisibility(answer)">
              {{ answer.is_hidden ? 'Reexibir resposta' : 'Ocultar resposta' }}
            </button>
          </div>
        </article>
      </section>
    </section>

    <p v-else-if="!loading" class="panel p-6 text-center text-slate-600">Conversa nao encontrada.</p>
  </AppShell>
</template>
