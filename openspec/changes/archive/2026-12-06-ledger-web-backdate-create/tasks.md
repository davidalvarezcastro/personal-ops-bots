# Tasks

## 1. Domain recording times

- [x] 1.1 Add `created_at` on `LedgerEntry`; on `record_expense` / `record_income` set `created_at` and `updated_at` to now, and set `occurred_at` to now when omitted. Verify Telegram-style record keeps occurrence = `created_at`.
- [x] 1.2 Accept an occurrence instant (Madrid noon for a past/today day) on record commands; reject a Madrid day after today. Verify October occurrence + December `created_at`; future day not persisted.
- [x] 1.3 ORM column + `_ensure_created_at_column` ALTER and backfill `created_at = occurred_at`. Verify existing rows get `created_at`.
- [x] 1.4 `update_details` still must not assign `occurred_at` or `created_at`. Verify PATCH-style edit leaves both frozen.

## 2. HTTP create

- [x] 2.1 Optional `occurred_at` on `EntryCreate`; map to occurrence instant; omit → now. Verify POST without date equals times; POST `2026-10-15` lists in October.
- [x] 2.2 `EntryOut.created_at`; future/invalid `occurred_at` 400. Verify payload has `created_at`; `2026-12-07` when today is 6 Dec is 400.
- [x] 2.3 PATCH still does not change occurrence or `created_at`. Verify December notes edit keeps October occurrence and original `created_at`.

## 3. Web capture

- [x] 3.1 Capture date control; default today on current month, 1st on another month; `max` today; POST `occurred_at`. Verify HomePage/CaptureSheet tests for those defaults.
- [x] 3.2 After save, set home month from the created entry’s Madrid `YYYY-MM`. Verify October create from December home stays on October with the new row.
- [x] 3.3 Types/api `created_at` + optional `occurred_at`; no `split("-").map(Number)` into `Date.UTC`. Verify `pnpm type-check` then `pnpm test`.

## 4. Verify

- [x] 4.1 `cd backend && uv run pytest` for record, HTTP create `occurred_at`, and PATCH frozen times.
