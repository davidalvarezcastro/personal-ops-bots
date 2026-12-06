# Spec Delta

## MODIFIED Requirements

### Requirement: HTTP can read expense history for a calendar year
The system SHALL return cashflow totals for a requested calendar year in timezone `Europe/Madrid`. The year MUST be `YYYY`. The payload MUST include that year’s inclusive start and end dates, and per currency: year expense total, year income total, year net (income minus expense), year expense totals by category, and twelve monthly buckets January–December each with expense total, income total, net, and expense by category. Transfer rows MUST be omitted. Months with no expense or income MUST still appear with zero totals. A currency with income and no expense MUST still appear. An invalid year MUST be rejected.

#### Scenario: Year with two months
- **GIVEN** a Groceries expense in March 2026 and a Transport expense in April 2026, both EUR
- **WHEN** a client requests expense history for year `2026`
- **THEN** the response year is 2026, March includes Groceries, April includes Transport, and the year expense total is their sum

#### Scenario: Invalid year
- **WHEN** a client requests expense history with year `26`
- **THEN** the system MUST NOT return monthly buckets and MUST notify that the year is invalid

#### Scenario: Income-only year
- **GIVEN** a Salary income in June 2026 EUR and no expenses that year
- **WHEN** a client requests expense history for year `2026`
- **THEN** the payload includes EUR with year income equal to that Salary, year expense zero, year net equal to income, and June income matching that amount

#### Scenario: Net is income minus expense
- **GIVEN** 2026 EUR expense of 1500 and EUR income of 180000
- **WHEN** a client requests expense history for year `2026`
- **THEN** EUR year net is 178500
