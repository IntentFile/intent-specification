# A user task the outside world can overtake - `endOn:`

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9247
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9255

## The problem

A `userTask` waits for a person. `timeout:` adds a path that runs beside it and does not end it,
`expire: { until: <field> }` ends it at a date read once, when the task is entered, and `abortOn:`
ends the whole flow. Nothing that happens to the record afterwards can end a task that waits and let
the flow go on.

An approval is often not the only way a matter gets decided. Who asked withdraws the request, or the
matter is decided in another system and the record is updated from there. The approval task should
then leave every inbox, and the process should go on along a path of its own - close the request,
record who decided. Today that is hand-written code that finds the task of the record and ends it
through the engine, outside the model and with knowledge of the generated process's identifiers, so
the model's "a task waits" and the code's "something else ended it" live in two places.

## The proposed shape

```yaml
processes:
  - name: RequestApproval
    trigger: { onCreate: PurchaseRequest }
    steps:
      - name: review
        kind: userTask
        args:
          assignee: approver
          form: ReviewRequest
          endOn:
            - { onTransition: PurchaseRequest, when: "Status == WITHDRAWN", next: closeRequest }
            - { onCreate: RequestNote, via: request, when: "Kind == DECISION", next: end }
          next: approved
      - { name: closeRequest, kind: serviceTask, args: { setRelationField: Status, value: CLOSED, next: end } }
      - { name: approved,     kind: serviceTask, args: { setRelationField: Status, value: APPROVED, next: end } }
```

## Expected behaviour

- While the `review` task waits, an event matching one of its `endOn` entries ends it: the task
  leaves every inbox, nobody completes it, and the flow continues at that entry's `next`.
- In the example, withdrawing the request closes it through `closeRequest`; a decision note posted
  on the request ends the review and the instance; completing the review runs `approved` as before.
- Only a waiting task is ended. An event before the task was entered, or after it was completed or
  ended, does nothing to it, and is not kept for a later pass through the task.
- An event about another instance's record does nothing to this one.

## Edge rules

- `endOn` is a non-empty list, and only a `userTask` takes it.
- Each entry names exactly one of `onCreate` / `onUpdate` / `onTransition`, on a declared entity,
  with the `via:` rule a `wait` has: the event entity's same-model to-one relation to the trigger
  entity, required when the two differ, rejected when they are the same. `onDelete` is rejected: a
  deleted record already retires the instance running for it (`whenDeleted`).
- `when` takes what a trigger's `when` takes - one comparison or a list of them, over the event
  record, a seeded name resolving against its relation's nomenclature. An `onUpdate` entry MUST carry
  a `when`: without one, any save of the record, the assignee's own edit included, would end the task.
- `next` names a declared step or `end`, routed like a decision branch.
- The process MUST declare a `trigger:` - the identifier stamped on its record names the instance
  whose task is ended.
- A status set by a `transitions:` button or by a workflow step is announced as a transition, not
  as an update: an entry that means a status change binds `onTransition`.

## Prior art / workarounds

A hand-written job or endpoint that queries the task of the record and completes or cancels it
through the process engine. In BPMN terms the construct is an interrupting message boundary event on
the task, its message correlated by the event. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9255.

## Specification text

**Anchor:** Processes > Steps: a new subsection *endOn — end a waiting user task on a data event*
follows *timeout / expire — boundary timers on a user task*, before *abortOn — cancel the instance on
a terminal status*.

#### endOn — end a waiting user task on a data event

A user task waits for a person, but a person is not always the only way a matter gets decided: the
requester withdraws the request, or it is decided elsewhere and the record is updated from there.
`endOn:` on a `userTask` lists the data events that **end** the waiting task, each with the step the
flow continues at:

```yaml
steps:
  - name: review
    kind: userTask
    args:
      assignee: approver
      form: ReviewRequest
      endOn:
        - { onTransition: PurchaseRequest, when: "Status == WITHDRAWN", next: closeRequest }
        - { onCreate: RequestNote, via: request, when: "Kind == DECISION", next: end }
      next: approved
```

- `onCreate | onUpdate | onTransition: <Entity>` (exactly one per entry) names the event, and
  `via: <relation>` walks from the event entity to the trigger entity when they differ - both as for
  [`wait`](#wait--park-the-process-on-a-data-event).
- `when:` - a guard over the **event record**, in the grammar of a trigger's `when`.
- `next: <step | end>` - where the flow continues once the task has been ended, routed like a
  decision branch.

An ended task leaves every inbox and is never completed. Like `wait`, `endOn` requires the process to
declare a `trigger:` and is **fail-soft**: an event that finds no waiting task is a no-op.

> **Normative.** `endOn` MUST be accepted on a `userTask` only, as a non-empty list. Each entry MUST
> declare exactly one of `onCreate`, `onUpdate` and `onTransition` naming a declared entity, and a
> `next` naming a declared step or `end`; `onDelete`, an unknown key, and a `via` that breaks the
> rule of `wait` MUST be rejected at authoring time, the report naming the step and the entry. An
> `onUpdate` entry without `when` MUST be rejected. A process declaring `endOn` without a `trigger:`
> MUST be rejected. A conforming generator MUST end the task when a matching event concerns the
> record of the instance while the task waits - withdrawing it from every assignee and candidate,
> without completing it - and MUST continue the flow at the entry's `next`. An event that arrives
> while the task does not wait MUST NOT end it, then or on a later pass through the task.

## DSL index

| Construct | What it does |
| --- | --- |
| [`endOn`](#endon--end-a-waiting-user-task-on-a-data-event) | on a user task: the data events (`onCreate` / `onUpdate` / `onTransition`, `via`, `when`) that end it while it waits, each continuing the flow at its own `next` |
