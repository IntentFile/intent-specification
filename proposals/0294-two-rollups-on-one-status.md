# Two or more status roll-ups on one status relation decide it together

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9978 (and https://github.com/eclipse-dirigible/dirigible/issues/9985)
- **Implementation:** pending
- **Builds on:** `rollups` with `status:` and `statusKeeps` (proposal 0287), the parent move (proposal 0293)

## The problem

Two capacity roll-ups may move one status relation of one parent. For example:
- payments: `statusWhenFull: 2` Paid, `statusWhenPartial: 1` Partially paid;
- credit notes: `statusWhenFull: 7` Credited, `statusWhenPartial: 6` Partially credited.

Both roll-ups remember the status they displaced in the parent's one remembered status per relation. Each moved
the status on its own and read the other's statuses as ones it may move from. So a credit note took the paid invoice
over and remembered Paid as the status to restore. A payment then did the same back. The status was whichever roll-up
moved last.

## The proposed shape

No new key. The roll-ups on one status relation of one parent decide its status together. The decision reads only
the parent:
- each roll-up's sum against its capacity;
- the authored status the roll-ups displaced.

So the status does not depend on the order in which the children changed. The roll-ups may share a seed, for example
Settled reached by a full payment or by a full credit.

## Expected behaviour

- A fully paid invoice (2) receives a credit note of part of the total: it stays Paid. The status to restore stays
  the authored one, Draft.
- The payment is deleted: the invoice moves to Partially credited (6) at once, and the status to restore is still
  Draft.
- A partial payment arrives while the invoice is partially credited: both roll-ups are partial, and the one listed
  first, the payments, decides: Partially paid (1).
- A credit note of the whole total arrives: a full band goes before a partial one, so the invoice moves to Credited
  (7).
- All money is gone: Draft comes back.
- Payments and credits both set Settled (2): the bill stays Settled while either sum is full.

## Edge rules

- **Which roll-ups are compared.** Only roll-ups that move the same status relation of the same parent. A roll-up
  alone on its relation behaves as before.
- **The authored status.** The status to restore is the status the parent held before any of the roll-ups moved it,
  recorded once. While a roll-up's status is held, `statusKeeps` and the parent's lifecycle are judged against that
  authored status.
- **A roll-up's own status recorded as the one to restore.** This is a remembered status written before this
  proposal. It is not an authored status: it is cleared at the next recompute and never restored. The authored
  status it replaced is lost, so the parent keeps its current status until an author moves it.
- **A move of the parent.** When the parent moves out of a status a roll-up leaves alone (proposal 0293), the parent
  takes the status the same decision selects.

## Alternatives

- **The roll-up holding the status keeps it.** Rejected: the outcome then depends on which child changed first.
- **Rejecting a shared seed.** Rejected: Settled by payment or by credit is an ordinary model.

## Prior art / workarounds

Both workarounds fix child changes but not the hand-back:
- a second status relation for the credit notes;
- a `statusKeeps` on each roll-up listing the other's seeds.

## Specification text

**Anchor:** Totals > rollups, after the paragraph on a parent moved out of a kept status (proposal 0293).

Two or more roll-ups may move one status relation of a parent. They decide its status together, from the parent:
- a roll-up whose sum puts the parent in its full band goes before one whose sum puts it in a partial band;
- among equals, the roll-up declared first wins;
- when none is in its band, the status the parent held before them comes back.

They may share a seed.

> **Normative.**
> When two or more roll-ups move the same status relation of the same parent, the parent's status MUST be:
> - the `statusWhenFull` of the first-declared roll-up whose sum is at or above its capacity and which does not
>   leave the authored status alone (a roll-up whose own status the parent holds is never kept from its other
>   one);
> - otherwise, the `statusWhenPartial` of the first-declared such roll-up whose sum is above zero;
> - otherwise, the authored status.
>
> The authored status is the status the parent held before any of these roll-ups moved it. The remembered status
> MUST hold only an authored status: a remembered value that is one of these roll-ups' statuses MUST be cleared and
> MUST NOT be restored. The decision MUST NOT depend on the order in which the children changed.

## DSL index

| Construct | Where | Since |
| --- | --- | --- |
| two or more `rollups[].status` on one status relation | Totals > rollups | proposal 0294 |
