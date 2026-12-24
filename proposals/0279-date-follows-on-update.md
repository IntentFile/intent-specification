# A following date follows a changed input on an update, unless it is the user's own

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9709
- **Builds on:** [0207 - a date that follows another date](0207-date-follows.md) and
  [0272 - a following to-one follows a changed input on an update](0272-following-relation-on-update.md)

## The problem

A date with `follows: addDays(<date>, <days>)` (0207) is filled where it arrives empty, and an update
that leaves it out keeps the stored date. The rule protects a date a person set, but it does not ask
whether the stored date was set or followed:

1. An invoice of 1 March for a customer with 10 days is stored due 11 March.
2. A caller moves the invoice to 1 April and leaves the due date out.
3. The invoice of 1 April stays due 11 March, before its own date.

Proposal 0272 answered the same question for a to-one and left the date as it was. One key with two
update rules is a trap: the answer cannot depend on whether the following value is a record or a date.

## The proposed shape

No new key. The update rule of `follows:` on a date becomes the one 0272 gives a to-one.

## Expected behaviour

On an update in which the date arrives empty or is left out:

- **Its inputs are unchanged:** the stored date is kept. The inputs are the date operand and the days
  operand; for `<to-one>.<field>` the days operand is the relation.
- **The stored date is the user's own** - it differs from what the *stored* inputs give: it is kept.
- **Otherwise it was followed, and it follows the changed input:** to the new date, or to none while
  an input has no value.

A date the caller sends is stored, as before. For a customer with 10 days:

| Stored invoice | Stored due | Update | Due afterwards |
| --- | --- | --- | --- |
| 1 March | 11 March (computed) | date 1 April, no due date sent | 11 April |
| 1 March | 11 March (computed) | a customer with 30 days, no due date sent | 31 March |
| 1 March | 11 March (computed) | date emptied, no due date sent | none |
| 1 March | 20 March (the user's) | date 1 April, no due date sent | 20 March |
| 1 March | any | date 1 April, due 5 April sent | 5 April |

## Edge rules

- **A date the user set that equals the computed one counts as computed.** Nothing records who set a
  stored date, so the comparison is the only evidence.
- **The related record is read as it stands at the write.** When only the customer's days changed, the
  invoice's inputs are unchanged and its date is kept. A later update that does change an input finds
  a date the stored inputs no longer give, and keeps it as the user's own. The error is on the safe
  side, as in 0272.
- **Order.** The dates are computed after the following relations, and a date that follows another
  following date after that one, so a chain is followed to its end in one write.
- **An input the update writes empty is a changed input.** The date then has nothing to follow and is
  stored empty; a `required` one is refused as any missing required value is.
- **An input a caller cannot write** (`readOnly`, `aggregate`) is not changed by leaving it out.
- **A following field the caller may not write** (`visibleTo`, or `sensitive` on a personal surface)
  is kept or followed by the same rule; what the caller sends for it is not taken.
- **A form that shows the date without previewing it** (0207 allows one) sends it empty when an input
  changed and the user did not set the date in this edit, so that the write decides. The stored date
  sent back would read as a date the user set.
- A system write that does not apply the expression on a create does not apply it on an update either.

## Prior art / workarounds

Sending the due date with every update that moves the invoice, which each caller must know to do and
compute for itself.

## Specification text

**Anchor:** Entities & fields > Calculated fields > *follows - a date that follows another date*
(0207), file `field-behaviour.md`. Two sentences of the introduction and two clauses of the normative
block are replaced, and one paragraph is appended to the normative block. 0272's edge rule "A date
that follows another (`addDays`) is unchanged" is superseded.

In the introduction, "A write completes a record that carries no date and never replaces one." becomes:

A write completes a record that carries no date and never replaces one that is sent. An update that
leaves the date out keeps a date the user set, and computes a followed one again when its inputs
change: moving the invoice from 1 March to 1 April moves its due date with it.

In the normative block, "on a create and on an update of a record that holds no date for it; it MUST
NOT replace a date the caller sent, and an update that leaves the field out MUST keep the stored date.
When an input has no value the field MUST be left as it is." becomes:

> on a create and on an update of a record that holds no date for it; it MUST NOT replace a date the
> caller sent, and on an update that leaves the field out it MUST keep or follow the stored date as
> stated below. On a create, when an input has no value the field MUST be left as it is.

The appended paragraph:

> On an update in which a following date arrives empty or is left out, a write MUST keep the stored
> date when neither input changed, and when the stored date differs from what the stored inputs give
> at the time of the write. In every other case it MUST store what the changed inputs give, or no
> date while an input has no value. The inputs are the date operand and the days operand; for
> `<to-one relation>.<integer field>` the days operand is the relation, as this write stores it. An
> input the caller may not write is unchanged when it is left out. A write MUST evaluate the following
> dates after the following relations, and each date after the following date it reads. A `required`
> date left without a value MUST be refused as a missing required value. A generated form that shows a
> following date without previewing it MUST send it empty on an update that changes one of its inputs,
> unless the user set the date in that edit; it MUST send a date the user set, and SHOULD send the
> stored one while the inputs are unchanged.
