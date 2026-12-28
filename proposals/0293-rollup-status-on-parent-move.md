# A parent moved out of a kept status takes the roll-up's status at once

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9896
- **Implementation:** pending
- **Builds on:** `rollups` with `status:`, `statusKeeps`, `lifecycle:` (proposal 0287)

## The problem

Since proposal 0287 a parent can hold money in a status its roll-up leaves alone: a status listed in `statusKeeps`, or
one its lifecycle declares no edge from into the roll-up's statuses. A prepaid draft stays a draft, a voided invoice
that receives a payment stays voided. When the author then moves the parent on - the draft is issued, the void is
reopened - into a status the roll-up may move from, no child changes, so nothing moves the status: the issued invoice
reads issued with everything paid until some later payment, which may never come.

## The proposed shape

No new key. The roll-up's status also follows a move of the parent out of a status it leaves alone.

## Expected behaviour

- With the lifecycle edges `3 -> [4, 5]` and `4 -> [1, 2, 5]` and a roll-up with `statusWhenFull: 2` and
  `statusWhenPartial: 1`, a draft (3) with its total prepaid stays a draft, and is paid (2) as soon as it is issued (4).
- A voided invoice (`statusKeeps: [5]`) with payments takes the roll-up's status as soon as it is reopened into a
  status the roll-up may move from.
- The status the parent held before the roll-up took it over is remembered, as for a move made by a payment, and is
  restored when the sum returns to zero.

## Edge rules

- Only a move OUT of a status the roll-up leaves alone hands the parent to the roll-up. A move out of
  `statusWhenFull` or `statusWhenPartial` - a paid order shipped - stays as the author made it, as does a move into
  one of them.
- Only the move into the roll-up's band is made; money leaving is decided by the children's changes, as before.
- A parent moved into another kept status keeps it.

## Alternatives

Leaving it to the next payment: the status is wrong for as long as no payment comes, and for a fully paid document none
ever will.

## Prior art / workarounds

A transition into the paid status beside every move that may leave money behind, or a custom handler on the parent's
status changes.

## Specification text

**Anchor:** Totals > rollups, the paragraph on `status` and `statusKeeps` (proposal 0287).

The roll-up also decides the parent's status when the parent itself moves out of a status the roll-up leaves alone. A
parent moved from such a status into one the roll-up may move from is moved into the status its sum selects at once,
and the status it was moved into is remembered as the one to restore at zero. Any other move of the parent - out of or
into one of the roll-up's own statuses - is left as the author made it.

> **Normative.**
> When the parent's status changes from a status the roll-up leaves alone into a status the roll-up may move from, and
> the sum selects `statusWhenFull` or `statusWhenPartial`, the roll-up MUST move the parent into the selected status
> without waiting for a change of a child, and MUST remember the status it displaced. A roll-up MUST NOT change the
> parent's status because the parent moved out of `statusWhenFull` or `statusWhenPartial`, nor move it out of them
> because the parent itself moved.

## DSL index

| Construct | Where | Since |
| --- | --- | --- |
| `rollups[].status` on a parent move out of a kept status | Totals > rollups | proposal 0293 |
