# A following to-one follows a changed input on an update, unless its record is the user's own

- **Status:** released in [1.26](../versions/1.26/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9634
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9716
- **Builds on:** [0238 - a to-one that follows a lookup](0238-relation-follows.md) and
  [0243 - a fallback, and a read-only following to-one](0243-relation-follows-otherwise-readonly.md)

## The problem

A to-one with `follows:` (proposal 0238) is filled where it arrives empty, and "an update that leaves
it out keeps the stored one". The rule protects a record the user picked, but it does not ask whether
the stored record was picked or followed:

1. Account `7123` exists, and account `71235` is stored under it: its parent followed its number.
2. The user renumbers `71235` to `7Q123`. No account is a prefix of that, so the form empties the
   parent.
3. The save sends the parent empty. The write reads that as "left out" and keeps `7123`: the account
   stays filed under an account whose number is not its prefix, although the form showed no parent.

A caller that renumbers a record and leaves the relation out gets the stale record as well. The
stored row then contradicts both the form and the rule the model states.

## The proposed shape

No new key. The update rule of `follows:` on a to-one is replaced.

## Expected behaviour

On an update in which the relation arrives empty or is left out:

- **The input is unchanged:** the stored record is kept.
- **The stored record is the user's own** - it differs from what the *stored* input gives: it is kept.
- **Otherwise it was followed, and it follows the changed input:** to the new match, to the `otherwise`
  record, or to none.

A record the caller sends is stored, as before.

| Stored number | Stored parent | Update | Stored afterwards |
| --- | --- | --- | --- |
| `71235` | `7123` (what `71235` gives) | number `7Q123`, no parent sent | no parent |
| `71235` | `7123` (what `71235` gives) | number `501`, no parent sent | `50` |
| `71235` | `7123` (what `71235` gives) | number `71235`, no parent sent | `7123` |
| `71235` | `40` (the user's pick) | number `7Q123`, no parent sent | `40` |
| `71235` | any | number `7Q123`, parent `50` sent | `50` |

## Edge rules

- **A form that shows the relation without previewing it** (0238 allows one) holds the stored record,
  and sending it back would read as a pick. Such a form sends the relation empty when the user did not
  pick it in this edit and its input changed, so that the write decides.
- **What a record gives includes its fallback.** A stored record equal to `otherwise`, where the stored
  input gives nothing, was followed.
- **Each relation is judged by its own input.** For a `<to-one>.<to-one>` relation the input is the
  relation it reads through, as this write stores it. A chain is therefore followed to its end in one
  write, in the order the relations read each other and not in the order they are declared.
- **A pick that equals the match counts as followed.** Nothing records who chose a stored record, so
  the comparison is the only evidence, and a user who picked the very record the input gives loses
  nothing until the input changes.
- **A lookup that has moved on makes the stored record the user's own.** When a closer prefix was added
  since the save, the stored input gives another record now, and the stored one is kept. The error is
  on the safe side: a record is never taken from a user by mistake, and a form opened on the record
  judges it the same way.
- **An input the update writes empty is a changed input.** It gives no match.
- **A user's own pick cannot be emptied by an update,** only replaced by another record: an empty
  value cannot say whether it was cleared or left out.
- **A required relation that ends up empty is refused** as any missing required value is.
- A read-only following relation (0243) is unchanged: it is derived on every write.
- A date that follows another (`addDays`) is unchanged: an update that leaves it out keeps it.
- A system write that does not apply the lookup on a create does not apply it on an update either.

## Prior art / workarounds

Sending the relation explicitly, which a form cannot do for "none", or `readOnly: true`, which takes
the pick away from the user. Storing beside the relation whether it was picked was considered: it
needs a column per relation and an answer for every record written before it, and the comparison gives
the same result in every case but the two named above.

## Specification text

**Anchor:** Relations & multi-model > relations > *follows - a to-one that follows a lookup* (0238) -
in its normative paragraph, the clause "MUST keep the stored record on an update that leaves the
relation out" is replaced, and "MUST evaluate the lookups by text before the `<to-one>.<to-one>`
relations" is extended; the paragraph below is appended to the subsection.

The replaced clause:

> MUST, on an update that leaves the relation out, keep or follow the stored record as stated below

The extended clause:

> MUST evaluate the lookups by text before the `<to-one>.<to-one>` relations, and each of those after
> the relation it reads through

The appended paragraph:

An update that leaves a following relation out does not always keep the stored record. A record the
user picked stays, and one that was followed follows its input: renumbering account `71235` to
`7Q123` leaves it without a parent, unless the user had filed it under an account of their choice.

**Normative.** On an update in which a following relation that is not read-only arrives empty or is
left out, a write MUST keep the stored record when the input the relation follows is unchanged, and
when the stored record differs from what the stored input gives at the time of the write - its
`otherwise` record included. In every other case the write MUST store what the changed input gives:
the matching record, the `otherwise` record, or none. For a `<to-one>.<to-one>` relation the input is
the relation it reads through, as this write stores it. An input the write does not take from the
caller (`readOnly`, `number`) MUST be judged by the value it stores. Records stored before this rule
are not repaired: one that differs from what its input gives counts as the user's own. A `required`
relation left without a record
MUST be refused as a missing required value. A generated form that does not preview a
following relation MUST send it empty on an update that changes its input, unless the user picked the
record in that edit; it MUST send a record the user picked, and SHOULD send the stored one while the
input is unchanged.
