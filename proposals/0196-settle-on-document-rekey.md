# A settlement follows a document that moves to another payer

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8964
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9112
- **Depends on:** [0021](0021-settlement-recompute-on-correction.md) (the payment-side run),
  [0167](0167-settle-on-total-growth.md) (the document-side run on a growing total)

## The problem

`settlements:` pairs a payment with a document through `match`: money is allocated only between a
document and a payment that agree on every `match` relation, the payer and the currency. The
specification follows that pairing when the PAYMENT changes. A payment corrected to another payer is
a change of the payment record, so its allocation is recomputed. Nothing is said about the DOCUMENT
changing, and the allocation it already holds outlives the change:

1. An invoice of 100.00 is issued to customer A. A's payment of 100.00 settles it in full.
2. A clerk corrects the invoice: it belongs to customer B. B has 70.00 on account.
3. The invoice stays paid by A's payment. A's money is spent on a document A no longer owes, B's
   statement shows an invoice B never paid as settled, and B's 70.00 stays on account. The aging
   report and both customer statements are wrong until someone deletes the allocation by hand.

## The proposed shape

No new key. The existing declaration covers it:

```yaml
settlements:
  - name: autoAllocate
    junction: SalesInvoiceCustomerPayment
    invoice: SalesInvoice
    payment: CustomerPayment
    amount: amount
    total: total
    paid: paid
    pot: amount
    order: date
    match: [Customer, Currency]
    status: Status
    payableStatuses: [3, 4, 6]
```

## Expected behaviour

- When a change of the settled document moves one of its `match` relations, every allocation the
  document holds from a payment that no longer matches it is released. The amount goes back to that
  payment's unallocated balance, and the document's `paid` roll-up follows the release down.
- The document-side allocation then runs, by the rules used when the document became payable:
  payments that match the document as it now stands, in `order`, each contributing its unallocated
  balance, up to the document's open amount, and only while the document is in one of
  `payableStatuses`.
- An allocation from a payment that still matches the document is kept.
- Repeating the run for the same change changes nothing.

## Edge rules

- Only a change of a `match` relation of the document triggers the run. A change of any other field
  does not, so an allocation a person removed by hand is not put back by an unrelated edit.
- The release happens whatever the document's status. A document outside `payableStatuses` keeps no
  allocation from a payment that no longer matches it, and is not settled again.
- The status is read when the run happens. A document whose status the `paid` roll-up moves - a paid
  status outside `payableStatuses` while it was settled in full - is released but not settled again
  in the same run. The money of the new payer is applied by the next run that reaches the document,
  for example the next payment of that payer.
- The released money stays on account. It is not spread onto the former payer's other open
  documents. The next payment-side or document-side run of that payer may use it.
- Releases are ordinary junction writes, made from the most recently created allocation first.
- Not covered: a change that LOWERS the document's `total` below the amounts already allocated to it.
  The allocation stays larger than the total. This proposal does not specify a release for it.
- Allocation stays eventually consistent, not transactionally exact, under concurrency, like every
  other run of a settlement.

## Prior art / workarounds

The payment-side twin of this rule is covered by 0021: a payment re-filed under another payer is a
change of the payment record, and its allocation is recomputed. On the document side, an author can
write a listener on the document's change that deletes the junction rows of non-matching payments
and runs the document-side allocation again. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9112.

## Specification text

**Anchor:** Declarative glue > settlements, appended after the normative block on a growing `total`
(0167).

A document can be corrected after it was settled, for example re-filed under another customer. The
money of the payer it no longer belongs to is given back, and the money of the payer it now belongs
to settles it.

> **Normative.** A conforming generator MUST run the following when a change of the settled
> document changes the value of one of its `match` relations. It MUST release every allocation the
> document holds through the `junction` from a payment that no longer matches the document on every
> `match` relation, from the most recently created allocation first, as ordinary junction writes, so
> that the document's `paid` roll-up follows the release. It MUST then run the document-side
> allocation by the same rules as when the document became payable: payments in `order`, matched on
> `match` against the document as it now stands, each contributing its unallocated balance, up to
> the document's open amount, while the document is in one of `payableStatuses`. An allocation from a
> payment that still matches MUST be kept. A change that moves no `match` relation MUST NOT trigger
> it. A repeated run MUST leave the allocation unchanged.

## DSL index

No new row: the `settlements` row stands.
