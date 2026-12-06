# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
