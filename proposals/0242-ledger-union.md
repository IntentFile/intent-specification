# An account card over the posted lines and an opening-balance register - `union:` under `kind: ledger`

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9336
- **Implementation:** pending
- **Builds on:** proposal 0226 (a union under `kind: balance | statement`) and proposal 0241 (the `opening: true` member key, defined there and not redefined here)

## The problem

Proposal 0226 lets a trial balance and a statement read the posted lines and an opening-balance register as
one ledger, and refuses `kind: ledger` with a union because the account card runs its balance in the key
order of one source's lines. The account card of a year is the report an accountant opens next to the trial
balance, and it must start from the same opening figure: the register rows of the year plus everything
posted before the window. Today it cannot, so the card and the trial balance disagree on every account
that has a register row.

## The proposed shape

```yaml
reports:
  - name: AccountCard
    kind: ledger
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: account } }
    account: account
    columns: [source]
```

## Expected behaviour

- A report with `kind: ledger` may declare `union:` in place of `source:`, with the members of proposal 0226
  (`date`, `debit`, `credit`, pass-through `columns:`). `account:` names a to-one column that every member
  passes through. The report's per-line `columns:` read the union's logical columns (`source`, `date`, a
  pass-through).
- The `opening: true` member of proposal 0241 is accepted under `kind: ledger` as well (0241 refuses it outside
  `balance | statement`; this proposal widens that rule to `ledger`), with the same date rule. Its rows belong to the opening row of any window that starts on or after their date, and are
  lines of a window that starts before it. Every other member's rows are opening when dated before the
  window's From date.
- The card has one deterministic order: by date, then the register's rows, then the other members in the
  order they are declared, then each member's own document and key. The opening row comes first, the
  closing row last, and the running balance is continuous across all members.
- The closing row equals the opening row plus the window's debit minus credit, and equals what
  `kind: balance` shows for the account over the same window.

## Edge rules

- Every member MUST have a primary key: it is the last ordering key.
- `correspondence` and `cashAccounts` MUST still be refused with a union.
- `account` MUST name a to-one column the members pass through. The generator's ordering columns are
  reserved names for pass-through columns under a ledger union.
- A member that is not marked `opening: true` is an ordinary dated line, a `startOfYear(...)` date included.
- 0241's edge rule "`opening: true` MUST be refused outside `kind: balance` or `kind: statement`" now reads
  "outside `kind: balance`, `statement` or `ledger`".

## Prior art / workarounds

A plain report over the register beside the account card, added up by hand.

## Specification text

**Anchor:** Presentation > reports > balance reports > An opening-balance register: the final sentence of that
subsection (`kind: ledger` is not combinable with a union) is replaced by the paragraph below.

An account card (`kind: ledger`) may read the same union. `account:` names a to-one column every member
passes through. A member marked `opening: true`, dated `startOfYear(<field>)`, is the opening register: its
rows are in the opening row of a window that starts on or after their date. The card is ordered by date, then
the register's rows, then the other members in the order they are declared, then each member's document and
primary key, and its running balance is continuous across the members.

> **Normative.**
> A `kind: ledger` report MAY declare `union:` in place of `source:`. Every member MUST have a primary key and
> map `date`, `debit` and `credit`; `account` MUST name a column every member passes through. A member with
> `opening: true` (proposal 0241) is accepted here and its rows MUST be counted in the opening row of a window
> whose From date is on or after their date. A generator MUST order the rows by
> date, then rows of an opening register, then members in declaration order, then the member's document and
> key, and MUST compute the running balance in that order. A generator MUST refuse `correspondence` and
> `cashAccounts` over a union.

## DSL index

| Construct | What it does |
| --- | --- |
| [`reports[].union` under `kind: ledger`](#an-opening-balance-register) | an account card over the posted lines and an opening-balance register, ordered across the members |
