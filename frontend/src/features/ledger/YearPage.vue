<script setup lang="ts">
import { useQuery } from "@tanstack/vue-query";
import { computed, ref } from "vue";

import { fetchEntryMonths, fetchExpenseYear } from "./api";
import LedgerNav from "./LedgerNav.vue";
import {
  MONTH_TICKS,
  STACK_FILLS,
  UNCATEGORIZED_FILL,
  formatCents,
  madridYear,
  madridYearMonth,
  occupiedYears,
  type CategoryTotal,
  type CurrencyExpenseYear,
} from "./types";

const selectedYear = ref(madridYear());
const yearInput = ref<HTMLInputElement | null>(null);

const monthsQuery = useQuery({
  queryKey: ["entry-months"],
  queryFn: fetchEntryMonths,
});
const yearQuery = useQuery({
  queryKey: computed(() => ["expense-year", selectedYear.value]),
  queryFn: () => fetchExpenseYear(selectedYear.value),
});

const occupied = computed(() => occupiedYears(monthsQuery.data.value?.months ?? []));
const canPrev = computed(() => occupied.value.includes(String(Number(selectedYear.value) - 1)));
const canNext = computed(() => occupied.value.includes(String(Number(selectedYear.value) + 1)));
const currencies = computed(() => yearQuery.data.value?.currencies ?? []);
const isYearPending = computed(() => yearQuery.isPending.value);
const showNoData = computed(() => !isYearPending.value && currencies.value.length === 0);

function goPrev() {
  selectedYear.value = String(Number(selectedYear.value) - 1);
}

function goNext() {
  selectedYear.value = String(Number(selectedYear.value) + 1);
}

function openYearPicker() {
  const input = yearInput.value;
  if (input && "showPicker" in input && typeof input.showPicker === "function") {
    input.showPicker();
    return;
  }
  input?.focus();
}

function onPick(event: Event) {
  const value = (event.target as HTMLInputElement).value;
  if (/^\d{4}$/.test(value)) {
    selectedYear.value = value;
  }
}

function maxMonth(group: CurrencyExpenseYear): number {
  return Math.max(1, ...group.months.map((bucket) => bucket.expense_cents));
}

function stackCategories(group: CurrencyExpenseYear): string[] {
  return group.expense_by_category.map((row) => row.category);
}

function fillFor(category: string, group: CurrencyExpenseYear): string {
  if (category === "Uncategorized") {
    return UNCATEGORIZED_FILL;
  }
  const others = stackCategories(group).filter((name) => name !== "Uncategorized");
  const index = Math.max(0, others.indexOf(category));
  const fill = STACK_FILLS[index % STACK_FILLS.length];
  return fill ?? "bg-[#111111]";
}

function isCurrentMonth(bucketMonth: string): boolean {
  return bucketMonth === madridYearMonth();
}

function monthTitle(group: CurrencyExpenseYear, bucket: CurrencyExpenseYear["months"][number]): string {
  const tick = MONTH_TICKS[Number(bucket.month.slice(5, 7)) - 1] ?? bucket.month;
  return `${tick} · ${formatCents(bucket.expense_cents, group.currency)}`;
}

function sliceHeight(amount: number, monthTotal: number): string {
  if (monthTotal <= 0) {
    return "0%";
  }
  return `${(amount / monthTotal) * 100}%`;
}

function monthHeight(amount: number, peak: number): string {
  return `${(amount / peak) * 100}%`;
}

function share(amount: number, total: number): string {
  if (total <= 0) {
    return "0%";
  }
  return `${Math.round((amount / total) * 100)}%`;
}

function slicesForMonth(group: CurrencyExpenseYear, cats: CategoryTotal[]): { category: string; amount: number }[] {
  const lookup = new Map(cats.map((row) => [row.category, row.amount_cents]));
  return stackCategories(group).map((category) => ({ category, amount: lookup.get(category) ?? 0 }));
}
</script>

<template>
  <div class="mx-auto max-w-md space-y-8 bg-white px-4 pb-8 pt-6 text-black" data-testid="year-page">
    <LedgerNav active="year" />
    <div class="flex items-center justify-between">
      <button
        type="button"
        class="flex h-11 w-11 items-center justify-center"
        :class="canPrev ? 'cursor-pointer' : 'cursor-default opacity-25'"
        :disabled="!canPrev"
        data-testid="prev-year"
        aria-label="Previous year"
        @click="goPrev"
      >
        <svg class="h-5 w-5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path d="M12.5 4.5 7 10l5.5 5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
      <button
        type="button"
        class="cursor-pointer text-xs uppercase tracking-[0.25em]"
        data-testid="year-label"
        @click="openYearPicker"
      >
        {{ selectedYear }}
      </button>
      <input
        ref="yearInput"
        type="number"
        class="sr-only"
        data-testid="year-picker"
        :value="selectedYear"
        min="1"
        max="9999"
        step="1"
        @change="onPick"
      />
      <button
        type="button"
        class="flex h-11 w-11 items-center justify-center"
        :class="canNext ? 'cursor-pointer' : 'cursor-default opacity-25'"
        :disabled="!canNext"
        data-testid="next-year"
        aria-label="Next year"
        @click="goNext"
      >
        <svg class="h-5 w-5" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path d="M7.5 4.5 13 10l-5.5 5.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
    </div>
    <p v-if="showNoData" class="text-sm uppercase tracking-widest" data-testid="no-data">No hay datos</p>
    <p v-else-if="isYearPending" class="text-sm uppercase tracking-widest">Loading</p>
    <article
      v-for="group in currencies"
      :key="group.currency"
      class="border-t border-black pt-4"
      :data-testid="'year-currency-' + group.currency"
    >
      <p class="text-xs uppercase tracking-[0.2em]">{{ group.currency }}</p>
      <div class="mt-6 flex h-52 items-stretch gap-[3px]" data-testid="year-chart">
        <div
          v-for="bucket in group.months"
          :key="bucket.month"
          class="relative flex min-w-0 flex-1 flex-col justify-end"
          :title="monthTitle(group, bucket)"
        >
          <div
            class="absolute inset-0 rounded-sm"
            :class="isCurrentMonth(bucket.month) ? 'bg-black/[0.08]' : 'bg-black/[0.035]'"
          />
          <div
            class="relative z-10 flex w-full flex-col justify-end overflow-hidden rounded-sm"
            :style="{ height: monthHeight(bucket.expense_cents, maxMonth(group)) }"
          >
            <div
              v-for="(slice, index) in slicesForMonth(group, bucket.expense_by_category)"
              :key="slice.category"
              v-show="slice.amount > 0"
              :class="fillFor(slice.category, group)"
              :style="{ height: sliceHeight(slice.amount, bucket.expense_cents) }"
            />
          </div>
        </div>
      </div>
      <div class="mt-2 flex justify-between text-[10px] uppercase tracking-widest">
        <span
          v-for="(tick, index) in MONTH_TICKS"
          :key="index"
          :class="isCurrentMonth(`${selectedYear}-${String(index + 1).padStart(2, '0')}`) ? 'text-black' : 'text-black/40'"
        >{{ tick }}</span>
      </div>
      <ul class="mt-5 flex flex-wrap gap-x-4 gap-y-2 text-[11px] uppercase tracking-widest" data-testid="year-legend">
        <li v-for="(name, index) in stackCategories(group)" :key="name" class="flex items-center gap-2">
          <span class="inline-block h-2.5 w-2.5 rounded-sm" :class="fillFor(name, group)" />
          {{ name }}
        </li>
      </ul>
      <p class="mt-8 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="year-range">
        Jan–Dec {{ selectedYear }}
      </p>
      <p class="mt-2 text-4xl font-normal tracking-tight" data-testid="year-expense">
        {{ formatCents(group.expense_cents, group.currency) }}
      </p>
      <ul class="mt-6 space-y-3 text-sm" data-testid="year-categories">
        <li v-for="(row, index) in group.expense_by_category" :key="row.category">
          <div class="flex items-baseline justify-between gap-3">
            <span class="flex min-w-0 items-center gap-2">
              <span class="inline-block h-2.5 w-2.5 shrink-0 rounded-sm" :class="fillFor(row.category, group)" />
              <span class="truncate">{{ row.category }}</span>
            </span>
            <span class="shrink-0 tabular-nums text-black/70">
              {{ formatCents(row.amount_cents, group.currency) }} · {{ share(row.amount_cents, group.expense_cents) }}
            </span>
          </div>
          <div class="mt-1.5 h-1 overflow-hidden rounded-full bg-black/10">
            <div
              class="h-full rounded-full"
              :class="fillFor(row.category, group)"
              :style="{ width: share(row.amount_cents, group.expense_cents) }"
            />
          </div>
        </li>
      </ul>
    </article>
  </div>
</template>
