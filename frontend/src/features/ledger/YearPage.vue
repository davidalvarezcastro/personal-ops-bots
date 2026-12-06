<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, ref } from "vue";
import { useRouter } from "vue-router";

import { deleteEntry, fetchCategories, fetchEntries, fetchEntryMonths, fetchExpenseYear, patchEntry } from "./api";
import CategoryShareList from "./CategoryShareList.vue";
import EditSheet from "./EditSheet.vue";
import EntryRow from "./EntryRow.vue";
import LedgerNav from "./LedgerNav.vue";
import {
  MONTH_TICKS,
  categoryFillClass,
  formatCents,
  madridYear,
  madridYearMonth,
  monthLabel,
  occupiedYears,
  sharePercent,
  yearBounds,
  type CategoryTotal,
  type CurrencyExpenseYear,
  type LedgerEntry,
} from "./types";

const router = useRouter();
const queryClient = useQueryClient();
type SeriesMode = "both" | "expense" | "income";

const selectedYear = ref(madridYear());
const series = ref<SeriesMode>("both");
const yearInput = ref<HTMLInputElement | null>(null);
const showExpense = computed(() => series.value !== "income");
const showIncome = computed(() => series.value !== "expense");
const showBoth = computed(() => series.value === "both");
const categoryFilter = ref<string | null>(null);
const extraCategoryEntries = ref<LedgerEntry[]>([]);
const editing = ref<LedgerEntry | null>(null);
const pendingDelete = ref<LedgerEntry | null>(null);

const monthsQuery = useQuery({
  queryKey: ["entry-months"],
  queryFn: fetchEntryMonths,
});
const yearQuery = useQuery({
  queryKey: computed(() => ["expense-year", selectedYear.value]),
  queryFn: () => fetchExpenseYear(selectedYear.value),
});

const occupied = computed(() => occupiedYears(monthsQuery.data.value?.months ?? []));
const previousYear = computed(() => String(Number(selectedYear.value) - 1));
const canPrev = computed(() => occupied.value.includes(previousYear.value));
const canNext = computed(() => occupied.value.includes(String(Number(selectedYear.value) + 1)));
const currencies = computed(() => yearQuery.data.value?.currencies ?? []);
const isYearPending = computed(() => yearQuery.isPending.value);
const showNoData = computed(() => !isYearPending.value && currencies.value.length === 0);

const priorYearQuery = useQuery({
  queryKey: computed(() => ["expense-year", previousYear.value]),
  queryFn: () => fetchExpenseYear(previousYear.value),
  enabled: () => occupied.value.includes(previousYear.value),
});

const bounds = computed(() => yearBounds(selectedYear.value));
const categoryQuery = useQuery({
  queryKey: computed(() => ["entries", selectedYear.value, categoryFilter.value]),
  queryFn: () => fetchEntries(null, 8, bounds.value.start, bounds.value.end, categoryFilter.value ?? undefined),
  enabled: computed(() => categoryFilter.value !== null),
});
const editCategories = useQuery({
  queryKey: ["categories", computed(() => editing.value?.type)],
  queryFn: () => fetchCategories(editing.value?.type ?? "expense"),
  enabled: computed(() => editing.value !== null),
});

const categoryRows = computed(() => [...(categoryQuery.data.value?.items ?? []), ...extraCategoryEntries.value]);
const categoryNext = computed(() => categoryQuery.data.value?.next_cursor ?? null);
const editCategoryList = computed(() => editCategories.data.value?.categories ?? ["Uncategorized"]);

function priorExpense(currency: string): number | null {
  const cents = priorGroup(currency)?.expense_cents ?? 0;
  if (cents <= 0) {
    return null;
  }
  return cents;
}

function showPriorOutline(currency: string): boolean {
  return showExpense.value && priorExpense(currency) !== null;
}

function goPrev() {
  selectedYear.value = previousYear.value;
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

function openMonth(yearMonth: string) {
  void router.push({ path: "/", query: { month: yearMonth } });
}

function openCategory(category: string) {
  extraCategoryEntries.value = [];
  categoryFilter.value = category;
}

function closeCategory() {
  categoryFilter.value = null;
  extraCategoryEntries.value = [];
  editing.value = null;
}

async function loadMoreCategory() {
  const cursor = categoryNext.value;
  const category = categoryFilter.value;
  if (!cursor || !category) {
    return;
  }
  const page = await fetchEntries(cursor, 8, bounds.value.start, bounds.value.end, category);
  extraCategoryEntries.value = [...extraCategoryEntries.value, ...page.items];
  await queryClient.setQueryData(["entries", selectedYear.value, category], {
    items: categoryQuery.data.value?.items ?? [],
    next_cursor: page.next_cursor,
  });
}

function invalidate() {
  extraCategoryEntries.value = [];
  void queryClient.invalidateQueries({ queryKey: ["expense-year"] });
  void queryClient.invalidateQueries({ queryKey: ["entries"] });
  void queryClient.invalidateQueries({ queryKey: ["entry-months"] });
}

const editMutation = useMutation({
  mutationFn: (payload: { category: string; payee: string; notes: string }) =>
    patchEntry(editing.value!.id, payload),
  onSuccess: () => {
    editing.value = null;
    invalidate();
  },
});

const deleteMutation = useMutation({
  mutationFn: (id: string) => deleteEntry(id),
  onSuccess: () => {
    pendingDelete.value = null;
    editing.value = null;
    invalidate();
  },
});

function priorGroup(currency: string): CurrencyExpenseYear | undefined {
  return priorYearQuery.data.value?.currencies.find((item) => item.currency === currency);
}

function priorMonthExpense(currency: string, month: string): number {
  const key = `${previousYear.value}-${month.slice(5)}`;
  return priorGroup(currency)?.months.find((bucket) => bucket.month === key)?.expense_cents ?? 0;
}

function expensePeak(group: CurrencyExpenseYear): number {
  const prior = priorGroup(group.currency);
  const priorMax = prior ? Math.max(0, ...prior.months.map((bucket) => bucket.expense_cents)) : 0;
  return Math.max(0, ...group.months.map((bucket) => bucket.expense_cents), priorMax);
}

function incomePeak(group: CurrencyExpenseYear): number {
  return Math.max(0, ...group.months.map((bucket) => bucket.income_cents));
}

function columnPeak(group: CurrencyExpenseYear): number {
  if (series.value === "income") {
    return Math.max(1, incomePeak(group));
  }
  if (series.value === "expense") {
    return Math.max(1, expensePeak(group));
  }
  return Math.max(1, expensePeak(group), incomePeak(group));
}

function monthlyAverage(group: CurrencyExpenseYear): number {
  return Math.trunc(group.expense_cents / 12);
}

function peakMonth(group: CurrencyExpenseYear): CurrencyExpenseYear["months"][number] {
  return group.months.reduce((best, bucket) => (bucket.expense_cents > best.expense_cents ? bucket : best));
}

function uncategorizedShare(group: CurrencyExpenseYear): string | null {
  const row = group.expense_by_category.find((item) => item.category === "Uncategorized");
  if (!row || group.expense_cents <= 0) {
    return null;
  }
  return sharePercent(row.amount_cents, group.expense_cents);
}

function stackCategories(group: CurrencyExpenseYear): string[] {
  return group.expense_by_category.map((row) => row.category);
}

function fillFor(category: string, group: CurrencyExpenseYear): string {
  return categoryFillClass(category, stackCategories(group));
}

function isCurrentMonth(bucketMonth: string): boolean {
  return bucketMonth === madridYearMonth();
}

function monthTick(bucketMonth: string): string {
  return MONTH_TICKS[Number(bucketMonth.slice(5, 7)) - 1] ?? bucketMonth;
}

function monthTitle(group: CurrencyExpenseYear, bucket: CurrencyExpenseYear["months"][number]): string {
  return `${monthTick(bucket.month)} · ${formatCents(bucket.expense_cents, group.currency)}`;
}

function incomeTitle(group: CurrencyExpenseYear, bucket: CurrencyExpenseYear["months"][number]): string {
  return `${monthTick(bucket.month)} · Income · ${formatCents(bucket.income_cents, group.currency)}`;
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
    <div v-if="!showNoData && !isYearPending" class="flex justify-center gap-8" data-testid="year-series">
      <button
        v-for="option in (['expense', 'both', 'income'] as const)"
        :key="option"
        type="button"
        class="text-[11px] uppercase tracking-[0.25em]"
        :class="series === option ? 'text-black' : 'cursor-pointer text-black/45'"
        :data-testid="'year-series-' + option"
        @click="series = option"
      >
        {{ option === 'both' ? 'Both' : option === 'expense' ? 'Expense' : 'Income' }}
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
        <button
          v-for="bucket in group.months"
          :key="bucket.month"
          type="button"
          class="relative flex min-w-0 flex-1 cursor-pointer flex-col justify-end"
          :title="monthTitle(group, bucket)"
          :data-testid="'year-month-' + bucket.month"
          @click="openMonth(bucket.month)"
        >
          <div
            class="absolute inset-0 rounded-sm"
            :class="isCurrentMonth(bucket.month) ? 'bg-black/[0.08]' : 'bg-black/[0.035]'"
          />
          <div class="relative z-10 h-full w-full overflow-hidden">
            <div
              v-if="showExpense"
              class="absolute bottom-0 left-0 right-0 z-20 flex flex-col justify-end overflow-hidden rounded-sm"
              :style="{ height: monthHeight(bucket.expense_cents, columnPeak(group)) }"
              :title="monthTitle(group, bucket)"
              :data-testid="'year-month-stack-' + bucket.month"
            >
              <div
                v-for="slice in slicesForMonth(group, bucket.expense_by_category)"
                :key="slice.category"
                v-show="slice.amount > 0"
                :class="fillFor(slice.category, group)"
                :style="{ height: sliceHeight(slice.amount, bucket.expense_cents) }"
              />
            </div>
            <div
              v-if="showIncome && bucket.income_cents > 0"
              class="absolute bottom-0 left-0 right-0 z-10"
              :class="showBoth ? 'border border-black bg-transparent' : 'bg-black'"
              :style="{ height: monthHeight(bucket.income_cents, columnPeak(group)) }"
              :title="incomeTitle(group, bucket)"
              :data-testid="'year-month-income-' + bucket.month"
            />
            <div
              v-if="showPriorOutline(group.currency)"
              class="pointer-events-none absolute bottom-0 left-[12%] right-[12%] border border-dashed border-black bg-transparent"
              :style="{ height: monthHeight(priorMonthExpense(group.currency, bucket.month), columnPeak(group)) }"
              :data-testid="'year-month-prior-' + bucket.month"
            />
          </div>
        </button>
      </div>
      <div class="mt-2 flex justify-between text-[10px] uppercase tracking-widest">
        <span
          v-for="(tick, index) in MONTH_TICKS"
          :key="index"
          :class="isCurrentMonth(`${selectedYear}-${String(index + 1).padStart(2, '0')}`) ? 'text-black' : 'text-black/40'"
        >{{ tick }}</span>
      </div>
      <ul
        v-if="showExpense"
        class="mt-5 flex flex-wrap gap-x-4 gap-y-2 text-[11px] uppercase tracking-widest"
        data-testid="year-legend"
      >
        <li v-for="name in stackCategories(group)" :key="name" class="flex items-center gap-2">
          <span class="inline-block h-2.5 w-2.5 rounded-sm" :class="fillFor(name, group)" />
          {{ name }}
        </li>
      </ul>
      <p class="mt-8 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="year-range">
        Jan–Dec {{ selectedYear }}
      </p>
      <p
        v-if="showExpense"
        class="mt-2 text-4xl font-normal tracking-tight"
        data-testid="year-expense"
      >
        {{ formatCents(group.expense_cents, group.currency) }}
      </p>
      <p
        v-else
        class="mt-2 text-4xl font-normal tracking-tight"
        data-testid="year-income"
      >
        {{ formatCents(group.income_cents, group.currency) }}
      </p>
      <button
        v-if="showExpense && uncategorizedShare(group)"
        type="button"
        class="mt-2 cursor-pointer text-left text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-uncategorized-share"
        @click="openCategory('Uncategorized')"
      >
        Uncategorized · {{ uncategorizedShare(group) }}
      </button>
      <p
        v-if="showBoth"
        class="mt-2 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-income"
      >
        Income · {{ formatCents(group.income_cents, group.currency) }}
      </p>
      <p
        v-if="showBoth"
        class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-net"
      >
        Net · {{ formatCents(group.net_cents, group.currency) }}
      </p>
      <p
        v-if="showExpense"
        class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-avg"
      >
        Avg · {{ formatCents(monthlyAverage(group), group.currency) }}
      </p>
      <p
        v-if="showExpense"
        class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-peak"
      >
        Peak · {{ monthLabel(`${peakMonth(group).month}-01`) }} · {{ formatCents(peakMonth(group).expense_cents, group.currency) }}
      </p>
      <p
        v-if="showExpense && priorExpense(group.currency) !== null"
        class="mt-2 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="year-prior"
      >
        {{ previousYear }} · {{ formatCents(priorExpense(group.currency) ?? 0, group.currency) }}
      </p>
      <div v-if="showExpense" data-testid="year-categories">
        <CategoryShareList
          :rows="group.expense_by_category"
          :total-cents="group.expense_cents"
          :currency="group.currency"
          clickable
          @select="openCategory"
        />
      </div>
    </article>
    <div
      v-if="categoryFilter"
      class="fixed inset-0 z-10 flex items-end bg-black/40"
      data-testid="year-category-sheet"
    >
      <div class="max-h-[80vh] w-full overflow-y-auto border-t border-black bg-white p-6">
        <div class="flex items-center justify-between">
          <h2 class="text-xs font-medium uppercase tracking-[0.25em]">{{ categoryFilter }}</h2>
          <button type="button" class="cursor-pointer text-xs uppercase tracking-widest" data-testid="close-category" @click="closeCategory">
            Close
          </button>
        </div>
        <ul class="mt-4 divide-y divide-black/10" data-testid="year-category-list">
          <EntryRow
            v-for="entry in categoryRows"
            :key="entry.id"
            :entry="entry"
            @edit="editing = entry"
          />
        </ul>
        <button
          v-if="categoryNext"
          type="button"
          class="mt-6 w-full cursor-pointer border border-black py-3 text-xs uppercase tracking-[0.2em]"
          data-testid="year-see-more"
          @click="loadMoreCategory"
        >
          See more
        </button>
      </div>
    </div>
    <EditSheet
      :entry="editing"
      :categories="editCategoryList"
      @close="editing = null"
      @save="editMutation.mutate"
      @remove="pendingDelete = editing"
    />
    <div v-if="pendingDelete" class="fixed inset-0 z-20 flex items-center justify-center bg-black/40" data-testid="confirm-delete">
      <div class="w-full max-w-sm border border-black bg-white p-6">
        <p class="text-sm">Delete {{ pendingDelete.payee }}?</p>
        <div class="mt-6 flex gap-3">
          <button type="button" class="flex-1 cursor-pointer border border-black py-2 text-xs uppercase tracking-widest" @click="pendingDelete = null">Cancel</button>
          <button
            type="button"
            class="flex-1 cursor-pointer bg-black py-2 text-xs uppercase tracking-widest text-white"
            data-testid="confirm-delete-yes"
            @click="deleteMutation.mutate(pendingDelete.id)"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
