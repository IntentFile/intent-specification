# The Intent File Specification 1.24 — Schedules

[Table of contents](README.md) · previous: [Notifications and the notify block](notify.md) · next: [Integrations, inbound, outbound, imports and exports](integration.md)

### schedules

Cron reminders / cleanups — query an entity and act per matching row.

A row's action is `notify`, `generate`, or both - or it is handed to hand-written code, by
[`delegate`](#delegate--a-clock-for-hand-written-code). A schedule that declares both writes the target
record and sends the message per matched row, as one unit; it MUST also declare a
[`generate.unique:`](#the-natural-key---generateunique) key, which gates both halves - a row whose
record already exists is skipped entirely, mail included.

```yaml
schedules:
  - name: staleOrders
    cron: "0 0 9 * * ?"
    entity: Order                                           # add model: <alias> for a cross-model source
    where:
      - { field: orderDate, op: lt, value: CURRENT_DATE }   # eq / ne / gt / ge / lt / le / like
    notify:
      to: ops@example.com
      subject: "Stale order {id} for {customer.name}"
      body: "This order is stale."
      # the full notify block applies here: attach: print to carry the row's document, forEach to fan out
```

The schedule's `entity` may be owned by another model: add `model: <alias>` (an alias declared in [`uses`](relations.md#reuse-dont-redefine--uses)) and the schedule queries the owner's entity — its `where` fields, `map` sources and notify paths are validated against the **owner's** model at generation time, exactly like a cross-model relation. The `generate` target and its `children` accept the same `model:` alias.

A cross-model source may `notify` as well as `generate`, and the block may attach a
[report **this** model declares](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) - the
module that owns a statement report seldom owns the customer it is about, and the schedule then has no
other home. What the owner alone can supply is out of reach: the recipient, the `{placeholder}`s,
`languageFrom`, `fileName` and the `bind` sources are direct fields of the source row.

> **Normative.** On a `schedules[].notify` whose source is cross-model a conforming generator MUST
> reject a `relation.field` hop off the source row, `{recordUrl}`, and `attach: print` /
> `attach: recordPrint` - the row's relations, its route and its document all belong to the owner
> model. The recipient, placeholder and `bind` fields MUST be checked against the owner's model at
> generation, and a source or field the owner does not supply MUST drop that schedule with a warning
> naming the owner, never emit a job that cannot run.

The `generate` variant creates a record through the **target's** own layer (so numbering, status init and calculated fields fire); the target may be cross-model via a `uses:` alias, and it may fan out `children`:

```yaml
schedules:
  - name: monthlyTimesheets
    cron: "0 0 1 1 * ?"
    entity: Employee
    where:
      - { field: status, op: eq, value: ACTIVE }
    generate:
      to: EmployeeTimesheet          # cross-model target via a uses: alias
      unique: [Employee, Period]           # the natural key - a re-run is a no-op
      map: { Employee: id }
      defaults: { Period: now }
      children:
        - to: DayAllocation
          parent: EmployeeTimesheet
          forEach: { days: workingDays }   # one child per working day
          dayField: day
```

`map` copies a value of the queried row; `defaults` sets a constant — `now` means "today", rendered in the **target field's own shape** (a `date` field gets today's date, a `month` field the current `YYYY-MM`, a `week` field the current `YYYY-Www`).

#### Which rows become children — `where`, and a refused child — `onRefused`

An `entity` child may take a `where:`: the conditions a schedule's own `where` carries, read on each
row of the collection, and only the rows that satisfy all of them become children. A condition reads a
field or to-one relation of the collection entity, or one relation hop, `<relation>.<field>`. The
collection, and the entity a hop reaches, may each be owned by another model - the hop reads the
related entity in the model that owns it:

```yaml
      children:
        - to: EmployeeTimesheet
          parent: ProjectTimesheet
          forEach: { entity: EmployeeProjectAssignment, model: projects, match: { Project: id } }
          where:
            - { field: Employee.active, op: eq, value: true }   # the employee is the employees model's
          map: { Employee: Employee }
          onRefused: skip
```

A source row's generation is one unit, so by default one child the target refuses fails the header
and every sibling. `onRefused: skip` on a children entry leaves such a child out instead, and the
header and the other children are still created.

> **Normative.**
> A conforming generator MUST create a child only for a collection row that satisfies every condition
> of the entry's `where`, with the operators and values of a schedule's `where`; a hop condition MUST
> be read on the row the relation points at, in the model that owns that row, and a row whose
> relation is empty MUST NOT satisfy it. It MUST reject `where` on a `days` child, a path longer than
> one hop, and a field or relation the entity it is read on does not have - checked against the
> owning model, for an entity another model owns. A seed name on a field of a collection of the same
> model MUST resolve as in a schedule's `where`.
>
> Under `onRefused: skip`, a child the target refuses through its own rules MUST be left out with
> everything written for it beneath it - its writes and the announcements of them taken back - and
> MUST be logged with the source row's key; the header and the other children MUST still be created.
> A refusal beneath a child whose own entry does not declare `onRefused: skip` MUST leave out the
> nearest child that does, or fail the source row when none does. Any other failure MUST fail the
> source row. A header's totals MUST reflect only the children that were created. `skip` is the only
> value; any other MUST be rejected. Where the data store cannot take back part of a unit of work, a
> refused child MUST fail the source row.

#### Bounding a tick — `batch`

A schedule's tick handles every row its `where` selects. When that selection grows with the data - a
dunning run, recurring documents, a reminder per open document - one tick grows with it, and holds
the scheduler for its whole length. `batch:` bounds the tick:

```yaml
schedules:
  - name: overdue-reminders
    cron: "0 0 8 ? * MON"
    entity: Invoice
    batch: 200                       # at most 200 rows a tick
    where:
      - { field: dueDate, op: lt, value: CURRENT_DATE }
    generate:
      to: Reminder
      unique: [Invoice, Level]       # a row met again is a no-op
      map: { Invoice: id }
    notify: { to: customer.email, subject: "Reminder for invoice {number}", attach: print }
```

A tick handles at most `batch` rows of the selection, in ascending order of the source's key. A tick
that handled a full batch is followed, about a minute later and in the same tenant, by a tick that
handles the next batch after the last key the previous one handled, and so on until a tick selects
fewer rows than `batch`. The rows a pass has handled are still selected (an overdue invoice is still
overdue), which is why a following tick continues after a key rather than selecting the first batch
again. A tick started by the schedule's `cron` always begins a new pass at the first key, so a schedule
that declares `batch:` SHOULD declare a `generate.unique:` key, which makes a row met again a no-op.

> **Normative.**
> `batch` MUST be a positive integer and MUST be refused on a schedule with a `delegate`, which owns
> its own iteration. A conforming generator MUST handle at most `batch` rows in one tick, selected in
> ascending order of the source's key, and MUST continue an unfinished pass with following ticks that
> select after the last key handled, until a tick selects fewer than `batch` rows; a tick of one
> tenant MUST NOT overlap another tick of the same schedule in that tenant. It MUST keep the position
> of a pass durably, per schedule and tenant, so that a restart resumes the pass after the last key
> handled and every instance of the application continues the same pass; two instances MUST NOT
> handle the same batch of one pass. A schedule without `batch` MUST behave as before.

#### The natural key - `generate.unique`

A tick creates once per matching row, and a second run of the same tick is ordinary - a replayed
deploy, the scheduler's misfire recovery, an operator pressing *Run*. `unique:` names the **target**
properties whose values identify one tick's output, so the second run finds the first run's record and
creates nothing:

```yaml
schedules:
  - name: monthly-project-timesheets
    cron: "0 0 2 1 * ?"
    entity: Project
    generate:
      to: ProjectTimesheet
      unique: [Project, period]                 # one project-month per project per period
      map: { Project: id }
      defaults: { period: now }
```

Each term is a field or to-one relation of the target that this same block assigns through `map` or
`defaults`. Pick the terms that identify the *run*, not the source: a schedule's source is a standing
row, so `[Project]` alone would generate the first period and never another.

A target with no period column - a recurring bill or retainer invoice generated from a template, a
plain document with a `date` - keys on **the period of the run** instead:

```yaml
    generate:
      to: PurchaseInvoice
      unique: [Supplier, supplierNumber, { run: month }]   # one bill per template per calendar month
      map: { Supplier: Supplier }
      defaults: { date: now, supplierNumber: "RECURRING - awaiting invoice" }
```

`run:` is `day`, `week`, `month`, `quarter` or `year`. It stores nothing: the guard ranges over the
`date` this block assigns from `now` (`of: <property>` names it when the block assigns more than one),
so a re-run on any day of the period finds what its first day created.

> **Normative.**
> Before a source row's target is constructed, a conforming generator MUST look the target up by the
> key's terms, binding for each property term **the value the target will store** for that row -
> rendered from this block's `map` / `defaults`, in the target field's own shape - and for a `run:`
> term the range of the current period over the named date (`day` is equality on today). A hit MUST
> skip the whole source row, `children` included; the skip MUST be counted and reported in the tick's
> summary as already existing, alongside the rows created and the rows that failed, and MUST NOT be
> reported as an error. A null property value MUST be compared null-safely (as "is null"), so the guard
> still finds the row's own earlier output; when any term binds null the tick MUST log a warning naming
> the term(s) and the source row, since two rows sharing that null collapse to one output under the key.
> A source row's whole generation - the header, its `children` and theirs - MUST be one unit of work,
> so a row refused halfway leaves nothing for the guard to find later; a row's failure MUST be caught,
> counted, logged with the row's key, and MUST NOT stop the rows after it. A child left out under
> [`onRefused: skip`](#which-rows-become-children--where-and-a-refused-child--onrefused) is taken back within that
> unit; the rest of the row is not. The guard is read-then-create
> and need not defend two concurrent ticks; a [`unique`](field-behaviour.md#unique--a-business-key-over-more-than-one-field)
> business key on the target over the same columns remains the durable guarantee.
>
> Each of the following MUST be rejected at generation, naming the schedule and the term: a property
> term this block does not assign through `map` or `defaults` (a term the [`escalate`](#escalate--a-level-chosen-by-days-past-a-date)
> ladder writes counts as assigned); a term that is not a field or to-one relation of a target whose
> model is at hand; a repeated term; a blank entry; an entry naming both a property and a `run:` period;
> a second `run:` term; `of:` on a property term; a `run:` value outside `day`, `week`, `month`,
> `quarter`, `year`; a `run:` term on a block that assigns no `date` property from `now`, or that
> assigns more than one without `of:` naming it, or whose `of:` names a property not so assigned (a
> `month` / `week` typed field is not a candidate - it holds the period and is keyed on as a property
> term); and a key whose only term is a `run:` period, which would identify one target per period for
> the whole schedule. `unique:` on an on-demand [`generates`](generates.md#generates--create-from) MUST be rejected:
> that action's cardinality is its event `mode`. A scheduled `generate` that declares no `unique:` MUST
> keep generating exactly as before, and the generation MUST report an advisory that a second run
> creates another target per matching row; a schedule declaring both `notify` and `generate` MUST
> require it.

#### escalate — a level chosen by days past a date

A reminder that repeats is rarely one wording: it is a first reminder, a second, a final notice, as
the document ages, each sent once. `escalate:` places the queried row on a **ladder** - an entity of
the model, normally a setting entity, whose rows are the levels - by how many whole days have passed
since a date of the row, writes the chosen level onto the generated record, and lets the message
read the level's own fields.

```yaml
schedules:
  - name: overdue-invoice-reminders
    cron: "0 0 8 * * MON"
    entity: SalesInvoice
    where:
      - { field: Status, op: eq, value: OVERDUE }
      - { field: dueOn,  op: lt, value: CURRENT_DATE }
    escalate:
      ladder: ReminderLevel        # the entity whose rows are the levels
      after: daysAfterDue          # integer field of the ladder: the threshold in days
      since: dueOn                 # date field of the queried row the days are counted from
      into: Level                  # to-one relation of the generate target that receives the level
    generate:
      to: PaymentReminder
      unique: [SalesInvoice, Level]   # the level is part of the key: each level goes out once
      map: { SalesInvoice: id }
      defaults: { sentOn: now }
    notify:
      to: contactEmail
      subject: "Invoice {number} - {escalation.name}"
      body: "{escalation.wording}"
      attach: print
```

The level applied is the **highest** ladder row whose `after` threshold the row has met
(`days since >= after`). A row that has met none is left for a later tick - not mailed at the
bottom rung - and the tick reports how many rows were in that state. Because `into` is part of the
[`unique:`](#the-natural-key---generateunique) key, the guard finds the first level's record and not
the second's, which is what advances the row from level to level as it ages. `{escalation.<field>}` in
the subject or body reads one field of the chosen level.

> **Normative.**
> A schedule MAY declare both `notify` and `generate`. One that does MUST declare `generate.unique:`
> and MUST, per matched row, resolve the recipient before writing anything, create the target record
> and send the message inside **one unit of work**, the send last, so that a failed delivery leaves
> no record and the row is completed by a later tick; a row with no recipient MUST leave no record.
> The `unique:` key gates both halves: a row whose record exists MUST be skipped entirely. A
> combined tick MUST report one summary, counting failures per row.
>
> `escalate:` MUST declare all of `ladder`, `after`, `since` and `into`. `ladder` MUST be an entity
> of this model; `after` MUST be an `integer` field of the ladder; `since` MUST be a `date` field of
> the queried entity; `into` MUST be a to-one relation of the generate target whose target is the
> ladder, MUST be a term of `generate.unique:`, and MUST NOT also be assigned by the generate's
> `map` or `defaults`. `escalate` without a `generate` MUST be refused. An escalating schedule's
> queried entity and generate target MUST both be local: a cross-model source or target MUST be
> refused. Days are counted in whole days from the row's `since` value to the day of the firing; the
> level applied MUST be the one with the highest threshold the row has met; a ladder row with no
> threshold takes part in no selection; a row that has met no threshold, or whose `since` value is
> empty, MUST be neither written nor mailed on that tick and MUST be counted. `{escalation.<field>}`
> MUST name one declared field of the ladder - never a path - and MUST be refused on a schedule that
> declares no `escalate:`. Each of these refusals MUST be an authoring error naming the schedule,
> reported before generation.

#### Relative moments — a `where` value offset from now

The archetypal schedule is a **staleness sweep** — rows still provisioning after 30 minutes,
quotations unanswered for 7 days. A `where` value may therefore be a moment **relative to the
firing**: the current-moment token carrying one ISO-8601 duration offset.

```yaml
schedules:
  - name: unansweredQuotations
    cron: "0 0 8 * * ?"
    entity: Quotation
    where:
      - { field: status, op: eq, value: Sent }
      - { field: sentOn, op: lt, value: "CURRENT_DATE-P7D" }
    notify: { to: owner.email, subject: "Quotation {id} has had no answer for a week" }
```

`CURRENT_DATE-P7D` is seven days before today; `CURRENT_TIMESTAMP-PT30M` is thirty minutes ago. The
forward form (`+`) is admitted symmetrically, for "falls due within the next week". This is a moment
vocabulary, not an expression language: exactly one offset on one token — no arithmetic between
fields, no nesting, no further operators. Existing files are unaffected; today's values keep their
meaning exactly.

> **Normative.**
> The value resolves at **each firing** against that run's clock; a conforming generator MUST NOT
> bake the resolved instant into the generated artifact. The comparison happens in the queried
> field's own shape — a date field against a date, a timestamp field against an instant — the rule
> a `now` default already follows. Each of the following MUST be an authoring error reported at
> generation, never a comparison that silently never matches: an offset the token's shape cannot
> carry (`CURRENT_DATE-PT30M` — a date has no time component); an offset that is not a single
> ISO-8601 duration (a bare `-30M`, a second offset); a moment compared with a non-temporal field;
> and a token of the other shape than the field's, offset or not. A field the queried entity does
> not itself declare — a generated audit column, or a field of a cross-model source — is exempt from
> the shape and temporality checks, which are not resolvable there; the token's own shape then
> decides.

#### delegate — a clock for hand-written code

Some work on a clock is neither a message nor a record: a sweep that reads another system and writes
what it found, a poll. The schedule still declares the clock - and, when the work is per record, which
records - and hands the work to a hand-written handler named by `delegate`, the same kind of handler a
[service task's `delegate`](processes.md#service-tasks) names:

```yaml
schedules:
  - name: reviewStateSweep
    cron: "0 */5 * * * ?"
    entity: PurchaseRequest
    where:
      - { field: status, op: eq, value: WAITING }
    delegate: custom.requests.ReviewStateSweep     # called once per matching row

  - name: exchangeRatePoll
    cron: "0 0 6 * * ?"
    delegate: custom.rates.ExchangeRatePoll        # no entity: called once per firing
```

With an `entity` the handler is called once for every row the schedule selects - by the same `where`
conditions and moments, and through the same `model:` alias for a cross-model source, as a `notify` or
`generate` schedule. Without an `entity` it is called once per firing.

The cron of any schedule may name the configuration key it is read from instead, as a notify
recipient may:

```yaml
schedules:
  - name: reviewStateSweep
    cron: "@config:REVIEW_SWEEP_CRON"
    entity: PurchaseRequest
    delegate: custom.requests.ReviewStateSweep
```

> **Normative.** A `delegate` MUST be a qualified name, and it MUST be the schedule's only action: a
> conforming generator MUST reject it combined with `notify`, `generate` or `escalate`, and MUST reject
> `where` on a schedule without `entity`. With an `entity`, the generated job MUST hand each selected
> row to the handler in its own attempt: a row the handler fails on MUST be logged with the row's key
> and counted, and MUST NOT stop the rows after it; the tick MUST report the rows handled and the rows
> that failed. Without an `entity`, the handler MUST be called exactly once per firing. The job MUST
> NOT open a unit of work around a call - the handler decides what commits together. A generator that
> scaffolds a missing handler MUST write it at most once and never overwrite it.
>
> A `cron` beginning with `@config:` names a configuration key, which MUST be read when the job is
> registered, and MUST be used as the deployment wrote it - neither translated nor validated at
> generation. An empty key MUST be rejected at generation; a key that is unset when the job is
> registered MUST leave the job unscheduled and MUST be reported naming the key.
