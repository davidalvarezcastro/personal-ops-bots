# Design

## Context

See `proposal.md` for motivation. `DatePeriod` already maps Madrid calendar dates to UTC half-open bounds (`start_utc`, `end_exclusive_utc`). HTTP balance already takes `start`/`end`. `GET /api/v1/entries` and `LedgerEntryListQueryService` / `list_recent` have no period: keyset on `(occurred_at, id)` only. Home loads `fetchBalance()` (implicit current month) and `fetchEntries(null, 8)` (all time), then appends pager pages into `extraEntries`. `MonthSummary` only prints `monthLabel(balance.start)`. Occupied-month detection must use Madrid dates, not SQLite `strftime` on UTC.

## Goals / Non-Goals

**Goals:**
- Same `DatePeriod` for list and balance on home.
- Occupied-month index for adjacent-arrow enablement, computed in application code from UTC instants + `Europe/Madrid`.
- Keep keyset pagination; period is request params, not encoded in the cursor.

**Non-Goals:**
- Telegram changes, `occurred_at` editing, Vue routes per month, a custom year/month grid (native `input type="month"`).

## Decisions

### 1. Reuse `start`/`end` on `GET /api/v1/entries`

Same query names and `parse_iso_date` / `resolve_period` as balance, except **omitted dates stay all-time** so existing unscoped list tests and callers keep working. The SPA always sends the first and last day of the selected month.

`list_recent` gains an optional period: `occurred_at >= start_utc AND occurred_at < end_exclusive_utc` plus the existing keyset predicate. Cursor continues only when the client repeats the same `start`/`end`.

**Alternative:** `month=YYYY-MM`. Rejected: two period languages next to balance.

### 2. Occupied months as a separate query

`GET /api/v1/entry-months` returns `{ "months": ["2026-12", "2026-10"] }` newest first. Query service loads occurrence timestamps of non-transfer rows (id not needed), converts each to a Madrid calendar date, unique `YYYY-MM`. Personal ledger size makes a full scan acceptable.

Repository stays a port: e.g. `list_occurrence_times()` returning `datetime`s. Do not group in SQL.

**Alternative:** skip-empty arrows (December → October). Rejected: operator asked adjacent occupancy only; picker covers gaps.

**Alternative:** hide arrows. Rejected: chrome keeps both chevrons so the title does not shift.

### 3. SPA month state and chrome

`selectedMonth` is `YYYY-MM` in Madrid. Default: current Madrid month via `Intl.DateTimeFormat` (`timeZone: "Europe/Madrid"`). `queryKey` includes that month for balance, entries, and months index. Changing month clears `extraEntries`.

Header in `MonthSummary`: previous chevron button (~44px tap target, thin stroke, not `<` text), month label (existing uppercase tracking), next chevron. Tapping the label activates a visually hidden `input type="month"`. Enabled chevrons: black + `cursor-pointer`. Disabled: `disabled`, ~25% opacity, same box size, no pointer cursor. Occupancy is adjacent `YYYY-MM` in the months index.

When the selected month has no rows (picker or empty ledger), hide currency totals and the entry list and show `No hay datos` (`data-testid="no-data"`). FABs stay so the operator can add.

On create success, set `selectedMonth` to the current Madrid month, then invalidate. Edit/delete stay on the viewed month.

**Alternative:** infer occupancy by probing `GET /entries?start&end&limit=1` for prev and next. Rejected: two extra round-trips per view vs one index.

## Risks / Trade-offs

- [SQLite UTC vs Madrid DST] → Convert in Python/JS with `ZoneInfo` / `Intl`, never `strftime` on stored UTC.
- [Cursor from another period] → Period filter still applied; result may be empty. SPA always sends matching dates.
- [Native `type=month` look] → Hide the input; the label remains the tappable title. Fallback: if the control does not open, the label still displays the month.
- [Empty month vs zero EUR] → Treat “no rows in selected month” as `No hay datos`, including a brand-new empty ledger.
- [Create while viewing the past] → Jumping to current month is abrupt but matches “now” occurrence; documented in specs.

## Migration Plan

Additive HTTP query params and a new GET. Old list clients omit dates and keep all-time pages. Deploy web + API together so the SPA never requests months the old image cannot serve. Rollback: revert SPA first, then API (new params unused).

## Open Questions

None. Empty-month copy, chevron chrome, and the November/December adjacent example are recorded in the proposal and specs.
