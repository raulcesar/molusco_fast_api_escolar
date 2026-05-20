<script setup lang="ts">
import { onMounted, ref } from 'vue'

import AppShell from '../components/AppShell.vue'
import { fmtDate } from '../lib/date'
import { listModerationLogs } from '../services/moderation'
import type { ModerationLog } from '../types/api'

const logs = ref<ModerationLog[]>([])
const loading = ref(false)

async function fetchLogs() {
  loading.value = true
  try {
    logs.value = await listModerationLogs()
  } finally {
    loading.value = false
  }
}

onMounted(fetchLogs)
</script>

<template>
  <AppShell>
    <section class="panel p-5">
      <h2 class="mb-1 text-2xl font-extrabold text-brand-900">Painel de Moderacao</h2>
      <p class="mb-4 text-sm text-slate-600">Registro das acoes de moderacao de professores e admins.</p>

      <div class="overflow-x-auto">
        <table class="min-w-full text-left text-sm">
          <thead>
            <tr class="border-b border-brand-100 text-slate-500">
              <th class="px-2 py-2">Data</th>
              <th class="px-2 py-2">Acao</th>
              <th class="px-2 py-2">Alvo</th>
              <th class="px-2 py-2">Moderador</th>
              <th class="px-2 py-2">Motivo</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="log in logs" :key="log.id" class="border-b border-brand-50">
              <td class="px-2 py-2">{{ fmtDate(log.created_at) }}</td>
              <td class="px-2 py-2 font-semibold text-brand-800">{{ log.action }}</td>
              <td class="px-2 py-2">{{ log.target_type }} #{{ log.target_id }}</td>
              <td class="px-2 py-2">{{ log.moderator_id }}</td>
              <td class="px-2 py-2 text-slate-600">{{ log.reason || '-' }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <p v-if="!loading && !logs.length" class="mt-3 text-sm text-slate-600">Nenhum log de moderacao ainda.</p>
    </section>
  </AppShell>
</template>
