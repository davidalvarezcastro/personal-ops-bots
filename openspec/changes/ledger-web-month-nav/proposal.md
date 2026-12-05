# Proposal

## Why

Home shows this month’s summary but lists the newest entries across all time, so “See more” mixes other months under a December header. The operator needs to move between months that actually have ledger activity, with a month picker for jumps that skip empty months.

## What Changes

- Default home still opens on the current calendar month (`Europe/Madrid`). Summary and the eight-row list (and its cursor pager) MUST cover **that same month**.
- Header chrome: chevron previous, month label, chevron next. Chevrons stay visible for layout. A chevron MUST be disabled (not activatable, no move) when the **adjacent** calendar month has no expense or income rows. Empty months are not skipped by chevrons; October after an empty November is reached only via the picker.
- Tapping the month label MUST open a month-level date picker so the operator can select any calendar month (including empty ones). An empty selected month MUST show the message `No hay datos` instead of a zero EUR summary.
- Example: only November and December 2026 have rows. Opening home in December enables previous and disables next. After previous, November disables previous and enables next.
- HTTP list accepts the same `start`/`end` period as balance. Cursor pagination stays inside that period. A months index endpoint lists calendar months (`YYYY-MM`, Madrid) that have at least one non-transfer entry, so the SPA can enable arrows.
- Saving a new expense or income still records “now”. After a successful create, home MUST show the current month (where the new row lives).
- Out of scope: Telegram `/balance` (already has dates), editing `occurred_at`, year-only navigation, URL routing for months.

**Assumed:** disabled chevrons stay in place at low opacity (not removed) so the title does not shift. The picker may land on an empty month; chevrons do not. Native `input type="month"` is enough. Copy for empty months is `No hay datos`.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-http-api`: list entries may be bounded by the same date period as balance; expose which calendar months contain entries.
- `ledger-web`: home is a selected month (default current); list matches that month; month chrome with disabled arrows and a month picker.

## Impact

- Application list query and SQL `list_recent` gain an optional `DatePeriod`.
- HTTP `GET /api/v1/entries` gains `start`/`end`; new read of occupied months; SPA `api.ts`, `HomePage`, `MonthSummary`.
- Tests: list query/repo/HTTP for period + cursor; HTTP months index; Vitest for Nov/Dec chevron enablement, picker, `No hay datos`, list scoped to month, create returns to current month.
- Telegram, Compose, and GHCR image layout unchanged.
