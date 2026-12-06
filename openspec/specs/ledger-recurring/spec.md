# ledger-recurring Specification

## Purpose

Lets the operator define monthly expense or income rules that post ordinary ledger entries on a Madrid calendar day, without a new movement type.

## Requirements

### Requirement: Operator can define a monthly recurring rule
The system SHALL persist a recurring rule with type expense or income, amount, currency, payee, category, notes, a day of month from 1 through 28, an enabled flag, a created calendar day, and the next due calendar day, all in `Europe/Madrid`. Amount, currency, payee, and category MUST follow the same validation as recording that type by hand. Day 29–31 MUST be rejected.

#### Scenario: Gym on the first
- **WHEN** the operator creates an enabled expense rule for `Gym` of 45 EUR on day 1
- **THEN** the system stores that rule with day of month 1, type expense, and a next due day

#### Scenario: Day 29 rejected
- **WHEN** the operator creates a rule with day of month 29
- **THEN** the system MUST NOT persist the rule and MUST notify that the day is invalid

### Requirement: Payee identifies a unique charge on a day
The system MUST reject a second rule whose type, payee (case-insensitive), and day of month match an existing rule. Distinct payees on the same day MUST be allowed. Distinct days for the same payee MUST be allowed. Distinct types for the same payee and day MUST be allowed.

#### Scenario: Duplicate gym rejected
- **GIVEN** an expense rule for payee `Gym` on day 1
- **WHEN** the operator creates another expense rule for payee `gym` on day 1
- **THEN** the system MUST NOT persist the second rule

#### Scenario: Two merchants same day
- **GIVEN** an expense rule for `Gym` on day 1
- **WHEN** the operator creates an expense rule for `Netflix` on day 1
- **THEN** both rules are stored

#### Scenario: Same merchant two days
- **GIVEN** an expense rule for `Gym` on day 1
- **WHEN** the operator creates an expense rule for `Gym` on day 15
- **THEN** both rules are stored

### Requirement: Due rules post ordinary ledger entries
When a rule is due, the system SHALL persist a `LedgerEntry` of that type through the same recording path as a manual expense or income. The posted row MUST carry the rule's amount, currency, payee, category, and notes. Occurrence MUST be that due calendar day in `Europe/Madrid`. Auto-posted rows MUST appear in HOME, FIND, year totals, and `/balance` like any other entry of that type.

#### Scenario: Due gym posts expense
- **GIVEN** an enabled expense rule for `Gym` of 45 EUR due on 1 December 2026
- **WHEN** the due tick runs on that day
- **THEN** a 45 EUR expense for `Gym` exists with occurrence 1 December 2026

#### Scenario: Balance includes auto income
- **GIVEN** an enabled income rule for `Nomina` due on 1 December 2026
- **WHEN** the due tick runs on that day
- **THEN** December `/balance` includes that income

### Requirement: Posted entry names its generating rule
Each entry posted by a due rule MUST retain the generating rule's identity so clients can mark it automatic. Manual captures MUST leave that identity empty.

#### Scenario: Auto row is attributable
- **WHEN** a due rule posts an expense
- **THEN** that stored entry identifies the generating rule

#### Scenario: Manual row is not attributable
- **WHEN** the operator records `/expense 12,50 Mercadona`
- **THEN** that stored entry has no generating rule

### Requirement: Next due advances after a post
After posting for a due day, the system SHALL set the rule's next due day to the same day of month in the following calendar month. Creating an enabled rule whose next due day is today MUST post immediately and then advance next due.

#### Scenario: December posts January next
- **GIVEN** an enabled rule due on 1 December 2026
- **WHEN** the due tick posts that day
- **THEN** the rule's next due day is 1 January 2027

#### Scenario: Create due today posts now
- **GIVEN** today is 6 December 2026 in `Europe/Madrid`
- **WHEN** the operator creates an enabled rule with day of month 6
- **THEN** an entry for 6 December 2026 is stored and next due is 6 January 2027

### Requirement: Catch-up posts each missed due day once
If the process was down across one or more due days, the next tick SHALL post one entry per missed due day, each with that day's occurrence, then advance next due past the last posted day. It MUST NOT collapse missed months into a single entry.

#### Scenario: Two missed months
- **GIVEN** an enabled rule due on the 1st, last posted for 1 October 2026, and today is 6 December 2026
- **WHEN** the due tick runs
- **THEN** entries exist for 1 November 2026 and 1 December 2026 and next due is 1 January 2027

### Requirement: Disabled rules skip due days without backfill
While a rule is disabled, due ticks MUST NOT post for it. Enabling it again MUST set next due to the next occurrence of its day of month that is today or later. Missed days while disabled MUST NOT be posted.

#### Scenario: Pause skips November
- **GIVEN** an enabled rule due 1 November 2026 that the operator disables on 31 October 2026
- **WHEN** the due tick runs on 1 November 2026
- **THEN** no entry is posted for that rule

#### Scenario: Resume does not backfill
- **GIVEN** a rule disabled through November 2026 with day of month 1
- **WHEN** the operator enables it on 6 December 2026
- **THEN** next due is 1 January 2027 and no November or December entry is posted by that action

### Requirement: Editing a rule changes future posts only
Changing amount, currency, payee, category, notes, or day of month MUST apply to later due posts. Type MUST NOT change after create. Existing entries posted by that rule MUST keep their stored fields. Changing the day of month of an enabled rule MUST recompute next due to the next occurrence of the new day that is today or later, without rewriting past occurrences.

#### Scenario: Amount change leaves old gym
- **GIVEN** a 45 EUR `Gym` rule that already posted 1 November 2026
- **WHEN** the operator sets the rule amount to 50 EUR
- **THEN** the November entry remains 45 EUR and the next post uses 50 EUR

#### Scenario: Type stays expense
- **GIVEN** an expense rule for `Gym`
- **WHEN** the operator edits that rule
- **THEN** the stored type remains expense

### Requirement: Deleting a rule keeps posted entries
Removing a rule MUST NOT delete or alter ledger entries it already posted. Those entries MAY keep the former rule identity for display.

#### Scenario: Delete gym keeps history
- **GIVEN** a rule that posted a November `Gym` expense
- **WHEN** the operator deletes the rule
- **THEN** the November expense remains

### Requirement: Authorized operator manages rules on Telegram
An authorized operator SHALL list, add, edit, enable, disable, and delete rules with `/recurring`. Auto-posts MUST NOT send a Telegram message. Unauthorized operators MUST receive no recurring replies.

#### Scenario: List shows next due
- **GIVEN** an enabled `Gym` rule next due 1 January 2027
- **WHEN** an authorized operator submits `/recurring`
- **THEN** the reply includes `Gym` and that next due day

#### Scenario: Auto-post is silent on Telegram
- **WHEN** a due rule posts an expense
- **THEN** the system MUST NOT send a Telegram message for that post

#### Scenario: Unknown operator blocked
- **WHEN** an operator who is not allowlisted submits `/recurring`
- **THEN** the system MUST NOT list or change rules

### Requirement: Due tick runs in the bot process
The bot process SHALL evaluate due rules at least once per hour while it is running. A failed evaluation MUST NOT stop later ticks while the process is running. The HTTP process MUST NOT be required for posts to occur.

#### Scenario: Hourly catch
- **GIVEN** an enabled rule whose next due day is today and the bot process is running
- **WHEN** an hour elapses without a post for that day
- **THEN** a later tick in that process posts the due entry

#### Scenario: Failed tick still retries
- **GIVEN** the bot process is running and a due evaluation fails
- **WHEN** the next hourly interval elapses
- **THEN** the process evaluates due rules again
