<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, ref } from "vue";

import { createRecurring, deleteRecurring, fetchCategories, fetchRecurring, patchRecurring } from "./api";
import LedgerNav from "./LedgerNav.vue";
import {
  CURRENCIES,
  amountInputFromCents,
  formatCents,
  formatOccurrenceDate,
  type EntryType,
  type RecurringRule,
} from "./types";

const queryClient = useQueryClient();
const creating = ref(false);
const editing = ref<RecurringRule | null>(null);
const pendingDelete = ref<RecurringRule | null>(null);
const entryType = ref<EntryType>("expense");
const amount = ref("");
const payee = ref("");
const notes = ref("");
const category = ref("Uncategorized");
const currency = ref("EUR");
const dayOfMonth = ref(1);
const enabled = ref(true);

const rulesQuery = useQuery({
  queryKey: ["recurring"],
  queryFn: fetchRecurring,
});
const categoriesQuery = useQuery({
  queryKey: computed(() => ["categories", entryType.value]),
  queryFn: () => fetchCategories(entryType.value),
  enabled: computed(() => creating.value || editing.value !== null),
});

const rules = computed(() => rulesQuery.data.value ?? []);
const empty = computed(() => !rulesQuery.isPending.value && rules.value.length === 0);
const categoryList = computed(() => categoriesQuery.data.value?.categories ?? ["Uncategorized"]);

function openCreate() {
  editing.value = null;
  entryType.value = "expense";
  amount.value = "";
  payee.value = "";
  notes.value = "";
  category.value = "Uncategorized";
  currency.value = "EUR";
  dayOfMonth.value = 1;
  enabled.value = true;
  creating.value = true;
}

function openEdit(rule: RecurringRule) {
  creating.value = false;
  editing.value = rule;
  entryType.value = rule.type;
  amount.value = amountInputFromCents(rule.amount_cents, rule.currency);
  payee.value = rule.payee;
  notes.value = rule.notes;
  category.value = rule.category;
  currency.value = rule.currency;
  dayOfMonth.value = rule.day_of_month;
  enabled.value = rule.enabled;
}

function calendarLabel(day: string) {
  return formatOccurrenceDate(day);
}

const saveMutation = useMutation({
  mutationFn: async () => {
    const body = {
      type: entryType.value,
      amount: amount.value,
      payee: payee.value,
      notes: notes.value,
      category: category.value,
      currency: currency.value,
      day_of_month: dayOfMonth.value,
      enabled: enabled.value,
    };
    if (editing.value) {
      await patchRecurring(editing.value.id, {
        amount: body.amount,
        payee: body.payee,
        notes: body.notes,
        category: body.category,
        currency: body.currency,
        day_of_month: body.day_of_month,
        enabled: body.enabled,
      });
      return;
    }
    await createRecurring(body);
  },
  onSuccess: async () => {
    creating.value = false;
    editing.value = null;
    await queryClient.invalidateQueries({ queryKey: ["recurring"] });
  },
});

const pauseMutation = useMutation({
  mutationFn: (rule: RecurringRule) => patchRecurring(rule.id, { enabled: !rule.enabled }),
  onSuccess: async () => {
    await queryClient.invalidateQueries({ queryKey: ["recurring"] });
  },
});

const deleteMutation = useMutation({
  mutationFn: (id: string) => deleteRecurring(id),
  onSuccess: async () => {
    pendingDelete.value = null;
    await queryClient.invalidateQueries({ queryKey: ["recurring"] });
  },
});
</script>

<template>
  <div class="mx-auto max-w-md space-y-8 bg-white px-4 pb-12 pt-6 text-black" data-testid="auto">
    <LedgerNav active="auto" />
    <p v-if="empty" data-testid="auto-empty">No data</p>
    <ul v-else class="divide-y divide-black/10" data-testid="auto-list">
      <li v-for="rule in rules" :key="rule.id" class="py-4" :data-testid="`auto-row-${rule.payee}`">
        <p class="font-medium">{{ rule.payee }}</p>
        <p class="mt-1 text-xs uppercase tracking-widest">
          {{ rule.category }} · {{ rule.type }} · day {{ rule.day_of_month }} · {{ rule.enabled ? "on" : "off" }}
        </p>
        <p class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="auto-created">
          {{ calendarLabel(rule.created_on) }}
        </p>
        <p class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="auto-next">
          {{ calendarLabel(rule.next_due) }}
        </p>
        <p class="mt-1 text-sm">{{ formatCents(rule.amount_cents, rule.currency) }}</p>
        <div class="mt-3 flex gap-3">
          <button type="button" class="cursor-pointer text-xs uppercase tracking-widest" data-testid="auto-edit" @click="openEdit(rule)">
            Edit
          </button>
          <button type="button" class="cursor-pointer text-xs uppercase tracking-widest" data-testid="auto-pause" @click="pauseMutation.mutate(rule)">
            {{ rule.enabled ? "Pause" : "Resume" }}
          </button>
          <button type="button" class="cursor-pointer text-xs uppercase tracking-widest" data-testid="auto-delete" @click="pendingDelete = rule">
            Delete
          </button>
        </div>
      </li>
    </ul>
    <button
      type="button"
      class="w-full cursor-pointer border border-black py-3 text-xs uppercase tracking-[0.2em]"
      data-testid="auto-add"
      @click="openCreate"
    >
      Add rule
    </button>
    <div v-if="creating || editing" class="fixed inset-0 z-10 flex items-end bg-black/40" data-testid="auto-sheet">
      <form class="w-full border-t border-black bg-white p-6" @submit.prevent="saveMutation.mutate()">
        <h2 class="text-xs font-medium uppercase tracking-[0.25em]">{{ editing ? "Edit rule" : "New rule" }}</h2>
        <label class="mt-5 block text-xs uppercase tracking-widest">Type
          <select
            v-model="entryType"
            class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none"
            data-testid="auto-type"
            :disabled="editing !== null"
          >
            <option value="expense">expense</option>
            <option value="income">income</option>
          </select>
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Amount
          <input v-model="amount" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-amount" required />
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Currency
          <select v-model="currency" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-currency">
            <option v-for="code in CURRENCIES" :key="code" :value="code">{{ code }}</option>
          </select>
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Merchant
          <input v-model="payee" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-payee" required />
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Notes
          <input v-model="notes" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-notes" />
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Category
          <select v-model="category" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-category">
            <option v-for="name in categoryList" :key="name" :value="name">{{ name }}</option>
          </select>
        </label>
        <label class="mt-5 block text-xs uppercase tracking-widest">Day
          <input v-model.number="dayOfMonth" type="number" min="1" max="28" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="auto-day" required />
        </label>
        <label class="mt-5 flex items-center gap-2 text-xs uppercase tracking-widest">
          <input v-model="enabled" type="checkbox" data-testid="auto-enabled" />
          Enabled
        </label>
        <div class="mt-8 flex gap-3">
          <button type="button" class="flex-1 cursor-pointer border border-black py-3 text-xs uppercase tracking-widest" @click="creating = false; editing = null">Cancel</button>
          <button type="submit" class="flex-1 cursor-pointer bg-black py-3 text-xs uppercase tracking-widest text-white" data-testid="auto-save">Save</button>
        </div>
      </form>
    </div>
    <div v-if="pendingDelete" class="fixed inset-0 z-20 flex items-center justify-center bg-black/40">
      <div class="w-full max-w-sm border border-black bg-white p-6">
        <p class="text-sm">Delete {{ pendingDelete.payee }}?</p>
        <div class="mt-6 flex gap-3">
          <button type="button" class="flex-1 cursor-pointer border border-black py-2 text-xs uppercase tracking-widest" @click="pendingDelete = null">Cancel</button>
          <button type="button" class="flex-1 cursor-pointer bg-black py-2 text-xs uppercase tracking-widest text-white" data-testid="auto-confirm-delete" @click="deleteMutation.mutate(pendingDelete.id)">
            Delete
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
