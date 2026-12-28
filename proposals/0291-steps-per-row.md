# A chain of steps run once per row

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9891
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9952

## The problem

Each line of an order is reserved, bought or made, and one that cannot be is asked about. A process has
one record, so the lines are handled by a loop inside one hand-written step: a line that fails takes the
others with it, it cannot be retried alone, and nobody can be given a task about it.

## The proposed shape

```yaml
- { name: lines,    kind: forEach,     args: { rows: OrderLine, step: reserve, next: decide } }
- { name: reserve,  kind: serviceTask, args: { delegate: custom.orders.ReserveLine, retry: { count: 3, every: PT30S },
                                               onError: ask, next: reserved } }
- { name: ask,      kind: userTask,    args: { assignee: warehouse, form: ResolveLine, next: asked } }
- { name: asked,    kind: decision,    args: { if: "action == 'retry'", then: reserve, else: join } }
- { name: reserved, kind: serviceTask, args: { setField: outcome, value: reserved, next: join } }
- { name: decide,   kind: decision,    args: { if: "linesResult == 'complete'", then: done, else: nothing } }
```

## Expected behaviour

- The chain that begins at `step` runs once for each row of `rows` that points at the trigger record.
- Inside it, the record of every step is the row; `record.<field>` is the document.
- Rows are independent: a failure, a retry and a task belong to one row.
- When every row is through, the process goes on to `next`, and `<step>Result` tells how it ended.

## Edge rules

- No rows: the step is passed at once, as `exhausted`.
- A row added after the step was reached does not join. A row deleted meanwhile ends its own chain.
- The chain follows the rules of a `parallel` branch: explicit routing, `join` at its end, no `end`.
- There is no `failed` result: a row that failed is written as such on the row, by a step of its chain.
- `kind: forEach`, not `kind: perRow`: `forEach` on a user task and on a `notify` already means once per
  row, and a second word would name the same thing twice.

Left for later proposals: a `wait` for one event per row, a `forEach` inside a `forEach`, and another
process run per row.

## Prior art / workarounds

A process per line, started when the line is created: the document then does not know when its lines are
done. Or a loop in a hand-written step, as above.

## Specification text

**Anchor:** Processes, after *Parallel branches*.

A process may run a few steps once per row of a related entity: a step of `kind: forEach` names the entity (`rows`), whose to-one relation points at the trigger record, and the first step of a chain (`step`). Every row that points at the record goes through the chain on its own - each line of an order is reserved, and the one that cannot be is asked about, while the others go on:

```yaml
- { name: lines,    kind: forEach,     args: { rows: OrderLine, step: reserve, next: decide } }
- { name: reserve,  kind: serviceTask, args: { delegate: custom.orders.ReserveLine, retry: { count: 3, every: PT30S },
                                               onError: ask, next: reserved } }
- { name: ask,      kind: userTask,    args: { assignee: warehouse, form: ResolveLine, next: asked } }
- { name: asked,    kind: decision,    args: { if: "action == 'retry'", then: reserve, else: join } }
- { name: reserved, kind: serviceTask, args: { setField: outcome, value: reserved, next: join } }
- { name: decide,   kind: decision,    args: { if: "linesResult == 'complete'", then: done, else: nothing } }
```

| Key | Meaning |
| --- | --- |
| `rows` | the entity whose rows the chain runs for - those whose to-one relation points at the trigger record |
| `via` | that relation, when the entity has several to the trigger entity |
| `step` | the first step of the chain |
| `next` | the step the process goes on with once every row is through |

The chain is everything its first step reaches, under the rules of a `parallel` branch: every step names its `next` - a `decision` its `then` and `else` - `join` ends the row, and no step goes to `end`. Inside the chain the record is the **row**: conditions, `setField`, `setRelationField` and `set`, the assignee walk, `stamp`, `notify` and the form of a user task are about it. `record.<field>` is the document: a condition compares its fields (`if: "quantity > 10 && record.priority > 1"`), a setter writes them (`setField: record.state`) and a `notify` reads them. A value that is written as it stands - `value`, a value of `set` or of `fields` - cannot name it.

The rows are read when the step is reached. A row added later does not join, and a row that is deleted ends its own steps wherever they stand. A row that fails does not hold up or roll back another: its `retry` and `onError` are its own. A step of the chain may be repeated after a failure, so what it does outside of the model has to be safe to repeat.

How the step ended is the variable `<step>Result`: `complete` when at least one row went through its chain, `exhausted` when none did - there were no rows, or all of them were deleted meanwhile. How a single row ended is written on the row.

> **Normative.**
> A step of kind `forEach` MUST run the chain that begins at `step` once for every row of `rows` whose relation - the only to-one relation of that entity to the trigger entity, or the one `via` names - points at the trigger record when the step is reached, and MUST go on to `next` once, when every row is through. Inside the chain a member MUST be resolved against the row, and `record.<member>` against the trigger record. What a step of one row writes through the model - a step's result, and step data declared in `vars` or `produces` - MUST NOT be visible to another row; a variable a delegate sets without declaring it is shared by all rows of the process. A row that fails MUST NOT end, hold up or roll back the steps of another row, and `retry` and `onError` MUST act on the failing row alone. A row deleted while its chain runs MUST end that chain, and counts as not through. `<step>Result` MUST be `complete` when at least one row went through and `exhausted` otherwise; a step with no rows MUST be passed at once. An abort, the deletion of the trigger record and the suspension of a tenant act on all rows. A separation applies to each person who completed the task for some row, also when that row is deleted afterwards. An implementation MAY limit the number of rows, and MUST then fail the step rather than run a part of them; it MAY run the automatic steps of the rows one after another. These MUST be reported as authoring errors: `rows` that names no entity of the model, or one with no such relation or several without a `via`; a process without a trigger entity; a `step` that is missing or not declared; a missing `next` outside of a parallel branch; a step of the chain that does not say where it goes on, or that routes to `end`; a chain entered other than through its step, or sharing a step with another chain; inside a chain, another `forEach`, on a step, a user task or a `notify`, an `endOn`, a `wait` for an event, a `script`, a form of another entity, a condition naming a member that neither the row nor `record` has, or a relation of `record`, and a literal value that names `record`; step data produced in a chain and used outside of it; and a comparison of `<step>Result` with another value.

## DSL index

| Construct | What it does |
| --- | --- |
| [`kind: forEach`](processes.md#steps-per-row) | a step running a chain of steps once per row of a related entity, each row with failures, retries and tasks of its own; the outcome is `<step>Result` (`complete` / `exhausted`) |
