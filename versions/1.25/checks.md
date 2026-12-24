# The Intent File Specification 1.25 — Checks

[Table of contents](README.md) · previous: [Visibility, keys, defaults, calculated fields, numbering and sharing](field-behaviour.md) · next: [Immutability, lifecycle, history and hierarchy](lifecycle.md)

### checks — declarative validations

Row-level and document-level validations, enforced on write / on a status transition, with an authored message:

```yaml
- name: JournalEntry
  checks:
    - { kind: itemsMin,      count: 1, status: 2, message: "An entry needs at least one line" }
    - { kind: itemsSumEqual, over: [debit, credit], status: 2, message: "Debits must equal credits" }
- name: JournalEntryItem
  checks:
    - { kind: exactlyOne, fields: [debit, credit], message: "Exactly one of debit / credit" }
```

`exactlyOne` runs on every user write; `itemsMin` / `itemsSumEqual` are gated on a status transition, so drafting stays unconstrained and a failing transition aborts with the message.

A check may carry an `id`, a stable name that keys its message in the translation catalog:

```yaml
- { id: zeroLines, kind: itemsCompare, field: price, op: gt, value: 0, message: "{count} line(s) at price zero" }
```

The message stays one string in the module's default language; the catalogs carry the other
languages, as for a `label:`.

> **Normative.** A conforming generator MUST seed the default-language catalog with every authored
> check, picker rule and business-key message, keyed `<Entity>_<id>` where an `id` is declared and
> by the check's name otherwise (below), and MUST deliver a refusal or warning in the reader's
> language where the catalog has an entry, resolving placeholders after the translation is chosen.
> An `id` repeated within an entity, and a `message` that is a mapping rather than a string, MUST be
> reported as authoring errors, the latter naming the catalog as the place for other languages. A
> conforming generator MUST also seed the default-language catalog with the refusals it makes on its
> own - a required value left out, a value longer than its `length`, a value off its `pattern`, a
> value repeating a `unique: true` field, a to-one naming a record that does not exist - and MUST
> deliver them in the reader's language, naming the field and the entity by their translated labels.
> A refusal about one field of the record - one of those, or a check whose `field:` is a field of
> the record itself - MUST name that field in a structured form beside the message, so that a client
> can mark the field without reading it out of the message.

> **Normative.** A check's message MUST be translatable under a name that stays with the check when
> the entity's other checks are added, removed or reordered: its `id:` where it declares one, else a
> name derived from what it is about - its kind and the field, relations or entity it names -
> wherever that singles it out among the entity's checks. Only a check that names nothing, or that
> is about the same thing as another check of the entity, MAY be named by its position.

Every refusal the generated application answers a person with is an entry of the model's catalog,
under `checks.<key>`, and is resolved for the reader's language exactly as a check's message is:
the status guards of transitions and create-froms, lifecycle moves, locked records and the lock a
master passes to its details, workflow-owned statuses, fixed fields, roll-up capacities, hierarchy
references, required values and the refusals of a create-from's undo.

> **Normative.** A refusal names an entity, an action and a property by its catalog label and a
> status by the label of its row in the reader's language. A refusal about one property carries
> that property as its field. A transition's and a create-from's refusal carry the same message,
> key, parameters and field as every other refusal. An authored roll-up `message:` is a catalog
> entry whose `{capacity}`, `{sum}`, `{requested}` and `{remaining}` are placeholders filled after
> translation.

A sentence shared by every model is resolved from the application's catalog in the reader's
language, then from the translation the runtime ships, then from its default text.

#### kind: compare — two values of one row

A row-level check that names a field of the record and the relation it must stand in to a second
value: another of the record's own fields (`than`) or a literal (`value`). A gated check may also
read `than` [from another record](#against-another-record--a-gated-than-formula).

```yaml
- name: SalesInvoice
  checks:
    - { kind: compare, field: due,  op: ge, than: date,  message: "Due cannot be before the invoice date" }
    - { kind: compare, field: paid, op: le, than: total, message: "Paid cannot exceed the total" }
    - { kind: compare, field: discountPercent, op: le, value: 100, message: "A discount cannot exceed 100%" }
- name: VacationRequest
  checks:
    - { kind: compare, field: from, op: ge, value: "CURRENT_DATE", message: "Leave cannot start in the past" }
    - { kind: compare, field: days, op: gt, value: 0, status: SUBMITTED,
        message: "A request must cover at least one working day" }
```

- `field` — the left operand: a field of the record itself.
- `op` — one of `ge`, `gt`, `le`, `lt`, `eq`, `ne`, read as `field <op> than` or `field <op> value`.
  Required.
- `than` — the right operand as another field of the same record, or, with `status`, a formula over
  one to-one relation of the record (see below). Exactly one of `than` / `value`.
- `value` — the right operand as a literal, typed by `field`: a number for a numeric field; for a
  `date` or `timestamp` field either a **moment** — `CURRENT_DATE`, `CURRENT_TIMESTAMP` or `NOW`
  with at most one signed ISO-8601 duration offset (`CURRENT_DATE+P7D`), the vocabulary a
  schedule's `where` carries, resolved against the clock of the write — or a quoted ISO-8601 date
  or instant.
- `status` — optional. Without it the check holds on every user write, like `exactlyOne`. With it
  the check is evaluated when the record is persisted carrying that status — the transition into
  it, not the drafting before it — and the refusal reaches whoever performed the transition.
- `message` — the authored text the refused write is reported with.

An absent operand is not a violation: a comparison is about two values that exist, and whether a
field may be empty at all is `required`, a separate declaration. A record with no `due` passes and
starts failing the moment a `due` earlier than `date` is entered; a record with no `days` is not
refused by `days > 0`.

> **Normative.** A conforming generator MUST evaluate a `compare` check on every user write of the
> record through every generated surface — or, when `status` is given, whenever the record is
> persisted carrying that status — and MUST refuse a violating write with the authored `message`.
> A `status` gate requires the entity to declare a `function: EntityStatus` relation. `op` is
> required; an entry without it MUST be reported as an authoring error, never defaulted. Exactly
> one of `than` and `value` MUST be given. Each of the following MUST be reported as an authoring
> error at generation: a `field` or `than` that is a relation rather than a field of the record;
> `than` naming the same field as `field`; two fields not of one comparison family (both dates,
> both timestamps, or both numbers of any width — a date against a timestamp is refused, not
> coerced); a field whose type is not a date, a timestamp or a number (a string, a boolean or a
> month/week label is refused rather than ordered lexicographically); a literal that is not a value
> of the field's type; a moment whose shape the field cannot carry (`CURRENT_TIMESTAMP`, or an
> offset with a time component, against a `date` field); and a temporal literal that is not quoted
> (an unquoted `2026-01-01` reaches the generator as a date object, and is refused with a message
> saying so). Numbers MUST compare by value, so a `decimal` against a `long`, or two decimals of
> different scale, compare exactly. A write in which either operand is absent MUST NOT be refused
> by the check. Several `compare` entries on one entity are independent and all hold.

##### Against another record — a gated `than:` formula

A gated `compare` MAY name, as `than:`, a formula over the fields of one to-one relation of the
entity, which MAY be a cross-model relation. It states "the figure this document stored is still
what its source says" at the move that relies on it:

```yaml
- { kind: compare, field: base, op: eq, than: "PurchaseInvoice.net - PurchaseInvoice.credited", status: ISSUED,
    message: "The purchase invoice changed since this protocol was drafted" }
```

The related record is read when the record is written carrying the gate status; a move into another
status - a Cancel - is never asked. The formula's result is rounded to the left field's scale, and a
record that references no related record has no right-hand side. As for every gated check, a later
write of a record still carrying the gate status is judged again, against the related record as it
then stands.

> **Normative.**
> A `than:` that reads a related record MUST be refused without a `status:` gate, on a left field
> that is not a number, when its terms read more than one relation, and when it contains anything but
> numbers, `+ - * /`, parentheses, the functions `round`, `abs`, `min`, `max`, `ceil`, `floor` and
> `<relation>.<field>` terms. A term that is not a number field of the related entity MUST be refused
> wherever the generator knows that entity. A conforming generator MUST read the related record when
> the record is written carrying the gate status, MUST NOT evaluate the check on a write into another
> status, and MUST round the formula's result to the left field's scale before it compares. A record
> that references no related record MUST NOT be refused by the check.

#### kind: agree — two relations that must agree on a shared target

An `agree` check names two to-one relations of the record and a property both of their targets
carry. It refuses the write while the two related records disagree on that property:

```yaml
- name: SalesInvoiceCustomerPayment
  checks:
    — { kind: agree, relations: [SalesInvoice, CustomerPayment], onProperty: Customer,
        message: "This payment belongs to a different customer than the invoice" }
- name: OpeningBalance
  checks:
    — { kind: agree, relations: [year, company], onProperty: company,
        message: "The fiscal year belongs to another company" }
```

Each side is read as `<relation>.<onProperty>`. Where one side's target has no such property and the
other side's has, that side is the record's own to-one named by the bare relation name — the shape of
a record that carries both a thing and the thing's owner.

> **Normative.** A conforming generator MUST refuse a create or update of the row, with `message`,
> when both sides resolve to a value and the values differ; a side with no value MUST NOT be read as
> a disagreement. It MUST also refuse a write of either related record that changes the agreed
> property while a row of the declaring entity still references it, with the same message in the
> language of the refused request, naming the agreed property as the refused field - whether that
> record belongs to the declaring model or to another one. Both sides MUST resolve to the same
> target entity; two different nomenclatures MUST be reported as an authoring error at generation.
> An `onProperty` that resolves on neither side MUST be reported as such and MUST NOT be read as a
> comparison of the two foreign keys. `relations` MUST name exactly two to-one relations of the
> record; `agree` takes no `status:` gate.

#### kind: exists — a write that needs a matching row of another entity

An `exists` check names another entity and the values a row of it must carry, read off the record
being written. It refuses the write while no such row exists:

```yaml
- name: ExpenseClaimItem
  checks:
    - { kind: exists, entity: EmployeeProjectAssignment, model: projects,
        match: { Project: Project, Employee: ExpenseClaim.Employee }, when: "billable == true",
        message: "Only an employee assigned to the project bills an expense to it" }
```

- `entity` — the entity the matching row belongs to; with `model`, an entity of the `uses:` model
  of that name.
- `match` — each property of `entity` and the path on the record its value must equal: a field or
  to-one of the record, or a one-hop `Relation.field`. All pairs hold on one row.
- `when` — optional; the condition under which the rule applies, in the `forbidWhen` grammar.
- `verbs` — optional; only `[create, update]`.
- `status` — optional; without it the check holds on every user write, with it when the record is
  persisted carrying that status.
- `message` — the authored text the refused write is reported with.

> **Normative.**
> A conforming generator MUST refuse a create or update of the record, with `message`, when `when`
> holds (or is absent), every `match` value is present, and no row of `entity` carries all of them;
> a `match` value that is absent MUST NOT refuse the write. With `status`, it MUST evaluate the check
> when the record is persisted carrying that status instead, and the gate requires a
> `function: EntityStatus` relation. The lookup MUST pass the values as bound parameters, never as
> query text. Each of the following MUST be reported as an authoring error: a missing `entity`,
> `match` or `message`; a `model` the file's `uses:` does not declare; an `entity` that is not
> declared, or is the record's own entity; a `match` path that does not resolve; a `match`
> property the target does not declare; a pair whose two sides are of different kinds; `verbs`
> naming `delete`; and `severity: warn`.

#### kind: notExists — a status move refused while a matching row of another entity exists

A `notExists` check names another entity and the rows of it that refuse a status move. The move
into the `status` gate is refused while one of those rows exists:

```yaml
- name: FiscalPeriod
  checks:
    - kind: notExists
      entity: JournalEntry
      where: ["Status == DRAFT", "date >= fromDate", "date <= toDate"]
      status: CLOSED
      message: "{count} draft entries are dated in this period"
```

- `entity` — the entity the refusing rows belong to; with `model`, an entity of the model of that
  name, which the file need not `uses:`.
- `match` — optional; each property of `entity` and the path on the record its value must equal, as
  on `exists`. A to-one of `entity` to the record's own entity matches the record's primary key.
- `where` — optional; a term or a list of terms over the rows of `entity`:
  `<property> <op> <literal or path on the record>` with `op` one of `== != >= <= > <`,
  `<property> == null`, `<property> != null`, or `<property> in [<literal>, ...]`.
- `having` — optional; a term or a list of terms over an aggregate of the matching rows:   `count(*) <op> <number>` or `sum(<property>) <op> <number>`, with `op` one of   `== != >= <= > <`. With `having`, the matching rows refuse the move only while every term   holds over them - a store with stock on hand:   `having: ["sum(quantity) != 0"]`.
- `when` — optional; the condition under which the rule applies, in the `forbidWhen` grammar.
- `status` — the status whose move is refused.
- `message` — the authored text the refused move is reported with; `{count}` is the number of rows
  that refuse it.

> **Normative.** A conforming generator MUST refuse a write that persists the record carrying
> `status`, with `message`, when `when` holds (or is absent), every `match` value and `where` path
> is present, and at least one row of `entity` satisfies every `match` pair and every `where` term.
> It MUST apply this to every writer of the status: a transition, a process step and a user's edit.
> It MUST pass the values as bound parameters, never as query text. A row of `entity` created while
> the move is written MUST either be counted by the check or be stored after the move commits. A
> status name in a `where` term on the target's status relation MUST resolve against the target's
> statuses. With a `model` the file does not `uses:`, the rows MUST be found by that model's and the
> entity's names when the check runs, and a model that is not deployed MUST be treated as holding no
> rows. Each of the following MUST be reported as an authoring error: a missing `entity`, `status`
> or `message`; neither `match` nor `where`; an `entity` of the file that is not declared, or is the
> record's own entity; a `match` or `where` path that does not resolve; a property the file's own
> target does not declare; an ordering of a value that is not a date, a timestamp or a number; a
> literal that is not a value of the property's type; `verbs`; and `severity: warn`. With `having`,
> the generator MUST refuse the move only when at least one row matches and every `having` term
> holds over all the matching rows, a `sum` of rows with no value being zero; it MUST compute the
> aggregate in the data store, not by reading the rows into the application. Each of the following
> MUST be reported as an authoring error: `having` on a check of another kind; an empty `having`; a
> term that is not `count(*)` or `sum(<property>)` compared with a number; and, for a target of the
> file's own model, a `sum` of a property that the target does not declare as a field or that is not
> a number.

#### kind: requiredWhen — a value required only under a condition

A row-level check that names a value, the condition under which it must be present, and
optionally the status at which the condition is evaluated.

```yaml
- name: SalesInvoice
  checks:
    # the address lives on the related customer; evaluated when the invoice is persisted as SENT
    - { kind: requiredWhen, field: Customer.email, when: "sentMethod == 1", status: SENT,
        message: "Sent Method is E-mail but the customer has no e-mail address" }
    # a rule about the record's own field, from the first save
    - { kind: requiredWhen, field: reference, when: "kind == 'export'",
        message: "An export needs a reference" }
```

- `field` — the value that must be present: a field of the record, or a one-hop `Relation.field`
  over a to-one relation of the record — the same path vocabulary a notification placeholder and a
  register lookup use. The relation's target may be owned by another model.
- `when` — the condition: a `<Property> ==|!= <literal>` comparison over the record's own
  properties, or a list of them, which is an implicit AND.
- `status` — optional; its presence decides when the rule is evaluated. Without it the rule holds
  on every user write, like `exactlyOne`. With it the rule is evaluated when the record is
  persisted carrying that status — the transition that sends the document, not the drafting before
  it — and the refusal reaches whoever performed the transition. A status may be named by its
  seeded name, as everywhere a status is referenced.
- `message` — the authored text the refused write is reported with.
- `whenAnyItem` — instead of `when`: the same comparison, read off each line of the document's
  items child. The value is required when at least one line satisfies it:

  ```yaml
  - { kind: requiredWhen, field: vatGround, whenAnyItem: "vatRate == 0", status: ISSUED,
      message: "A zero-rated line needs its legal ground" }
  ```

A value is present when it is neither absent nor blank. A record on which the condition does not
hold is unaffected. When `field` is a path, the value is read through the relation: the related
record is loaded and the field read from it; a relation that is not set is an absent value, so the
check fires — the value the rule is about cannot be reached.

> **Normative.** A conforming generator MUST evaluate a `requiredWhen` check on every user write of
> the record through every generated surface — or, when `status` is given, whenever the record is
> persisted carrying that status — and MUST refuse a write on which the condition holds and the
> value is absent or blank, with the authored `message`. A `status` gate requires the entity to
> declare a `function: EntityStatus` relation. The condition MUST be evaluated from the record
> being written alone; every property it names MUST be the record's own field or to-one relation.
> The condition compares strings, integers of any width, booleans and a to-one relation's key —
> the types an equality is exact on; a property declared without a type is a string. A to-one's
> key MUST compare by value whatever its width, so a guard on a to-one holds for an `integer` key
> and a `long` key alike, including a target owned by another model. Each of the following MUST be
> reported as an authoring error at generation, naming the property's type as authored: a
> condition over a `decimal`, `double` or date property; a literal that is not a value of the
> compared property's type; and a condition that does not have the comparison shape at all — it
> MUST NOT be read as always true (an unconditional `required` nobody authored) nor as always
> false (a rule silently switched off). A `field` path MAY cross at most one relation whose target
> is owned by another model, and that hop MUST be the last. Several `requiredWhen` entries on one
> entity are independent and all hold.

> **Normative.**
> A `requiredWhen` MUST carry exactly one of `when` and `whenAnyItem`. With `whenAnyItem` the
> condition MUST be evaluated against every row of the entity's composition items child, holding when
> any row satisfies it and not holding for a document without lines; the named property MUST be the
> child's own field or to-one key and is subject to the same type rules as `when`. With a `status`
> gate the check MUST run when the document is persisted carrying that status, after its lines are
> stored; without one it MUST run on every user write of the document and of its lines. An entity
> without a composition items child MUST report `whenAnyItem` as an authoring error.

#### kind: guard — a precondition over an aggregate

A guard compares a keyed [aggregate](totals.md#aggregates--keyed-cross-entity-totals) against a minimum and decides what a violating write does:

```yaml
- name: StockMovement
  checks:
    - kind: guard
      aggregate: onHand                 # an `aggregates` entry whose `of` is THIS entity
      minimum: 0                        # recomputed total (prior rows + this row) must stay >= minimum
      message: "Insufficient stock"
      enabledBy: BLOCK_NEGATIVE_STOCK   # optional: enforced only while this configuration key is "true"
- name: SalesOrder
  checks:
    - kind: guard
      aggregate: openExposure
      minimum: 0
      outcome: task                     # accept the write, mark it for a human step
      marker: withinCredit
- name: LeaveRequest
  checks:
    - kind: guard
      aggregate: remaining
      minimum: 0
      outcome: reject                   # accept the write, file it already rejected
      setStatus: 4
```

`outcome` selects what a violation does:

| `outcome` | Companion attribute | A violating write |
| --- | --- | --- |
| `block` (default) | - | is rejected with `message`; nothing is stored |
| `task` | `marker:` a boolean field | is stored; `marker` is set to `false` (and to `true` whenever the guard holds) |
| `reject` | `setStatus:` a status seed id | is stored; the record's status relation is set to that value |

**Normative.** The guarded entity MUST be the aggregate's own source (`of`). The total MUST be recomputed from the source rows themselves for the incoming record's key-tuple - excluding the record being updated - rather than read from the materialised target, so the decision cannot race the aggregate's maintenance. Consequently a guard and its aggregate are two independent computations of the same total, and the guard is the authoritative one. `outcome: task` MUST name a boolean field of the entity; `outcome: reject` MUST name a status seed value and the entity MUST declare a status relation. A companion attribute that does not belong to the declared outcome (a `marker` on a blocking guard, a `setStatus` on a marking one) MUST be reported as an authoring error rather than ignored.

A record with any of the aggregate's grouping keys unset belongs to no tuple — the half of the
rule [`aggregates`](totals.md#aggregates--keyed-cross-entity-totals) already states. It contributes to no
total and can breach no minimum, so the guard is not applied to it. Its non-application is not an
outcome: nothing is refused, nothing is marked, nothing is filed rejected. A record acquiring its
missing key is an ordinary update, and the guard applies to it from then on, as does the
aggregate. The skip says nothing about requiredness: a grouping key that must always be there is
declared `required`, a separate and better statement where it is true.

> **Normative.** A conforming generator MUST NOT apply a guard to a record with any of the
> aggregate's grouping keys unset: the write proceeds, no violation is reported, a `marker` takes
> the value a holding guard gives it, and a `setStatus` is not written. It MUST NOT compare the
> record against the total of a zero-row tuple, nor against the rows whose key is also unset. A
> conforming generator SHOULD record that it skipped, naming the guard, so a record that is never
> guarded can be traced to the key it lacks.

> **Normative.** A guard with `outcome: block` MUST also hold for a record that leaves its
> key-tuple - deleted, deleted together with a record that owns it, or updated into another one: when
> the record's own value is positive and the total of the rows left in the tuple it leaves is below
> `minimum`, the delete or the update MUST be refused with `message`, and MUST write nothing. A
> removal whose value is zero or negative MUST NOT be refused. A record deleted together with the
> target of one of the aggregate's grouping keys MUST NOT be refused. A guard with `outcome: task` or
> `outcome: reject` is not applied to a removal.

`outcome: task` sets a flag; it does not itself create or route to a task. A workflow [decision](processes.md#decision-steps) reads the marker and routes the record - the two constructs compose, and the guard is the part that computes.

#### kind: forbidWhen — a write refused while a condition holds

A `forbidWhen` check refuses a create, update or delete of the row - or only the ones its `verbs`
names - while its condition holds, with an authored message. It names no value - only the
condition and the reason:

```yaml
- name: SalesInvoiceCustomerPayment          # a composition child of SalesInvoice
  locksWithMaster: false
  checks:
    - { kind: forbidWhen, when: "SalesInvoice.Status == PAID",
        message: "Cannot add a payment to a fully paid invoice" }
- name: VacationRequest
  checks:
    - { kind: forbidWhen, when: "withdrawn == true", status: SUBMITTED,
        message: "A withdrawn request cannot be submitted" }
```

`when` is one `<Property> ==|!= <literal>` term or a list of them, all of which must hold.
`<Property>` is a field or to-one relation of the record, or a one-hop `<Relation>.<field>` over a to-one relation of the record, whose target
may belong to another model. A child may thereby refuse a write on the strength of its parent's
state. The literal is a number, a quoted string, a boolean, a bare word or a seeded status name;
in a one-hop term whose field is the target's status relation, the name is the **target's**
status. The optional `status:` gate routes the rule exactly as on every gated row check: without
it the rule holds on every user write; with it, when the record is persisted carrying that status.

Where the entity is a composition child and every term reads its composition master, the
generated master-detail panel hides the child's add, edit and delete affordances while the
condition holds against the master record it displays. The server refusal stands underneath on
every path.

A term may test whether a value is set at all: `<Property> != null` holds while the field or the
to-one is set, `<Property> == null` while it is not. A to-one compared against a value reads its key.

```yaml
- name: PayrollEntry
  checks:
    - { kind: forbidWhen, when: "Payslip != null", message: "An entry swept into a payslip is part of it" }
```

> **Normative.**
> A conforming generator MUST refuse a create or update of the row while every term of `when`
> holds, with `message`, as a validation outcome and never as a fault, on every surface it
> generates for user writes. Without a `status:` gate the rule MUST hold on every user write; with
> one it MUST be evaluated when the record is persisted carrying that status, on the path the
> transition runs on, so the refusal reaches the person who acted. A one-hop term MUST read the
> related row the record's foreign key names; an unset relation reads as no value, so a `==` term
> against a value does not hold and a `!=` term does. A status name in a one-hop term MUST be
> resolved against the relation target's nomenclature; a name against a target owned by another
> model is an authoring error directing the author to the numeric id.
> When the entity is a composition child and every term reads its composition master, the
> generator MUST hide the child's add, edit and delete affordances on the master-detail panel while
> the condition holds against the displayed master, without an additional read, and MUST keep the
> server refusal in force regardless. A condition with a record-local term, or a term over a
> relation that is not the composition master, is enforced server-side only.
> A generator MUST reject as an authoring error: a `field` or any value-naming key on a
> `forbidWhen`; a missing `message`; a missing or empty `when`; a term that is not
> `<Property> ==|!= <literal>` or `<Relation>.<field> ==|!= <literal>`; a path that does not
> resolve, walks more than one hop, or crosses a relation that is not a to-one; a compared
> property whose type is not a string, an integer, a boolean or a to-one key; a literal that is not
> a value of that type; a status name against a cross-model target; and a `status:` gate on an
> entity without a `function: EntityStatus` relation. `requiredWhen`'s condition remains
> record-local; a dotted term there stays an authoring error.
> A conforming generator MUST refuse the delete of the row while every term of `when` holds against
> the stored row, with `message`, on every surface it generates for user deletes, as it refuses a
> create or update; a `status:` gate is judged against the status the stored row carries. A term
> `<Property> == null` MUST hold exactly when the property has no value and `<Property> != null`
> exactly when it has one; `null` MUST NOT be read as a string literal. A to-one named on the left
> of a value comparison MUST be compared by its key. The master-detail affordance hiding MUST include
> the delete affordance under the same condition.

A rule may name the writes it covers. `verbs` lists them, over `create`, `update` and `delete`;
without it a rule covers all three. A rule about adding leaves the removal open, and a rule about
removal leaves the row free to be written:

```yaml
- name: SalesInvoiceCustomerPayment
  checks:
    - { kind: forbidWhen, when: "SalesInvoice.Status == PAID", verbs: [create, update],
        message: "Cannot add a payment to a fully paid invoice" }
- name: Note
  checks:
    - { kind: forbidWhen, when: "locked == true", verbs: [delete],
        message: "A locked note cannot be removed" }
```

`create` and `update` are one pair: one validation of the written row serves both, so a rule names
both or neither.

> **Normative.**
> A `forbidWhen` without `verbs` MUST cover the create, the update and the delete of the row. With
> `verbs` it MUST refuse exactly the writes it lists while the condition holds, and MUST NOT refuse
> the others: a rule listing `create` and `update` MUST accept the delete, and a rule listing only
> `delete` MUST accept the create and the update. On the master-detail panel the generator MUST hide
> only the affordances of the listed verbs - the add affordance for `create`, the row edit for
> `update`, the row delete for `delete` - and the server refusal of the listed verbs stands
> underneath on every path. A generator MUST reject as an authoring error: an empty `verbs`; a verb
> other than `create`, `update` and `delete`; `verbs` on a check kind other than `forbidWhen` and `exists`, which takes only
> `[create, update]`;
> `verbs` together with `severity: warn`; and a list naming one of `create` and `update` without the
> other. A file declaring no `verbs` MUST generate byte-identical output.

#### Warn and confirm — `severity: warn`, `duplicate`, `itemsCompare`

A check may warn instead of refuse. A warning is shown, and the write proceeds once the person
confirms it; it is enforced on every surface, not only on a form.

```yaml
- name: Customer
  checks:
    — { kind: duplicate, fields: [name], message: "A customer with this name already exists: {match}" }
    — { kind: compare, field: discount, op: le, value: 50, severity: warn, message: "A discount above 50%" }
- name: SalesInvoice
  checks:
    — { kind: itemsCompare, field: price, op: gt, value: 0, message: "{count} line(s) at price zero" }
```

`severity: warn` turns an ungated row-level check into a warning. `duplicate` warns when another
row carries the same `fields`, comparing `string` / `text` values ignoring case and surrounding
spaces, with `{match}` naming the colliding record; `itemsCompare` warns about the document's lines
that satisfy the comparison, with `{count}` as their number. Neither takes a `severity`. An update
is asked about a `duplicate` only when it changes one of its `fields`, compared the same way, so a
duplicate confirmed once is not asked again on every later save of the record.

> **Normative.** A conforming generator MUST evaluate a write's warnings before it stores anything,
> MUST answer a write that raises one or more unconfirmed warnings with the full list — a stable
> code and the authored message each — without storing, and MUST store the same write when the
> caller confirms those warnings. The code MUST be derived from the check's name as above, so it
> stays the same when the entity's other checks are added, removed or reordered. The tier MUST be
> enforced on every generated write surface. A warning MUST NOT be promoted to a refusal and a
> refusal MUST NOT be demoted; a write that raises both is answered with the refusal.
> `severity: warn` MUST be accepted on `compare`, `requiredWhen`, `forbidWhen` and `exactlyOne`
> without a `status:` gate, and MUST be rejected with one - except on a create-from's source status,
> as the rule below allows - on `duplicate`, on `itemsCompare`, and on every other kind. A
> `duplicate` MUST compare `string` / `text` members ignoring case and leading and trailing
> whitespace and every other member by value, MUST exclude the row being updated from its own
> search, and MUST resolve `{match}` to the colliding record's display label. On an update, a
> conforming generator MUST evaluate a `duplicate` without a `status:` gate only when at least one
> of its `fields` differs from the stored row - a `string` / `text` member compared ignoring case
> and leading and trailing whitespace, every other member by value - and MUST evaluate it on every
> create; a gated `duplicate` follows the rule below. An `itemsCompare` MUST resolve `{count}` to
> the number of matching lines.

A warning's code is the name the caller confirms it by. A check that declares an `id` gives its
warning that name, so the code survives any edit of the entity's `checks:` list; a check without
one is named by what it is about - its kind and the field, relations or entity it names - and by
its position only where that does not single it out.

> **Normative.** The code of a warning whose check declares an `id` MUST be `<Entity>_<id>`, and
> MUST NOT depend on the position of the check among the entity's checks. The code of a warning
> whose check declares no `id` MUST be derived from the entity and the check's name - its kind and
> what it is about, its position only where that does not single it out - and MUST NOT be of the
> form `<Entity>_<id>`. A warning MUST be confirmed only by its own code: a conforming generator
> MUST NOT accept another code for a check that declares an `id`. A check without an `id` that stays
> in a model generated without an optional dependency MUST keep the code it has when nothing is left
> out.

A `duplicate` with a `status:` gate is not a warning. It refuses the move into that status while
another row with the same values holds one of the statuses `among` lists:

```yaml
- { kind: duplicate, fields: [Supplier, supplierNumber], status: APPROVED, among: [APPROVED, PARTIAL, PAID],
    message: "This supplier invoice number is already approved for this supplier: {match}" }
```

> **Normative.**
> A `duplicate` that declares `status:` MUST be enforced as a refusal whenever the record is stored
> carrying that status, on every write path, and MUST refuse the write, storing nothing, when another
> row of the entity carries the same `fields` values - compared as an ungated `duplicate` compares
> them - and holds one of the `among` statuses. The row being written MUST NOT count against itself,
> an absent value MUST NOT match, and `{match}` MUST resolve to the colliding record's display label.
> Concurrent writes that would each pass the check alone MUST NOT both be stored. `among` MUST be
> required with `status:` and MUST be rejected without it and on every other kind; `severity: warn`
> MUST be rejected together with `status:` on a `duplicate`.

A `duplicate` over one text field may list the values that repeat nothing - a placeholder many
records legitimately share:

```yaml
- { kind: duplicate, fields: [vatNumber], except: ['999999999999999'],
    message: "A customer with this VAT number already exists: {match}" }
```

> **Normative.**
> `except` MUST be accepted on a `duplicate` whose `fields` names exactly one field of a text type,
> as a non-empty list of quoted text values, and MUST be rejected on a `duplicate` over several
> fields or over a field that is not text, when empty, when an entry is blank or is not text, and on
> every other check kind. A record whose value of that field equals an entry of `except` - compared
> ignoring letter case and surrounding white space - MUST be treated as a record whose value is
> absent: it MUST NOT raise the warning, and MUST NOT be refused by a `duplicate` that declares
> `status:`. Every other value MUST be compared as without `except`. `when` MUST be rejected on a
> `duplicate`.

A warning may be gated on the status a create-from moves its source to. It is then asked of the
person who invokes that create-from, before anything is created:

```yaml
entities:
  - name: ProjectMonth
    checks:
      - { kind: compare, field: periodEnd, op: lt, value: CURRENT_DATE, status: INVOICED, severity: warn,
          message: "This month has not ended yet - invoice it anyway?" }

generates:
  - name: generate-invoice
    from: ProjectMonth
    to: Invoice
    forEntity: ProjectMonth
    sourceStatus: INVOICED      # the gate of the warning above
    map: { Month: id }
```

> **Normative.**
> `severity: warn` MUST be accepted together with a `status:` gate on `compare`, `requiredWhen` and
> `forbidWhen` when the gate is the `sourceStatus` of a create-from of the same model whose `from` is
> the entity declaring the check and which contributes a button, and MUST be rejected with every
> other gate. A conforming generator MUST evaluate such warnings on the source record when that
> create-from is invoked by a user, after the invocation's refusals and before anything is created,
> MUST answer an invocation that raises one or more unconfirmed warnings with the full list - a
> stable code and the authored message each - creating nothing, moving no status and drawing no
> document number, and MUST run the same invocation when the caller confirms those warnings. A gated
> warning MUST NOT be asked on a save of the record, and MUST NOT stop a status move made by anything
> other than that invocation. A gated check that does not declare `severity: warn` remains a refusal.
