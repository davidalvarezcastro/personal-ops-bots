<script setup lang="ts">
import { formatCents, formatOccurrenceDate, type LedgerEntry } from "./types";

defineProps<{ entry: LedgerEntry }>();
const emit = defineEmits<{ edit: [] }>();
</script>

<template>
  <li>
    <button
      type="button"
      class="flex w-full cursor-pointer items-center justify-between gap-3 py-4 text-left"
      data-testid="entry-row"
      @click="emit('edit')"
    >
      <div class="min-w-0">
        <p class="truncate font-medium">
          {{ entry.payee }}
          <span
            v-if="entry.source_rule_id"
            class="ml-2 text-[10px] uppercase tracking-[0.18em] text-black/45"
            data-testid="entry-auto"
          >AUTO</span>
        </p>
        <p class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="occurred-at">
          {{ formatOccurrenceDate(entry.occurred_at) }}
        </p>
        <p v-if="entry.notes" class="mt-1 text-sm" data-testid="notes">{{ entry.notes }}</p>
        <p class="mt-1 text-xs uppercase tracking-widest">{{ entry.category }} · {{ entry.type }}</p>
      </div>
      <span class="shrink-0">
        {{ entry.type === "income" ? "+" : "-" }}{{ formatCents(entry.amount_cents, entry.currency) }}
      </span>
    </button>
  </li>
</template>
