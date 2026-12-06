<script setup lang="ts">
import { computed, ref } from "vue";

import CategoryShareList from "./CategoryShareList.vue";
import { formatCents, monthLabel, shiftMonth, type Balance } from "./types";

const props = defineProps<{
  selectedMonth: string;
  occupiedMonths: string[];
  balance: Balance | null;
  empty: boolean;
}>();

const emit = defineEmits<{
  prev: [];
  next: [];
  pick: [yearMonth: string];
  selectCategory: [category: string];
}>();

const monthInput = ref<HTMLInputElement | null>(null);
const canPrev = computed(() => props.occupiedMonths.includes(shiftMonth(props.selectedMonth, -1)));
const canNext = computed(() => props.occupiedMonths.includes(shiftMonth(props.selectedMonth, 1)));

function openPicker() {
  const input = monthInput.value;
  if (input && "showPicker" in input && typeof input.showPicker === "function") {
    input.showPicker();
    return;
  }
  input?.click();
}

function onPick(event: Event) {
  const value = (event.target as HTMLInputElement).value;
  if (value) {
    emit("pick", value);
  }
}
</script>

<template>
  <section class="space-y-8">
    <div class="flex items-center justify-between">
      <button
        type="button"
        class="flex h-11 w-11 items-center justify-center"
        :class="canPrev ? 'cursor-pointer' : 'cursor-default opacity-25'"
        :disabled="!canPrev"
        data-testid="prev-month"
        aria-label="Previous month"
        @click="emit('prev')"
      >
        <svg class="h-5 w-5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path d="M12.5 4.5 7 10l5.5 5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
      <button
        type="button"
        class="cursor-pointer text-xs uppercase tracking-[0.25em]"
        data-testid="month-label"
        @click="openPicker"
      >
        {{ monthLabel(`${selectedMonth}-01`) }}
      </button>
      <input
        ref="monthInput"
        type="month"
        class="sr-only"
        data-testid="month-picker"
        :value="selectedMonth"
        @change="onPick"
      />
      <button
        type="button"
        class="flex h-11 w-11 items-center justify-center"
        :class="canNext ? 'cursor-pointer' : 'cursor-default opacity-25'"
        :disabled="!canNext"
        data-testid="next-month"
        aria-label="Next month"
        @click="emit('next')"
      >
        <svg class="h-5 w-5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path d="M7.5 4.5 13 10l-5.5 5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
    </div>
    <template v-if="!empty && balance">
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
        <div data-testid="expense-categories">
          <CategoryShareList
            :rows="group.expense_by_category"
            :total-cents="group.expense_cents"
            :currency="group.currency"
            clickable
            testid-prefix="home-category-"
            @select="emit('selectCategory', $event)"
          />
        </div>
        <ul
          v-if="group.income_by_category.length"
          class="mt-4 space-y-1 text-sm"
          data-testid="income-categories"
        >
          <li v-for="row in group.income_by_category" :key="'i-' + row.category">
            {{ row.category }} {{ formatCents(row.amount_cents, group.currency) }}
          </li>
        </ul>
      </article>
    </template>
  </section>
</template>
