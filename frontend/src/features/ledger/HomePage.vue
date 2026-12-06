<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import { createEntry, deleteEntry, fetchBalance, fetchCategories, fetchEntries, fetchEntryMonths, patchEntry } from "./api";
import LedgerNav from "./LedgerNav.vue";
import CaptureSheet from "./CaptureSheet.vue";
import EditSheet from "./EditSheet.vue";
import EntryRow from "./EntryRow.vue";
import MonthSummary from "./MonthSummary.vue";
import {
  defaultOccurrenceOn,
  madridDate,
  madridYearMonth,
  monthBounds,
  parseYearMonth,
  shiftMonth,
  type EntryType,
  type LedgerEntry,
} from "./types";

const route = useRoute();
const router = useRouter();
const queryClient = useQueryClient();
const captureType = ref<EntryType | null>(null);
const editing = ref<LedgerEntry | null>(null);
const pendingDelete = ref<LedgerEntry | null>(null);
const categoryFilter = ref<string | null>(null);
const extraCategoryEntries = ref<LedgerEntry[]>([]);
const selectedMonth = computed(
  () => parseYearMonth(typeof route.query.month === "string" ? route.query.month : null) ?? madridYearMonth(),
);
const extraEntries = ref<LedgerEntry[]>([]);

function setMonth(yearMonth: string) {
  void router.replace({ path: "/", query: { month: yearMonth } });
}

watch(selectedMonth, () => {
  extraEntries.value = [];
  extraCategoryEntries.value = [];
  categoryFilter.value = null;
});

const bounds = computed(() => monthBounds(selectedMonth.value));
const balanceQuery = useQuery({
  queryKey: computed(() => ["balance", selectedMonth.value]),
  queryFn: () => fetchBalance(bounds.value.start, bounds.value.end),
});
const entriesQuery = useQuery({
  queryKey: computed(() => ["entries", selectedMonth.value]),
  queryFn: () => fetchEntries(null, 8, bounds.value.start, bounds.value.end),
});
const monthsQuery = useQuery({
  queryKey: ["entry-months"],
  queryFn: fetchEntryMonths,
});
const captureCategories = useQuery({
  queryKey: ["categories", captureType],
  queryFn: () => fetchCategories(captureType.value ?? "expense"),
  enabled: computed(() => captureType.value !== null),
});
const editCategories = useQuery({
  queryKey: ["categories", computed(() => editing.value?.type)],
  queryFn: () => fetchCategories(editing.value?.type ?? "expense"),
  enabled: computed(() => editing.value !== null),
});
const categoryQuery = useQuery({
  queryKey: computed(() => ["entries", selectedMonth.value, categoryFilter.value]),
  queryFn: () => fetchEntries(null, 8, bounds.value.start, bounds.value.end, categoryFilter.value ?? undefined),
  enabled: computed(() => categoryFilter.value !== null),
});

const balance = computed(() => balanceQuery.data.value ?? null);
const isBalancePending = computed(() => balanceQuery.isPending.value);
const nextCursor = computed(() => entriesQuery.data.value?.next_cursor ?? null);
const captureCategoryList = computed(() => captureCategories.data.value?.categories ?? ["Uncategorized"]);
const editCategoryList = computed(() => editCategories.data.value?.categories ?? ["Uncategorized"]);
const occupiedMonths = computed(() => monthsQuery.data.value?.months ?? []);
const rows = computed(() => [...(entriesQuery.data.value?.items ?? []), ...extraEntries.value]);
const categoryRows = computed(() => [...(categoryQuery.data.value?.items ?? []), ...extraCategoryEntries.value]);
const categoryNext = computed(() => categoryQuery.data.value?.next_cursor ?? null);
const showNoData = computed(
  () => !entriesQuery.isPending.value && !balanceQuery.isPending.value && rows.value.length === 0,
);

async function loadMore() {
  const cursor = nextCursor.value;
  if (!cursor) {
    return;
  }
  const page = await fetchEntries(cursor, 8, bounds.value.start, bounds.value.end);
  extraEntries.value = [...extraEntries.value, ...page.items];
  await queryClient.setQueryData(["entries", selectedMonth.value], {
    items: entriesQuery.data.value?.items ?? [],
    next_cursor: page.next_cursor,
  });
}

function invalidate() {
  extraEntries.value = [];
  extraCategoryEntries.value = [];
  void queryClient.invalidateQueries({ queryKey: ["balance"] });
  void queryClient.invalidateQueries({ queryKey: ["entries"] });
  void queryClient.invalidateQueries({ queryKey: ["entry-months"] });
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
  await queryClient.setQueryData(["entries", selectedMonth.value, category], {
    items: categoryQuery.data.value?.items ?? [],
    next_cursor: page.next_cursor,
  });
}

function goPrev() {
  setMonth(shiftMonth(selectedMonth.value, -1));
}

function goNext() {
  setMonth(shiftMonth(selectedMonth.value, 1));
}

const saveMutation = useMutation({
  mutationFn: (payload: {
    amount: string;
    payee: string;
    notes: string;
    category: string;
    currency: string;
    occurred_at: string;
  }) =>
    createEntry({
      type: captureType.value ?? "expense",
      amount: payload.amount,
      payee: payload.payee,
      notes: payload.notes,
      category: payload.category,
      currency: payload.currency,
      occurred_at: payload.occurred_at,
    }),
  onSuccess: (created) => {
    captureType.value = null;
    setMonth(madridYearMonth(new Date(created.occurred_at)));
    invalidate();
  },
});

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
</script>

<template>
  <div class="mx-auto max-w-md space-y-8 bg-white px-4 pb-28 pt-6 text-black" data-testid="home">
    <LedgerNav active="home" />
    <MonthSummary
      :selected-month="selectedMonth"
      :occupied-months="occupiedMonths"
      :balance="balance"
      :empty="showNoData"
      @prev="goPrev"
      @next="goNext"
      @pick="setMonth($event)"
      @select-category="openCategory"
    />
    <p v-if="showNoData" class="text-sm uppercase tracking-widest" data-testid="no-data">No hay datos</p>
    <p v-else-if="isBalancePending" class="text-sm uppercase tracking-widest">Loading</p>
    <section v-if="!showNoData">
      <h2 class="mb-4 text-xs font-medium uppercase tracking-[0.2em]">Recent</h2>
      <ul class="divide-y divide-black/10" data-testid="recent-list">
        <EntryRow
          v-for="entry in rows"
          :key="entry.id"
          :entry="entry"
          @edit="editing = entry"
        />
      </ul>
      <button
        v-if="nextCursor"
        type="button"
        class="mt-6 w-full cursor-pointer border border-black py-3 text-xs uppercase tracking-[0.2em]"
        data-testid="see-more"
        @click="loadMore"
      >
        See more
      </button>
    </section>
    <div class="fixed bottom-4 left-1/2 flex -translate-x-1/2 gap-6">
      <button
        type="button"
        class="flex h-14 w-14 cursor-pointer items-center justify-center rounded-full bg-black text-2xl text-white"
        data-testid="add-expense"
        @click="captureType = 'expense'"
      >
        −
      </button>
      <button
        type="button"
        class="flex h-14 w-14 cursor-pointer items-center justify-center rounded-full border border-black bg-white text-2xl text-black"
        data-testid="add-income"
        @click="captureType = 'income'"
      >
        +
      </button>
    </div>
    <div
      v-if="categoryFilter"
      class="fixed inset-0 z-10 flex items-end bg-black/40"
      data-testid="home-category-sheet"
    >
      <div class="max-h-[80vh] w-full overflow-y-auto border-t border-black bg-white p-6">
        <div class="flex items-center justify-between">
          <h2 class="text-xs font-medium uppercase tracking-[0.25em]">{{ categoryFilter }}</h2>
          <button type="button" class="cursor-pointer text-xs uppercase tracking-widest" data-testid="close-category" @click="closeCategory">
            Close
          </button>
        </div>
        <ul class="mt-4 divide-y divide-black/10" data-testid="home-category-list">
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
          data-testid="home-see-more"
          @click="loadMoreCategory"
        >
          See more
        </button>
      </div>
    </div>
    <CaptureSheet
      :open="captureType !== null"
      :entry-type="captureType ?? 'expense'"
      :categories="captureCategoryList"
      :default-on="defaultOccurrenceOn(selectedMonth)"
      :max-on="madridDate()"
      @close="captureType = null"
      @save="saveMutation.mutate"
    />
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
