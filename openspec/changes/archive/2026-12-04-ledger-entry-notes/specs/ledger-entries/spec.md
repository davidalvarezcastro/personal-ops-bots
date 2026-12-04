# Spec Delta

## MODIFIED Requirements

### Requirement: Authorized operator can record an expense
The system SHALL record an expense when an authorized operator submits `/expense <amount> [<currency>] [<category>] <merchant...> [-- <notes...>]`. Currency, when present, MUST sit immediately after the amount. The merchant MUST be the remaining text after amount, optional currency, and optional category, and before an optional notes delimiter.

#### Scenario: Expense with merchant only
- **WHEN** an authorized operator submits `/expense 12,50 Mercadona`
- **THEN** the system records an expense of 1250 EUR minor units with merchant `Mercadona`, category `Uncategorized`, and currency `EUR`

#### Scenario: Expense with category and multi-word merchant
- **WHEN** an authorized operator submits `/expense 89,90 Shopping El Corte Ingles`
- **THEN** the system records an expense of 8990 EUR minor units with category `Shopping` and merchant `El Corte Ingles`

#### Scenario: Expense rejected without merchant
- **WHEN** an authorized operator submits `/expense 12,50`
- **THEN** the system MUST NOT record an entry and MUST notify that merchant is required

### Requirement: Authorized operator can record income
The system SHALL record income when an authorized operator submits `/income <amount> [<currency>] [<category>] <source...> [-- <notes...>]`. Currency, when present, MUST sit immediately after the amount. The source MUST be the remaining text after amount, optional currency, and optional category, and before an optional notes delimiter.

#### Scenario: Income with source only
- **WHEN** an authorized operator submits `/income 1800 Nomina`
- **THEN** the system records income of 180000 EUR minor units with source `Nomina`, category `Uncategorized`, and currency `EUR`

#### Scenario: Income with category
- **WHEN** an authorized operator submits `/income 1800 Salary Company`
- **THEN** the system records income of 180000 EUR minor units with category `Salary` and source `Company`

### Requirement: Category is optional with longest catalog match
The system SHALL treat category as optional. After the amount and optional currency, it MUST consume the longest case-insensitive prefix that matches a category allowed for that entry type. If none matches, category MUST be `Uncategorized`. Remaining text before an optional notes delimiter MUST be the merchant or source.

#### Scenario: Known multi-word expense category
- **WHEN** an authorized operator submits `/expense 15 Food & Drinks Cafe Central`
- **THEN** the system records category `Food & Drinks` and merchant `Cafe Central`

#### Scenario: Unknown token is merchant not category
- **WHEN** an authorized operator submits `/expense 15 Mercadona`
- **THEN** the system records category `Uncategorized` and merchant `Mercadona`

## ADDED Requirements

### Requirement: Optional notes follow a delimiter
After the merchant or source, the operator MAY supply notes by inserting a whitespace-separated `--` token. Text after the first such token MUST be stored as notes. When `--` is absent, notes MUST be empty and the remaining text MUST stay the merchant or source. Notes MUST NOT affect amount, currency, category, or balance totals.

#### Scenario: Notes after merchant
- **WHEN** an authorized operator submits `/expense 45.8 EUR Mercadillo Navidad -- Panetone y Trenza`
- **THEN** the system records merchant `Mercadillo Navidad`, notes `Panetone y Trenza`, and 4580 EUR minor units

#### Scenario: Notes with category
- **WHEN** an authorized operator submits `/expense 45.8 EUR Groceries Mercadillo Navidad -- Panetone y Trenza`
- **THEN** the system records category `Groceries`, merchant `Mercadillo Navidad`, and notes `Panetone y Trenza`

#### Scenario: No delimiter keeps notes empty
- **WHEN** an authorized operator submits `/expense 12,50 Mercadona`
- **THEN** the stored notes are empty and the merchant is `Mercadona`

#### Scenario: Delimiter without merchant rejected
- **WHEN** an authorized operator submits `/expense 12,50 -- Panetone y Trenza`
- **THEN** the system MUST NOT record an entry and MUST notify that merchant is required

#### Scenario: Later delimiter stays in notes
- **WHEN** an authorized operator submits `/expense 10 Shop -- foo -- bar`
- **THEN** the merchant is `Shop` and notes are `foo -- bar`
