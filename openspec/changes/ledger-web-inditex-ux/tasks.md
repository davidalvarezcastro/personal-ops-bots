# Tasks

## 1. Chrome and pointer

- [x] 1.1 Restyle home, summary, rows, and sheets to black-on-white sparse chrome (no stone palette, no toy-colored FABs); verify a frontend test that home uses a light page and bottom-center add controls (`ledger-web`)
- [x] 1.2 Add `cursor-pointer` on add, edit, delete, save, cancel, and load-older controls; verify a frontend test that the edit control includes a pointer cursor class (`ledger-web`)
- [x] 1.3 Add bottom padding on the home column so the list and pager clear the add controls; verify a frontend test that the home container includes that padding (`ledger-web`)

## 2. Single home list

- [x] 2.1 Remove the header See more link, `EntriesPage.vue`, and the `/entries` route; verify router tests that `/entries` is not a list route and home has only the bottom pager (`ledger-web`)
- [x] 2.2 Keep edit and delete wired on every home row after the pager loads older items; verify a frontend test that edit on a post-pager row opens the edit sheet (`ledger-web`)

## 3. Integration checks

- [x] 3.1 From `frontend/`, run `pnpm test` and verify the suite passes

## Workflow follow-up

- Archive the change after review.
