<script setup lang="ts">
import { computed, ref, watch } from "vue";

import { CURRENCIES, type EntryType } from "./types";

const props = defineProps<{
  open: boolean;
  entryType: EntryType;
  categories: string[];
  defaultOn: string;
  maxOn: string;
}>();
const emit = defineEmits<{
  close: [];
  save: [payload: { amount: string; payee: string; notes: string; category: string; currency: string; occurred_at: string }];
}>();

const amount = ref("");
const payee = ref("");
const notes = ref("");
const category = ref("Uncategorized");
const currency = ref("EUR");
const occurredAt = ref(props.defaultOn);
const title = computed(() => (props.entryType === "expense" ? "Expense" : "Income"));

watch(
  () => props.open,
  (open) => {
    if (open) {
      amount.value = "";
      payee.value = "";
      notes.value = "";
      category.value = "Uncategorized";
      currency.value = "EUR";
      occurredAt.value = props.defaultOn;
    }
  },
);

function submit() {
  emit("save", {
    amount: amount.value,
    payee: payee.value,
    notes: notes.value,
    category: category.value,
    currency: currency.value,
    occurred_at: occurredAt.value,
  });
}
</script>

<template>
  <div v-if="open" class="fixed inset-0 z-10 flex items-end bg-black/40" data-testid="capture-sheet">
    <form class="w-full border-t border-black bg-white p-6" @submit.prevent="submit">
      <h2 class="text-xs font-medium uppercase tracking-[0.25em]">{{ title }}</h2>
      <label class="mt-5 block text-xs uppercase tracking-widest">Amount
        <input v-model="amount" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="amount" required />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Currency
        <select v-model="currency" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="currency">
          <option v-for="code in CURRENCIES" :key="code" :value="code">{{ code }}</option>
        </select>
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Date
        <input
          v-model="occurredAt"
          type="date"
          class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none"
          data-testid="occurred-at"
          :max="maxOn"
          required
        />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">{{ entryType === "expense" ? "Merchant" : "Source" }}
        <input v-model="payee" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="payee" required />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Notes
        <input v-model="notes" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="notes" />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Category
        <select v-model="category" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="category">
          <option v-for="name in categories" :key="name" :value="name">{{ name }}</option>
        </select>
      </label>
      <div class="mt-8 flex gap-3">
        <button type="button" class="flex-1 cursor-pointer border border-black py-3 text-xs uppercase tracking-widest" @click="emit('close')">Cancel</button>
        <button type="submit" class="flex-1 cursor-pointer bg-black py-3 text-xs uppercase tracking-widest text-white" data-testid="save">Save</button>
      </div>
    </form>
  </div>
</template>
