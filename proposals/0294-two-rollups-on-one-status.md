# Two status roll-ups on one status relation leave each other's statuses alone

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9978
- **Implementation:** pending
- **Builds on:** `rollups` with `status:` and `statusKeeps` (proposal 0287), the parent move (proposal 0293)

## The problem

Two capacity roll-ups may move one status relation of one parent: payments (`statusWhenFull: 2` Paid,
`statusWhenPartial: 1` Partially paid) and credit notes (`statusWhenFull: 7` Credited, `statusWhenPartial: 6`
Partially credited) on an invoice's status. Each remembers the status it displaced in the parent's one remembered
status per relation, and each reads the other's statuses as ones it may move from: a credit note takes the paid invoice
over and remembers Paid as the status to restore, a payment then does the same back, and the status is whichever roll-up
moved last.

## The proposed shape

No new key. Each status roll-up leaves alone the statuses the other roll-ups on the same status relation of the same
parent set, as if its `statusKeeps` listed them. Two such roll-ups may not share a seed.

## Expected behaviour

- A fully paid invoice (2) receives a credit note: it stays paid, and the status to restore at zero stays the one the
  payment displaced.
- The payment is deleted: the payments' roll-up restores the status it displaced, and the credit notes' roll-up, whose
  sum is above zero, moves the invoice into Partially credited (6) at once, as for a parent moved out of a kept status
  (proposal 0293).
- A payment then arrives: the invoice stays Partially credited.

## Edge rules

- Only roll-ups that move the same status relation of the same parent are compared; a roll-up on another relation, or
  on another parent, is unaffected.
- A seed listed by both roll-ups (both set Paid) is rejected: each would own that status, and each would hand it back
  when its own sum returned to zero.

## Alternatives

Rejecting any two status roll-ups on one relation. Payments and credit notes on one invoice status is an ordinary
model, so the combination stays valid and only the shared seed is rejected.

## Prior art / workarounds

A second status relation for the credit notes, or a `statusKeeps` on each roll-up listing the other's seeds - which
fixes the child changes but not the hand-back at zero.

## Specification text

**Anchor:** Totals > rollups, after the paragraph on a parent moved out of a kept status (proposal 0293).

Two roll-ups may move one status relation of a parent, each with statuses of its own. Each leaves the statuses the other
sets alone, as if its `statusKeeps` listed them: the roll-up that holds the status keeps it, and when it hands the status
back the other moves the parent into the status its sum selects at once.

> **Normative.**
> A roll-up MUST NOT change the parent's status while it stands in `statusWhenFull` or `statusWhenPartial` of another
> roll-up on the same status relation of the same parent. When such a roll-up restores the status it displaced, the
> other roll-up MUST treat the change as a move of the parent out of a status it leaves alone. Two roll-ups on one status
> relation of one parent that share `statusWhenFull` or `statusWhenPartial` values MUST be rejected.

## DSL index

| Construct | Where | Since |
| --- | --- | --- |
| two `rollups[].status` on one status relation | Totals > rollups | proposal 0294 |
