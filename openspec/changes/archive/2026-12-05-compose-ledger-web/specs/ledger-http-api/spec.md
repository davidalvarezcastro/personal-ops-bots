# Spec Delta

## ADDED Requirements

### Requirement: HTTP process serves the SPA on the same origin
When the HTTP process is started with the built web assets present, it SHALL serve the ledger SPA for browser navigations that are not ledger API paths. `/api/v1` routes MUST keep their JSON behavior. A client that requests `/` or `/entries` MUST receive the SPA document so Vue history routing works. API calls from that origin MUST succeed without a separate CORS origin.

#### Scenario: Home document
- **WHEN** a client GET `/` with no credentials
- **THEN** the response is the SPA HTML and MUST NOT be a JSON error

#### Scenario: Client route fallback
- **WHEN** a client GET `/entries`
- **THEN** the response is the SPA HTML

#### Scenario: API still JSON
- **WHEN** a client GET `/api/v1/balance`
- **THEN** the response is the balance JSON payload
