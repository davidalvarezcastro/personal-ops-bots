# Spec Delta

## ADDED Requirements

### Requirement: Operator can find entries by payee
The ledger SHALL offer a `FIND` view with a payee field. After the operator submits a non-empty query, FIND MUST list matching expense and income rows newest first, eight at a time, with type, amount, currency, payee, notes when non-empty, category, and occurrence date. Empty or whitespace-only query MUST show no rows and MUST NOT load the unbounded ledger. Rows MUST use the same edit and delete as home.

#### Scenario: Mercadona across months
- **GIVEN** a Mercadona expense in March 2025 and a Mercadona expense in October 2026 and a Lidl expense
- **WHEN** the operator opens FIND and searches `mercadona`
- **THEN** both Mercadona rows are listed and Lidl is absent

#### Scenario: Empty query does not dump the ledger
- **GIVEN** stored expenses exist
- **WHEN** the operator opens FIND without a query
- **THEN** no ledger rows are listed

#### Scenario: Longer find list
- **GIVEN** twelve Mercadona expenses
- **WHEN** the operator searches `Mercadona` on FIND and then uses the longer-list control
- **THEN** older matching rows appear that were not on the first eight

#### Scenario: Edit from find does not change month
- **GIVEN** FIND lists an October Mercadona expense while the calendar is December 2026
- **WHEN** the operator opens that row, sets payee to `Mercadillo Navidad`, and saves
- **THEN** FIND still lists that row in October with the new payee

## MODIFIED Requirements

### Requirement: Operator can move between home and year
The ledger chrome SHALL show three uppercase destinations, `HOME`, `YEAR`, and `FIND`, on home, year, and find. Choosing `HOME` SHALL show the month home. Choosing `YEAR` SHALL show the year insights view. Choosing `FIND` SHALL show the payee find view. The current destination MUST be visually distinct from the others. Capture FABs MUST remain on home and MUST NOT appear on year or find.

#### Scenario: Open year from home
- **WHEN** the operator chooses `YEAR`
- **THEN** the year insights view is shown and the capture controls are not on that view

#### Scenario: Return to home
- **GIVEN** the operator is on year insights
- **WHEN** the operator chooses `HOME`
- **THEN** the month home is shown

#### Scenario: Open find from home
- **WHEN** the operator chooses `FIND`
- **THEN** the payee find view is shown and the capture controls are not on that view
