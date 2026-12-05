# Tasks

## 1. List period on the query and HTTP API

- [x] 1.1 Extend `list_recent` and the list query to accept an optional Madrid `DatePeriod`; verify unit tests that a November range omits December rows and that omitted dates still return all-time pages (`ledger-http-api`)
- [x] 1.2 Pass `start`/`end` on `GET /api/v1/entries` through the same date parsers as balance (invalid range rejected); verify HTTP tests for period filter, invalid range, and cursor continuation that stays inside November (`ledger-http-api`)

## 2. Occupied months index

- [x] 2.1 Add a read of occurrence timestamps and a query that unique-sorts `YYYY-MM` in `Europe/Madrid`, omitting transfers and empty months; verify a unit test that October and December appear and November does not (`ledger-http-api`)
- [x] 2.2 Expose `GET /api/v1/entry-months` as `{ "months": [...] }` newest first; verify an HTTP test for the occupied-months-only scenario (`ledger-http-api`)

## 3. Home month chrome and scoped data

- [x] 3.1 Send `start`/`end` for the selected Madrid month on balance and entries, key queries by month, and clear pager extras on month change; verify a frontend test that December home does not list November rows (`ledger-web`)
- [x] 3.2 Render chevron previous/next (~44px) with `disabled` and low opacity when the adjacent calendar month is missing from the months index; verify a test that December with only November also occupied enables previous and disables next, and after previous November disables previous and enables next (`ledger-web`)
- [x] 3.3 Open a native month picker from the month label; on an empty month show `No hay datos` instead of EUR zeros; pointer cursor only on enabled chevrons and the label; verify tests that picking empty November shows `no-data`, picking October changes period, and a disabled previous control has no `cursor-pointer` (`ledger-web`)
- [x] 3.4 After a successful create, set the selected month to the current Madrid month; verify a frontend test that recording from an October view shows December and the new row (`ledger-web`)

## 4. Integration checks

- [x] 4.1 From `backend/`, run pytest for list, HTTP, and months tests and verify they pass
- [x] 4.2 From `frontend/`, run `pnpm test` and verify the suite passes

## Workflow follow-up

- Archive the change after review.
