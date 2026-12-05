# ledger-entries Specification

## Purpose

Records personal expense and income movements in a single ledger so daily cashflow can be captured quickly from text commands.

## Requirements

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

### Requirement: Amounts are euro cents parsed from decimal text
The system SHALL parse the amount as decimal text (comma or dot separator) and persist an integer number of minor units for the entry's currency. For EUR (the default), 0 to 2 fractional digits apply and one fractional digit is normalized to two (`25,2` is 25.20 EUR). Amounts with more fractional digits than the currency allows MUST be rejected.

#### Scenario: One fractional digit with comma
- **WHEN** an authorized operator records an expense amount `25,2`
- **THEN** the system stores 2520 EUR minor units

#### Scenario: Two fractional digits with comma
- **WHEN** an authorized operator records an expense amount `0,99`
- **THEN** the system stores 99 EUR minor units

#### Scenario: Dot decimal separator
- **WHEN** an authorized operator records an expense amount `25.20`
- **THEN** the system stores 2520 EUR minor units

#### Scenario: Too many fractional digits
- **WHEN** an authorized operator records an expense amount `12,345`
- **THEN** the system MUST NOT record an entry and MUST notify that the amount is invalid

### Requirement: Optional currency follows the amount
Immediately after the amount, the operator MAY supply a currency as an ISO 4217 code, catalog symbol, or listed alias, with or without a space (`65 €`, `65€`, `65 EUR`). When omitted, the stored currency MUST be `EUR`. Allowed stored codes are EUR, USD, GBP, JPY, and CNY. Tokens: `€` EUR, `$` USD, `£` GBP, `JPY`/`JP¥` JPY, `¥`/`RMB`/`CNY`/`CN¥` CNY. Aliases MUST store the ISO code, not the alias text.

#### Scenario: Euro symbol
- **WHEN** an authorized operator submits `/expense 65 € Mercadona`
- **THEN** the system records 6500 EUR minor units and currency `EUR`

#### Scenario: ISO code
- **WHEN** an authorized operator submits `/expense 12,50 USD Starbucks`
- **THEN** the system records 1250 USD minor units and currency `USD`

#### Scenario: Omitted currency stays euro
- **WHEN** an authorized operator submits `/expense 12,50 Mercadona`
- **THEN** the stored currency is `EUR` and the amount is 1250 EUR minor units

#### Scenario: Yen has no fraction
- **WHEN** an authorized operator submits `/expense 65 JP¥ Konbini`
- **THEN** the system records 65 JPY minor units and currency `JPY`

#### Scenario: Unknown ISO code rejected
- **WHEN** an authorized operator submits `/expense 10 INR Shop`
- **THEN** the system MUST NOT record an entry and MUST notify that the currency is not supported

#### Scenario: Bare yen sign is yuan
- **WHEN** an authorized operator submits `/expense 65 ¥ Shop`
- **THEN** the system records 6500 CNY minor units and currency `CNY`

#### Scenario: RMB alias is yuan
- **WHEN** an authorized operator submits `/expense 12,50 RMB Shop`
- **THEN** the system records 1250 CNY minor units and currency `CNY`

### Requirement: Fraction digits follow the currency
EUR, USD, GBP, and CNY MUST use 0–2 fractional digits (one digit normalized to two). JPY MUST be a whole number with no fractional part. Too many fraction digits for that currency MUST be rejected.

#### Scenario: JPY with cents rejected
- **WHEN** an authorized operator submits `/expense 65,50 JPY Shop`
- **THEN** the system MUST NOT record an entry and MUST notify that the amount is invalid

### Requirement: Category is optional with longest catalog match
The system SHALL treat category as optional. After the amount and optional currency, it MUST consume the longest case-insensitive prefix that matches a category allowed for that entry type. If none matches, category MUST be `Uncategorized`. Remaining text before an optional notes delimiter MUST be the merchant or source.

#### Scenario: Known multi-word expense category
- **WHEN** an authorized operator submits `/expense 15 Food & Drinks Cafe Central`
- **THEN** the system records category `Food & Drinks` and merchant `Cafe Central`

#### Scenario: Unknown token is merchant not category
- **WHEN** an authorized operator submits `/expense 15 Mercadona`
- **THEN** the system records category `Uncategorized` and merchant `Mercadona`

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

### Requirement: Entry type owns its category catalog
Expense categories MUST be Uncategorized, Food & Drinks, Groceries, Transport, Shopping, Entertainment, Health, Personal Care, Bills & Utilities, Subscriptions, Travel, and Education. Income categories MUST be Uncategorized, Salary, Bonus, Interest, Gifts, and Refunds. A name valid only on the other type MUST NOT be treated as a category.

#### Scenario: Income category is not valid on expense
- **WHEN** an authorized operator submits `/expense 15 Salary Store`
- **THEN** the system records category `Uncategorized` and merchant `Salary Store`

### Requirement: Default payment method and occurrence time
The system SHALL store payment method `card` on every recorded entry in this version. When the operator does not supply an occurrence calendar day, occurrence time MUST equal recording time. The operator MUST NOT be required to supply payment method or timestamp. Telegram recording MUST omit an occurrence day so both times match.

#### Scenario: Expense without payment method
- **WHEN** an authorized operator records `/expense 10 Shop`
- **THEN** the stored entry has payment method `card` and an occurrence time equal to the recording time

#### Scenario: Telegram occurrence matches recording time
- **WHEN** an authorized operator records `/expense 10 Shop` in December 2026
- **THEN** occurrence and recording time are the same instant

### Requirement: Single ledger of typed entries
The system SHALL persist expenses and income in one ledger of entries distinguished by type `expense` or `income`. Recording commands MUST NOT create `transfer` entries.

#### Scenario: Expense type stored
- **WHEN** an authorized operator records an expense
- **THEN** the stored entry type is `expense`

#### Scenario: Income type stored
- **WHEN** an authorized operator records income
- **THEN** the stored entry type is `income`

### Requirement: Unauthorized operators cannot record entries
The system SHALL reject recording attempts from operators who are not allowlisted and MUST NOT persist an entry.

#### Scenario: Unknown operator expense
- **WHEN** an operator who is not allowlisted submits `/expense 10 Shop`
- **THEN** the system MUST NOT persist an entry

### Requirement: Operator can list ledger entries newest first
The system SHALL return stored expense and income entries ordered by occurrence time descending, excluding `transfer` entries. A requested page size MUST be honored when it is a positive integer; otherwise the page size MUST be 8.

#### Scenario: Default eight
- **GIVEN** ten expenses with distinct occurrence times
- **WHEN** an operator lists entries without a page size and without a cursor
- **THEN** the result contains the eight newest expenses in descending occurrence order

### Requirement: Operator can continue an entry list with a cursor
The system SHALL continue a list from an opaque cursor for the last item of the previous page, not from a numeric offset. The next page MUST be older remaining entries and MUST NOT repeat the previous page. When no older entries remain, the result MUST omit a next cursor.

#### Scenario: Second page via cursor
- **GIVEN** twelve expenses with distinct occurrence times
- **WHEN** an operator lists the first page and then continues with the returned cursor
- **THEN** the second page contains older expenses that were not on the first page

#### Scenario: Inserts do not duplicate a continued page
- **GIVEN** an operator has a cursor after the eight newest entries
- **WHEN** a newer expense is recorded and the operator continues with that cursor
- **THEN** the next page still starts at the same older entries and MUST NOT repeat the original eight

### Requirement: Operator can change an entry category
The system SHALL persist a new category on an existing expense or income when the name is in that entry type's catalog. Amount, type, and occurrence time MUST remain unchanged when category, payee, or notes are updated. When only category is supplied, payee MUST remain unchanged.

#### Scenario: Expense recategorized
- **GIVEN** an expense stored as `Uncategorized`
- **WHEN** an operator changes its category to `Groceries`
- **THEN** the stored category is `Groceries` and the amount is unchanged

#### Scenario: Income category rejected on expense
- **GIVEN** an expense
- **WHEN** an operator tries to set its category to `Salary`
- **THEN** the system MUST NOT change the entry and MUST notify that the category is not allowed

#### Scenario: Missing entry
- **WHEN** an operator changes the category of an id that is not stored
- **THEN** the system MUST notify that the entry was not found

### Requirement: Operator can change payee and notes
The system SHALL persist a new payee and notes on an existing expense or income. Payee MUST be non-empty after trim. Notes MAY be empty. Amount, currency, type, payment method, and occurrence time MUST stay unchanged.

#### Scenario: Merchant and notes corrected
- **GIVEN** an expense with payee `Mercadona` and empty notes that occurred in October 2026
- **WHEN** an operator sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza` in December 2026
- **THEN** stored payee is `Mercadillo Navidad`, notes are `Panetone y Trenza`, and occurrence remains in October 2026

#### Scenario: Empty payee rejected
- **GIVEN** a stored expense
- **WHEN** an operator sets payee to blank
- **THEN** the system MUST NOT change the entry and MUST notify that merchant is required

### Requirement: Last update time is stored separately from occurrence
On record, `updated_at` MUST equal recording time (`created_at`). After a successful change to category, payee, or notes, `updated_at` MUST become the time of that change. Lists, month occupancy, month balances, and year expense history MUST use occurrence time, not `created_at` or `updated_at`. Recording time MUST NOT change after insert.

#### Scenario: Edit in a later month stays in the original month
- **GIVEN** an expense whose occurrence is October 2026
- **WHEN** an operator changes its notes in December 2026
- **THEN** October lists and October occupancy still include it, December occupancy does not gain it from that edit, and `updated_at` is in December 2026

#### Scenario: Backdated create lists in the occurrence month
- **GIVEN** recording time is December 2026
- **WHEN** an expense is recorded with occurrence day 15 October 2026
- **THEN** October lists and October occupancy include it, December occupancy does not gain it from that create, `created_at` is in December 2026, and occurrence remains 15 October 2026

### Requirement: Recording time is stored separately from occurrence
The system SHALL store `created_at` as the instant the entry is first persisted. When no occurrence day is supplied, `created_at` MUST equal occurrence time. When an occurrence day is supplied, `created_at` MUST be recording time and MUST differ from occurrence when that day is not today.

#### Scenario: Telegram create
- **WHEN** an authorized operator records `/expense 10 Shop`
- **THEN** `created_at` equals occurrence time

### Requirement: Recorded occurrence day may be in the past
The system SHALL accept an occurrence calendar day in timezone `Europe/Madrid` that is today or earlier. That day MUST become the stored occurrence (month lists use it). A day after today MUST be rejected and MUST NOT persist an entry. Amount, payee, and category rules are unchanged.

#### Scenario: October day recorded in December
- **WHEN** an authorized operator records an expense with occurrence day 15 October 2026 while today is 6 December 2026
- **THEN** the stored occurrence is 15 October 2026 in `Europe/Madrid`

#### Scenario: Future day rejected
- **WHEN** an authorized operator records an expense with occurrence day 7 December 2026 while today is 6 December 2026
- **THEN** the system MUST NOT persist an entry and MUST notify that the occurrence day is invalid

### Requirement: Operator can delete a ledger entry
The system SHALL remove an existing expense or income by id. After removal the entry MUST NOT appear in lists or in later balance totals.

#### Scenario: Deleted expense omitted from balance
- **GIVEN** a current-month expense of 2000 cents
- **WHEN** an operator deletes that entry
- **THEN** a current-month balance does not include those 2000 cents

#### Scenario: Missing entry on delete
- **WHEN** an operator deletes an id that is not stored
- **THEN** the system MUST notify that the entry was not found
