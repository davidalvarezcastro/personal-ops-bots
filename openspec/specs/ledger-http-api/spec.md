# ledger-http-api Specification

## Purpose

Lets any caller read and change the income/expense ledger over HTTP without presenting credentials, using the same period and money rules as the Telegram bot.

## Requirements

### Requirement: HTTP callers need no credentials
The HTTP ledger API MUST accept read and write requests without authentication or an operator allowlist.

#### Scenario: Balance without credentials
- **WHEN** a client requests the current-month balance over HTTP with no auth header or cookie
- **THEN** the system returns the balance payload and MUST NOT require a login

#### Scenario: Create without credentials
- **WHEN** a client submits a valid new expense over HTTP with no auth header or cookie
- **THEN** the system persists the expense

### Requirement: HTTP balance matches Telegram period rules
When a client requests a balance over HTTP with no dates, one `YYYY-MM-DD` date, or two dates, the system SHALL return the same period bounds and the same per-currency income, expense, net, and category totals as `/balance` would for those arguments (`Europe/Madrid`, integer minor units, no mixing currencies, no `transfer` rows).

#### Scenario: Default month
- **WHEN** a client requests HTTP balance with no dates during November 2026
- **THEN** the payload period is 2026-11-01 through 2026-11-30 inclusive and totals include only entries in that period, grouped by currency

#### Scenario: Invalid range
- **WHEN** a client requests HTTP balance with start after end
- **THEN** the system MUST NOT return totals and MUST respond that the date range is invalid

### Requirement: HTTP can list ledger entries newest first
The system SHALL list stored expense and income entries over HTTP, newest occurrence first, excluding `transfer` rows. The client MAY pass a positive page size; when omitted the page size MUST be 8. Each item MUST include id, type, amount in minor units, currency ISO code, payee, notes, category, payment method, occurrence time, and last-update time. Notes MUST be an empty string when the entry has none. When the client sends `start` and `end` as `YYYY-MM-DD`, the list MUST use the same period rules as HTTP balance (`Europe/Madrid`, inclusive dates) and MUST include only entries whose occurrence falls in that period. When those dates are omitted, the list MUST remain unbounded in time.

#### Scenario: Default page
- **GIVEN** twelve persisted expenses with distinct occurrence times
- **WHEN** a client lists entries over HTTP with no page size and no cursor
- **THEN** the response contains the eight newest expenses in descending occurrence order

#### Scenario: Transfers omitted
- **GIVEN** a stored `transfer` row and an expense
- **WHEN** a client lists entries over HTTP
- **THEN** the transfer is absent and the expense is present

#### Scenario: Notes present on listed item
- **GIVEN** a persisted expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`
- **WHEN** a client lists entries over HTTP
- **THEN** that item's payload includes notes `Panetone y Trenza`

#### Scenario: Period excludes other months
- **GIVEN** an expense in November 2026 and an expense in December 2026
- **WHEN** a client lists entries with start `2026-11-01` and end `2026-11-30`
- **THEN** the November expense is present and the December expense is absent

#### Scenario: Invalid list range
- **WHEN** a client lists entries with start after end
- **THEN** the system MUST NOT return items and MUST respond that the date range is invalid

#### Scenario: Period uses occurrence not last update
- **GIVEN** an expense that occurred on 2026-10-15 and whose last update is 2026-12-05
- **WHEN** a client lists entries with start `2026-10-01` and end `2026-10-31`
- **THEN** that expense is present

### Requirement: HTTP continues an entry list with a cursor
The system SHALL continue a list using an opaque cursor from the previous page, not a numeric offset. A request that sends that cursor MUST return older entries and MUST NOT repeat the previous page. When no older entries remain, the response MUST omit a next cursor. When the first page used a date period, the continuation MUST use the same period and MUST NOT return entries outside it. When the first page used a payee query, the continuation MUST use the same payee match and MUST NOT return entries that fail it.

#### Scenario: Second page via cursor
- **GIVEN** twelve persisted expenses with distinct occurrence times
- **WHEN** a client lists entries with no cursor, then lists again with the returned cursor
- **THEN** the second page contains older expenses that were not on the first page

#### Scenario: Last page has no cursor
- **GIVEN** three persisted expenses
- **WHEN** a client lists entries over HTTP with no cursor
- **THEN** the response omits a next-page cursor

#### Scenario: Cursor stays inside period
- **GIVEN** twelve November 2026 expenses and older October expenses
- **WHEN** a client lists November with start `2026-11-01` and end `2026-11-30`, then continues with the returned cursor and the same dates
- **THEN** every item on the second page occurred in November 2026

#### Scenario: Cursor stays on payee match
- **GIVEN** twelve Mercadona expenses and older Lidl expenses
- **WHEN** a client lists with payee `Mercadona`, then continues with the returned cursor and the same payee
- **THEN** every item on the second page has payee containing `Mercadona`

### Requirement: HTTP can list expenses in a category for a period
When a client lists entries with an expense category name and a start and end date, the result MUST include only expenses whose category matches that name and whose occurrence falls in that period (`Europe/Madrid`, inclusive dates). Income and other categories MUST be omitted. An unknown category name MUST be rejected without listing. Omitting category MUST keep the existing unfiltered list.

#### Scenario: Groceries in 2026
- **GIVEN** a 2026 Groceries expense, a 2026 Transport expense, and a 2025 Groceries expense
- **WHEN** a client lists entries with category `Groceries`, start `2026-01-01`, and end `2026-12-31`
- **THEN** the 2026 Groceries expense is present and the others are absent

#### Scenario: Unknown category
- **WHEN** a client lists entries with category `NotACatalog`
- **THEN** the system MUST NOT return items and MUST notify that the category is not allowed

#### Scenario: Category omitted
- **GIVEN** a Groceries expense and a Salary income in November 2026
- **WHEN** a client lists November with no category
- **THEN** both items are present

### Requirement: HTTP can list entries whose payee contains text
When a client lists entries with a non-empty payee query, the result MUST include only expense and income whose payee contains that text, ignoring letter case, newest occurrence first. Transfers MUST stay omitted. Notes MUST NOT affect the match. Omitting payee, or sending only whitespace, MUST keep the existing unfiltered list. The query MAY combine with a date period; when dates are omitted the list MUST stay unbounded in time except for the payee match.

#### Scenario: Contains match ignores case
- **GIVEN** an expense with payee `Mercadona` and an expense with payee `Lidl`
- **WHEN** a client lists entries with payee `mercadona`
- **THEN** Mercadona is present and Lidl is absent

#### Scenario: Notes are not searched
- **GIVEN** an expense with payee `Lidl` and notes `Mercadona`
- **WHEN** a client lists entries with payee `Mercadona`
- **THEN** that Lidl expense is absent

#### Scenario: Whitespace payee is omitted
- **GIVEN** a Groceries expense and a Salary income
- **WHEN** a client lists entries with payee consisting of spaces
- **THEN** both items are present

#### Scenario: Payee match without dates spans months
- **GIVEN** a Mercadona expense in October 2026 and a Mercadona expense in March 2025
- **WHEN** a client lists entries with payee `Mercadona` and no start or end
- **THEN** both expenses are present

### Requirement: HTTP can record expense and income
The system SHALL persist an expense or income over HTTP when the body includes type, a valid amount, a non-empty payee or source, and a category allowed for that type (or omit category to store `Uncategorized`). Amount parsing MUST match Telegram (comma or dot, fraction digits allowed for that currency). Currency MAY be an ISO code, catalog symbol, or listed alias (`RMB`, `JP¥`, `¥`); when omitted it MUST be `EUR`. Aliases MUST store the matching ISO code. Optional `notes` MUST be stored as given after trim; when omitted or blank, stored notes MUST be empty.

#### Scenario: Expense created
- **WHEN** a client posts type `expense`, amount `12,50`, payee `Mercadona`, and category `Groceries`
- **THEN** the system stores 1250 EUR minor units, currency `EUR`, payee `Mercadona`, category `Groceries`, type `expense`, payment method `card`

#### Scenario: Expense created in USD
- **WHEN** a client posts type `expense`, amount `12,50`, currency `USD`, payee `Starbucks`, and category `Food & Drinks`
- **THEN** the system stores 1250 USD minor units and currency `USD`

#### Scenario: Expense created with RMB
- **WHEN** a client posts type `expense`, amount `12,50`, currency `RMB`, payee `Shop`, and category `Shopping`
- **THEN** the system stores 1250 CNY minor units and currency `CNY`

#### Scenario: Missing payee rejected
- **WHEN** a client posts type `expense` and amount `10` with an empty payee
- **THEN** the system MUST NOT persist an entry and MUST notify that merchant is required

#### Scenario: Expense created with notes
- **WHEN** a client posts type `expense`, amount `45.8`, payee `Mercadillo Navidad`, category `Groceries`, and notes `Panetone y Trenza`
- **THEN** the system stores payee `Mercadillo Navidad` and notes `Panetone y Trenza`

### Requirement: HTTP can set occurrence day on create
The system SHALL persist an optional `occurred_at` calendar day (`YYYY-MM-DD` in `Europe/Madrid`) on HTTP create. The same field name `occurred_at` MUST be used on create and on the stored entry. When omitted, occurrence MUST equal recording time. When present, that day MUST be today or earlier and MUST become the stored occurrence used by lists and month occupancy. An invalid or future day MUST be rejected without persisting. Create MAY send a date-only value; responses MUST return `occurred_at` as an instant whose Madrid calendar day is that date.

#### Scenario: Create without occurred_at
- **WHEN** a client posts type `expense`, amount `12,50`, payee `Mercadona`, and category `Groceries` with no `occurred_at`
- **THEN** occurrence equals recording time

#### Scenario: Create with October day
- **GIVEN** today is 6 December 2026
- **WHEN** a client posts an expense with `occurred_at` `2026-10-15`
- **THEN** the stored occurrence is 15 October 2026 in `Europe/Madrid` and recording time is 6 December 2026

#### Scenario: Future occurred_at rejected
- **GIVEN** today is 6 December 2026
- **WHEN** a client posts an expense with `occurred_at` `2026-12-07`
- **THEN** the system MUST NOT persist an entry and MUST notify that the occurrence day is invalid

### Requirement: HTTP entry includes recording time
Each HTTP entry representation MUST include `occurred_at`, `created_at`, and `updated_at`.

#### Scenario: Created entry payload
- **WHEN** a client creates an expense
- **THEN** the response includes `occurred_at`, `created_at`, and `updated_at`

### Requirement: HTTP can change an entry category
The system SHALL update a persisted entry's category, payee, and notes over HTTP when the id exists. Category, when supplied, MUST be allowed for that entry's type. Payee, when supplied, MUST be non-empty after trim. Notes, when supplied, MUST be stored after trim (blank becomes empty). Omitted fields MUST stay unchanged. Occurrence time MUST NOT change. Recording time MUST NOT change. Last-update time MUST become the time of a successful patch.

#### Scenario: Recategorize uncategorized expense
- **GIVEN** an expense id whose category is `Uncategorized`
- **WHEN** a client sets that entry's category to `Groceries` over HTTP
- **THEN** the stored category is `Groceries` and amount and payee are unchanged

#### Scenario: Unknown id
- **WHEN** a client updates a ledger id that does not exist
- **THEN** the system MUST NOT create an entry and MUST notify that the entry was not found

#### Scenario: Patch payee and notes keeps occurrence
- **GIVEN** an expense that occurred in October 2026
- **WHEN** a client sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza` over HTTP in December 2026
- **THEN** payee and notes are stored as given, occurrence remains October 2026, recording time is unchanged, and last-update time is in December 2026

### Requirement: HTTP can delete an entry
The system SHALL remove a persisted expense or income over HTTP when the id exists. After deletion the entry MUST NOT appear in lists or balance totals.

#### Scenario: Delete then balance
- **GIVEN** an expense of 500 cents in the current month
- **WHEN** a client deletes that entry over HTTP
- **THEN** a current-month balance no longer includes those 500 cents

#### Scenario: Delete unknown id
- **WHEN** a client deletes a ledger id that does not exist
- **THEN** the system MUST notify that the entry was not found

### Requirement: HTTP process serves the SPA on the same origin
When the HTTP process is started with the built web assets present, it SHALL serve the ledger SPA for browser navigations that are not ledger API paths. `/api/v1` routes MUST keep their JSON behavior. A client that requests `/`, `/year`, `/find`, `/auto`, or `/entries` MUST receive the SPA document so Vue history routing works. API calls from that origin MUST succeed without a separate CORS origin.

#### Scenario: Home document
- **WHEN** a client GET `/` with no credentials
- **THEN** the response is the SPA HTML and MUST NOT be a JSON error

#### Scenario: Client route fallback
- **WHEN** a client GET `/entries`
- **THEN** the response is the SPA HTML

#### Scenario: Year document
- **WHEN** a client GET `/year`
- **THEN** the response is the SPA HTML

#### Scenario: Find document
- **WHEN** a client GET `/find`
- **THEN** the response is the SPA HTML

#### Scenario: Auto document
- **WHEN** a client GET `/auto`
- **THEN** the response is the SPA HTML

#### Scenario: API still JSON
- **WHEN** a client GET `/api/v1/balance`
- **THEN** the response is the balance JSON payload

### Requirement: HTTP can list months that have entries
The system SHALL list calendar months (`YYYY-MM`) in timezone `Europe/Madrid` that contain at least one stored expense or income. Transfer rows MUST NOT create a month. Months MUST be newest first. A month with no such entries MUST be omitted.

#### Scenario: Occupied months only
- **GIVEN** expenses in October 2026 and December 2026 and none in November 2026
- **WHEN** a client requests the months that have entries
- **THEN** the payload includes `2026-12` and `2026-10` and MUST NOT include `2026-11`

### Requirement: HTTP can read expense history for a calendar year
The system SHALL return cashflow totals for a requested calendar year in timezone `Europe/Madrid`. The year MUST be `YYYY`. The payload MUST include that year’s inclusive start and end dates, and per currency: year expense total, year income total, year net (income minus expense), year expense totals by category, and twelve monthly buckets January–December each with expense total, income total, net, and expense by category. Transfer rows MUST be omitted. Months with no expense or income MUST still appear with zero totals. A currency with income and no expense MUST still appear. An invalid year MUST be rejected.

#### Scenario: Year with two months
- **GIVEN** a Groceries expense in March 2026 and a Transport expense in April 2026, both EUR
- **WHEN** a client requests expense history for year `2026`
- **THEN** the response year is 2026, March includes Groceries, April includes Transport, and the year expense total is their sum

#### Scenario: Invalid year
- **WHEN** a client requests expense history with year `26`
- **THEN** the system MUST NOT return monthly buckets and MUST notify that the year is invalid

#### Scenario: Income-only year
- **GIVEN** a Salary income in June 2026 EUR and no expenses that year
- **WHEN** a client requests expense history for year `2026`
- **THEN** the payload includes EUR with year income equal to that Salary, year expense zero, year net equal to income, and June income matching that amount

#### Scenario: Net is income minus expense
- **GIVEN** 2026 EUR expense of 1500 and EUR income of 180000
- **WHEN** a client requests expense history for year `2026`
- **THEN** EUR year net is 178500

### Requirement: HTTP can list recurring rules
The system SHALL list stored recurring rules over HTTP without credentials. Each item MUST include id, type, amount in minor units, currency ISO code, payee, notes, category, day of month, enabled flag, created calendar day, and next due calendar day.

#### Scenario: List includes created and next
- **GIVEN** an enabled `Gym` expense rule created 1 November 2026 next due 1 January 2027
- **WHEN** a client lists recurring rules over HTTP with no auth header
- **THEN** that item includes payee `Gym`, created day `2026-11-01`, and next due `2027-01-01`

### Requirement: HTTP can create a recurring rule
The system SHALL persist a recurring rule over HTTP when the body includes type, a valid amount, a non-empty payee, and a day of month from 1 through 28. Amount, currency, category, and notes MUST follow HTTP create-entry rules. Duplicate type, payee, and day MUST be rejected. Creating an enabled rule whose next due is today MUST post that day's entry.

#### Scenario: Create gym rule
- **WHEN** a client posts type `expense`, amount `45`, payee `Gym`, category `Subscriptions`, and day of month 1
- **THEN** the system stores that enabled rule

#### Scenario: Duplicate rejected
- **GIVEN** an expense rule for `Gym` on day 1
- **WHEN** a client posts another expense rule for `Gym` on day 1
- **THEN** the system MUST NOT persist a second rule

### Requirement: HTTP can update a recurring rule
The system SHALL change a stored rule's amount, currency, payee, category, notes, day of month, or enabled flag over HTTP without rewriting entries already posted by that rule. Type MUST NOT change. Duplicate type, payee, and day after the update MUST be rejected. Unknown id MUST be reported as not found.

#### Scenario: Pause via HTTP
- **GIVEN** an enabled `Gym` rule
- **WHEN** a client sets that rule's enabled flag to false
- **THEN** later due ticks MUST NOT post for it

#### Scenario: Unknown rule
- **WHEN** a client updates a recurring id that does not exist
- **THEN** the system MUST notify that the rule was not found

### Requirement: HTTP can delete a recurring rule
The system SHALL remove a stored rule over HTTP without deleting ledger entries it posted. Unknown id MUST be reported as not found.

#### Scenario: Delete keeps entry
- **GIVEN** a rule that posted a `Gym` expense
- **WHEN** a client deletes that rule
- **THEN** the `Gym` expense remains and later lists omit the rule

### Requirement: HTTP listed entry includes generating-rule id
Each HTTP ledger-entry representation MUST include `source_rule_id`. When the entry was posted by a recurring rule, that field MUST be the rule's id. When the entry was recorded by hand, that field MUST be null.

#### Scenario: Auto entry has rule id
- **GIVEN** a due rule posted an expense
- **WHEN** a client lists entries over HTTP
- **THEN** that item's `source_rule_id` is the generating rule's id

#### Scenario: Manual entry has null rule id
- **GIVEN** a hand-recorded Mercadona expense
- **WHEN** a client lists entries over HTTP
- **THEN** that item's `source_rule_id` is null

