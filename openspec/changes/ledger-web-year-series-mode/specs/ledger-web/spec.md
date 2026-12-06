# Spec Delta

## ADDED Requirements

### Requirement: Operator can choose year income or expense series
Year SHALL offer three chart modes: expense, income, and both. Default MUST be both. Expense mode MUST hide this year’s income bars. Income mode MUST hide expense stacks, the expense legend, and previous-year expense outlines. Both MUST keep the overlay. Month columns MUST stay twelve and MUST still open home.

#### Scenario: Default is both
- **GIVEN** March 2026 EUR Groceries expense and June 2026 EUR Salary income
- **WHEN** the operator opens year 2026
- **THEN** March’s stack and June’s income bar are both shown

#### Scenario: Expense mode hides income bars
- **GIVEN** March 2026 EUR Groceries expense and June 2026 EUR Salary income
- **WHEN** the operator chooses expense mode
- **THEN** March’s stack is shown and June’s income bar is absent

#### Scenario: Income mode hides expense stacks
- **GIVEN** March 2026 EUR Groceries expense and June 2026 EUR Salary income
- **WHEN** the operator chooses income mode
- **THEN** June’s income bar is shown and March’s Groceries stack and the expense legend are absent

#### Scenario: Columns still open home
- **GIVEN** year 2026 insights and expenses in March 2026
- **WHEN** the operator chooses expense mode and activates the March column
- **THEN** home’s visible period is March 2026

### Requirement: Year chart hover names the pointed series
When both mode is shown, pointing at a month’s expense stack MUST show that month’s expense amount, and pointing at that month’s income bar MUST show that month’s income amount.

#### Scenario: Income hover in both
- **GIVEN** June 2026 EUR income of 180000 and year 2026 in both mode
- **WHEN** the operator points at June’s income bar
- **THEN** the pointer label includes 180000 EUR income

#### Scenario: Expense hover in both
- **GIVEN** March 2026 EUR expense of 1500 and year 2026 in both mode
- **WHEN** the operator points at March’s expense stack
- **THEN** the pointer label includes 1500 EUR expense

## MODIFIED Requirements

### Requirement: Year insights show expense evolution by category
For the selected year the system SHALL chart monthly expense totals stacked by expense category, one column per calendar month January through December of that year. When both or expense mode is shown, each column MUST show that year’s monthly expense stack. When both mode is shown, each column MUST also show that year’s monthly income as a hollow bar. When income mode is shown, each column MUST show that year’s monthly income as a bar and MUST NOT show expense stacks. When both or expense mode is shown and the immediately previous calendar year has at least one expense in that currency, each column MUST also show that previous year’s monthly expense total as a hollow outline. When that previous year has income and no expense in that currency, or when income mode is shown, the chart MUST NOT show previous-year expense outlines. When both mode is shown, column height MUST be scaled to the peak of this year’s monthly expense, this year’s monthly income, and previous-year monthly expense when that outline is shown, so income and expense heights are proportional. When expense mode is shown, column height MUST be scaled to this year’s monthly expense and previous-year monthly expense. When income mode is shown, column height MUST be scaled to this year’s monthly income. Months with no expense MUST still occupy a column. When the year has no expenses and no income the view MUST show `No hay datos` rather than a zero chart.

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

#### Scenario: Both scale compares income and expense
- **GIVEN** March 2026 EUR expense of 1500 and June 2026 EUR income of 180000
- **WHEN** the operator views year 2026 in both mode
- **THEN** June’s income bar fills the chart height and March’s expense stack is a small proportional share of that same scale

#### Scenario: Expense mode scales to expense
- **GIVEN** March 2026 EUR expense of 1500 and June 2026 EUR income of 180000
- **WHEN** the operator chooses expense mode
- **THEN** March’s expense stack fills the chart height

### Requirement: Year insights show a summary of the selected range
Below the chart the system SHALL show the selected range (that calendar year) and, per currency that has expense or income in the range, figures that follow the chart mode. When both or expense mode is shown: total expense, and when both is shown also total income and net (income minus expense), monthly average expense (year expense divided by 12), and the calendar month with the highest expense total in that year with its amount. Expense categories MUST list with amount and share of that currency’s year expense when expense series is shown. Categories with no expense in the range MUST be omitted. When Uncategorized has expense in the range and expense series is shown, the summary MUST show Uncategorized’s share of that currency’s year expense as a distinct figure under the year expense total. Activating that Uncategorized share figure MUST open the same year category sheet as activating Uncategorized in the category list. When both or expense mode is shown and the immediately previous calendar year has at least one expense in that currency, the summary MUST also show that previous year’s expense total for comparison. When income mode is shown, the summary MUST show that currency’s year income total and MUST hide net, expense total, Uncategorized share, expense average, expense peak, previous-year expense, and expense category rows.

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

#### Scenario: Expense mode hides income and net
- **GIVEN** 2026 EUR expense of 1500 and EUR income of 180000
- **WHEN** the operator chooses expense mode
- **THEN** expense total is shown and income total and net are absent

#### Scenario: Income mode hides expense summary
- **GIVEN** 2026 EUR expense of 1500 Groceries and EUR income of 180000
- **WHEN** the operator chooses income mode
- **THEN** income total is shown and expense total, net, Groceries shares, and Uncategorized share are absent
