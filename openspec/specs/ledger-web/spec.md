# ledger-web Specification

## Purpose

Gives the operator a single-page web app to see this month's cashflow and recent movements, and to add, recategorize, or delete ledger entries without signing in.

## Requirements

### Requirement: Home shows current month and recent entries
When the operator opens the app's home view with no extra navigation, the system SHALL show the current calendar month summary (`Europe/Madrid`) including, per currency, income, expense, net, and totals by category, and SHALL show the eight most recent ledger entries **of that month** with type, amount, currency, payee, notes when non-empty, and category.

#### Scenario: Open home in November
- **WHEN** the operator opens the home view during November 2026
- **THEN** the visible period is November 2026 and the list shows up to eight newest November entries

#### Scenario: Empty ledger
- **WHEN** the operator opens home with no stored entries
- **THEN** home shows the message `No data` rather than a zero EUR summary or an error

#### Scenario: Notes visible on a listed entry
- **GIVEN** a recent expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`
- **WHEN** the operator opens home
- **THEN** that row shows the payee and the notes `Panetone y Trenza`

#### Scenario: Other months omitted from the list
- **GIVEN** the current month is December 2026 with four December expenses and older November expenses
- **WHEN** the operator opens home
- **THEN** the list contains only December expenses

### Requirement: Operator can open a longer entry list
The system SHALL provide exactly one control on home that loads older movements **in the selected month** using the list cursor from the first eight, not a numeric offset. That control MUST keep the operator on home. Home MUST NOT offer a second control that leaves home for a separate list.

#### Scenario: See more
- **GIVEN** home is showing eight of twelve entries for the selected month
- **WHEN** the operator chooses to see more entries
- **THEN** the remaining older entries of that month become visible and the original eight are not duplicated

#### Scenario: Pager stays on home
- **GIVEN** home is showing eight of twelve entries
- **WHEN** the operator chooses to see more entries
- **THEN** the operator remains on home and activating any visible row still opens edit for that entry

### Requirement: Operator can record expense and income from forms
The system SHALL provide distinct expense and income capture flows. Each MUST collect amount, optional currency (default EUR), payee or source, optional notes, an occurrence calendar date, and an optional category from that type's catalog. On success the new entry MUST appear in the recent list of its occurrence month and the month summary MUST include it in that currency's totals. Notes MUST be optional; omitted notes MUST store empty. After a successful create, home MUST show the occurrence month of that entry.

#### Scenario: Save grocery expense
- **WHEN** the operator opens expense capture, enters `12,50`, payee `Mercadona`, category `Groceries`, leaves currency as EUR, and saves
- **THEN** home lists a `Groceries` expense of 12,50 EUR for Mercadona and the EUR month expense total increases by 1250 minor units

#### Scenario: Income capture uses income categories
- **WHEN** the operator opens income capture
- **THEN** the category choices are the income catalog and MUST NOT list expense-only names such as `Groceries`

#### Scenario: Save expense with notes
- **WHEN** the operator opens expense capture, enters amount `45.8`, payee `Mercadillo Navidad`, notes `Panetone y Trenza`, and saves
- **THEN** home lists that expense with payee `Mercadillo Navidad` and notes `Panetone y Trenza`

#### Scenario: Create from a past month keeps that month
- **GIVEN** home is showing October 2026 during December 2026
- **WHEN** the operator records a new expense with occurrence in October 2026
- **THEN** the visible period is October 2026 and that expense is in the list

### Requirement: Capture form offers an occurrence date
Expense and income capture MUST show a date control for occurrence in `Europe/Madrid`. When home is the current calendar month, the default MUST be today. When home is another month, the default MUST be the first day of that visible month. The operator MUST be able to pick another day that is today or earlier. A future day MUST NOT be submitted as a successful create.

#### Scenario: Default today on current month
- **GIVEN** home shows December 2026 and today is 6 December 2026
- **WHEN** the operator opens expense capture
- **THEN** the occurrence date is 6 December 2026

#### Scenario: Default first of a past month
- **GIVEN** home shows October 2026 during December 2026
- **WHEN** the operator opens expense capture
- **THEN** the occurrence date is 1 October 2026

#### Scenario: Backdated save
- **GIVEN** home shows December 2026
- **WHEN** the operator sets occurrence to 15 October 2026 and saves an expense
- **THEN** home shows October 2026 and the new row’s occurrence date is 15 October 2026

### Requirement: Operator can edit and delete a listed entry
Activating a listed row SHALL open the edit sheet for that entry so the operator can change category, payee or source, and notes, and SHALL offer delete after confirmation from that sheet. After delete the entry MUST disappear from the list and from the month summary. Edit and delete MUST work on every row currently shown on home, including rows loaded through the longer-list control. Saving an edit MUST NOT move the row to another month. Listed rows MUST NOT show separate Edit and Delete text controls.

#### Scenario: Recategorize from the list
- **GIVEN** a listed expense with category `Uncategorized`
- **WHEN** the operator activates the row, sets its category to `Transport`, and saves
- **THEN** the list shows `Transport` for that row and category totals reflect the change

#### Scenario: Delete confirmed
- **GIVEN** a listed expense
- **WHEN** the operator opens that row and confirms deletion
- **THEN** that row is gone from the list

#### Scenario: Edit after loading older rows
- **GIVEN** home showed eight entries and the operator loaded older rows
- **WHEN** the operator activates a row that appeared after that load
- **THEN** the edit form opens for that entry

#### Scenario: Correct merchant and notes in a later month
- **GIVEN** home is showing October 2026 during December 2026 and a listed expense with payee `Mercadona`
- **WHEN** the operator opens that row, sets payee to `Mercadillo Navidad` and notes to `Panetone y Trenza`, and saves
- **THEN** that row still appears in October with the new payee and notes

### Requirement: Listed entries show their occurrence date
Each listed row MUST show the occurrence calendar date in timezone `Europe/Madrid` as day, month, and year, using the same sparse black-on-white uppercase chrome as other home labels. That date MUST be occurrence, not last-update.

#### Scenario: October row
- **GIVEN** a listed expense that occurred on 15 October 2026
- **WHEN** the operator views home for October 2026
- **THEN** that row shows a date for 15 October 2026

### Requirement: Web app does not require a login
The SPA MUST load and perform balance, list, create, update, and delete actions without asking the operator for a username, password, or token.

#### Scenario: First visit
- **WHEN** the operator opens the app with an empty browser store
- **THEN** home loads ledger data without a login screen

### Requirement: Hosted SPA calls the API on the same origin
When the operator opens the hosted SPA from a LAN URL (host IP and published port), the app MUST request balance, list, create, update, and delete against that same origin. It MUST NOT target `127.0.0.1` on the phone or other LAN client.

#### Scenario: Same-origin API from a LAN phone
- **WHEN** the operator opens the hosted SPA at `http://<host-ip>:8080` on a phone
- **THEN** ledger requests go to that host and port, not to localhost on the phone

### Requirement: Home chrome is black on white and uncluttered
Home MUST present summary, list, and add controls on a light background with dark text and without decorative color blocks. Add expense and add income MUST remain two distinct bottom-center controls and MUST use the same sparse chrome as the rest of home.

#### Scenario: Open home
- **WHEN** the operator opens home
- **THEN** the page is light with dark text and the two add controls sit at the bottom center

### Requirement: Add controls do not cover listed entries
Listed rows, including their edit and delete actions, MUST remain fully usable. The list MUST leave clear space above the add controls so a row is never hidden under them.

#### Scenario: Last row stays reachable
- **WHEN** home shows enough entries that the list reaches the bottom of the viewport
- **THEN** the operator can activate edit and delete on the last visible row without hitting an add control

### Requirement: Interactive controls show a pointing cursor
When a pointing device hovers an add, save, cancel, load-older, enabled month-arrow, month-label, listed row, year month column, year category row, or enabled year-arrow control, the system MUST show a pointing cursor. A disabled month or year arrow MUST NOT show a pointing cursor.

#### Scenario: Hover edit
- **WHEN** a pointing device hovers a listed row
- **THEN** the cursor is a pointer

#### Scenario: Hover disabled previous month
- **GIVEN** the previous calendar month has no entries
- **WHEN** a pointing device hovers the previous-month control
- **THEN** the cursor is not a pointer

### Requirement: Operator can move to an adjacent month that has entries
Home MUST show previous-month, current-month label, and next-month controls in that order, using chevron controls (not `<` / `>` text). The previous control MUST be usable only when the immediately previous calendar month has at least one expense or income. The next control MUST be usable only when the immediately next calendar month has at least one expense or income. Chevrons MUST remain visible when unusable. Activating a usable chevron MUST load that month's summary and list. An empty adjacent month MUST NOT be skipped.

#### Scenario: Previous month with data
- **GIVEN** home shows December 2026 and November 2026 has expenses
- **WHEN** the operator activates previous month
- **THEN** the summary and list are November 2026

#### Scenario: December with only November also occupied
- **GIVEN** the current month is December 2026, November 2026 has expenses, and no other month has entries
- **WHEN** the operator opens home
- **THEN** previous month is usable and next month is not

#### Scenario: After previous from that December
- **GIVEN** home shows December 2026, November 2026 has expenses, and no other month has entries
- **WHEN** the operator activates previous month
- **THEN** the visible period is November 2026, previous month is not usable, and next month is usable

#### Scenario: Previous month empty disables the chevron
- **GIVEN** home shows December 2026, November 2026 has no entries, and October 2026 has entries
- **WHEN** the operator views home
- **THEN** previous month is not activatable and the visible period remains December 2026

#### Scenario: Next month empty on the current month
- **GIVEN** home shows the current calendar month and the next calendar month has no entries
- **WHEN** the operator views home
- **THEN** next month is not activatable

### Requirement: Operator can pick a calendar month
Activating the month label MUST open a month-level date picker. Choosing a month MUST load that month. When the chosen month has no expense or income, home MUST show the message `No data` and MUST NOT show a zero EUR summary.

#### Scenario: Pick October
- **GIVEN** home shows December 2026
- **WHEN** the operator selects October 2026 from the month picker
- **THEN** the visible period is October 2026

#### Scenario: Pick empty November
- **GIVEN** November 2026 has no entries
- **WHEN** the operator selects November 2026 from the month picker
- **THEN** home shows the message `No data` rather than a zero EUR summary or an error

### Requirement: Operator can move between home and year
The ledger chrome SHALL show four uppercase destinations, `HOME`, `YEAR`, `FIND`, and `AUTO`, on home, year, find, and auto. Choosing `HOME` SHALL show the month home. Choosing `YEAR` SHALL show the year insights view. Choosing `FIND` SHALL show the payee find view. Choosing `AUTO` SHALL show the recurring-rules view. The current destination MUST be visually distinct from the others. Capture FABs MUST remain on home and MUST NOT appear on year, find, or auto.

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

#### Scenario: Open auto from home
- **WHEN** the operator chooses `AUTO`
- **THEN** the recurring-rules view is shown and the capture controls are not on that view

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

### Requirement: Year insights default to the current calendar year
When the operator opens year insights with no other year chosen, the system SHALL show the current calendar year in timezone `Europe/Madrid`.

#### Scenario: Open year in December 2026
- **WHEN** the operator opens year insights during December 2026
- **THEN** the visible range is calendar year 2026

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

### Requirement: Year insights show expense evolution by category
For the selected year the system SHALL chart monthly expense totals stacked by expense category, one column per calendar month January through December of that year. When both or expense mode is shown, each column MUST show that year’s monthly expense stack. When both mode is shown, each column MUST also show that year’s monthly income as a hollow bar. When income mode is shown, each column MUST show that year’s monthly income as a bar and MUST NOT show expense stacks. When both or expense mode is shown and the immediately previous calendar year has at least one expense in that currency, each column MUST also show that previous year’s monthly expense total as a hollow outline. When that previous year has income and no expense in that currency, or when income mode is shown, the chart MUST NOT show previous-year expense outlines. When both mode is shown, column height MUST be scaled to the peak of this year’s monthly expense, this year’s monthly income, and previous-year monthly expense when that outline is shown, so income and expense heights are proportional. When expense mode is shown, column height MUST be scaled to this year’s monthly expense and previous-year monthly expense. When income mode is shown, column height MUST be scaled to this year’s monthly income. Months with no expense MUST still occupy a column. When the year has no expenses and no income the view MUST show `No data` rather than a zero chart.

#### Scenario: Stacked months
- **GIVEN** Groceries expense in March 2026 and Transport expense in March and April 2026
- **WHEN** the operator views year 2026
- **THEN** March’s column includes Groceries and Transport and April’s column includes Transport

#### Scenario: Empty year
- **WHEN** the operator views a calendar year with no expenses and no income
- **THEN** the view shows `No data`

#### Scenario: Income-only year is not empty
- **GIVEN** Salary income in June 2026 and no expenses that year
- **WHEN** the operator views year 2026
- **THEN** the view MUST NOT show `No data` and June’s column includes a hollow income bar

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

### Requirement: Home expense categories show share of monthly expense
Per currency on home, expense categories MUST list under expense with amount and share of that currency’s month expense, using the same sparse bar treatment as year category rows. Those expense category rows MUST be activatable. Income categories MUST list under income and MUST NOT mix into the expense list and MUST NOT open the expense category sheet.

#### Scenario: Groceries share
- **GIVEN** November 2026 EUR expense of 1000 Groceries and 500 Transport, and income of 180000 Salary
- **WHEN** the operator views home for November 2026
- **THEN** expense lists Groceries and Transport with shares, and Salary appears only under income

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

### Requirement: Year month column opens that month on home
Activating a year-chart month column SHALL show home for that calendar month in `Europe/Madrid`. An empty month MUST still open home and MUST show `No data`.

#### Scenario: March column
- **GIVEN** year 2026 insights and expenses in March 2026
- **WHEN** the operator activates the March column
- **THEN** home’s visible period is March 2026

#### Scenario: Empty February column
- **GIVEN** year 2026 insights and no entries in February 2026
- **WHEN** the operator activates the February column
- **THEN** home shows February 2026 and `No data`

### Requirement: Year category opens that year’s expenses
Activating an expense category in the year summary SHALL show a sheet of expenses in that category whose occurrence falls in the selected calendar year, newest first, page size 8 with the same cursor pager as home. Income MUST NOT appear. Closing the sheet MUST leave the operator on year insights.

#### Scenario: Groceries in 2026
- **GIVEN** two 2026 Groceries expenses and one Transport expense
- **WHEN** the operator activates Groceries on year 2026
- **THEN** the sheet lists only those Groceries expenses

#### Scenario: Pager in category sheet
- **GIVEN** twelve 2026 Groceries expenses
- **WHEN** the operator activates Groceries and then loads older rows
- **THEN** the remaining Groceries expenses of 2026 become visible without leaving year insights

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

### Requirement: Operator can manage recurring rules on AUTO
The ledger SHALL offer an `AUTO` view that lists recurring rules with type, amount, currency, payee, category, day of month, enabled state, created calendar day, and next due calendar day. The operator MUST create, edit, pause, resume, and delete rules there. Amount fields MUST use capture decimal text, not minor units. Type MUST be set on create only. Capture FABs MUST NOT appear on AUTO. Empty AUTO MUST show `No data`.

#### Scenario: List shows created and next
- **GIVEN** an enabled `Gym` rule created 1 November 2026 next due 1 January 2027
- **WHEN** the operator opens AUTO
- **THEN** that row shows `Gym`, created 1 November 2026, and next due 1 January 2027

#### Scenario: Empty auto
- **WHEN** the operator opens AUTO with no stored rules
- **THEN** AUTO shows the message `No data`

#### Scenario: Create from AUTO
- **WHEN** the operator creates an enabled expense rule for `Gym` of 45 EUR on day 1 from AUTO
- **THEN** AUTO lists that rule

#### Scenario: Edit keeps decimal amount
- **GIVEN** a 45 EUR `Gym` rule
- **WHEN** the operator opens that rule to edit
- **THEN** the amount field shows `45,00` and saving without a change MUST NOT store 4500 EUR

#### Scenario: Type locked on edit
- **GIVEN** an expense `Gym` rule
- **WHEN** the operator opens that rule to edit
- **THEN** the type control MUST NOT change the stored type

### Requirement: Movement rows mark auto-posted entries
HOME and FIND movement rows MUST show an `AUTO` badge when the listed entry has a generating-rule id. Manual rows MUST NOT show that badge. YEAR stacks, month totals, prior-year outlines, and year titles MUST NOT show the badge.

#### Scenario: Home gym is auto
- **GIVEN** a due rule posted a December `Gym` expense
- **WHEN** the operator opens HOME for December
- **THEN** that `Gym` row shows `AUTO`

#### Scenario: Manual mercadona has no badge
- **GIVEN** a hand-recorded Mercadona expense in December
- **WHEN** the operator opens HOME for December
- **THEN** that Mercadona row MUST NOT show `AUTO`

#### Scenario: Year chart has no badge
- **GIVEN** auto-posted December expenses
- **WHEN** the operator opens YEAR for that year
- **THEN** the month stacks and totals MUST NOT show `AUTO`


