# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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

### Requirement: HTTP process serves the SPA on the same origin
When the HTTP process is started with the built web assets present, it SHALL serve the ledger SPA for browser navigations that are not ledger API paths. `/api/v1` routes MUST keep their JSON behavior. A client that requests `/`, `/year`, `/find`, or `/entries` MUST receive the SPA document so Vue history routing works. API calls from that origin MUST succeed without a separate CORS origin.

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

#### Scenario: API still JSON
- **WHEN** a client GET `/api/v1/balance`
- **THEN** the response is the balance JSON payload
