# Spec Delta

## ADDED Requirements

### Requirement: Operator can move between home and year
The ledger chrome SHALL show two uppercase destinations, `HOME` and `YEAR`, on both the month home and the year view. Choosing `HOME` SHALL show the month home. Choosing `YEAR` SHALL show the year insights view. The current destination MUST be visually distinct from the other. Capture FABs MUST remain on home and MUST NOT appear on year.

#### Scenario: Open year from home
- **WHEN** the operator chooses `YEAR`
- **THEN** the year insights view is shown and the capture controls are not on that view

#### Scenario: Return to home
- **GIVEN** the operator is on year insights
- **WHEN** the operator chooses `HOME`
- **THEN** the month home is shown

### Requirement: Year insights default to the current calendar year
When the operator opens year insights with no other year chosen, the system SHALL show the current calendar year in timezone `Europe/Madrid`.

#### Scenario: Open year in December 2026
- **WHEN** the operator opens year insights during December 2026
- **THEN** the visible range is calendar year 2026

### Requirement: Year insights show expense evolution by category
For the selected year the system SHALL chart monthly expense totals stacked by expense category, one column per calendar month January through December of that year. Income MUST NOT appear in the chart. Months with no expense MUST still occupy a column. When the year has no expenses the view MUST show `No hay datos` rather than a zero chart.

#### Scenario: Stacked months
- **GIVEN** Groceries expense in March 2026 and Transport expense in March and April 2026
- **WHEN** the operator views year 2026
- **THEN** March’s column includes Groceries and Transport and April’s column includes Transport

#### Scenario: Empty year
- **WHEN** the operator views a calendar year with no expenses
- **THEN** the view shows `No hay datos`

### Requirement: Year insights show a summary of the selected range
Below the chart the system SHALL show the selected range (that calendar year) and, per currency that has expense in the range, total expense and each expense category with its amount. Categories with no expense in the range MUST be omitted.

#### Scenario: Year totals
- **GIVEN** 2026 expenses of 1000 EUR Groceries and 500 EUR Transport
- **WHEN** the operator views year 2026
- **THEN** the summary names 2026, shows 1500 EUR expense, Groceries 1000 EUR, and Transport 500 EUR

### Requirement: Operator can change the insights year
The operator SHALL be able to move to the previous or next calendar year when that year has at least one expense, and SHALL be able to pick a calendar year. A chevron whose adjacent year has no expenses MUST stay visible and MUST be disabled.

#### Scenario: Previous year with data
- **GIVEN** expenses in 2025 and 2026 and year insights showing 2026
- **WHEN** the operator chooses previous year
- **THEN** the visible range is 2025 and the chart and summary use 2025 expenses

#### Scenario: Adjacent year empty
- **GIVEN** expenses only in 2026 and year insights showing 2026
- **WHEN** the operator looks at the next-year control
- **THEN** that control is disabled
