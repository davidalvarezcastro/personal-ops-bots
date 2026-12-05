# Spec Delta

## MODIFIED Requirements

### Requirement: HTTP can list ledger entries newest first
The system SHALL list stored expense and income entries over HTTP, newest occurrence first, excluding `transfer` rows. The client MAY pass a positive page size; when omitted the page size MUST be 8. Each item MUST include id, type, amount in minor units, currency ISO code, payee, notes, category, payment method, and occurrence time. Notes MUST be an empty string when the entry has none. When the client sends `start` and `end` as `YYYY-MM-DD`, the list MUST use the same period rules as HTTP balance (`Europe/Madrid`, inclusive dates) and MUST include only entries whose occurrence falls in that period. When those dates are omitted, the list MUST remain unbounded in time.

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

### Requirement: HTTP continues an entry list with a cursor
The system SHALL continue a list using an opaque cursor from the previous page, not a numeric offset. A request that sends that cursor MUST return older entries and MUST NOT repeat the previous page. When no older entries remain, the response MUST omit a next cursor. When the first page used a date period, the continuation MUST use the same period and MUST NOT return entries outside it.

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

## ADDED Requirements

### Requirement: HTTP can list months that have entries
The system SHALL list calendar months (`YYYY-MM`) in timezone `Europe/Madrid` that contain at least one stored expense or income. Transfer rows MUST NOT create a month. Months MUST be newest first. A month with no such entries MUST be omitted.

#### Scenario: Occupied months only
- **GIVEN** expenses in October 2026 and December 2026 and none in November 2026
- **WHEN** a client requests the months that have entries
- **THEN** the payload includes `2026-12` and `2026-10` and MUST NOT include `2026-11`
