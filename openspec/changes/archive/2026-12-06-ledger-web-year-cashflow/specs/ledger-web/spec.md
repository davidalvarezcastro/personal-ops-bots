# Spec Delta

## MODIFIED Requirements

### Requirement: Year insights show expense evolution by category
For the selected year the system SHALL chart monthly expense totals stacked by expense category, one column per calendar month January through December of that year. Each column MUST also show that year’s monthly income as a hollow bar. When the immediately previous calendar year has at least one expense in that currency, each column MUST also show that previous year’s monthly expense total as a hollow outline. When that previous year has income and no expense in that currency, the chart MUST NOT show previous-year outlines. Months with no expense MUST still occupy a column. When the year has no expenses and no income the view MUST show `No hay datos` rather than a zero chart.

#### Scenario: Stacked months
- **GIVEN** Groceries expense in March 2026 and Transport expense in March and April 2026
- **WHEN** the operator views year 2026
- **THEN** March’s column includes Groceries and Transport and April’s column includes Transport

#### Scenario: Empty year
- **WHEN** the operator views a calendar year with no expenses and no income
- **THEN** the view shows `No hay datos`

#### Scenario: Income-only year is not empty
- **GIVEN** Salary income in June 2026 and no expenses that year
- **WHEN** the operator views year 2026
- **THEN** the view MUST NOT show `No hay datos` and June’s column includes a hollow income bar

#### Scenario: Previous-year monthly outline
- **GIVEN** March 2025 EUR expense of 800 and March 2026 EUR expense of 400
- **WHEN** the operator views year 2026
- **THEN** March’s column includes a hollow outline at the 2025 height as well as the 2026 stack

#### Scenario: Previous year income only omits outlines
- **GIVEN** Salary income in 2025, expenses in 2026, and year insights showing 2026
- **WHEN** the operator views year 2026
- **THEN** the chart MUST NOT show previous-year monthly outlines

### Requirement: Year insights show a summary of the selected range
Below the chart the system SHALL show the selected range (that calendar year) and, per currency that has expense or income in the range, total expense, total income, net (income minus expense), monthly average expense (year expense divided by 12), and the calendar month with the highest expense total in that year with its amount. Expense categories MUST list with amount and share of that currency’s year expense. Categories with no expense in the range MUST be omitted. When Uncategorized has expense in the range, the summary MUST show Uncategorized’s share of that currency’s year expense as a distinct figure under the year expense total. When the immediately previous calendar year has at least one expense in that currency, the summary MUST also show that previous year’s expense total for comparison.

#### Scenario: Year totals
- **GIVEN** 2026 expenses of 1000 EUR Groceries and 500 EUR Transport
- **WHEN** the operator views year 2026
- **THEN** the summary names 2026, shows 1500 EUR expense, Groceries 1000 EUR, and Transport 500 EUR

#### Scenario: Previous year present
- **GIVEN** 2025 EUR expense of 2000 and 2026 EUR expense of 1500
- **WHEN** the operator views year 2026
- **THEN** the 2026 summary also shows 2000 EUR for 2025

#### Scenario: Previous year empty omits comparison
- **GIVEN** expenses only in 2026
- **WHEN** the operator views year 2026
- **THEN** the summary MUST NOT show a previous-year expense total

#### Scenario: Income and net
- **GIVEN** 2026 EUR expense of 1500 and EUR income of 180000
- **WHEN** the operator views year 2026
- **THEN** the summary shows 180000 EUR income and 178500 EUR net under the expense total

#### Scenario: Monthly average and peak month
- **GIVEN** 2026 EUR expense of 400 in March and 200 in April only
- **WHEN** the operator views year 2026
- **THEN** the summary shows monthly average 50 EUR and March as the peak month with 400 EUR

#### Scenario: Uncategorized share
- **GIVEN** 2026 EUR expense of 250 Uncategorized and 750 Groceries
- **WHEN** the operator views year 2026
- **THEN** the summary shows Uncategorized as 25 percent of year expense under the expense total

### Requirement: Operator can change the insights year
The operator SHALL be able to move to the previous or next calendar year when that year has at least one expense or income, and SHALL be able to pick a calendar year. A chevron whose adjacent year has no expenses and no income MUST stay visible and MUST be disabled.

#### Scenario: Previous year with data
- **GIVEN** expenses in 2025 and 2026 and year insights showing 2026
- **WHEN** the operator chooses previous year
- **THEN** the visible range is 2025 and the chart and summary use 2025 expenses

#### Scenario: Adjacent year empty
- **GIVEN** expenses only in 2026 and year insights showing 2026
- **WHEN** the operator looks at the next-year control
- **THEN** that control is disabled

#### Scenario: Previous year income only
- **GIVEN** Salary income in 2025, expenses in 2026, and year insights showing 2026
- **WHEN** the operator chooses previous year
- **THEN** the visible range is 2025
