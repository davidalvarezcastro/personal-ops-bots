<script setup lang="ts">
import { computed, ref, watch } from "vue";

import { formatOccurrenceDate, madridCalendarDay, type LedgerEntry } from "./types";

const props = defineProps<{
  entry: LedgerEntry | null;
  categories: string[];
}>();
const emit = defineEmits<{
  close: [];
  save: [payload: { category: string; payee: string; notes: string }];
  remove: [];
}>();

const payee = ref("");
const notes = ref("");
const category = ref("Uncategorized");
const showUpdated = computed(() => {
  const entry = props.entry;
  if (!entry) {
    return false;
  }
  return madridCalendarDay(entry.updated_at) !== madridCalendarDay(entry.occurred_at);
});

watch(
  () => props.entry,
  (entry) => {
    if (entry) {
      payee.value = entry.payee;
      notes.value = entry.notes;
      category.value = entry.category;
    }
  },
  { immediate: true },
);

function submit() {
  emit("save", { category: category.value, payee: payee.value, notes: notes.value });
}
</script>

<template>
  <div v-if="entry" class="fixed inset-0 z-10 flex items-end bg-black/40" data-testid="edit-sheet">
    <form class="w-full border-t border-black bg-white p-6" @submit.prevent="submit">
      <h2 class="text-xs font-medium uppercase tracking-[0.25em]">Edit</h2>
      <p class="mt-3 text-[11px] uppercase tracking-[0.18em] text-black/45" data-testid="edit-occurred">
        {{ formatOccurrenceDate(entry.occurred_at) }}
      </p>
      <p
        v-if="showUpdated"
        class="mt-1 text-[11px] uppercase tracking-[0.18em] text-black/45"
        data-testid="edit-updated"
      >
        Updated {{ formatOccurrenceDate(entry.updated_at) }}
      </p>
      <label class="mt-5 block text-xs uppercase tracking-widest">{{ entry.type === "expense" ? "Merchant" : "Source" }}
        <input v-model="payee" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="edit-payee" required />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Notes
        <input v-model="notes" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="edit-notes" />
      </label>
      <label class="mt-5 block text-xs uppercase tracking-widest">Category
        <select v-model="category" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="edit-category">
          <option v-for="name in categories" :key="name" :value="name">{{ name }}</option>
        </select>
      </label>
      <div class="mt-8 flex gap-3">
        <button type="button" class="flex-1 cursor-pointer border border-black py-3 text-xs uppercase tracking-widest" @click="emit('close')">Cancel</button>
        <button type="submit" class="flex-1 cursor-pointer bg-black py-3 text-xs uppercase tracking-widest text-white" data-testid="edit-save">Save</button>
      </div>
      <button
        type="button"
        class="mt-4 w-full cursor-pointer py-2 text-xs uppercase tracking-widest underline"
        data-testid="edit-delete"
        @click="emit('remove')"
      >
        Delete
      </button>
    </form>
  </div>
</template>
