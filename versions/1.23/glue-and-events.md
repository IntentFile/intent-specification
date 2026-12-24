# The Intent File Specification 1.23 — Declarative glue and the event axis

[Table of contents](README.md) · previous: [Widgets, views and printable documents](views-and-print.md) · next: [Notifications and the notify block](notify.md)

## Declarative glue

Beyond the model artefacts, the intent declares **glue**: the common integrations and background activities that would otherwise be hand-written code. The abstraction is one line:

> glue = **on** `<event>` **do** `<action>`, with action parameters bound by resolver paths.

Three axes:

- **Event** — an entity `onCreate` / `onUpdate` / `onDelete` (with an optional `when:` guard), a declared enrichment phase announced (`onPhase`), a process step reached or completed, a schedule (`cron`), or an inbound arrival (a webhook, a message, a dropped file).
- **Action** — notify (email), call out (HTTP), ingest into an entity, recompute a counter, start a process, create a document.
- **Binding** — the **resolver-path grammar** (`customer.name`, `member.email`): one-hop relation walks off the triggering entity, validated at parse time.

**Normative.** The repair of a moved record belongs to the WRITE, not to one writer. Where a generator
emits several ways to write a record — a form submit that carries the whole record, and targeted writers
such as a process step's field setter, a lookup that resolves a relation, or a task form that persists
what it edited — every one of them MUST observe the grouping columns and repair both groups. A targeted
writer raises no ordinary change event by design; the repair MUST reach the derived-total handlers
without turning into one.

### Glue is generated integration code

Unlike the model generators, each glue activity is generated as an annotated **integration class** against the platform's SDK, placed in the generated events folder. The annotated class *is* the artefact: the runtime synchronises and runs it, it is deterministic and regenerated with the app, and it is replaceable by a hand-written override.

> **Event-key gotcha.**
> An event-binding key is `event:`, never `on:` — YAML 1.1 resolves a bare `on` (also `off` / `yes` / `no`) to a boolean, so an `on:` key is silently swallowed. An action key is `do:`.

### The event axis — lifecycle events and process-step events

A glue entry that reacts (`notifications`, `integrations`) declares **exactly one** `event:`, on one of four axes:

| Axis | Shape | Fires when |
| --- | --- | --- |
| entity lifecycle | `{ onCreate\|onUpdate\|onDelete: <Entity> }` | a record of that entity is created / updated / deleted |
| process step | `{ onStepReached\|onStepCompleted: { process: <Process>, step: <step> } }` | a running process arrives at that step / has just finished it |
| enrichment phase | `{ onPhase: <Entity>, phase: <phase> }` | an enriching listener announced that declared [phase](lifecycle.md#phases--enrichment-moments-an-entity-announces) of a record |
| delivery | `{ onNotifyFailed: <Entity> }` | a notify block about a record of that entity, declaring an [`outcome`](notify.md#recording-the-delivery--outcome), stamped `failed` |

```yaml
processes:
  - name: LoanApproval
    trigger: { onCreate: Loan }
    steps:
      - { name: librarianReview, kind: userTask,    args: { assignee: librarian, next: activate } }
      - { name: activate,        kind: serviceTask, args: { setField: status, value: ACTIVE } }

notifications:
  # "when the review task becomes available, tell the member's branch manager"
  - name: reviewPending
    event: { onStepReached: { process: LoanApproval, step: librarianReview } }
    to: member.branch.managerEmail
    subject: "Loan {id} is waiting for review"
    body: "A librarian must approve it."

integrations:
  # "when the loan has been activated, tell the partner system"
  - name: pushActivation
    event: { onStepCompleted: { process: LoanApproval, step: activate } }
    method: POST
    url: "@config:PARTNER_URL"
```

> **Normative.**
> A step event is an event **about the record the process runs on** — the process's `trigger` entity. Every action parameter therefore resolves exactly as it does for a lifecycle event: the same recipient rule, the same `{placeholder}` interpolation, the same `when:` guard, the same forwarded body. A conforming generator MUST reject a step event whose process is not declared, whose step is not declared in that process, whose step is not a `userTask` or a `serviceTask` (no other step kind occupies an observable moment), or whose process declares no `trigger` (there is then no record for the event to be about). `onStepReached` MUST be observable before the step's own work begins, and `onStepCompleted` after it has finished and after any writes that step performs (a task's edits, a `setField`) are persisted — an observer of a completed step never sees a stale record. Any number of entries may observe the same step moment; the record is published once. A `then`/`else` jump back into an observed step re-enters it, so its `onStepReached` observers fire again.

Every binding of the axis MAY carry a **`when:` guard** inside its `event:` map, deciding per record
whether the reaction runs at all. It is one comparison `<Property> ==|!= <literal>` over the event
record's own properties - a field, or a to-one relation's key - **or a list of such comparisons,
meaning their AND**:

```yaml
notifications:
  - name: issued-by-mail
    event:
      onUpdate: SalesInvoice
      when:
        - "Status == ISSUED"        # the seeded name, resolved on SalesInvoice's status nomenclature
        - "sentMethod == 1"
```

The list is how converging paths to one status are told apart: a lookup routes a record to a status
automatically and stamps its `outcome:` trace field, a person's task sets the same status by hand, and
a reaction that must observe only the automatic path guards on the status **and** the trace. A list
cannot express an alternative, a negated conjunction or a grouping; what it cannot say is not part of
the format.

> **Normative.**
> A conforming generator MUST accept the guard as a single comparison string or as a list of them, and
> MUST run the reaction only when every comparison holds, all evaluated against the record the
> single guard is evaluated against. Each comparison is resolved on its own: one naming the record's
> status relation MAY name the status by its seeded name or its id, resolved on the nomenclature of
> the entity the event is about (the entity a lifecycle binding names; for a step binding, the
> trigger entity of the process) before any other validation; every other comparison is taken as
> written, a bare word on the right of a string comparison being a string literal. Every comparison
> MUST be rendered against the property's declared type. The generator MUST reject: an empty list; an
> element that is not a comparison string of the shape above; a property the record does not carry;
> a property whose type has no exact equality (only a string, a text, an integer, a long, a boolean
> and a to-one's key are guardable); a literal that is not a value of the property's type; and the
> same property compared twice. A guard that does not parse is an authoring error, never a guard
> read as *true*. A binding site of the format that does not take the list form MUST refuse a list
> with a message naming where the form is available, never read it as one comparison.

#### Enrichment phases — `onPhase`

A glue consumer that binds an entity event MAY bind a declared [phase](lifecycle.md#phases--enrichment-moments-an-entity-announces) instead of the insert it would otherwise race:

```yaml
postings:
  - name: cogsPosting
    event: { onPhase: StockMovement, phase: costed }
    creates: JournalEntry
    backReference: StockMovement
    rule: { entity: PostingRule, match: { documentType: "Goods Issue" } }
    items:
      - { Account: rule(costOfSalesAccount), debit: "CostValue" }
      - { Account: rule(inventoryAccount),   credit: "CostValue" }
```

> **Normative.**
> An `onPhase` binding MUST carry a sibling `phase:` naming a declared phase of the bound entity. A binding naming an undeclared phase MUST be rejected — it would bind a channel nothing publishes to, and the consumer would simply never fire. A `phase:` key on a binding of another axis MUST be rejected rather than ignored, since ignoring it leaves the consumer bound to the moment it was trying to avoid. A binding declares exactly one axis: `onPhase` alongside another `on*` key MUST be rejected.
> The `when:` guard is OPTIONAL on `onPhase` — a phase already names one moment, where a status transition is any status write.
> A consumer bound to a phase MUST receive the record with the same payload, recipient paths, placeholders and guard semantics as a consumer bound to any other entity event. Only the moment differs.

When the bound entity is owned by another model, its phases are declared there and the name is not resolvable from the consumer's model — the same limit a cross-model status nomenclature has (see [Planned](dsl-index.md#planned--recognised-but-not-yet-implemented)).
