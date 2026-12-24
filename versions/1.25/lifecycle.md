# The Intent File Specification 1.25 — Immutability, lifecycle, history and hierarchy

[Table of contents](README.md) · previous: [Checks](checks.md) · next: [Relations and multi-model](relations.md)

### immutableWhen / immutable — user-write immutability

```yaml
- name: JournalEntry
  immutableWhen: "Status == 2"   # while POSTED, user update / delete are rejected (join terms with ||)
- name: InvoiceSnapshot
  immutable: true                # append-only: a frozen copy stored when a record is finalised
```

`immutableWhen` requires a `function: EntityStatus` relation; `immutable: true` needs none and is mutually exclusive with it. System / workflow writes stay possible — corrections to an immutable record are flow-generated reversals, never edits.

### immutableInPeriod / period — period locking

`immutableWhen` freezes a record for what it **is**: a journal entry stops being editable because its own status says POSTED. Accounting also needs the other axis — freezing a record for **when it falls**. Once the accountant closes March, nothing dated in March may be created, edited or deleted any more, whatever status the individual record carries: not a draft nobody posted, not a document someone was still correcting, not a line added to an already-issued invoice. The close is the point at which the month's figures were reported, and they must stop moving.

Two declarations carry it, because the two facts live in two places. The **register** — an ordinary entity whose rows are the dated windows — says which of its fields are the bounds and which statuses mean closed:

```yaml
entities:
  - name: AccountingPeriod
    period:
      start: startDate
      end: endDate                       # inclusive
      closedWhen: "Status == CLOSED"     # the immutableWhen grammar; seeded names or ids
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: name,      type: string, length: 100 }
      - { name: startDate, type: date, required: true }
      - { name: endDate,   type: date, required: true }
    relations:
      - { name: Status, kind: manyToOne, to: PeriodStatus, function: EntityStatus, init: OPEN }
```

Each **guarded** entity spends one line naming the register and which of its own dates decides which window it falls in:

```yaml
  - name: JournalEntry
    immutableInPeriod: { period: AccountingPeriod, date: entryDate }
```

The date that counts is a modelling decision, not a convention — the issue date, the tax event date and the posting date are three different answers, and different jurisdictions pick different ones — so it is authored, never inferred. Closing a period is a plain status transition on the register: a [transition](transitions-and-postings.md#transitions--guarded-status-flips) button, a [lifecycle](#lifecycle--the-legal-status-graph) edge, a workflow step. Nothing in this construct writes the register.

> **Normative.**
> While the register row covering a record's declared date is closed, the **user** write surface MUST refuse that record with the same conflict response `immutableWhen` produces: the **update** and **delete** of a record whose stored date falls in a closed window; the **create** of a record dated inside a closed window — unlike the status guard, which has no create to protect, refusing the create is most of what closing a period means; and an **update that moves** a record into a closed window, checked against the incoming date as well as the stored one. Writes performed by the application itself — a workflow step, a roll-up, a generated reversal — stay possible, exactly as for `immutableWhen`: a correction to a closed period is a reversal booked in an open one, never an edit of the original. Where a generator exposes a pre-check for status immutability, so that a form opened on a frozen record renders read-only rather than failing on save, that pre-check MUST answer for this guard too.
> A date covered by **no** period is open — periods are opened as they are needed, and an undeclared future month must not freeze what is booked into it; a record whose date is unset falls in no period and stays writable. When more than one row covers a date - rows stored before the register refused overlap - and any of them is closed, the record is frozen. Both bounds MUST be `required` `date` fields of the register, the end bound inclusive — a timestamp bound would make "the period covering this date" depend on a time of day nobody authored — and the guarded `date` MUST be a `date` field of the guarded entity. `closedWhen` is the `immutableWhen` grammar over the register's own `function: EntityStatus` relation — terms `<Status> == <seed id>` joined with `||`, seeded status names accepted; a register without such a relation, or without `closedWhen`, is a validation error, since nothing would ever close it.
> The lock reaches a composition child of a guarded master as a status lock does — a line write recomputes the document's totals, so a document dated in a closed period freezes its lines with it — and [`locksWithMaster: false`](#lockswithmaster--a-child-collection-that-outlives-its-masters-lock) opts a child out in the same way. `immutableInPeriod` and `immutableWhen` compose: an entity may declare either, both or neither, and a record frozen by either is frozen. The register MUST be an entity of the same model — the guard is generated alongside the entities it guards and reads the register directly; a register owned by another model MUST be rejected rather than generating a guard that silently never fires.

The register partitions time: its windows do not overlap.

> **Normative.**
> A conforming generator MUST refuse a create or an update of a register row whose window overlaps
> another row's window, as a conflict naming the overlapped row and its window, on every writer of
> the register. Both bounds MUST be read inclusively: two windows sharing a day overlap, two windows
> where one ends the day before the other starts do not. The whole register MUST be the scope of the
> rule. An update MUST be asked only when it changes a bound. Two concurrent writes to a register
> holding rows MUST NOT both commit overlapping windows; an implementation is not required to
> serialise the first rows written concurrently into an empty register.

A [posting](transitions-and-postings.md#postings--source-document-to-ledger) whose target is guarded is the application writing,
but a posting into a closed period is exactly the figure the close was meant to stop moving. So it
does not write: it is **deferred**. The source document has committed by then - it is routinely
another model's, which has no register to ask - and stays as it is, unposted, with the refusal
recorded against it. Reopening the period posts it.

> **Normative.** A posting whose target would fall in a closed period MUST NOT write; the refusal is
> recorded against the source document, and the source stays unposted. When the period is reopened,
> by a transition or a plain edit of the period register, every source the posting's own guard
> selects, dated inside the reopened period and not yet back-referenced by a target, MUST be posted
> again through the posting's own body - its guard, its determination rule, its at-most-once
> back-reference and this period check apply as on the event. A register write that leaves the
> period closed MUST post nothing. A target without a period lock is unaffected.

### lifecycle — the legal status graph

Everything else about statuses is stated one edge at a time: `init:` names where a record starts, a [`transitions`](transitions-and-postings.md#transitions--guarded-status-flips) button guards the flips a user performs through it, a workflow step sets one, a [check](checks.md#checks--declarative-validations) files a rejected record in another. Nowhere does the file say which moves are legal *at all* — so any writer that is not a transition button (a workflow branch, an API call, a custom action) can move a document from any status to any other, and nothing notices.

`lifecycle:` states the whole graph, once:

```yaml
- name: SalesInvoice
  lifecycle:
    edges:
      - { from: DRAFT,  to: [ISSUED, CANCELLED] }
      - { from: ISSUED, to: [PAID, VOIDED] }
```

- One entry per **source** status, listing every status reachable from it. Both sides accept a [seeded status name or its id](data-and-naming.md#status-references--name-not-number).
- The graph is always over the entity's `function: EntityStatus` relation, so it names no column; the nomenclature MUST be seeded in the same file (a status entity owned by another model is seeded there, and so is its lifecycle).
- A status not listed as any `from` is **terminal**; a status listed nowhere is simply unreachable through this entity.

> **Normative.** A conforming generator MUST validate every status write against the graph — user, workflow, glue, transition button alike — and reject a move no edge declares, with a message naming both statuses. Enforcement therefore belongs to the layer every writer passes through (the generated persistence layer), never to the transition endpoints alone, which would leave every other writer unguarded. Where the status relation declares `init:`, a record MUST also be *created* in that status - with `init: { from, valueFrom }`, in the status its related record names, when it names one: entering the lifecycle anywhere else skips the graph rather than travelling it.

> **Normative.** With a lifecycle declared, `transitions` become **presentation over its edges**: each `from` status of a transition MUST reach its `setStatus` along a declared edge, and a status written by a workflow step or forced by a check's rejection MUST be one that some edge reaches. A conforming generator reports the disagreement when the file is read, not when the button is pressed — a reject path transiting through an approved status is exactly the mistake the graph exists to catch.

It composes with the [`stage:` classification](data-and-naming.md#stage--what-a-status-means-to-the-lifecycle): a stage says what a status *means* (draft, live, cancelled, void) and scopes reports by it; the lifecycle says how a record may *move* between statuses.
An entity's immutability also covers its **composition children, at every depth**: a child inherits the nearest lock above it, through masters that declare none of their own, down to a child declaring `locksWithMaster: false`, which outlives the lock together with everything composed into it. The children's writes maintain the master's derived values — see [`locksWithMaster`](#lockswithmaster--a-child-collection-that-outlives-its-masters-lock) for the collection that must outlive the lock.

> **Normative.**
> A generator MUST refuse a user create, update or delete of any record in the composition chain
> below a currently immutable master - a child, a child's child, and so on - unless the record, or a
> master between it and the locked one, declares `locksWithMaster: false`. The refusal MUST cover
> every user surface it generates, not only the affordances it renders: a child write that
> maintains the master's derived values — a line that resums the document's totals — reaches
> exactly what the lock protects, and permitting it undoes the lock through a different door. It
> MUST NOT extend to system / workflow writes, which are what corrects an immutable record.

### locksWithMaster — a child collection that outlives its master's lock

An entity's immutability covers that entity **and the collections composed into it**. For some
children that default is wrong — a master that freezes its own content says nothing about a
collection recording what happens to the document afterwards:

```yaml
- name: Invoice
  immutableWhen: "Status == 3"        # ISSUED: the document's own content freezes
- name: InvoiceAllocation
  locksWithMaster: false              # ...but money keeps being recorded against it
  relations:
    - { name: Invoice, kind: manyToOne, to: Invoice, composition: true, required: true }
```

The canonical case is settlement: an issued invoice's lines are frozen — that is the audit trail —
while payment allocations against it go on being recorded for months. Content and settlement are
different lifecycles on the same document.

> **Normative.**
> `locksWithMaster` defaults to **true**, so a child that says nothing keeps freezing with its
> master — in the affordances a generator renders for that collection AND in the writes it accepts
> for it (see [immutability](#immutablewhen--immutable--user-write-immutability)).
> A generator MUST NOT extend a master's user-write immutability to a child collection declared
> `locksWithMaster: false` — including the affordances it renders for that collection, not merely
> the writes it accepts. A read-only rendering that the server would have permitted is the same
> defect as a refused write.
> The declaration is only meaningful on a composition child whose master actually declares
> immutability; a generator MUST reject it elsewhere rather than ignore it, since an inert
> declaration is indistinguishable from a working one until someone needs it.
> It does not apply to a document's own line items, which ARE the document's content.

### history — the change trail

`audit: true` records only the **last** writer and time, in four columns of the row itself. Where a
domain has to answer *what changed, from what to what, by whom, when* — for every write, for years —
declare a history:

```yaml
- name: Contract
  audit: true
  history: true                  # every write is recorded as field-level deltas
  fields:
    - { name: id,     type: integer, primaryKey: true }
    - { name: amount, type: decimal }
```

The entity gains a **shadow history table** — a sibling of its own table, like the
[multilingual](data-and-naming.md#multilingual-data) language table — carrying one entry per property whose value
actually changed on a write: the property, its old value, its new value, who wrote it, when, and
whether the write came from a **user** or from the **system** (a roll-up total, a workflow
write-back, a recomputed document total). A create is recorded as `null -> value` and a delete as
`value -> null`, so the trail alone reconstructs the row at any point in its life. The record's own
form shows it as a read-only **History** panel.

The source matters as much as the delta. Once a total the application recomputed and an amount a
person typed sit in the same column, nothing downstream can tell them apart — and "who changed this"
is the first question asked of a trail.

> **Normative.**
> The shadow table is **append-only by construction**: a generator MUST NOT emit any create, update
> or delete path to it — not a service, not an endpoint, not a UI affordance. Append-only enforced by
> policy is not append-only.
> Every write path the generated data-access layer offers MUST append, including the targeted
> single-column and multi-column writes the system uses; a path that writes silently is worse than
> no trail, because the trail then reads as complete.
> An entry MUST record whether the write was a user write or a system write.
> Only properties whose value actually changed are recorded. Values that differ solely in
> representation (a decimal of a different scale, a translated overlay of a stored value) are NOT
> changes, and a generator MUST NOT record them as such.
> The primary key and the audit columns are NOT tracked — the key never changes and the audit columns
> restate what the entry already carries.
> A [scoped surface](roles-and-tools.md#personal-and-partner-surfaces) that hides `sensitive:` fields MUST NOT be given
> a history it cannot filter: either the trail it exposes excludes those properties, or it exposes
> none. Leaking a hidden field's old and new values defeats the scoping exactly.
> Rows written outside the generated data-access layer — [seeds](data-and-naming.md#seeds), direct database writes —
> have no history, and a conforming tool documents that rather than implying completeness.

### phases — enrichment moments an entity announces

Not everything a record needs is known when its row is inserted. An inventory ledger values stock at a moving average: a `StockMovement` row is created when a goods document posts, and a costing listener bound to that create reads the pool, computes the movement's `costValue` and writes it back — **without** raising an update event, because an enrichment is not a user's edit, and publishing one would re-fire every consumer that reacts to an edit. The enrichment is silent, so a consumer of the enriched value has no moment to bind: a [posting](transitions-and-postings.md#postings--source-document-to-ledger) on `onCreate` listens to the same event as the costing listener, nothing orders the two, and it may read the row before the cost is written — a perfectly balanced journal entry for a null amount, with a green deployment and a wrong ledger. The shape is general: a snapshot column copied from a register, an identifier fetched from an external system, a classification derived from a lookup.

An entity declares the enrichment moments it announces:

```yaml
entities:
  - name: StockMovement
    phases: [costed]
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: quantity,  type: decimal, precision: 18, scale: 3 }
      - { name: costValue, type: decimal, precision: 18, scale: 2 }
```

A declared phase is a channel of the entity, distinct from its create, update, delete and status channels. The enriching listener calls the phase's operation instead of a plain silent write, and a glue consumer binds the phase on [the event axis](glue-and-events.md#enrichment-phases--onphase). A global ordering tier ("enrichment listeners run before consumers") was considered and rejected: delivery to independent subscribers is concurrent by construction, so an ordering contract across them is one an implementation cannot keep. A phase needs none — it is an explicit channel, declared where the moment exists and bound where it is consumed.

> **Normative.**
> A phase name MUST be a lower-camel identifier, MUST be unique within its entity, and MUST NOT be a channel the implementation itself publishes (an update, a delete, a status transition, or any other reserved channel), since announcing one would re-fire that channel's consumers.
> For each declared phase, the generated data-access layer of the entity MUST expose an operation that applies a set of column values and announces that phase as one write, such that no consumer can observe the announcement without the values, nor the values without an announcement. An announcement carries values by definition: announcing a phase with nothing to write is not a moment that happened.

### hierarchy / leafOnly — tree entities

```yaml
- name: Account
  hierarchy: Parent                                     # the tree edge (a self-relation)
  relations:
    - { name: Parent, kind: manyToOne, to: Account }
# elsewhere - only leaf accounts are referenceable (server-enforced):
- { name: Account, kind: manyToOne, to: Account, model: accounts, leafOnly: true }
```

The list renders as an expandable tree; the server rejects cycles and leaf-only references to a node that has children.

A self-reference that is a tree but wants none of the tree list - a task's parent task - declares the
edge alone:

```yaml
- name: ProjectTask
  relations:
    - { name: Parent, kind: manyToOne, to: ProjectTask, tree: true,
        treeMessage: "A task cannot sit under itself" }
```

The edge never closes a cycle: a row cannot be saved under itself or under one of its descendants.
The `hierarchy:` edge is such an edge already, without the key.

> **Normative.**
> For a relation declaring `tree: true`, and for the relation an entity names as its `hierarchy:`, a
> conforming generator MUST refuse a create or an update whose value for the relation is the row
> itself or one of its descendants, as invalid input naming the relation and carrying `treeMessage:`
> where one is declared, or the implementation's message otherwise; the message is seeded in the
> translation catalog. The refusal MUST hold for every writer of the entity, not only for a generated
> user interface, and MUST hold under concurrency: two writes that would together close a cycle MUST
> NOT both commit. A cycle already present in the stored data MUST end the walk rather than loop it.
> An update MUST be asked only when it changes the relation. `tree: true` on anything but an optional,
> non-composition `manyToOne` whose target is the declaring entity in the same model, `treeMessage:`
> without `tree: true`, and a blank `treeMessage:` MUST be reported as authoring errors. A model
> declaring neither `tree:` nor `hierarchy:` MUST generate byte-identical output.

A reference that landed on a leaf keeps it one: a node that leaf-only references point at cannot gain
a child.

> **Normative.**
> A conforming generator MUST refuse a create of a row of a `hierarchy:` entity, and an update that
> changes its `hierarchy:` edge, whose new parent is referenced through any relation declaring
> `leafOnly: true`, as invalid input naming each referencing entity and the number of its rows, with
> a message seeded in the translation catalog. The count MUST cover every such relation whatever model
> declares it, and the rule MUST hold for every writer of the tree entity. A child and a leaf-only
> reference written to the same node concurrently MUST NOT both commit. An update that leaves the
> parent unchanged MUST NOT be asked.
