# A roll-up's status leaves alone the statuses its author did not let it move from

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9883
- **Implementation:** pending
- **Builds on:** `rollups` with `status:`, `statusWhenFull` / `statusWhenPartial`; `lifecycle:`

## The problem

A roll-up with `status:` moves its parent into `statusWhenFull` or `statusWhenPartial` whenever the sum is above zero,
from whatever status the parent stands in. The specification says that a status set by hand is never relinquished
when the sum returns to zero, but nothing stops the next move above zero: a voided invoice whose payment is deleted,
or that receives one, comes back as partially paid, and the void is only remembered as the status to restore at zero.

## The proposed shape

A new optional key on a roll-up that moves a status, `statusKeeps`, lists the seed ids it leaves alone:

```yaml
rollups:
  - { name: invoicePaid, entity: Payment, via: Invoice, field: paid, op: sum, of: amount,
      capacity: total, status: Status, statusWhenFull: 2, statusWhenPartial: 1, statusKeeps: [5] }
```

A parent with a `lifecycle:` over the same status needs no list when the lifecycle declares an edge into one of the
roll-up's statuses: the roll-up then moves only along a declared edge.

## Expected behaviour

- While the parent stands in a kept status, the roll-up keeps the sum and the balance current and leaves the status
  as it is. A sum back at zero leaves it too.
- Under a lifecycle that declares an edge into `statusWhenFull` or `statusWhenPartial`, the roll-up moves the parent
  into the status the sum picks only from a status with a declared edge into that status; every other status stays.
- A process step that writes a kept status writes the status itself, not the status the roll-up restores at zero.

## Edge rules

- `statusKeeps` is valid only on a sum roll-up with `capacity` and `status`, and never lists `statusWhenFull` or
  `statusWhenPartial`.
- A lifecycle that declares no edge into the roll-up's statuses restricts nothing.
- A parent without a status yet has nothing to keep.

## Alternatives

Inferring the kept statuses from the transitions. A void and an issue are both transitions, and real models void from
statuses the roll-up must still move out of, so no rule separates them without the author saying so.

## Prior art / workarounds

A custom handler that puts the status back after each recompute.

## Specification text

**Anchor:** Totals > rollups, the paragraph on `status` ("Only a status the roll-up itself set is relinquished").

The roll-up moves the parent's status only from a status its author lets it move from. `statusKeeps` lists the seed
ids it leaves alone: while the parent stands in one of them, the sum and the balance follow the children and the
status stays, at zero too. When the parent's lifecycle declares an edge from another status into `statusWhenFull` or
`statusWhenPartial`, the roll-up moves into the status the sum picks only along such an edge. A process step writing a
status the roll-up leaves alone writes that status.

> **Normative.**
> A roll-up MUST NOT change the parent's status while it stands in a status listed in `statusKeeps`. When the
> parent's lifecycle declares an edge into `statusWhenFull` or `statusWhenPartial`, the roll-up MUST move the parent
> into the status the sum selects only from a status with a declared edge into that status. `statusKeeps` on a roll-up
> without `capacity` and `status`, or listing `statusWhenFull` or `statusWhenPartial`, MUST be rejected.

## DSL index

| Construct | Where | Since |
| --- | --- | --- |
| `rollups[].statusKeeps` | Totals > rollups | proposal 0287 |
