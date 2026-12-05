# Proposal

## Why

Home shows one month. There is no way to see how expense by category moved across a year, or a single summary for that longer range. The operator has to page month by month.

## What Changes

- A second view, **Year**, opened from a two-word strip (`HOME` / `YEAR`) at the top of the ledger chrome. Default range is the **current calendar year** in `Europe/Madrid`.
- That view shows **expense only**: a monthly evolution chart (stacked by category) for the selected year, and below it a **global summary** of the same range (total expense, per-category totals and share, period label).
- The operator can change year with chevrons (adjacent year enabled only if that year has expenses) and by picking a year. An empty year shows `No hay datos`.
- HTTP exposes a year expense series so the SPA does not call balance twelve times.

**Nav choice:** not a hamburger and not a third FAB. The app has two destinations; Inditex chrome is a pair of uppercase labels (`HOME` active = black, inactive = `text-black/45`), same tracking as the month title. A drawer would hide the only extra screen; FABs stay for capture on home.

**Assumed:** income stays on the month home, not this chart. Several currencies render as stacked blocks like home (no FX). Chart is CSS bars with a categorical palette (home chrome stays black/white), no chart library. Range is a full calendar year, not an arbitrary start–end.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-web`: year view, chart, summary, `HOME`/`YEAR` strip.
- `ledger-http-api`: year expense history payload; SPA fallback for `/year`.

## Impact

- Vue route `/year`, shared strip, Insights page, Vitest + `pnpm type-check`.
- Query service + GET `/api/v1/expense-year?year=YYYY`.
- Reuse `entry-months` to know which years have data.
- FastAPI already serves unknown paths as SPA HTML.
