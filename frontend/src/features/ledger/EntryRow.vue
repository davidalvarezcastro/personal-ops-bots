<script setup lang="ts">
import { formatCents, formatOccurrenceDate, type LedgerEntry } from "./types";

defineProps<{ entry: LedgerEntry }>();
const emit = defineEmits<{ edit: []; remove: [] }>();
</script>

<template>
  <li class="flex items-center justify-between gap-3 py-4">
    <div class="min-w-0">
      <p class="truncate font-medium">{{ entry.payee }}</p>
      <p class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="occurred-at">
        {{ formatOccurrenceDate(entry.occurred_at) }}
      </p>
      <p v-if="entry.notes" class="mt-1 text-sm" data-testid="notes">{{ entry.notes }}</p>
      <p class="mt-1 text-xs uppercase tracking-widest">{{ entry.category }} · {{ entry.type }}</p>
    </div>
    <div class="flex shrink-0 items-center gap-3">
      <span>
        {{ entry.type === "income" ? "+" : "-" }}{{ formatCents(entry.amount_cents, entry.currency) }}
      </span>
      <button type="button" class="cursor-pointer text-xs uppercase tracking-widest underline" data-testid="edit" @click="emit('edit')">Edit</button>
      <button type="button" class="cursor-pointer text-xs uppercase tracking-widest underline" data-testid="delete" @click="emit('remove')">Delete</button>
    </div>
  </li>
</template>
