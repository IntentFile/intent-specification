# A ledger report over the posted lines and an opening-balance register - `union:` under `kind: balance | statement`

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8298
- **Implementation:** pending

## The problem

`kind: balance` and `kind: statement` compute their opening columns from the one `source:` they read: the
lines dated before the window. A ledger's migration register - opening balances per fiscal year and account -
is not a set of journal lines, so no ledger report reads it. An accountant who enters the opening balances for
a year sees 0.00 in every Opening Debit and Opening Credit of the trial balance. The `union:` of an
aging report cannot help: a member carries one signed amount, not a debit and a credit, and a ledger kind
reads one source.

## The proposed shape

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

## Expected behaviour

- A report with a ledger `kind:` of `balance` or `statement` may declare `union:` in place of `source:`.
- Each member maps `date:`, `debit:` and `credit:` (never `amount:`) and the dimensions the report groups by;
  the report's own `date`, `debit` and `credit` are the union's columns and are not declared.
- A member's `date:` may be `startOfYear(<integer field>)`: the first day of the year the field names, for a
  register keyed by fiscal year.
- The opening columns of a window hold every member's rows dated before its From date; a register row dated on
  the From date is a period row. Opening + period = closing for every row.

## Edge rules

- `kind: ledger` MUST be refused with a union (its running balance needs one source's key order), as MUST
  `correspondence` and `cashAccounts` (they read the sibling lines of one source's document).
- A member of a ledger-kind union MUST map `debit` and `credit` and MUST NOT map `amount`; a member of any
  other union MUST NOT map `debit` or `credit`.
- `startOfYear(...)` MUST name an integer field.

## Prior art / workarounds

A plain report over the register beside the trial balance, read by hand.

## Specification text

**Anchor:** Presentation > reports > balance reports - a new subsection *An opening-balance register* follows.

#### An opening-balance register

A `union:` under `kind: balance` or `kind: statement` reads the posted lines and the register as one
ledger. Each member maps `date:` (required on every member), `debit:` and `credit:` - each a numeric
field, or numeric fields joined by `+` and `-` - instead of `amount:`, and passes the report's
dimensions through as `columns:` entries. The report's own `date`, `debit` and `credit` are the
union's columns and are left out. A member's `date:` may be `startOfYear(<field>)`, where the field
is an integer: the row is dated the first day of that year. The opening columns then hold the
register's rows dated before the window's From date, and opening + period = closing holds for every
row. `kind: ledger`, `correspondence:` and `cashAccounts:` are not combinable with a union.

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

> **Normative.**
> A `kind: balance` or `kind: statement` report MAY declare `union:` in place of `source:`. Each member MUST map
> `date`, `debit` and `credit`, and MUST NOT map `amount`. A member's `date` MAY be `startOfYear(<field>)` over
> an integer field, read as the first day of that year. The report's opening columns MUST include every member's
> rows dated before the window's From date. A generator MUST refuse a union under `kind: ledger`, and a
> `correspondence` or `cashAccounts` over a union.

## DSL index

| Construct | What it does |
| --- | --- |
| [`reports[].union` under `kind: balance \| statement`](#an-opening-balance-register) | reads the posted lines and an opening-balance register as one ledger, so the opening columns carry the register's rows |
