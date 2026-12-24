# An account card over a union keeps its per-line columns - scalar `columns:` and `correspondence:` under `kind: ledger`

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9567
- **Implementation:** pending
- **Builds on:** proposal 0191 (a report over a union, its pass-through `columns:`), proposal 0242 (`union:` under `kind: ledger`)

## The problem

Proposal 0242 lets an account card read the posted lines and an opening-balance register as one list. But a
union member passes through only to-one columns, each mapped by every member or by none, and 0242 refuses
`correspondence:` over a union. An account card that reads one source today shows, per line, the entry
number, the document number, the note and the counter-side accounts. Moved to the union it keeps its running
balance and loses all four, so a model must choose between the opening register and the card's columns.

## The proposed shape

```yaml
reports:
  - name: AccountAnalysis
    kind: ledger
    union:
      - { source: JournalEntryItem, date: JournalEntry.date, debit: debit, credit: credit,
          columns: { account: Account, number: JournalEntry.number,
                     documentNumber: JournalEntry.documentNumber, note: note } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: Account, documentNumber: documentNumber } }
    account: account
    columns: [source, number, documentNumber, note]
    correspondence: account.number
```

## Expected behaviour

- A member's `columns:` entry may name a field: the member's own (`note: note`) or a field one to-one hop away
  (`number: JournalEntry.number`). Such a column is a **scalar column** of the union; the others stay to-one
  columns. A column is scalar when no member of the model maps it to a to-one relation and one maps it to a
  field.
- A member that does not map a scalar column reads it as empty, typed as the column. The register row of the
  example shows no entry number and no note, and its own document number.
- The report reads a scalar column like any field of the union: in `columns:`, a dimension, a filter or a
  parameter.
- Under `kind: ledger`, `correspondence:` lists each line's counter-accounts: the accounts of the lines on the
  other side of the same entry, as for a report over one source. The entry of a line is the first hop of its
  member's `date:`, so a member whose date is not such a path (the register) has no entry, and its rows show
  no counter-account.
- A report whose members map no scalar column and that declares no `correspondence:` is unchanged.

## Edge rules

- The members that map a scalar column MUST map fields of the same type.
- A scalar column takes the names a to-one column may take, and is refused under the same names.
- `correspondence:` over a union is accepted under `kind: ledger` only, and only when exactly ONE member's
  `date:` is a path over a to-one relation of that member: two such members would number their entries
  independently, and one entry number would pair the lines of two documents.
- `correspondence:` stays refused over a union under `kind: balance` and `kind: statement`, and `cashAccounts`
  over every union.
- The counter-accounts are read from the members' rows as the union selects them, after each member's own
  `filter`.

## Prior art / workarounds

The account card stays on one source, without the opening register; the opening balance is read off a
separate report.

## Specification text

**Anchor:** Presentation > reports > balance reports > An opening-balance register: after the paragraph on the
account card (`kind: ledger`) over a union (proposal 0242).

A member's `columns:` entry may also name a field, its own or one to-one hop away: a scalar column. A member
that does not map it reads it as empty, so the register's row shows no entry number beside the posted lines'
own. Under `kind: ledger`, `correspondence:` lists the accounts on the other side of each line's entry; the
entry is the first hop of the member's `date:`, and exactly one member may have one.

> **Normative.**
> A union member's `columns:` entry MAY name a field of the member, or a field of the entity one to-one
> relation of it points at. A column that no member maps to a to-one relation is a scalar column. A member that
> does not map a scalar column MUST read it as null, typed as the column. Every member mapping a scalar column
> MUST map a field of the same type. A `kind: ledger` report over a union MAY declare `correspondence:` when
> exactly one member's `date:` is a path over a to-one relation of that member; a generator MUST list, for each
> row of that member, the correspondence path of the rows of the same entry on the opposite side, and MUST
> leave it null for the rows of every other member. A generator MUST refuse `correspondence:` over a union
> under any other `kind:`.

## DSL index

| Construct | What it does |
| --- | --- |
| [`reports[].union[].columns` - a scalar column](#an-opening-balance-register) | a per-line field passed through a union, empty for a member that does not map it |
