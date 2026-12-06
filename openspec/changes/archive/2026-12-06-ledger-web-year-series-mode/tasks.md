# Tasks

## 1. YEAR series selector

- [x] 1.1 Add Expense / Both / Income control on `YearPage` (default Both). Verify March Groceries + June Salary: default shows stack and income bar; Expense hides the income bar; Income hides stacks and legend; March column still opens home.
- [x] 1.2 Scale both to max(expense, income, prior expense). Expense mode scales to expense; income mode to income. Hide income/net in expense summary; income mode shows income hero and hides expense summary. Verify 15 EUR March vs 1800 EUR June: in both, June income is 100% and March stack is a small share; in expense, March is 100%.
- [x] 1.4 In both, expense stack `title` is the month expense and income bar `title` is the month income. Verify March stack title includes 15,00 EUR and June income title includes 1800,00 EUR.
- [x] 1.3 From `frontend/`, `pnpm type-check` then `pnpm test`. Verify both succeed.
