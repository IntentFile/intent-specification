# An opening register in a balance union - `opening: true` on a union member

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9472
- **Implementation:** pending
- **Builds on:** proposal 0226 (an opening-balance register under `kind: balance | statement`)

## The problem

Under 0226 an opening-balance register row dated `startOfYear(year)` is dated the first day of its
year, and a row dated ON the window's From date is a period row (the opening columns hold rows dated
before it). The year-to-date trial balance an accountant runs from 1 January therefore shows 0.00 in
every Opening column and the year's opening balances as period turnover; only a window starting later
in the year reads the register as opening.

## The proposed shape

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

## Expected behaviour

- A member MAY declare `opening: true` (boolean, default `false`): it is an opening register.
- A row of an opening-register member dated exactly on the window's From date is counted in the opening
  columns and not in the period columns. Every other row, of every member, is counted as before.
- So a window starting on 1 January of year Y reads year Y's register in its Opening columns; a window
  of year Y-1 never reaches it (its date is after that window's To date); a window starting earlier and
  spanning the date counts it once, as period. Opening + period = closing holds for every row.
- Without `opening: true` the behaviour of 0226 is unchanged.

## Edge rules

- `opening: true` MUST be refused unless the member's `date:` is `startOfYear(<field>)`.
- `opening: true` MUST be refused on a union that is not under `kind: balance` or `kind: statement`.

## Prior art / workarounds

Dating the register the day before 1 January puts its rows in the opening columns of the 1 January
window, but also in the period of the previous year's window; a member-level rule has no such leak.

## Specification text

**Anchor:** Presentation > reports > balance reports > An opening-balance register (0226) - a paragraph
and example follow it.

#### An opening register member

A member of an opening-balance register (a union member whose `date:` is `startOfYear(<field>)`) may
declare `opening: true`. The member's rows are then dated the first day of their year and open that
year's books: a window whose From date is that day reads them in its **opening** columns, not as
period turnover, so the year-to-date window an accountant runs from 1 January shows the year's opening
balances where they belong. Every other window is unchanged - a window of the previous year never
reaches the rows, and a window that starts earlier and spans the date counts them once, as period.
Opening + period = closing holds for every row. Without the flag a row dated on the From date is a
period row.

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

> **Normative.**
> A member of a `union:` under `kind: balance` or `kind: statement` MAY declare `opening: true`, and
> MUST then have a `date:` of the form `startOfYear(<field>)`. A generator MUST count the rows of such
> a member that are dated on the window's From date in the opening columns and not in the period
> columns; it MUST count every other row as it would without the flag. A generator MUST refuse
> `opening: true` on any other member.

## DSL index

| Construct | What it does |
| --- | --- |
| [`reports[].union[].opening`](#an-opening-register-member) | marks a union member as an opening register, so a window starting on its date reads the rows as opening |
