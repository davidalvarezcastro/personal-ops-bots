# Design

## Context

See proposal.md for why. Ledger writes go through `RecordExpenseHandler` / `RecordIncomeHandler` and `LedgerEntry` (expense or income only). SQLite WAL is shared by the bot process and FastAPI. Schema grows via `metadata.create_all` plus `_ensure_*` ALTER helpers. SPA chrome is `LedgerNav` (`HOME` / `YEAR` / `FIND`); `GET /{path}` already falls through to `index.html`. PTB v21 has no job loop today. YEAR cashflow is aggregates only.

## Goals / Non-Goals

**Goals:**
- Domain `RecurringRule` plus a due-post use case that records through existing expense/income commands
- SQLite rules table, nullable `source_rule_id` on entries, uniqueness on type + folded payee + day
- HTTP `/api/v1/recurring` and `source_rule_id` on `EntryOut`
- Vue `AUTO` + `EntryRow` badge; Telegram `/recurring`; hourly tick in the bot process

**Non-Goals:**
- Weekly/yearly/last-day cadences, FX, budgets, Chart.js
- A third Compose service or HTTP-side scheduler
- Telegram messages on auto-post
- YEAR chart/summary changes
- Cascading delete of posted entries
- Unique constraint on (payee, day) ignoring type

## Decisions

1. **`RecurringRule` is not an `EntryType`.** Due posts build `RecordExpenseCommand` / `RecordIncomeCommand` with `occurred_at` = `occurrence_at_madrid_noon(due_day)` and `source_rule_id`, then persist through `persist_expense` / `persist_income` in the **same** UoW as advancing `next_due`. Alternative: call `RecordExpenseHandler.handle` — rejected (nested UoW / two commits). Alternative: a third ledger type — rejected (YEAR, FIND, `/balance` already treat only expense/income).

2. **`source_rule_id` on `LedgerEntry`, optional, no FK.** Survives rule delete so HOME still shows `AUTO`. ALTER existing DBs: `source_rule_id VARCHAR NULL`. Manual records leave it `None`. Extend `_record` / both record commands with the optional id.

3. **Identity unique index `(type, payee_fold, day_of_month)`.** Persist `payee_fold = payee.casefold()` for SQLite uniqueness; domain also rejects duplicates before insert. Same merchant two days, two merchants one day, and expense vs income on the same merchant/day remain allowed.

4. **Next due is a stored `date`.** `next_due(day_of_month, today)` is the next calendar day with that day-of-month that is `>= today` (months always have 1–28). Create of an enabled rule uses that function; if `next_due == today`, post then advance one month in the same unit of work. After each post, `next_due = add_month(due)`. Disabled rules are skipped. Enable recomputes `next_due` from today and does not catch up skipped months.

5. **Catch-up is a while-loop in `PostDueRecurringHandler`.** While enabled and `next_due <= today`, post that day then advance. One SQLite writer plus advancing `next_due` before the next iteration avoids double posts. Tick does not notify Telegram.

6. **Hourly `asyncio` task in the bot process**, started from PTB `post_init`, cancelled on shutdown. Sleep 3600s (and run once at startup). A failed tick MUST log `recurring.tick_failed` and MUST NOT cancel the loop (`CancelledError` still stops shutdown). Do not add `python-telegram-bot[job-queue]` / APScheduler. HTTP does not run the ticker; creating a rule due today still posts in the create handler so AUTO/HTTP work without waiting for the bot.

7. **UoW grows `rules`.** `AbstractUnitOfWork` exposes `AbstractRecurringRuleRepository` beside `entries`. SQLAlchemy UoW opens both on the same session.

8. **HTTP `/api/v1/recurring`.** `GET` list, `POST` create, `PATCH` `{id}` amount/currency/payee/category/notes/day/enabled, `DELETE` `{id}`. PATCH MUST NOT change type. Amount on create/patch is decimal text (`45` / `45,00`), same as entries — never raw minor units. Unauthenticated like the rest of the ledger. Dates as `YYYY-MM-DD`. `EntryOut.source_rule_id: str | None`. SPA `/auto` is covered by the existing fallback; add a GET `/auto` test next to `/find`.

9. **Vue `AutoPage` + nav `AUTO`.** Reuse capture field patterns (amount as decimal text via `amountInputFromCents`, currency, payee, category, notes, day 1–28, enabled). Type is chosen on create and locked on edit. List created and next as Madrid calendar days (`YYYY-MM-DD` into `formatOccurrenceDate`). `EntryRow` shows `AUTO` when `source_rule_id` is non-null; YEAR does not use `EntryRow`.

10. **Telegram `/recurring`.** Default `/recurring` lists payee, type, day, enabled, next due. Subcommands: `add`, `edit`, `on`, `off`, `del` (parse in `parser.py`, dispatch like `/expense`). Help + `MENU_COMMANDS` include it. Unauthorized path unchanged.

## Risks / Trade-offs

- [Bot down, HTTP up] → Create-due-today still posts; missed days catch up on next bot tick or next create/enable path that runs the handler. Operators who only run HTTP need the bot for hourly catch-up.
- [Two processes tick] → Only the bot ticks. If an operator later starts a second bot, unique next_due updates plus SQLite locking make a duplicate post unlikely; do not run two bots.
- [Orphan `source_rule_id`] → Badge remains after delete; acceptable per spec.
- [Hourly lag after midnight] → Startup tick plus hourly sleep; worst case just under one hour unless the process was stopped.
- [Tick exception] → Log and retry next interval; do not leave the bot running with a dead task.

## Migration Plan

1. Deploy bot+web that call `create_schema` (new table + ALTER `source_rule_id`).
2. Existing entries read `source_rule_id=None`.
3. Rollback: revert image; leftover `recurring_rules` table and column are unused. Do not drop columns in rollback.

## Open Questions

None.
