# Tasks

## 1. Domain and persistence

- [x] 1.1 Add `RecurringRule` (type, amount, currency, payee, `payee_fold`, category, notes, day 1–28, enabled, created day, next due) with uniqueness on type + folded payee + day. Verify unit tests: day 29 rejected; `gym` vs `Gym` on day 1 rejected; Netflix same day allowed; same payee day 1 and 15 allowed; expense vs income same payee/day allowed.
- [x] 1.2 Add `next_due(day_of_month, today)` and month advance. Verify 6 Dec + day 6 → 6 Dec; 6 Dec + day 1 → 1 Jan; after posting 1 Dec → next 1 Jan.
- [x] 1.3 Add optional `source_rule_id` on `LedgerEntry.record_*` and both record commands. Verify auto record stores the id; `/expense` path leaves it `None`.
- [x] 1.4 Map `recurring_rules` plus unique index, ALTER nullable `source_rule_id`, extend UoW `rules`. Verify `create_schema` on a legacy entries table reads `source_rule_id is None` and can insert a rule.

## 2. Due posts

- [x] 2.1 Implement `PostDueRecurringHandler`: enabled rules with `next_due <= today` post via `persist_expense` / `persist_income` in the same UoW (Madrid noon occurrence), log a structured event without the bot token, advance next due; loop for catch-up. Verify two missed months post two entries; income due posts income; disabled November is skipped; enable on 6 Dec sets next due 1 Jan with no backfill; edit amount leaves old entry; delete rule keeps entries; auto-post does not call Telegram send.

## 3. HTTP API

- [x] 3.1 `GET/POST/PATCH/DELETE /api/v1/recurring` without auth. Verify list includes created and next; create gym; duplicate 400; pause stops posts; unknown id 404; delete keeps posted expense; create with day = today posts immediately.
- [x] 3.2 Add `source_rule_id` on `EntryOut`. Verify listed auto row has the rule id and listed manual row is null. Verify `GET /auto` returns SPA HTML.

## 4. Telegram and bot tick

- [x] 4.1 Add `/recurring` list/add/edit/on/off/del for allowlisted operators; help and `MENU_COMMANDS` include it. Verify help lists `/recurring`; unauthorized `/recurring` is silent; list shows Gym and next due.
- [x] 4.2 Start an hourly asyncio tick (and one run at startup) in the bot process only. A failed tick MUST log and retry. Verify a due rule posts when the tick runs; a boom on the first tick still runs a later tick; HTTP process does not start the ticker.

## 5. Web AUTO and badge

- [x] 5.1 Add `AUTO` to `LedgerNav` (`/auto`, `nav-auto`) and `AutoPage`: list type/amount/currency/payee/category/day/enabled/created/next; create/edit/pause/resume/delete; decimal amount on edit; type locked on edit; no FABs; empty `No data`. Verify Gym created + next dates; empty copy; create from AUTO lists the rule; edit shows `45,00`; FABs absent.
- [x] 5.2 Add `source_rule_id` on the frontend entry type. `EntryRow` shows `AUTO` when it is set. Verify HOME auto Gym has the badge, manual Mercadona does not; YEAR chart/summary has no `AUTO` text. From `frontend/`, `pnpm type-check` then `pnpm test`; both succeed.

## Workflow follow-up

- Archive the change after review (`/opsx-archive`) when asked.
- Open a PR from `feature/ledger-recurring-rules` when asked.
