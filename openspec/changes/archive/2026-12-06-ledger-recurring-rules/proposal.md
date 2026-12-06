# Proposal

## Why

Ad-hoc `/expense` and HOME capture stay. Recurring charges (gym on the 1st, car payment on the 10th) still have to be typed every month. The operator needs a rule that posts the same `LedgerEntry` the existing views already know.

## What Changes

- A recurring rule stores type (expense or income), amount, currency, payee, category, notes, monthly day 1–28, enabled flag, created time, and next run date (`Europe/Madrid`).
- Payee identifies the rule. A second rule with the same type, same payee (case-insensitive), and same day MUST be rejected. One merchant + one day = one automatic charge.
- Due rules post through the existing record expense/income path. HOME, YEAR, FIND, and `/balance` do not gain a new entry type. YEAR chart and summary stay as they are.
- Posted rows keep a generating-rule id. HOME (and other `EntryRow` lists) show an `AUTO` badge. YEAR stacks, totals, and outlines MUST NOT show that badge.
- Editing a rule changes future posts only and MUST NOT change type. Amount edits use the same decimal text as capture. Deleting a rule MUST NOT delete past entries. Pause skips due dates without backfill. Catch-up after downtime posts each missed due date once with that date as occurrence. A failed hourly tick MUST retry on the next interval.
- Web `AUTO` destination: list rules with created and next dates; create/edit/delete/pause. Telegram `/recurring` list/add/edit/on/off/del. Help and the command menu include it. Auto-posts MUST NOT ping Telegram. The due job runs in the bot process.

**Assumed:** cadence is monthly day-of-month only (1–28). No weekly/yearly/last-day. Tick at least hourly in the bot container. Creating a rule whose next date is today posts immediately. HTTP stays unauthenticated. No Compose third service.

## Capabilities

### New Capabilities

- `ledger-recurring`: monthly rules that post ordinary ledger entries on a Madrid calendar day

### Modified Capabilities

- `ledger-http-api`: CRUD for rules; listed entries expose generating-rule id when present
- `ledger-web`: AUTO destination; rule list with created/next; AUTO badge on movement rows
- `telegram-guidance`: `/recurring` in help and the command menu
- `operator-logging`: structured event when a due rule posts

## Impact

Domain `RecurringRule` + post-due use case calling existing record handlers; SQLite rules table + optional `source_rule_id` on entries; HTTP `/api/v1/recurring`; Vue AUTO page + `EntryRow` badge; Telegram `/recurring*`; hourly tick in the bot process. Tests for uniqueness, next-date, catch-up, pause, HTTP, Vue, Telegram parse, `pnpm type-check`.
