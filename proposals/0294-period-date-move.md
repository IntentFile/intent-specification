# A write that moves a record in time is judged on both dates, whoever writes it

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9971
- **Implementation:** pending
- **Builds on:** `period:` / `immutableInPeriod:`

## The problem

`immutableInPeriod:` refuses a user's create, update or delete dated inside a closed period, and a system write that
stores such a date. It said nothing about a write that MOVES the record's date without being a user's edit: a
transition that asks for the date, a workflow step that sets it. Such a write could date a record into a closed March,
or take a March record out of it into April - the figures March reported change either way.

## The proposed shape

No new key. The rule of `immutableInPeriod:` is stated by what a write does to the record's place in time, not by who
writes it.

## Expected behaviour

- A write that changes the guarded date is refused when the date it leaves OR the date it takes falls inside a closed
  period - a user's update, a transition's prompted date, a workflow step, a system write alike.
- A write that leaves the guarded date as it is - a status move, a value of another field, a derived total - is not
  stopped by a closed period: a March invoice is still approved, paid and settled in April.
- A user's update or delete of a record inside a closed period is refused as before, whatever it changes.

## Edge rules

- A date covered by no period is open, as before; a move from an uncovered date into a closed period is refused, a move
  from a closed period to an uncovered date is refused.
- A derived value is not a move anybody makes and is never refused by a closed period.
- The check and the write commit together: a period closed meanwhile refuses the move instead of being missed.

## Alternatives

Refusing every non-system write to a record inside a closed period: it stops the moves that follow a period close in
every business - an invoice of the closed month paid in the next - while the figures the period reported do not depend
on them.
