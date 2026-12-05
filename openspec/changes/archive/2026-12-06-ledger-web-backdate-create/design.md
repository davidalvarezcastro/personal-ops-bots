# Design

## Context

See proposal.md. `LedgerEntry` already takes optional `occurred_at` on `record_*`, but HTTP and Telegram never pass it; `_record` sets `occurred_at` and `updated_at` to the same instant. Home `onSuccess` forces `selectedMonth` to Madrid today (`HomePage.vue`). Lists/year already filter `occurred_at`. There is no `created_at` column.

## Goals / Non-Goals

**Goals:**
- Optional occurrence day on the write command as `occurred_at`; Telegram omits it.
- Persist `created_at`; keep list/occupancy/year on `occurred_at`.
- Capture date control; after save, show the occurrence month.

**Non-Goals:**
- Telegram command tokens for a date.
- PATCH of occurrence or `created_at`.

## Decisions

1. **One name: `occurred_at`.** Do not use `occurred_on`. Create/form send `YYYY-MM-DD` (Madrid). Domain/SQLite/list JSON store an instant whose Madrid calendar date is that day: noon `Europe/Madrid` converted to UTC (avoids DST midnight edges). `created_at` and `updated_at` are instants. Do not rename the column.

2. **`created_at` on insert only.** `_record` always sets `created_at = updated_at = now`. If `occurred_at` is omitted, set it to that same now. `update_details` still only bumps `updated_at`. SQLite: `_ensure_created_at_column` ALTER + backfill `created_at = occurred_at`.

3. **Validate the day in the application/domain, not the Vue control alone.** Parse create `occurred_at` as `YYYY-MM-DD`. Reject if Madrid calendar day > Madrid today (`InvalidDateFormatError` or a small domain error reused as 400). Commands grow optional `occurred_at: datetime | None`.

4. **HTTP.** `EntryCreate.occurred_at: date | None`. `EntryOut.occurred_at` datetime plus `created_at`. Telegram handlers unchanged.

5. **SPA.** `CaptureSheet` native `input type="date"` (`max` = Madrid today). Default from home’s `selectedMonth`: if that month is current, today; else `YYYY-MM-01`. Save sends `occurred_at` as `YYYY-MM-DD`. `onSuccess` sets `selectedMonth` from the created entry’s `occurred_at` instant (Madrid `YYYY-MM`), not `madridYearMonth()`.

6. **Type-check.** Date strings via slices/`Number`, not `split("-").map(Number)` into `Date.UTC`. `pnpm type-check` in tasks.

## Risks / Trade-offs

- **[Noon vs start-of-day]** → Noon Madrid keeps the stored instant inside the intended local day across DST.
- **[Default 1st of past month]** → Operator can still pick another day in that month; cheaper than guessing “last shop day”.

## Migration Plan

1. Domain + command + SQLite `created_at` + tests (Telegram path: times equal).
2. HTTP `occurred_at` day + 400 future; `created_at` on `EntryOut`.
3. Capture date + home month after save; `pnpm type-check` then Vitest.

Existing rows: `created_at = occurred_at`.

## Open Questions

- None.
