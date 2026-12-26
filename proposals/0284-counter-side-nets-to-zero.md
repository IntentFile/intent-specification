# A general ledger counts an amount once when its counter side adds up to nothing

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9839
- **Implementation:** pending
- **Builds on:** `correspondence` on a balance report

## The problem

A general ledger splits each amount over the counter side of its entry in proportion to the amounts there. The
specification says what happens when that side is empty: the amount stays whole in the bucket without a
counter-account. It does not say what happens when the side has lines whose amounts cancel out, such as a credit
and its reversal in one entry. There is no proportion to split by, and a generator that repeats the amount in
each bucket gives an account more turnover than its trial balance.

## The proposed shape

No new syntax. The general ledger is declared as today:

```yaml
reports:
  - name: GeneralLedger
    kind: balance
    source: JournalEntryItem
    date: journalEntry.entryDate
    debit: debit
    credit: credit
    dimensions: [account.code]
    correspondence: account.code
```

## Expected behaviour

An amount whose counter side adds up to zero is reported once, whole, in the bucket without a counter-account -
the same place as an amount with no counter side at all. For an entry of 401 debit 5, 4531 credit 2 and 603
credit -2:

| Account | Counter-account | Debit | Credit |
| --- | --- | --- | --- |
| 401 | (empty) | 5 | 0 |
| 4531 | 401 | 0 | 2 |
| 603 | 401 | 0 | -2 |

## Edge rules

- The two sides are decided apart. A line carrying both a debit and a credit may have its debit whole in the
  empty bucket and its credit split over the debits of the entry.
- A counter side with positive and negative amounts that do not cancel out is split in proportion as before:
  a debit of 100 against credits of 150 and -50 gives 150 and -50.
- Amounts stored as floating numbers that cancel out count as adding up to zero.
- A `kind: ledger` report is unchanged: it lists the accounts on the other side of a line's entry and splits
  nothing, so it still names 4531 and 603 for the line of 401.

## Alternatives

Splitting by the absolute amounts (2 and 2, so 2.50 each). It invents a rule that no other entry follows, and
makes the figure of a bucket depend on whether a side happens to cancel out.

## Prior art / workarounds

None in the model: the reversal has to be posted as an entry of its own.

## Specification text

**Anchor:** Presentation > reports > balance reports, the `correspondence` paragraphs. "a line whose document has
nothing on the counter side keeps its full amount in one empty bucket" becomes the first paragraph below, and in
the normative block "a line with no counter side MUST keep its full amount in one empty bucket rather than be
dropped" becomes the second.

An amount whose counter side is empty, or adds up to zero (a credit and its reversal in one entry), is kept whole,
once, in one empty bucket. A line's debit and its credit are decided separately.

> **Normative.**
> An amount whose counter side has no lines, or whose counter-side amounts total zero, MUST be kept whole, exactly
> once, in the one empty bucket, and MUST NOT form a bucket for a counter-side account. The debit and the credit
> of a line MUST be allocated independently of each other.
