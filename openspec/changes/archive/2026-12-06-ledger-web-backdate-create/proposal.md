# Proposal

## Why

Web create always stamps occurrence as “now”, so a movement added while looking at October lands in the current month. Telegram can keep recording time = occurrence; web needs an occurrence date on create so month lists, occupancy, and year insights stay keyed to when the money happened.

## What Changes

- Web capture collects an occurrence calendar date (`Europe/Madrid`). Default is a day in the month home currently shows. On success, home shows that occurrence month (not forced to today).
- HTTP create accepts an optional occurrence date. When omitted, occurrence equals recording time (Telegram and other clients unchanged).
- Domain stores `created_at` as recording time. Telegram: `created_at` and occurrence are the same instant. Web backdate: occurrence is the chosen Madrid day; `created_at` (and `updated_at` on insert) is now.
- Lists, month occupancy, balances, and year insights keep using occurrence, never `created_at` or `updated_at`.
- Edit still must not change occurrence or `created_at`.

**Assumed:** one field name `occurred_at` everywhere (domain, SQLite, HTTP create, HTTP read, SPA). Create/form send a Madrid calendar day `YYYY-MM-DD`; storage and list JSON are an instant on that day. `created_at` / `updated_at` are instants. Date-only on the form (no time). Past and today allowed; a future calendar day is rejected. Default day: Madrid today if the visible month is the current month, otherwise the 1st of the visible month.

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `ledger-entries`: occurrence on Telegram record stays “now”; `created_at` is recording time; lists still sort/filter by occurrence
- `ledger-http-api`: POST may include `occurred_at` as a calendar day; responses expose `occurred_at`, `created_at`, `updated_at`
- `ledger-web`: capture date; after save, stay on the occurrence month

## Impact

`LedgerEntry`, record commands/handlers, SQLite `created_at` + backfill, HTTP `EntryCreate`/`EntryOut`, Vue `CaptureSheet`/`HomePage`/`createEntry`. Telegram handlers omit the date. No FX, no PATCH of occurrence.
