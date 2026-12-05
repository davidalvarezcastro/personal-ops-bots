# Design

## Context

See `proposal.md` for motivation. Home is `HomePage.vue` plus `MonthSummary`, `EntryRow`, `CaptureSheet`, `EditSheet`. Palette is Tailwind `stone` with `shadow-sm` cards. Add controls are `fixed bottom-4` rose/emerald circles. `EntryRow` edit/delete are `<button>` without `cursor-pointer`. Header `RouterLink` to `/entries` is a separate page (`EntriesPage.vue`) that renders `EntryRow` with no `@edit` / `@remove`. Bottom `See more` stays on home and does wire those events. `styles.css` is only `@import "tailwindcss"`. No domain or HTTP changes.

## Goals / Non-Goals

**Goals:**

- One home surface; pager on home; edit/delete on every visible row.
- Black/white sparse chrome inspired by inditex.com, using Tailwind tokens and a system sans stack.
- Pointer cursor on interactive controls; list padding so FABs never steal taps.

**Non-Goals:**

- New npm UI kits, webfonts, or Inditex trademarks.
- Changing capture/edit fields, amounts, or API clients.

## Decisions

### 1. Tokens in CSS, not a design-system package

Set page background white, text black, and a shared `cursor-pointer` utility on buttons and add controls in `styles.css` / component classes. Replace `bg-stone-*`, `text-stone-*`, and colored FABs with `black` / `white` / thin borders.

**Alternative:** import ABC Monument Grotesk. Rejected: licensed; system `-apple-system, Helvetica, sans-serif` is enough.

### 2. Drop `/entries`

Delete the header link, `EntriesPage.vue`, and the `/entries` route. Home is the only list. Bottom pager (`data-testid="see-more"`) is the only older-rows control. Router tests: `/entries` MUST NOT be a named list route.

**Alternative:** keep `/entries` and wire edit. Rejected: two lists, operator already asked to drop the header control.

### 3. FAB clearance

Keep `fixed` bottom-center add buttons. Add bottom padding on the home column (about FAB height + gap, e.g. `pb-28`) so the last row and pager sit above them. Restyle FABs as black (expense) and white-with-black-border (income) or both black with a `−` / `+` glyph; larger tap target, `cursor-pointer`.

**Alternative:** move add buttons into the header. Rejected: operator said placement is correct.

### 4. Tests

Vitest: no `/entries`; home has no header See more link; after pager click, edit on a newly loaded row opens `EditSheet`; class/style assertions for `cursor-pointer` on edit; list container includes bottom padding class. Do not require visual screenshot tests.

## Risks / Trade-offs

- [SPA fallback still serves `/entries` HTML] → Vue has no that route; operator lands on empty view unless we add a redirect. Redirect `/entries` → `/` is optional; prefer delete the route only.
- [High-contrast FABs look harsh] → Accept; matches the reference site.

## Migration Plan

1. Tokens + cursor + FAB restyle + list padding.
2. Remove `/entries` and header link; pager-only tests including edit after load.
3. `pnpm test`.
