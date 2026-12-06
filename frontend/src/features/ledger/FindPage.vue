<script setup lang="ts">
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, ref } from "vue";

import { deleteEntry, fetchCategories, fetchEntries, patchEntry } from "./api";
import EditSheet from "./EditSheet.vue";
import EntryRow from "./EntryRow.vue";
import LedgerNav from "./LedgerNav.vue";
import type { LedgerEntry } from "./types";

const queryClient = useQueryClient();
const draft = ref("");
const applied = ref("");
const extraEntries = ref<LedgerEntry[]>([]);
const editing = ref<LedgerEntry | null>(null);
const pendingDelete = ref<LedgerEntry | null>(null);

const entriesQuery = useQuery({
  queryKey: computed(() => ["find-entries", applied.value]),
  queryFn: () => fetchEntries(null, 8, undefined, undefined, undefined, applied.value),
  enabled: computed(() => applied.value.length > 0),
});
const editCategories = useQuery({
  queryKey: ["categories", computed(() => editing.value?.type)],
  queryFn: () => fetchCategories(editing.value?.type ?? "expense"),
  enabled: computed(() => editing.value !== null),
});

const rows = computed(() => [...(entriesQuery.data.value?.items ?? []), ...extraEntries.value]);
const nextCursor = computed(() => entriesQuery.data.value?.next_cursor ?? null);
const editCategoryList = computed(() => editCategories.data.value?.categories ?? ["Uncategorized"]);

function search() {
  extraEntries.value = [];
  applied.value = draft.value.trim();
}

async function loadMore() {
  const cursor = nextCursor.value;
  if (!cursor || !applied.value) {
    return;
  }
  const page = await fetchEntries(cursor, 8, undefined, undefined, undefined, applied.value);
  extraEntries.value = [...extraEntries.value, ...page.items];
  await queryClient.setQueryData(["find-entries", applied.value], {
    items: entriesQuery.data.value?.items ?? [],
    next_cursor: page.next_cursor,
  });
}

function invalidate() {
  extraEntries.value = [];
  void queryClient.invalidateQueries({ queryKey: ["find-entries"] });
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
</script>

<template>
  <div class="mx-auto max-w-md space-y-8 bg-white px-4 pb-12 pt-6 text-black" data-testid="find">
    <LedgerNav active="find" />
    <form class="space-y-3" @submit.prevent="search">
      <label class="block text-xs font-medium uppercase tracking-[0.2em]" for="find-payee">Payee</label>
      <input
        id="find-payee"
        v-model="draft"
        class="w-full border border-black px-3 py-2 text-sm"
        data-testid="find-payee"
      />
      <button
        type="submit"
        class="w-full cursor-pointer border border-black py-3 text-xs uppercase tracking-[0.2em]"
        data-testid="find-search"
      >
        Search
      </button>
    </form>
    <section v-if="applied">
      <ul class="divide-y divide-black/10" data-testid="find-list">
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
