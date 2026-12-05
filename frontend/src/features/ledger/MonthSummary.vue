<script setup lang="ts">
import { formatCents, monthLabel, type Balance } from "./types";

defineProps<{ balance: Balance }>();
</script>

<template>
  <section class="space-y-8">
    <p class="text-xs uppercase tracking-[0.25em]">{{ monthLabel(balance.start) }}</p>
    <article
      v-for="group in balance.currencies"
      :key="group.currency"
      class="border-t border-black pt-4"
      :data-testid="'currency-' + group.currency"
    >
      <p class="text-xs uppercase tracking-[0.2em]">{{ group.currency }}</p>
      <p class="mt-2 text-4xl font-normal tracking-tight" data-testid="net">{{ formatCents(group.net_cents, group.currency) }}</p>
      <dl class="mt-4 grid grid-cols-2 gap-4 text-sm">
        <div>
          <dt class="text-xs uppercase tracking-widest">Income</dt>
          <dd class="mt-1" data-testid="income">{{ formatCents(group.income_cents, group.currency) }}</dd>
        </div>
        <div>
          <dt class="text-xs uppercase tracking-widest">Expense</dt>
          <dd class="mt-1" data-testid="expense">{{ formatCents(group.expense_cents, group.currency) }}</dd>
        </div>
      </dl>
      <ul class="mt-4 space-y-1 text-sm" data-testid="categories">
        <li v-for="row in group.expense_by_category" :key="'e-' + row.category">
          {{ row.category }} {{ formatCents(row.amount_cents, group.currency) }}
        </li>
        <li v-for="row in group.income_by_category" :key="'i-' + row.category">
          {{ row.category }} {{ formatCents(row.amount_cents, group.currency) }}
        </li>
      </ul>
    </article>
  </section>
</template>
