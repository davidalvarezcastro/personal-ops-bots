# Spec Delta

## MODIFIED Requirements

### Requirement: HTTP process serves the SPA on the same origin
When the HTTP process is started with the built web assets present, it SHALL serve the ledger SPA for browser navigations that are not ledger API paths. `/api/v1` routes MUST keep their JSON behavior. A client that requests `/`, `/year`, or `/entries` MUST receive the SPA document so Vue history routing works. API calls from that origin MUST succeed without a separate CORS origin.

#### Scenario: Home document
- **WHEN** a client GET `/` with no credentials
- **THEN** the response is the SPA HTML and MUST NOT be a JSON error

#### Scenario: Client route fallback
- **WHEN** a client GET `/entries`
- **THEN** the response is the SPA HTML

#### Scenario: Year document
- **WHEN** a client GET `/year`
- **THEN** the response is the SPA HTML

#### Scenario: API still JSON
- **WHEN** a client GET `/api/v1/balance`
- **THEN** the response is the balance JSON payload

## ADDED Requirements

### Requirement: HTTP can read expense history for a calendar year
The system SHALL return expense totals for a requested calendar year in timezone `Europe/Madrid`. The year MUST be `YYYY`. The payload MUST include that year’s inclusive start and end dates, and per currency: year expense total, year expense totals by category, and twelve monthly buckets January–December each with expense total and expense by category. Income and `transfer` rows MUST be omitted. Months with no expense MUST still appear with zero totals. An invalid year MUST be rejected.

#### Scenario: Year with two months
- **GIVEN** a Groceries expense in March 2026 and a Transport expense in April 2026, both EUR
- **WHEN** a client requests expense history for year `2026`
- **THEN** the response year is 2026, March includes Groceries, April includes Transport, and the year expense total is their sum

#### Scenario: Invalid year
- **WHEN** a client requests expense history with year `26`
- **THEN** the system MUST NOT return monthly buckets and MUST notify that the year is invalid
