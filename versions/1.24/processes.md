# The Intent File Specification 1.24 — Processes

[Table of contents](README.md) · previous: [Relations and multi-model](relations.md) · next: [Forms and actions](forms-and-actions.md)

## Processes & forms

### processes

```yaml
processes:
  - name: OrderApproval
    trigger: { onCreate: Order, when: "total > 0" }
    steps:
      - { name: managerReview, kind: userTask,    args: { assignee: manager, form: ApproveOrder } }
      - { name: bigOrder,      kind: decision,    args: { if: "customer.creditLimit > 10000", then: cfoReview, else: activate } }
      - { name: cfoReview,     kind: userTask,    args: { assignee: cfo, form: ApproveOrder } }
      - { name: activate,      kind: serviceTask, args: { setRelationField: Status, value: 2, next: done } }
      - { name: done,          kind: end }
```

Generates one process definition per `processes[]` entry (a standard workflow model plus its diagram layout, so a modeller renders it).

Step kinds: `userTask`, `serviceTask`, `decision`, `script`, `wait`, `end`.

#### Step routing — the linear chain and `next:`

Steps flow **linearly in declaration order**. Any step may override its successor with `args: { next: <step | end> }` — this is how two decision branches **converge** instead of the first falling through into the second (an `activate` branch routes to `done` so it never falls into the `cancel` branch declared after it). `next` must name a declared step or the literal `end`.

#### Service tasks

Service-task shapes: `setField` / `clearField` / `setRelationField` / `set` (generated handlers that
write a field, erase a field, flip a status relation on a branch, or write several members of one
record at once), `notify` (the step's work IS an outbound
message — see [the notify block](notify.md#the-notify-block--and-attach-print-sending-the-document-itself)),
and `delegate` (a handler referenced by name with injected `fields` — hand-written, or a generated one
such as a [snapshot generator](field-behaviour.md#attachments-and-snapshots)). Set a status on the *branch* that reaches
it, never on the shared task, so a reject path does not transit through the approved status.

A service task's hand-written work is a **`delegate:`**. A `call:` names the same work in an older
spelling: a `call:` that names a class is read as a `delegate:` of that class, and a `call:` that
names a script handler is **deprecated**.

> **Normative.** A conforming generator MUST treat a `call:` naming a class exactly as a `delegate:`
> naming that class. A `call:` naming a script handler is deprecated: a generator that still accepts
> it MUST report it on every generation, naming the process, the step and the handler, as an
> advisory rather than an authoring error, and an author SHOULD rewrite it as a `delegate:`.

`setField: <field>, value: <literal>` writes a literal into a `string` / `text` field of the process's
trigger entity; the `value` is required and may not be blank. `clearField: <field>` is its erasure
twin: it names a `string` / `text` field of the trigger entity and takes no `value`, and the step
writes nothing into it, so the field reads as empty afterwards. It exists so a flow can take back a
field it wrote earlier - the failure text an [error route](#retry--onerror--a-steps-failure-is-part-of-the-model)
records with a `setField` is cleared at the head of the flow, and an instance re-driven to success
does not end in a success status still carrying the previous failure's explanation:

```yaml
steps:
  - { name: resetError, kind: serviceTask, args: { clearField: errorMessage, next: provision } }
```

> **Normative.**
> `setField` and `clearField` are accepted on a `serviceTask` only, and only in a process that
> declares a `trigger:` - the record they act on is the trigger record, or the record one hop away its path names. Each MUST name a `string` /
> `text` field the trigger entity declares; a field of another type, a relation, or a name the entity
> does not declare MUST be rejected at authoring time, the report naming the process, the step and
> the field. A `setField` MUST declare a non-blank `value`; a `clearField` MUST NOT carry a `value`
> - the two keys are the write and the erasure, and a blank literal is neither. A single-member setter writes
> one field, one way: `clearField` MUST NOT be combined with `setField` or `setRelationField` on the same
> step, nor with `delegate`. A `clearField` is accepted wherever a `setField` is,
> including an [`abortOn`](#aborton--cancel-the-instance-on-a-terminal-status) `then:` cleanup.
> A `clearField` step's write is a targeted single-column write of the trigger record, observable
> exactly where a `setField` step's write is observable and silent exactly where it is silent; an
> `onStepCompleted` observer of the step MUST see the field already empty.
> A `notify` service task stands alone: it MUST NOT carry another action (`setField`, `clearField`,
> `setRelationField`, `call`, `delegate`) on the same step. Sending is the step's whole purpose, and
> a step that both writes and sends hides which of the two failed.

A setter may write **one hop away**: the target of a `setField`, `clearField` or `setRelationField`
may be `<relation>.<member>`, a member of the record a to-one relation of the trigger entity points
at. A flow started by one record can then move the record it belongs to:

```yaml
- { name: markOrderApproved, kind: serviceTask, args: { setRelationField: order.Status, value: APPROVED, next: done } }
```

> **Normative.** A setter target containing a dot MUST be `<relation>.<member>`, where `<relation>`
> is a to-one relation of the trigger entity declared in the same model and `<member>` is a member
> of its target that the same setter could write on that entity. A path with more than one dot, a
> first segment that is not such a relation (a to-many relation, a field, a cross-model relation or
> an unknown name), a member the target does not declare or the setter cannot write, and a status
> name the target's nomenclature does not carry MUST be rejected at authoring time, the report
> naming the process, the step and the path. A `setRelationField` one hop away over the target's
> status MUST be checked against the target's declared legal status moves as the target's own
> setter is. At run time the step MUST write the member through the target record's own targeted
> write, so that the target's status rules apply and a refused move fails the step, its timestamps
> tied to entering a status are stamped, the checks it declares over that status judge the write,
> and a status move publishes the target's status-change event after the write commits. A trigger
> record whose relation is unset MUST make the step write nothing and report it, naming the
> process, the step and the relation; the flow continues. A setter target without a dot MUST
> behave as before.

`set:` writes several members of one record in **one** write, for a change that is one fact - a run
that releases its slot as it moves to `DONE` never reads as free while still `RUNNING`:

```yaml
- { name: finish, kind: serviceTask, args: { set: { slotKey: null, Status: DONE }, next: done } }
```

> **Normative.** A `serviceTask` MAY instead declare `set:`, a map of members of one record to
> values. Each key MUST name a member a single-member setter could write, and each value MUST be one
> that setter accepts, a `null` standing for the `clearField` erasure; a value the key's setter would
> refuse MUST be rejected, naming the step and the key. Every key MUST address the same record; a mix
> MUST be rejected, naming the paths. The step's writes MUST be one unit of work, judged once by the
> record's legal status moves and the stamps of the status it enters, and observed once - a status
> move among them publishes one status-change event; a refused write leaves every member unchanged.
> `set:` MUST NOT be combined with `setField`, `setRelationField`, `clearField`, `value`, `delegate`,
> `call` or `notify`, and MUST NOT be empty. On a `userTask` it MAY declare relation keys only, as
> `setRelationField` there. A `set:` with one key MUST behave as the single-member setter it names.

`setField` also records when a step ran: on a `timestamp` or `date` field its value is the token
`{now}`, the current instant or the current date, and no literal.

```yaml
- { name: stampApproved, kind: serviceTask, args: { setField: approvedAt, value: "{now}", next: markApproved } }
```

> **Normative.**
> A `setField` naming a `timestamp` or `date` field of the trigger entity MUST declare the value
> `{now}` and no other; the step MUST write the current instant into a `timestamp` field and the
> current date into a `date` field. The write is a targeted single-column write of the trigger
> record, observable exactly where a `clearField` step's write is observable and silent exactly where
> it is silent. `{now}` MUST be rejected on a `string` or `text` field, where it would be stored as
> text, and as part of a larger value. This amends the rule that a `setField` names a `string` /
> `text` field: a `timestamp` or `date` field is accepted with `{now}`; every other type is still
> rejected.

#### retry / onError — a step's failure is part of the model

A service task whose work is a **call** — a `delegate:` handler, or a `notify:` send — may declare
what happens when that call does not succeed:

```yaml
- name: createSchema
  kind: serviceTask
  args:
    delegate: SchemaProvisioner
    retry: { count: 3, every: PT30S }
    onError: recordFailure
    next: provisioned
- { name: recordFailure, kind: serviceTask, args: { setField: failureMessage, value: "{error}", next: failed } }
```

- **`retry: { count: <n>, every: <ISO-8601 duration> }`** — re-attempt the failed step `count`
  **further** times (an integer >= 1), spaced by `every` (the same vocabulary as a boundary timer's
  `after`). Each failed attempt is undone before the next runs.
- **`onError: <step | end>`** — where the exhausted failure routes, validated and routed like a
  decision branch. With no `retry`, the first failure is the exhausted one. Route the main flow
  around the error steps with `next`, as with decision branches.
- **`{error}`** — the failure message of the attempt that routed. A `setField` value of exactly
  `{error}` writes it onto the record the process is about.

> **Normative.** `retry` and `onError` apply to a `delegate:` and to a non-fan-out `notify:` service
> task. On any other step they MUST be an authoring error rather than an accepted key with no effect:
> on a `setField` / `setRelationField` step, because a status write is refused by the model's own gates
> and a gated one is refused to the person who acted, so routing that failure away would take the
> refusal out of their hands; on a `call:` or bare service task, because neither is covered; on a
> fan-out `notify` (one carrying `forEach`), because a fan-out MUST NOT fail its activity, so neither
> key could ever fire — a fan-out's deliveries are observed per row, through the block's
> [`outcome:`](notify.md#recording-the-delivery--outcome) stamp and the `onNotifyFailed` event a failed one
> publishes, not through the step's failure;
> and on any step kind other than `serviceTask`.

> **Normative.** A step that declares neither key keeps the platform's own failure handling, and an
> intent using neither is unaffected. The writes on an `onError` route MUST commit — the route exists
> so the record carries why the step failed — while the intermediate re-attempted failures MUST NOT.
> The message made readable as `{error}` MUST name the failure's cause and not only the step that
> failed; it is the only account of the failure the record will carry. `{error}` MUST be rejected on a
> step no `onError` route reaches, and as part of a larger value.

> **Normative.** A `next` naming its own step, and a decision whose `then` or `else` names itself,
> MUST be rejected: a self-loop never advances. A cycle through a wait state, or a timer boundary
> re-opening its own user task, is not a self-loop.

#### A status the flow writes is the flow's column

An entity whose `function: EntityStatus` relation is written by a `setRelationField` step of a
`processes` flow has declared, by that step, that the flow owns the status. No further key is
needed. A `setRelationField` step that writes the status **one hop away** has declared, by that step,
that the flow owns the status of the target entity in the same way. A create or update of the record through a generated surface that sets or changes that
relation is refused as a conflict, naming the relation:

```
'Status' changes through the workflow, not a direct edit
```

The flow's own writers are unaffected: a `setRelationField` step and a `transitions` entry write
the column through the model's own targeted-write path, never through a create or an update of
the whole record, so nothing the model declares loses its way to move the status. The status is
derived state owned by the flow — the same class of column as an aggregate or a roll-up target,
which a user write already may not set.

- **An absent value is not a change.** A caller sends the fields its form edits; a write that does
  not carry the status keeps the stored one — neither refused nor erased.
- **A create may carry the declared start.** With `init` declared on the relation, a create naming
  exactly that status is accepted; any other value is refused. With no `init`, any status on a
  create is refused. A record cannot be created in the middle of its own flow.
- **A `transitions` entry does not claim the column.** It is the declared way a person moves the
  status by hand; the construct that guards every other hand write is `lifecycle`.
- An entity whose status no flow writes generates exactly as before.

> **Normative.** Where any `processes` entry carries a `setRelationField` step over an entity's
> `function: EntityStatus` relation, a conforming generator MUST refuse a create or an update
> through every generated surface that sets that relation to a value other than the one stored (on
> update) or other than the declared `init` (on create), reporting the refusal as a conflict (409
> where the surface is HTTP) and naming the relation. A write that does not carry the relation
> MUST keep the stored value. With no `init` declared, a create carrying any value for the relation
> MUST be refused. The refusal MUST NOT apply to the model's `setRelationField` steps or its
> `transitions` entries, which write the relation by a targeted write. A `transitions` entry over
> the relation MUST NOT by itself make the relation flow-owned. An entity whose status relation no
> `processes` step writes MUST generate as before. A `setRelationField` step over
> `<relation>.<status>` MUST make the target entity's status relation flow-owned exactly as a
> `setRelationField` step of a process triggered by the target itself does.

#### Decision steps

`if` + `then` are mandatory, `else` optional. `then` / `else` must name a declared step or the literal `end`; the parser validates this, so a typo fails at parse time rather than producing an invalid workflow. Without `else`, the gateway default falls through to the next step.

A decision condition may walk **one hop** off the trigger entity (`customer.creditLimit > 10000`): a resolver step is generated before the gateway to load the related entity and rewrite the condition.

A decision condition may name the trigger entity's fields and its to-one relations; a relation is
compared by its key, and a relation to a seeded nomenclature may name the value by its seeded name:

```yaml
- { name: how, kind: decision, args: { if: "SendMethod == EMAIL", then: email, else: print } }
```

> **Normative.** A conforming generator MUST make the trigger entity's fields and to-one relations
> available to a decision condition, read from the stored record at the time the gateway is reached,
> and MUST resolve a seeded name on the right-hand side of a relation comparison against that
> relation's nomenclature. A seeded name the nomenclature does not carry, and a to-many relation as
> an operand, MUST be reported as authoring errors.

#### wait — park the process on a data event

A `wait` step parks the process until an entity lifecycle event resumes it — a case waiting for a reply, a flow waiting for a payment, an order waiting for its goods receipt:

```yaml
steps:
  - { name: requestInfo, kind: serviceTask, args: { setRelationField: Status, value: 4, next: awaitReply } }
  - { name: awaitReply,  kind: wait, args: { onCreate: CaseMessage, via: case, when: "internal == false", next: work } }
  - { name: work,        kind: userTask, args: { assignee: agent, form: WorkCase } }
```

- `onCreate | onUpdate: <Entity>` (exactly one; `onDelete` is rejected — a deleted record cannot resume a wait) names the resuming event.
- `via: <relation>` — when the event entity is not the trigger entity itself: the event entity's to-one relation that walks back to the trigger entity (here `CaseMessage.case`). Omitted when the event entity *is* the trigger entity; same-model relations only.
- `when:` — a single-comparison guard over the **event record** (`field ==|!= literal`), so e.g. an internal note does not resume the wait.
- `after: <ISO-8601 duration>` - instead of a resuming event, a **timed wait**: the process parks
  for the duration, then continues at `next`.

```yaml
steps:
  - { name: exportDone, kind: decision, args: { if: "exportState == 'DONE'", then: publish, else: pause } }
  - { name: pause,      kind: wait,     args: { after: PT10S, next: checkExport } }
```

The timed wait is how a process **polls**: a task reads a state and produces it, a decision routes
on it, and a timed wait loops back to the task. A step's `retry` is for unexpected failures, not for
a state the process expects to wait for.

> **Normative.** A `wait` MUST declare either `after` or exactly one resuming event; `after` together
> with an event, `via` or `when`, and a wait declaring neither, MUST be rejected at authoring time,
> the report naming the step. `after` MUST be a positive ISO-8601 duration or period; a zero, a
> negative or a malformed value MUST be rejected. A timed wait correlates no record and MUST NOT
> require a `trigger:`. Cancelling or aborting the instance MUST cancel its pending timed wait.

Correlation rides an identifier the trigger listener already writes back, so an event `wait` requires the process to declare a `trigger:`. It is **fail-soft**: an instance that is no longer running is a no-op - never an error. An event
that arrives **before** the instance is parked on the wait is not lost: it is kept, and the wait
continues on it as soon as it is armed.

> **Normative.** An event matching an event wait that arrives while the instance is running but not
> parked on it MUST be kept, and the wait MUST continue on the kept event once it is armed rather than
> park. Only an event that arrived since the process left its previous user task counts: a kept event
> MUST be discarded when a user task of the instance completes. A kept event MUST be spent when the
> wait is left, whatever resumed it. An event for an instance that is no longer running MUST be the
> no-op.

#### timeout / expire — boundary timers on a user task

Two optional attributes on a `userTask`'s args give a flow a notion of time. Both route `then` like a decision branch:

```yaml
steps:
  - name: approve
    kind: userTask
    args:
      assignee: approver
      form: ApproveQuotation
      timeout: { after: P3D, then: remind }              # non-cancelling: the task STAYS claimable
      expire:  { until: validUntil, then: markExpired }  # cancelling: the task is WITHDRAWN
      next: done
```

- **`timeout: { after: <ISO-8601 duration>, then: <step> }`** — a non-cancelling boundary timer (`PT4H`, `P3D`): after the duration the `then` branch runs (a reminder / escalation) while the task stays claimable.
- **`expire: { until: <field>, then: <step> }`** — a cancelling boundary timer driven by a `date` / `timestamp` field of the trigger entity: when the moment passes, the task is withdrawn and the flow continues at `then`. The date is **re-read at task entry**, so editing it mid-flow moves the timer. A `date` names the last valid day (the timer fires at the start of the next day); a `null` arms a far-future date so the timer never effectively fires.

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

#### abortOn — cancel the instance on a terminal status

A running process should not outlive its document. `abortOn:` on the process cancels the **whole in-flight instance** — pending user tasks withdrawn, parked waits and armed boundary timers cancelled — the moment the trigger entity **transitions into** any of the listed status ids (the same transition event a [`transitions`](transitions-and-postings.md#transitions--guarded-status-flips) button or a workflow status set publishes):

```yaml
processes:
  - name: QuotationFollowUp
    trigger: { onCreate: Quotation }
    abortOn: { status: [3, 4, 6], then: markVoid }   # accepted / rejected / expired
    steps:
      - { name: followUp, kind: userTask, args: { assignee: sales, form: FollowUp } }
      - { name: done,     kind: end }
      # abort-only cleanup - never routed to from the main flow:
      - { name: markVoid, kind: serviceTask, args: { setRelationField: Status, value: 6 } }
```

- `status:` — one or more status ids of the trigger entity's `function: EntityStatus` relation; reaching any of them aborts.
- `then:` (optional) — a single cleanup `serviceTask` (`setField` / `clearField` / `setRelationField`) that runs **only** on the abort path; it must not be reachable from the main flow. Omitted (or `end`) means terminate with no cleanup.

Like `wait`, `abortOn` requires the process to declare a `trigger:` (correlation rides the instance
identifier stamped on the record) and is **fail-soft** — no running instance is a no-op. It is the
structural answer to orphaned inbox tasks on the **status** path: cancel a review the moment its
document is voided elsewhere. A record also leaves a running flow by being **deleted**, which is not
a transition and which `abortOn` does not see — that path is [`whenDeleted`](#whendeleted--retire-the-instance-when-the-document-is-deleted).

#### whenDeleted — retire the instance when the document is deleted

A deleted record must not leave its flow running: a user task over a row that no longer exists opens
an empty form and can still be completed, driving the flow over nothing. `whenDeleted:` on a process
with an entity trigger chooses between the two safe outcomes:

```yaml
processes:
  - name: SalesInvoiceApproval
    trigger: { onCreate: SalesInvoice }
    whenDeleted: refuse      # abort (the default) | refuse
```

- **`abort`** (the default; the key may be omitted) — deleting the record goes through and cancels
  the instance this process stamped on it: pending user tasks withdrawn, parked waits and armed
  boundary timers cancelled.
- **`refuse`** — deleting the record is rejected while the instance this process stamped on it is
  still running. The record becomes deletable once the flow has ended — completed, or aborted through
  [`abortOn`](#aborton--cancel-the-instance-on-a-terminal-status).

Either way no task may point at a deleted row. `whenDeleted` decides which of the two outcomes; it
cannot ask for the third.

> **Normative.** For every process that declares an entity `trigger:`, a conforming generator MUST
> react to the trigger entity's deletion by cancelling the instance this process stamped on the
> deleted record, if that instance is still running — its pending user tasks, parked waits and armed
> timers with it — whatever `whenDeleted` says. The reaction MUST be fail-soft: no stamp, or an
> instance that has already ended, is a no-op. A cancellation that did not take effect MUST be
> reported. The `then:` cleanup of `abortOn` MUST NOT run on this path — there is no record left for
> it to write.

> **Normative.** With `whenDeleted: refuse`, a deletion of the trigger entity's record requested
> through **any** interface the generator produces — including a personal or partner surface — MUST
> be rejected while the instance this process stamped on the record is still running, as a conflict
> the caller can distinguish from a generic failure, with a message naming the record's entity and
> the process it is still in. Nothing MUST be deleted and the instance MUST be untouched. An instance
> that has ended MUST NOT block the deletion. The refusal covers the generated interfaces and MUST NOT
> extend to a deletion that reaches the row otherwise — a cascade from a master, a reaction — where
> the cancelling reaction above applies instead.

`whenDeleted` is valid only on a process with an entity trigger; on a process started by a schedule,
a message or another flow it MUST be rejected with either value. Its values are `abort` and `refuse`;
any other value MUST be rejected. `whenDeleted` and `abortOn` are independent: the one reacts to the
deletion, the other to a transition, and neither requires the other. What a deletion does to the
**rows** a record owns is the composition relation's [`whenMasterDeleted`](relations.md#relation-attributes), not
this key.

#### trigger

`trigger: { onCreate | onUpdate | onDelete | onNotifyFailed: <Entity>, when: "<expr>" }` starts the process on that entity's lifecycle event, or on the [delivery event](notify.md#recording-the-delivery--outcome) a failed notify attempt about one of its records publishes:

- the parser validates at most one event kind, and that the target is a declared entity;
- the entity gains a back-reference column so the process starts at most once;
- a generated listener loads the entity, applies the `when` guard - one `field ==|!= literal` comparison or a list of them meaning their AND, a status named by its seeded name or its id - starts the process, and writes the instance identifier back.

The business key defaults to the entity PK but is configurable:

```yaml
trigger: { onCreate: Order, businessKey: orderNo, businessKeyStrategy: timestamp }
```

`businessKey` names which field becomes the started instance's business key; `businessKeyStrategy: timestamp` mints a `yyyyMMddHHmmss` value into that field when it is blank (the field must be `string` / `text`).

#### Task assignment

A user task's `assignee` is a role / candidate-group name, a list of them, or the literal **`assignee: personal`** to route the task to the **record owner's** inbox (requires the trigger entity to declare a `personal:` relation — see [scoped surfaces](roles-and-tools.md#scoped-surfaces--roles)), or a **relation walk** off the trigger record:

```yaml
- name: approve
  kind: userTask
  args:
    assignee: { path: employee.manager, fallback: manager }
    form: ApproveRequest
```

Every segment of `path` is a **to-one relation** — the first of the trigger entity, each further one of the previous target — and the walk ends at an entity that declares `identity`, which is what maps a record to a login. A **cross-model** relation may only be the **last** segment: a projection carries the target's own properties but not its relations, so there is nothing to walk on from there. A conforming generator validates every hop when the file is read, so a dangling segment is reported then rather than when the process runs.

`fallback` is **required** and names the candidate group, or a list of them. The walk is resolved when the task is reached, not when the process starts — so a relation an earlier step of the same process set is visible — and when it resolves to nobody (a null hop, a missing record, a blank identity) the task is created **unassigned** and the fallback group can still claim it. That is what makes the unresolvable case total: a resolver path can never mint a task nobody can see.

A task that more than one role may decide names them as a list: each name is a candidate group of
the task, so a user holding any of the roles may claim it, and nobody needs a third role made for
both groups' people. A walk's `fallback` takes the same list.

```yaml
- { name: review, kind: userTask, args: { assignee: [approver, moduleAdmin], form: ReviewRequest } }
```

> **Normative.**
> An `assignee` - or a walk's `fallback` - MAY be a list of role names. Each name MUST become a
> candidate group of the task, resolved as a single name is, and a user holding any of the roles
> MUST be able to claim and complete the task as a user holding a single-name assignee's role can.
> An empty `assignee` list, and a list entry that is not a role name - `personal`, a relation walk,
> or a blank - MUST be reported as authoring errors. The report of a role-literal `assignee` that
> no `permissions` entry declares MUST cover each name of the list.

Who may take a task is one half of assignment; who may not is the other. An approval is not taken
by the user who submitted what it approves.

> **Normative.**
> A user task whose form offers the `approve` action MUST NOT be claimable, nor completable, by the
> user who completed another user task of the same process instance - the user who submitted the
> record it approves. The refusal MUST be a conflict (409 where the surface is HTTP), not an
> authorization failure. Its message MUST name what the user attempted - taking the task, or
> completing it with the action they chose, named by that action's label - and the document the task
> is about, by its label, and MUST be resolved in the language of the refused request, the labels
> included. A completion naming no action the task offers MAY be refused in general terms. A
> candidate group that every user of the deployment holds MUST NOT widen it. The completer of a task
> MUST be recorded by the implementation at completion, never taken from the completing request.

A user task is offered to its `assignee`. Roles a deployment adds to every gate are not among its
candidates unless the step declares `extraRoles: true`. An approval's separation from the other
user tasks of its process is the default; `separateFrom` names the steps instead, or turns it off:

```yaml
- { name: approve, kind: userTask,
    args: { assignee: Finance, form: ApproveClaim, separateFrom: [submit] } }
```

> **Normative.**
> A user task MUST NOT be offered to the roles a deployment adds to every gate unless its step
> declares `extraRoles: true`. A user task declaring `separateFrom: <step>` or
> `separateFrom: [a, b]` MUST NOT be claimable, nor completable, by the user who completed one of
> the named tasks in the same process instance, with the refusal stated for the default
> separation; `separateFrom: []` MUST turn the separation off. `separateFrom` naming a step that is
> not another user task of the same process, and `extraRoles` that is not a boolean, MUST be
> reported as authoring errors. A role-literal `assignee` that no `permissions` entry declares MUST
> be reported at generation.

A user task may hold its record while someone decides it: `onClaim` moves the trigger record into a
status when the task is claimed, and `onUnclaim` moves it back when the task is unclaimed.

```yaml
- { name: confirm, kind: userTask,
    args: { assignee: approver, form: ConfirmSalesOrder,
            onClaim:   { setRelationField: Status, value: SUBMITTED },
            onUnclaim: { setRelationField: Status, value: DRAFT } } }
```

> **Normative.**
> A user task declaring `onClaim` and `onUnclaim` MUST set the named to-one relation of the
> process's trigger record to the `onClaim` value when the task is claimed, and to the `onUnclaim`
> value when it is unclaimed, through every path that claims or unclaims it; a task created with an
> assignee counts as claimed. Each move MUST happen only from the other value, and MUST be subject
> to the record's lifecycle, a refused move failing the claim or unclaim. Such a task MUST NOT be
> completable while it is unclaimed. Declaring only one of the two, a key other than
> `setRelationField` and `value`, a relation that is not a to-one relation of the trigger record, two
> different relations, or the same value twice MUST be reported as authoring errors; on the
> lifecycle status, a missing edge between the two values MUST be reported as an authoring error.

A user task may stamp its decision on the record it decided: `stamp` writes who completed the task
into a member of the trigger record, and when into a timestamp field of it.

```yaml
- { name: review, kind: userTask,
    args: { assignee: approver, form: ReviewRequest,
            stamp: { by: decidedBy, at: decidedAt } } }
```

`by` is a string field (the completer's login) or a to-one relation to the entity that declares
`identity:` (the completer's record); `at` is a timestamp field. Either may stand alone.

> **Normative.**
> A user task declaring `stamp` MUST, when it is completed by any path and as part of that
> completion, write the moment of completion into the `at` field and who completed the task into
> the `by` member of the process's trigger record: the completer's login into a string field, or,
> into a to-one relation, the record of the identity entity whose identity value is that login. A
> stamp that cannot be written MUST fail the completion. When no identity record maps to the
> completer, the relation MUST be left unchanged and the rest of the stamp written. The completer
> MUST be the one the implementation recorded at completion, never taken from the request's data.
> The stamp MUST NOT re-fire update reactions. A `stamp` that is not a map naming `by`, `at` or
> both, any other key, a process without a trigger entity, a `by` that is neither a string field nor
> a to-one relation of the trigger record, a relation whose target declares no `identity:`, an `at`
> that is not a timestamp field of the trigger record, and a `stamp` on a step that is not a user
> task MUST be reported as authoring errors.
