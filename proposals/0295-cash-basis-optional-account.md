# A cash-flow statement over an account that may be empty is warned about

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9870
- **Implementation:** pending
- **Builds on:** [0078 - a statement on the cash basis](0078-statement-cash-basis.md), [0285 - an entry whose sides total zero](https://github.com/IntentFile/intent-specification/pull/393)

## The problem

On the cash basis the cash of an entry is attributed to its non-cash lines, and a line is told from a
cash line by its account. A line whose account is empty is neither. In an entry of 501 debit 5 and a
line without an account credited 5, 5 of cash came in, and the statement attributes it to no line: it
no longer equals the change in cash, which the specification requires of every balanced entry. That
holds only when every line has an account, and nothing tells the author whose account may be left
empty.

## The proposed shape

No new syntax. The statement is declared as today; the account of its lines is optional:

```yaml
entities:
  - name: JournalEntryItem
    fields:
      - { name: id,     type: integer, primaryKey: true, generated: true }
      - { name: debit,  type: decimal }
      - { name: credit, type: decimal }
    relations:
      - { name: journalEntry, kind: manyToOne, to: JournalEntry, composition: true }
      - { name: account,      kind: manyToOne, to: Account }          # not required
reports:
  - name: CashFlow
    kind: statement
    source: JournalEntryItem
    date: journalEntry.entryDate
    debit: debit
    credit: credit
    account: account.code
    cashAccounts: "50*"
    lines:
      - { code: IN, label: Received from customers, accounts: "41*", measure: periodCredit }
```

## Expected behaviour

The statement is generated as before, and the author is told that `CashFlow` reads the account of a
line by `account.code`, which may be empty, so cash facing a line without an account is attributed to
no line. Declaring the relation `required: true` removes the warning.

## Edge rules

- The account may be empty when it is read through a to-one relation that is not required, or is a
  field of the source that is not required.
- An account record whose code is empty is not warned about: no line selector matches it, on either
  basis.
- A statement without `cashAccounts` is not concerned: it attributes nothing, it sums the lines of
  each account.
- The warning changes nothing that is generated.

## Alternatives

- Showing the cash such a line faces in a line of its own, "not attributed". The statement would then
  reconcile, but it needs a row and a label the author did not declare, in every language of the
  application, to answer a choice made in the model.
- Rejecting the statement. An optional account is a legitimate choice, for a draft line for example,
  and the statement is right wherever the lines that move cash carry one.

## Prior art / workarounds

Declare the account of the lines required.

## Specification text

**Anchor:** Presentation > reports > the cash basis - `cashAccounts`. The paragraph follows "...as for
a correspondence". The normative sentence follows "A statement without `cashAccounts` is read on the
accrual basis, as before." in the normative block.

A line without an account is neither a cash line nor a counter-account, so the cash it faces is
attributed to no line, and the statement then no longer equals the change in cash.

> **Normative.**
> When a line's `account` may be empty - it is read through a to-one relation of the source, or is a
> field of the source, that is not required - a conforming generator MUST tell the author, naming the
> report, that cash facing a line without an account is attributed to no line. The statement MUST
> still be generated.
