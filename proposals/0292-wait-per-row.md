# A wait for the answers of several

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9891
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9959

## The problem

A request goes to several suppliers, or an opinion is asked of several departments. The process should go
on when enough have answered, or on the closing date with the answers it has. A `wait` takes the first event
and goes on, so the author counts the answers in hand-written code, where a second answer of one party, an
answer of somebody not asked and two answers at the same moment are each easy to get wrong.

## The proposed shape

```yaml
- name: quotes
  kind: wait
  args:
    forEach: InvitedSupplier
    onCreate: Quote
    via: Request
    match: { Supplier: Supplier }
    completeWhen: { count: 3 }
    timeout: { after: P3D, then: remind }
    expire: { until: answerBy, then: evaluate }
    next: evaluate
- { name: remind,   kind: serviceTask, args: { setField: reminded, value: sent, next: join } }
- { name: evaluate, kind: decision,    args: { if: "quotesResult == 'complete'", then: compare, else: tooFew } }
```

## Expected behaviour

- The step waits for each party named by a row of `InvitedSupplier` that points at the trigger record.
- A `Quote` is the answer of the party whose row has the same `Supplier`.
- The third answer, or the closing date, moves the process on, once; `quotesResult` tells which.
- A supplier that has not answered after three days is reminded, by a step about that row.

## Edge rules

- No rows, or nobody left to answer: the step is passed as `exhausted`.
- A second answer of one party, and an answer of somebody not asked, change nothing.
- An answer that arrives before the step is reached follows the rule of an ordinary `wait`, and is kept for
  the party. One that arrives after the step does not count when the process comes back to it,
  unless a person has completed a user task of the process in between, on any branch.
- An event on the rows themselves needs a `when`, or a reminder that writes the row would answer for it.
- A `when` that is no readable comparison is an error: every event would be an answer.
- A row deleted meanwhile counts as not answered, also when the instance is suspended at that moment. A record that answered may be changed or deleted.
- `via` keeps its meaning on a `wait`, the relation of the event's entity, so the entity of the rows has one
  relation to the trigger entity.

Left for later proposals: a rule over the content of the answers, an answer taken back, and such a wait
inside a chain run per row.

## Prior art / workarounds

An `onCreate` step that counts the rows in a delegate and loops back to a `wait`: two answers at the same
moment are then one event for the waiting process.

## Specification text

**Anchor:** Processes, after *Waiting for an event*.

A `wait` with `forEach` waits for several parties at once: a request goes to the invited suppliers, and the process goes on when three have quoted or the time is up. `forEach` names the entity whose rows are the parties, and an event of another record - or a change of the row itself - is the answer of the party that `match` finds:

```yaml
- name: quotes
  kind: wait
  args:
    forEach: InvitedSupplier
    onCreate: Quote
    via: Request
    match: { Supplier: Supplier }
    completeWhen: { count: 3 }
    timeout: { after: P3D, then: remind }
    expire: { until: answerBy, then: evaluate }
    next: evaluate
- { name: remind,   kind: serviceTask, args: { setField: reminded, value: sent, next: join } }
- { name: evaluate, kind: decision,    args: { if: "quotesResult == 'complete'", then: compare, else: tooFew } }
```

| Key | Meaning |
| --- | --- |
| `forEach` | the entity whose rows are waited for - those whose only to-one relation to the trigger entity points at the trigger record |
| `onCreate` / `onUpdate` / `onTransition`, `when` | the event that answers, as on an ordinary `wait`; its entity is not the trigger entity. `when` is one comparison (`==` / `!=`) of a member of the event's record with a value, or a list that has to hold as a whole; it is required when the event is on the rows themselves |
| `via` | the to-one relation of the event's entity to the trigger entity |
| `match` | which rows the event answers for: `{ <member of the event's record>: <member of the row> }`; several pairs all have to agree, and one of them at least names another member of the row than its relation to the trigger record |
| `completeWhen` | when enough have answered: `all`, `any`, `{ count: <n> }` or `{ percent: <n> }` |
| `timeout` | `{ after, then }` - steps run once for each row that has not answered after that time, beside the waiting |
| `expire` | `{ until, then }` - the date or timestamp of the trigger record at which the waiting ends |
| `next` | the step the process goes on with once enough have answered, or nobody is left to answer |

A party answers once. Rows with the same values in `match` are one party, a second answer changes nothing, and neither does the answer of somebody who is not among the rows. An answer counts when it arrives: changing or deleting its record later takes nothing back. The rows are read when the step is reached. A row added later is not waited for, and a row that is deleted counts as not answered; `all` and `percent` are of the parties the rows named when the step was reached.

An answer that arrives before the process reaches the step is kept for its party until a person completes a task, as the event of an ordinary `wait` is, provided the row that names the party exists by then. One that arrives once the step is over belongs to that round: should the process come back to the step, it is not counted there. That holds until a person completes a user task of the process, on any branch, also one parallel to the step: an answer after that is one to the next round, even a second one of a party that has answered.

The values a pair of `match` compares are of one kind: two relations to the same entity, a relation to the entity of the rows and the row's key, the two keys when the row itself is what changes (`onUpdate: InvitedSupplier`, `match: { id: id }`), or two fields of the same type, `string`, `integer` or `long`. A `uuid` cannot be matched: every record gets one of its own, and a value that is sent is replaced.

When the event is on the rows themselves, `when` says what a row holds once its party has answered, because other writes of the row are events too. Choose a member that no step of `timeout` writes: a reminder that leaves the row meeting `when` can count as the answer.

The steps that `timeout` leads to are about the row, like the chain of a step of `kind: forEach`, and end at `join`. They do not end the waiting, and what is left of them is dropped when the party answers.

How the step ended is the variable `<step>Result`: `complete` when enough have answered, `exhausted` when they have not - nobody was left to answer, there were no rows, or the time was up.

> **Normative.**
> A `wait` that declares `forEach` MUST wait for the parties named by the rows of that entity whose relation points at the trigger record when the step is reached. An event of the declared kind on a record whose `via` relation points at the trigger record, and which meets `when`, MUST count as the answer of the party whose row has equal values in every pair of `match`, and MUST change nothing when there is no such row, when a value is missing, or when that party has answered. Of answers of several parties arriving at the same moment none MUST be lost, and the steps after the wait MUST run once each time the step is reached. An answer that arrives once the step is over MUST NOT count when the process reaches the step again, unless a person has completed a user task of the process in between, on any branch: from then on an answer MAY count in the next round, whichever party it is from. The deletion of a row while the instance is suspended MUST take effect once it is resumed; an answer arriving while an operator has suspended the instance MAY be refused. The step MUST go on to `next` when `completeWhen` is met or when no party is left to wait for, and to the `then` of `expire` when that moment comes first. `count` and `percent` are of the parties named when the step was reached, `percent` rounded up; a party whose rows are all deleted counts as not answered. An answer that arrives before the process reaches the step, for a row that exists, MUST be treated as the event of an ordinary `wait` is, and MUST be kept for the party, whichever of its rows are deleted meanwhile. The steps of `timeout` MUST be run at most once for each row still waited for, under the rules of a chain run per row, and MUST NOT end the waiting. `<step>Result` MUST be `complete` when `completeWhen` was met and `exhausted` otherwise. An abort, the deletion of the trigger record and the suspension of a tenant act on the step as a whole. An implementation MAY limit the number of rows, and MUST then fail the step rather than wait for a part of them. These MUST be reported as authoring errors: a `forEach` that names no entity of the model, or one with no to-one relation to the trigger entity or with several; a missing `match`, `completeWhen` or, outside of a parallel branch, `next`; an event on the trigger entity; an event on the entity of the rows without `when`; a `when` that is empty, is not a comparison or a list of them, names an unknown member, or compares it with a value it can never hold; `after` together with `forEach`; `match`, `completeWhen`, `timeout` or `expire` on a `wait` without `forEach`; an `action` in `completeWhen`; a pair of `match` naming an unknown member or comparing values of two kinds or a `uuid`; a `match` whose pairs name only the relation of the rows to the trigger entity; an `expire` whose `then` is the step itself; a step named `end`; a `timeout` whose `then` is not a declared step; such a step inside a chain run per row; and a comparison of `<step>Result` with another value.

## DSL index

| Construct | What it does |
| --- | --- |
| [`forEach` on a `wait`](processes.md#waiting-for-several) | waiting for the answers of several parties, one per row of a related entity, until enough have answered (`completeWhen`) or the time is up (`expire`); the outcome is `<step>Result` (`complete` / `exhausted`) |
