<script setup lang="ts">
defineProps<{ active: "home" | "year" | "find" | "auto" }>();
</script>

<template>
  <nav class="flex justify-center gap-8" data-testid="ledger-nav">
    <RouterLink
      to="/"
      class="text-[11px] uppercase tracking-[0.25em]"
      :class="active === 'home' ? 'text-black' : 'cursor-pointer text-black/45'"
      data-testid="nav-home"
    >
      Home
    </RouterLink>
    <RouterLink
      to="/year"
      class="text-[11px] uppercase tracking-[0.25em]"
      :class="active === 'year' ? 'text-black' : 'cursor-pointer text-black/45'"
      data-testid="nav-year"
    >
      Year
    </RouterLink>
    <RouterLink
      to="/find"
      class="text-[11px] uppercase tracking-[0.25em]"
      :class="active === 'find' ? 'text-black' : 'cursor-pointer text-black/45'"
      data-testid="nav-find"
    >
      Find
    </RouterLink>
    <RouterLink
      to="/auto"
      class="text-[11px] uppercase tracking-[0.25em]"
      :class="active === 'auto' ? 'text-black' : 'cursor-pointer text-black/45'"
      data-testid="nav-auto"
    >
      Auto
    </RouterLink>
  </nav>
</template>
