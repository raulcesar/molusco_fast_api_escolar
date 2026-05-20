<script setup lang="ts">
defineProps<{ tone?: 'neutral' | 'success' | 'warning' | 'danger'; text: string }>()
</script>

<template>
  <span
    class="inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold"
    :class="{
      'bg-slate-100 text-slate-700': !tone || tone === 'neutral',
      'bg-emerald-100 text-emerald-700': tone === 'success',
      'bg-amber-100 text-amber-700': tone === 'warning',
      'bg-rose-100 text-rose-700': tone === 'danger',
    }"
  >
    {{ text }}
  </span>
</template>
