# Spec Delta

## MODIFIED Requirements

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

### Requirement: HTTP can change an entry category
The system SHALL update a persisted entry's category, payee, and notes over HTTP when the id exists. Category, when supplied, MUST be allowed for that entry's type. Payee, when supplied, MUST be non-empty after trim. Notes, when supplied, MUST be stored after trim (blank becomes empty). Omitted fields MUST stay unchanged. Occurrence time MUST NOT change. Last-update time MUST become the time of a successful patch.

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
- **THEN** payee and notes are stored as given, occurrence remains October 2026, and last-update time is in December 2026
