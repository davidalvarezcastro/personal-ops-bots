<script setup lang="ts">
import { computed } from "vue";

import { categoryFillClass, formatCents, sharePercent, type CategoryTotal } from "./types";

const props = defineProps<{
  rows: CategoryTotal[];
  totalCents: number;
  currency: string;
  clickable?: boolean;
  testidPrefix?: string;
}>();

const emit = defineEmits<{
  select: [category: string];
}>();

const names = computed(() => props.rows.map((row) => row.category));
</script>

<template>
  <ul class="mt-6 space-y-3 text-sm" data-testid="category-shares">
    <li v-for="row in rows" :key="row.category">
      <component
        :is="clickable ? 'button' : 'div'"
        :type="clickable ? 'button' : undefined"
        class="w-full text-left"
        :class="clickable ? 'cursor-pointer' : undefined"
        :data-testid="clickable ? (testidPrefix ?? 'year-category-') + row.category : undefined"
        @click="clickable ? emit('select', row.category) : undefined"
      >
        <div class="flex items-baseline justify-between gap-3">
          <span class="flex min-w-0 items-center gap-2">
            <span class="inline-block h-2.5 w-2.5 shrink-0 rounded-sm" :class="categoryFillClass(row.category, names)" />
            <span class="truncate">{{ row.category }}</span>
          </span>
          <span class="shrink-0 tabular-nums text-black/70">
            {{ formatCents(row.amount_cents, currency) }} · {{ sharePercent(row.amount_cents, totalCents) }}
          </span>
        </div>
        <div class="mt-1.5 h-1 overflow-hidden rounded-full bg-black/10">
          <div
            class="h-full rounded-full"
            :class="categoryFillClass(row.category, names)"
            :style="{ width: sharePercent(row.amount_cents, totalCents) }"
          />
        </div>
      </component>
    </li>
  </ul>
</template>
