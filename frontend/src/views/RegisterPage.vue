<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()

const form = reactive({ full_name: '', email: '', password: '' })
const error = ref('')

async function submit() {
  error.value = ''
  try {
    await auth.doRegister(form)
    router.push('/app/conversations')
  } catch {
    error.value = 'Nao foi possivel criar cadastro. Tente outro email.'
  }
}
</script>

<template>
  <div class="mx-auto flex min-h-screen w-full max-w-md items-center px-4">
    <section class="panel w-full p-6">
      <p class="text-xs uppercase tracking-[0.2em] text-brand-700">Escola Molusco</p>
      <h1 class="mb-2 text-3xl font-extrabold text-brand-900">Criar conta</h1>
      <p class="mb-6 text-sm text-slate-600">Entre no forum da escola e compartilhe conhecimento.</p>

      <form class="space-y-3" @submit.prevent="submit">
        <input v-model="form.full_name" class="field" placeholder="Nome completo" required />
        <input v-model="form.email" class="field" placeholder="Email" type="email" required />
        <input v-model="form.password" class="field" placeholder="Senha" type="password" required />
        <p v-if="error" class="text-sm text-rose-600">{{ error }}</p>
        <button class="btn-primary w-full" :disabled="auth.loading">Criar conta</button>
      </form>

      <p class="mt-4 text-sm text-slate-600">
        Ja tem conta?
        <RouterLink to="/login" class="font-semibold text-brand-700">Entrar</RouterLink>
      </p>
    </section>
  </div>
</template>
