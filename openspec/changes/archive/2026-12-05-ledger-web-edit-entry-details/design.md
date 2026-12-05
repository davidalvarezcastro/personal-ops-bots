# Design

## Context

`LedgerEntry` already has `occurred_at` (set at record time) and `notes`. HTTP PATCH and `EditSheet` only send `category`. `ChangeEntryCategoryCommand` / `change_category` never touch payee or notes. Month list, occupancy, and balance filter on `occurred_at`. There is no `updated_at`. Home rows show payee, notes, amount, and category — not a calendar date.

## Goals

- Edit payee and notes (with category) without rewriting occurrence.
- Persist `updated_at` so detail can show a later modification.
- Show occurrence day/month/year on each home row in Inditex chrome.
- Keep month membership on `occurred_at`.

## Decisions

1. **Immutable occurrence, separate last-write clock.** Domain keeps `occurred_at` on record. Add `updated_at` (UTC datetime). Record sets both to the same instant. Any successful mutation sets only `updated_at` to `datetime.now(UTC)`. List/query/occupancy/balance stay on `occurred_at`.

2. **SQLite ALTER like notes.** `_ensure_updated_at_column`: add `updated_at` if missing; backfill `updated_at = occurred_at` so historical rows do not jump months or look freshly edited. ORM column NOT NULL after backfill.

3. **One domain mutation.** Extend `change_category` or add `update_details(category, payee, notes)` that validates category catalog, rejects blank payee, stores `notes.strip()`, never assigns `occurred_at`. Prefer one method used by one command (`ChangeEntryCategoryCommand` renamed in code to `UpdateLedgerEntryCommand` with optional fields, **or** keep the command name and add optional `payee` / `notes`). HTTP PATCH: omitted keys unchanged (load current, overlay supplied). Web always sends category, payee, and notes from the form.

4. **API JSON.** `EntryOut` adds `updated_at` (ISO). `occurred_at` stays. `EntryPatch`: `category`, `payee`, `notes` all optional; empty payee when the key is present is 4xx merchant required.

5. **Date on the row.** Format `occurred_at` in `Europe/Madrid` as uppercase day + English month abbreviation + year (`15 OCT 2026`), `text-[11px]`, `tracking-[0.18em]`, `text-black/45`, not a button. Do not show `updated_at` on the row. Edit sheet may show a second muted line `UPDATED 5 DEC 2026` when `updated_at` calendar day (Madrid) differs from occurrence; skip that line when they are the same day to keep the sheet sparse.

6. **Edit sheet fields.** Same stacked black/white inputs as capture: merchant, notes (optional), category. Amount and date read-only if shown at all (occurrence date as the same uppercase label). Save stays PATCH.

7. **Type-check.** Vue date helpers MUST NOT use `split("-").map(Number)` into `Date.UTC`. Prefer slice/parts helpers that type as `number`. Tasks include `pnpm type-check` as well as Vitest.

## Risks / Trade-offs

- **[Backfill vs NOW() default]** → Copy `occurred_at`, not SQLite `CURRENT_TIMESTAMP`, so old rows are not “modified today”.
- **[Partial PATCH vs always-all-fields]** → HTTP stays PATCH-optional; SPA sends all three so a blank notes field clears notes.
- **[English month abbr vs Spanish]** → Existing home month chrome is English (`DECEMBER 2026`); keep English for the row date.

## Migration Plan

1. Domain + ORM + ALTER + command/handler.
2. HTTP schemas and PATCH.
3. Vue `EditSheet` / `EntryRow` / types; Vitest + `pnpm type-check`.
4. Existing DBs pick up the column on next process start (same as `notes`).

Rollback: unused `updated_at` is harmless; revert PATCH extra fields and UI.

## Open Questions

- None.
