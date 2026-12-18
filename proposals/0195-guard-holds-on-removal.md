# A guard holds for a row that leaves its group - a delete, a cascade, a move

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8965
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9110

## The problem

Two constructs keep a total within a bound by refusing the write that would break it:

- `checks: kind: guard` - a keyed aggregate total must stay at or above `minimum`;
- a roll-up's `capacity` - the children's sum must stay within the parent's capacity.

Both are stated for the record being written: the total is recomputed with the incoming row. A row
can also leave the group it counts in - it is deleted, it is deleted together with a record that
owns it, or an edit moves it to another parent or key-tuple - and the text says nothing about that.
An implementation that checks only the group a row enters lets the removal do what the edit is
refused for:

- stock received 10 and issued 10; the receipt is deleted, or re-pointed to another item, and the
  item stands at -10 under `minimum: 0`;
- a cash desk opened with 100 (`capacity: opening`), took a receipt of 50 (an outflow of -50) and
  paid out 140; the receipt is deleted, or moved to another desk, and the desk has paid out 140 of
  100 - while lowering the same receipt to 0 is refused.

## The proposed shape

No new key.

## Expected behaviour

- A delete of a counted row, and an edit that moves it out of its group (another parent, another
  key-tuple), is refused with the refusal the guard already defines when the rows left in that group
  breach the bound.
- Only a removal that moves the total towards the breach is refused: a negative amount taken out of
  a capacity roll-up, a positive one taken out of an aggregate guarded by a minimum. A removal that
  relieves a group already in breach - the payment taken off an overdrawn desk - is never refused.
- A row deleted because a record that owns it is deleted (a composition master, a target whose
  `whenTargetDeleted: cascade` reaches it) is held to the same rule - unless the record being deleted
  is the roll-up's parent, or the target of one of the aggregate's grouping keys: the whole group
  goes with it, and what it sums to half-way through that cascade breaches nothing.
- A refused delete or move writes nothing.

## Edge rules

- A capacity check gated by `guardAt:` is evaluated when a child is persisted carrying that status.
  A removal is not such a write and is not checked.
- A guard with `outcome: task` or `outcome: reject` never fails a write, and a removed record has
  nothing left to mark or file; a removal is not checked by it.
- A guard switched off by `enabledBy:` is off for a removal too.
- A child the roll-up's `where:` excludes counts against nothing, and its removal is not checked.
- A record whose grouping key is unset belongs to no key-tuple, and its removal is not checked.
- An ungated capacity check is decided together with the removal it judges, as it is with the write
  it judges (proposal 0165).

## Prior art / workarounds

A hand-written check in the delete path of every guarded entity, outside the file.

## Specification text

**Anchor:** two places, one normative block each.

1. Entities > checks > `kind: guard — a precondition over an aggregate`, after the normative block
   on a record with an unset grouping key:

> **Normative.** A guard with `outcome: block` MUST also hold for a record that leaves its
> key-tuple - deleted, deleted together with a record that owns it, or updated into another one: when
> the record's own value is positive and the total of the rows left in the tuple it leaves is below
> `minimum`, the delete or the update MUST be refused with `message`, and MUST write nothing. A
> removal whose value is zero or negative MUST NOT be refused. A record deleted together with the
> target of one of the aggregate's grouping keys MUST NOT be refused. A guard with `outcome: task` or
> `outcome: reject` is not applied to a removal.

2. Declarative glue > `rollups — denormalised parent totals`, appended to the normative block on
   `where:` / `guardAt:`:

> A capacity check not gated by `guardAt:` MUST also hold for a child that leaves its parent -
> deleted, deleted together with a record that owns it, or moved to another parent: when the child
> counts in that parent, its amount is negative and the sum of the children left exceeds the
> capacity, the delete or the move MUST be refused with the refusal the check defines - `{sum}` the
> total with the child, `{requested}` what taking it out adds - decided together with the removal,
> and MUST write nothing. A child whose amount is zero or positive MUST NOT be refused for leaving,
> nor a child deleted together with its parent. A check gated by `guardAt:` is not evaluated on a
> removal.

## DSL index

No new row.
