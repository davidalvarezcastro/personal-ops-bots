<script setup lang="ts">
import { ref, watch } from "vue";

import type { LedgerEntry } from "./types";

const props = defineProps<{
  entry: LedgerEntry | null;
  categories: string[];
}>();
const emit = defineEmits<{
  close: [];
  save: [category: string];
}>();

const category = ref("Uncategorized");

watch(
  () => props.entry,
  (entry) => {
    if (entry) {
      category.value = entry.category;
    }
  },
  { immediate: true },
);
</script>

<template>
  <div v-if="entry" class="fixed inset-0 z-10 flex items-end bg-black/40" data-testid="edit-sheet">
    <form class="w-full border-t border-black bg-white p-6" @submit.prevent="emit('save', category)">
      <h2 class="text-xs font-medium uppercase tracking-[0.25em]">Edit {{ entry.payee }}</h2>
      <label class="mt-5 block text-xs uppercase tracking-widest">Category
        <select v-model="category" class="mt-2 w-full border-b border-black bg-transparent py-2 outline-none" data-testid="edit-category">
          <option v-for="name in categories" :key="name" :value="name">{{ name }}</option>
        </select>
      </label>
      <div class="mt-8 flex gap-3">
        <button type="button" class="flex-1 cursor-pointer border border-black py-3 text-xs uppercase tracking-widest" @click="emit('close')">Cancel</button>
        <button type="submit" class="flex-1 cursor-pointer bg-black py-3 text-xs uppercase tracking-widest text-white" data-testid="edit-save">Save</button>
      </div>
    </form>
  </div>
</template>
