# Spec Delta

## ADDED Requirements

### Requirement: Home expense category opens that month’s expenses
Activating an expense category in the home summary SHALL show a sheet of expenses in that category whose occurrence falls in the visible calendar month, newest first, page size 8 with the same cursor pager as the home list. Income MUST NOT appear. Closing the sheet MUST leave the operator on home for that month.

#### Scenario: Groceries in November
- **GIVEN** home showing November 2026, two November Groceries expenses, one November Transport expense, and one October Groceries expense
- **WHEN** the operator activates Groceries
- **THEN** the sheet lists only those November Groceries expenses

#### Scenario: Pager in home category sheet
- **GIVEN** twelve Groceries expenses in November 2026
- **WHEN** the operator activates Groceries and then loads older rows
- **THEN** the remaining November Groceries expenses become visible without leaving home

## MODIFIED Requirements

### Requirement: Home expense categories show share of monthly expense
Per currency on home, expense categories MUST list under expense with amount and share of that currency’s month expense, using the same sparse bar treatment as year category rows. Those expense category rows MUST be activatable. Income categories MUST list under income and MUST NOT mix into the expense list and MUST NOT open the expense category sheet.

#### Scenario: Groceries share
- **GIVEN** November 2026 EUR expense of 1000 Groceries and 500 Transport, and income of 180000 Salary
- **WHEN** the operator views home for November 2026
- **THEN** expense lists Groceries and Transport with shares, and Salary appears only under income

### Requirement: Year insights show a summary of the selected range
Below the chart the system SHALL show the selected range (that calendar year) and, per currency that has expense or income in the range, total expense, total income, net (income minus expense), monthly average expense (year expense divided by 12), and the calendar month with the highest expense total in that year with its amount. Expense categories MUST list with amount and share of that currency’s year expense. Categories with no expense in the range MUST be omitted. When Uncategorized has expense in the range, the summary MUST show Uncategorized’s share of that currency’s year expense as a distinct figure under the year expense total. Activating that Uncategorized share figure MUST open the same year category sheet as activating Uncategorized in the category list. When the immediately previous calendar year has at least one expense in that currency, the summary MUST also show that previous year’s expense total for comparison.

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

#### Scenario: Uncategorized share opens the year sheet
- **GIVEN** two 2026 Uncategorized expenses and one Groceries expense
- **WHEN** the operator activates the Uncategorized share figure on year 2026
- **THEN** the sheet lists only those Uncategorized expenses
