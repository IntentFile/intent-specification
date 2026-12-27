# A user task asked once per row, with a rule over the answers

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9891
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/issues/9891

## The problem

A user task has one assignee: a role, the record's owner, or the person a relation walk names. An
approval by several people - two of the three an order names, everybody on a committee, the first of
the on-call engineers - has no form. The people are data, a different number of them on each record,
so they cannot be written as steps either.

## The proposed shape

```yaml
- name: approve
  kind: userTask
  args:
    forEach: OrderApprover
    assignee: { path: Approver, fallback: manager }
    form: ApproveOrder
    stamp: { at: decidedAt }
    outcome: decision
    completeWhen: { action: approve, count: 2 }
    failWhen: { action: reject, count: 1 }
```

## Expected behaviour

- Each row of the named entity that points at the trigger record gives one task to the person it names.
- The rows are read when the step is reached, and each answer is written on the row it was given for.
- The step ends when `completeWhen` or `failWhen` is met, or when everybody has answered; the tasks
  still open are withdrawn.
- `<step>Result` tells the decisions after it how it ended.

## Edge rules

- No rows: the step is passed at once, as `exhausted`.
- A row added after the step was reached is not asked. A row deleted while it waits withdraws its task
  and counts as not answered.
- One person named by several rows gets one task, and nobody answers one pass of a step twice.
- `failWhen` is evaluated before `completeWhen`. A percentage is of the people asked, rounded up.
- A user task without `forEach` is what it was before this proposal.

Left for later proposals: a `wait` for one event per row, a sub-flow per row, the result written into
a field of the record, and asking every member of a role.

## Prior art / workarounds

A fixed number of approval steps, each with its own relation on the record, and a hand-written step
that counts. It asks the same number of people on every record.

## Specification text

**Anchor:** Processes > *Task assignment*, after the normative paragraph on `stamp`.

A user task may be asked once per row of a related entity: `forEach` names an entity with a to-one relation to the trigger record, and every row that points at the record gives one task to the person it names. That is how an approval by several named people is written - two of the three people an order names must approve it - without one step per approver:

```yaml
entities:
  - name: OrderApprover
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: decision,  type: string, length: 20, readOnly: true }
      - { name: decidedAt, type: timestamp, readOnly: true }
    relations:
      - { name: Order,    kind: manyToOne, to: Order, composition: true, required: true }
      - { name: Approver, kind: manyToOne, to: Employee, required: true }

processes:
  - name: OrderApproval
    trigger: { onCreate: Order }
    steps:
      - { name: submit, kind: userTask, args: { assignee: personal, form: SubmitOrder } }
      - name: approve
        kind: userTask
        args:
          forEach: OrderApprover
          assignee: { path: Approver, fallback: manager }   # walked from the row
          form: ApproveOrder
          stamp: { at: decidedAt }                          # written on the row
          outcome: decision                                 # written on the row
          completeWhen: { action: approve, count: 2 }
          failWhen: { action: reject, count: 1 }
      - { name: decide,   kind: decision,    args: { if: "approveResult == 'complete'", then: activate, else: refuse } }
      - { name: activate, kind: serviceTask, args: { setRelationField: Status, value: APPROVED, next: end } }
      - { name: refuse,   kind: serviceTask, args: { setRelationField: Status, value: REJECTED, next: end } }
```

| Key | Meaning |
| --- | --- |
| `forEach` | the entity whose rows are asked - those whose to-one relation points at the trigger record |
| `via` | that relation, when the entity has several to the trigger entity |
| `assignee` | a relation walk with its `fallback`, taken from the row |
| `stamp` | as on any user task, written on the row |
| `outcome` | a string field of the row, which receives the action the person chose |
| `completeWhen` | when the step is complete: `all` (everybody has answered), `any` (somebody has), `{ action, count }` or `{ action, percent }`; without `action` a rule counts every answer |
| `failWhen` | when the step has failed: `{ action, count }` or `{ action, percent }`; optional |
| `sequential` | `true` asks one person after another, in the order of the rows; absent, everybody is asked at once |

The rows are read when the step is reached. A row added later is not asked, so a process started by the creation of the record needs a step before this one in which the rows are entered. A row that is deleted while it waits takes its task with it and counts as not answered. One person named by several rows gets one task, and the answer is written on each of those rows. The step is decided as soon as a rule is met, and the tasks still open then disappear.

How the step ended is the variable `<step>Result`, which the decisions after it test: `complete` when `completeWhen` was met, `failed` when `failWhen` was, and `exhausted` when everybody has answered - or there was nobody to ask - and neither was met.

> **Normative.**
> A user task declaring `forEach` MUST be offered once per person named by the rows of that entity
> whose relation - the only to-one relation of it to the trigger entity, or the one `via` names -
> points at the trigger record when the step is reached. A row whose `assignee` walk resolves to
> nobody MUST be offered to the `fallback` group on its own. Rows of the same person MUST give one
> task, whose answer is written on each of them. `stamp` and `outcome` MUST be written on the
> rows, as part of the completion. After each answer `failWhen` MUST be evaluated first and
> `completeWhen` second; a percentage is of the people asked, rounded up. When either is met the
> step MUST end and its remaining tasks MUST be withdrawn. `<step>Result` MUST be `complete`,
> `failed` or `exhausted` accordingly, and a step with no rows MUST be passed at once as
> `exhausted`. Answers given at the same time MUST all be counted, and the steps after the task
> MUST run once. A row deleted while its task waits MUST withdraw the task, unless the person has
> another row, and counts as asked and not answered. The same person MUST NOT answer one pass of
> the step twice. A separation from other steps applies to each person asked, and a step separated
> from this one MUST keep out everybody who answered it. A boundary timer, an `endOn` event and an
> abort act on the step as a whole. An implementation MAY limit the number of rows, and MUST then
> fail the step rather than ask a part of them. These MUST be reported as authoring errors: a
> `forEach` that names no entity of the model, or one with no such relation or several without a
> `via`; a process without a trigger entity; an `assignee` that is not a walk; a missing
> `completeWhen`; a rule with neither or both of `count` and `percent`, a `count` below 1, a
> `percent` outside 1 to 100, an `action` the form does not offer, or a `failWhen` without an
> action; an `outcome` that is not a string field of the row; `onClaim` / `onUnclaim` or a form
> with editable fields on such a step; a decision right after it that tests `action`, or one that
> compares `<step>Result` with another value; and `via`, `outcome`, `completeWhen`, `failWhen` or
> `sequential` without `forEach`.

## DSL index

| Construct | What it does |
| --- | --- |
| [`forEach`](processes.md#task-assignment) | on a user task: asked once per row of a related entity, each person the rows name getting a task, until `completeWhen` / `failWhen` is met; the outcome is `<step>Result` (`complete` / `failed` / `exhausted`) |
