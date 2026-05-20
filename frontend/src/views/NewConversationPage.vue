<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import AppShell from '../components/AppShell.vue'
import { createConversation } from '../services/conversations'

const router = useRouter()
const form = reactive({ title: '', content: '' })
const error = ref('')

async function submit() {
  error.value = ''
  try {
    const created = await createConversation(form)
    router.push(`/app/conversations/${created.id}`)
  } catch {
    error.value = 'Nao foi possivel criar a conversa.'
  }
}
</script>

<template>
  <AppShell>
    <section class="panel mx-auto w-full max-w-2xl p-5">
      <h2 class="mb-1 text-2xl font-bold text-brand-900">Nova duvida</h2>
      <p class="mb-5 text-sm text-slate-600">Explique sua duvida com contexto para receber respostas melhores.</p>

      <form class="space-y-3" @submit.prevent="submit">
        <input v-model="form.title" class="field" placeholder="Titulo" required />
        <textarea
          v-model="form.content"
          class="field min-h-40"
          placeholder="Descreva sua duvida"
          required
        />
        <p v-if="error" class="text-sm text-rose-600">{{ error }}</p>
        <button class="btn-primary">Publicar</button>
      </form>
    </section>
  </AppShell>
</template>
