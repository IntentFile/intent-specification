# A cash-flow statement keeps the cash of an entry whose sides each total zero

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9856
- **Implementation:** pending
- **Builds on:** proposal 0078, `cashAccounts` on a statement report

## The problem

On the cash basis every line of an entry takes a share of the entry's cash in proportion to its amount over the
entry's total on its side. The specification does not say what happens when that total is zero, and there is then
nothing to divide by. An entry of 501 debit 5, 411 debit -5, 701 credit 2 and 701 credit -2 balances, and 5 of
cash came in. A generator that attributes nothing leaves the 5 out, and the statement no longer equals the change
in cash, which the specification requires for every balanced entry.

## The proposed shape

No new syntax. The statement is declared as today:

```yaml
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
      - { code: IN,  label: Received from customers, accounts: "41*", measure: periodCredit }
      - { code: OUT, label: Paid to customers,       accounts: "41*", measure: periodDebit }
      - { code: NET, label: Net,                     sum: [IN], less: [OUT] }
```

## Expected behaviour

In a balanced entry a side that totals zero faces a side that totals zero. The other lines of the cash's own side
then cancel the cash exactly, so they are its counterpart: each is attributed its own amount with the sign turned.

| Entry | Attributed |
| --- | --- |
| 501 debit 5, 411 debit -5, 701 credit 2, 701 credit -2 | 5 received from 411 |
| 501 credit 7, 401 credit -7 | 7 paid to 401 |
| 501 debit 8, 411 debit -8, 503 credit 3, 401 credit -3 | 8 received from 411, 3 paid to 401 |
| 501 debit -5, 411 debit 5 (the reversal of an entry like the first) | -5 received from 411 |

## Edge rules

- An entry with a total other than zero is attributed as before, also when some of its amounts are negative.
- A side without cash attributes nothing, so 701 and 702 credited with 2 and -2 beside the first entry show no flow.
- An entry of cash lines only has no other lines and no flow; it changes no cash in total.
- Amounts stored as floating numbers that cancel out count as adding up to zero.
- Shares are not rounded. The lines are added up before they are shown, so a cash amount of 100.00 over three equal
  lines may show 33.33 three times under a subtotal of 100.00.

## Alternatives

- Reporting such cash in a line of its own, "not attributed". The counterpart is known, so the statement would
  hide what the entry says.
- Attributing each non-cash line its amount on the side it is posted on. It adds up as well, but reads the first
  entry as -5 paid to the customer, although cash was received.

## Prior art / workarounds

None in the model: the entry has to be posted again without the negative amounts.

## Specification text

**Anchor:** Presentation > reports > the cash basis - `cashAccounts`. The first paragraph below follows "...as for a
correspondence". The second follows "...the cash accounts' own lines MUST NOT be read by a leaf line." in the
normative block.

An entry whose debits and credits each total zero has no total to take a share of. There the other lines on the
cash's own side cancel the cash, and are its counter-accounts: in an entry of 501 debit 5 and 411 debit -5, 5 is
received from 411.

> **Normative.**
> For an entry whose debit total and credit total are both zero, a non-cash line MUST instead be attributed as cash
> received its debit amount with the sign turned, when the entry's cash debit is not zero, and as cash paid its
> credit amount with the sign turned, when the entry's cash credit is not zero.
