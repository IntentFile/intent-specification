# The Intent File Specification 1.26 — Expansions and create-from

[Table of contents](README.md) · previous: [Roll-ups, aggregates and settlements](totals.md) · next: [Transitions, postings, reversals and lookups](transitions-and-postings.md)

### expansions — child rows from a date span

Generate one child row per day / week / month of a span on the parent:

```yaml
expansions:
  - name: installments
    from: Loan
    into: LoanInstallment
    unit: month                                       # day (default) | week | month
    between: { start: startDate, end: endDate }
    map: { dueDate: period }
    spread: { total: principal, into: amount, round: 2 }   # last row absorbs the remainder
    count: periods
```

A span change is **reconciled** against the rows that exist rather than rebuilt: the periods that are
missing are added, the rows whose period the span no longer covers are deleted, and the rows it still
covers are kept — the same rows, with the same identifiers, and with whatever was edited on them.
Never mix hand-entered rows into an expanded child: the expansion owns the set, so a row on a period
the span does not cover is deleted as stale, and a second row on a covered period as a duplicate.

> **Normative.**
> A generator MUST apply a span change to the generated child set as a diff: it MUST create a row for
> each period the new span covers that has none, MUST delete each row whose period the new span does
> not cover, and MUST NOT delete or recreate a row whose period the new span still covers. Where
> `spread` is declared, it MUST recompute a kept row's share for the new row count. A reconciliation
> that resolves to the set already present MUST write nothing.
>
> The rule exists because the reconciliation's individual writes are not one atomic step: an
> implementation that deletes the whole set before recreating it destroys committed rows whenever the
> recreation is interrupted, whereas a diff leaves the set incomplete at worst — repaired by the next
> reconciliation, which resolves duplicate rows on one period down to one.

> **Normative.** Deleting the master removes the rows the expansion generated for it. Only rows
> selected by the expansion's own back-reference are removed, and each is removed through the child's
> layer, so the child's delete event fires for every row and anything reacting to a deleted child
> reacts exactly as it would for a hand-deleted one. The removal is idempotent.

### generates — create-from

One-click "create a document from this document":

```yaml
generates:
  - name: invoice-from-timesheet
    from: ProjectTimesheet
    to: SalesInvoice
    uses: sales                       # model alias when the target is cross-model
    map: { Customer: Customer }
    defaults: { InvoiceDate: now }
    items: { from: ProjectTimesheetItem, to: SalesInvoiceItem, map: { Description: Description } }
    sourceStatus: 3                   # optional: flip the source's status after the target is created
```

Adds a button on the source view; the clone saves through the target's own layer, so numbering, status init and calculated fields fire. `map` copies a source value; `defaults` sets a constant — `now` means "today", rendered in the **target field's own shape** (a `date` field gets today's date, a `month` field the current `YYYY-MM`, a `week` field the current `YYYY-Www`). An optional `sourceStatus` flips the source record's status once the target exists.

A create-from MAY declare [`primary: true`](forms-and-actions.md#actions--custom-buttons), with the effect it has on an
action: while the entry applies to the record, it is the record's filled button.

A create-from may declare the source statuses it may run from:

```yaml
generates:
  - name: invoice-from-proforma
    from: ProformaInvoice
    to: SalesInvoice
    forEntity: ProformaInvoice
    fromStatus: [CONFIRMED]           # the statuses the source may stand in
    sourceStatus: INVOICED            # where the source lands once the invoice exists
    map: { Customer: Customer, ProformaInvoice: id }
```

> **Normative.**
> A create-from declaring `fromStatus` is refused when the source record does not stand in one of the listed statuses; the refusal names the action and the source's current status, and is decided before anything is created. A per-record action is not offered on a record its guard would refuse, and the refusal on the action's own endpoint remains the enforcement. A create-from that declares `sourceStatus` and no `fromStatus` is guarded against exactly that status, since a source standing where the completion hook put it has already been generated from; a create-from declaring neither is unguarded. `fromStatus` guards an invocation by a user: on a create-from that contributes no button it is an authoring error, as it is on an action scoped to the whole view, on a source declaring no entity-status relation, and when it lists the `sourceStatus` the action itself writes. The status guard MUST be decided against the source as it stands when the target is created: two concurrent invocations on one source MUST NOT both pass a guard that only one of them could pass alone.

A create-from may also be guarded by the source's own values:

```yaml
generates:
  - name: invoice-from-template
    from: InvoiceTemplate
    to: SalesInvoice
    forEntity: InvoiceTemplate
    when: "active == true"            # a condition over the source record
    whenMessage: "Activate the template first"
```

> **Normative.**
> A create-from declaring `when` is refused, with its `whenMessage`, when the condition does not hold
> on the source record; the condition is read in the vocabulary of a `forbidWhen` check over the
> record's own fields and to-one relations (a comparison, or a list of comparisons that MUST all
> hold), and the refusal is decided before anything is created, against the source as it stands when
> the target is created. A per-record action is not offered on a record for which the condition does
> not hold, and the refusal on the action's own endpoint remains the enforcement. `when` and
> `fromStatus` both apply when both are declared. `when` without `whenMessage`, `whenMessage` without
> `when`, a comparison that does not read against the source, and `when` on a create-from that
> contributes no button, on an action scoped to the whole view or on a scheduled generation are
> authoring errors.

`items` has two mutually-exclusive shapes. As an **object** (above) it **mirrors** each source child row 1:1. As a **list** it builds **computed** synthetic lines whose cells are expressions over the **source** record — use it when a create-from must produce a computed line (e.g. one invoice line carrying a period's rolled-up total) rather than a 1:1 clone. The target's line-items child is resolved automatically (it is never named):

```yaml
    items:                                 # computed synthetic lines over the SOURCE record
      - name: "Services for {period}"      # string: {field} interpolation (or a source-field copy / literal)
        quantity: 1                        # numeric: an arithmetic expression over the source, rounded to
        price: BillableAmount              #   the target field's scale (a bare literal is a trivial one)
        when: "BillableAmount != 0"        # optional guard: the posting row-guard grammar
```

A **numeric** cell is an arithmetic expression evaluated the same way as a calculated field or a posting item amount (source identifiers are the field names; a null reads as 0); a **string** cell interpolates `{field}` placeholders, copies a bare source property, or is a plain literal; a **to-one relation** cell copies the source foreign key; a `when` cell guards the whole line. A computed line's `when` is the [posting row guard](transitions-and-postings.md#postings--source-document-to-ledger), with its grammar and its authoring errors, the create-from named in place of the posting. The list form is not available on a scheduled generate. A string cell that interpolates is a text the create-from writes into the record, and is written in the application's language as [a posting's text](transitions-and-postings.md#postings--source-document-to-ledger) is.

#### Which source rows become lines — `items.where` / `items.refuse`

The mirror form of `items` may carry a rule over the source rows, in the shape a schedule's `where`
already uses, and optionally an authored refusal:

```yaml
    items:
      from: EmployeeTimesheet
      to: SalesInvoiceItem
      where:
        - { field: Status,     op: eq, value: APPROVED }   # only approved member timesheets
        - { field: totalHours, op: gt, value: 0 }          # an empty one is not a line
      refuse: "Member timesheet is not approved"           # optional: an unqualified row stops the generation
      map: { name: employeeName, quantity: totalHours, price: rate }
```

- `where` — a list of conditions, every one of which must hold for a source row to become a target
  line. `field` names a field or a to-one relation of the items `from` entity; `op` is one of `eq`,
  `ne`, `gt`, `ge`, `lt`, `le`, `like`; `value` is a literal, a status reference, or a moment
  (`CURRENT_DATE`, `CURRENT_TIMESTAMP-PT30M`) resolved against the clock of the run that generates.
- `refuse` — optional. Without it a row that fails the rule is simply not a line. With it an
  unqualified row refuses the whole generation with the authored message, which identifies the
  rows that failed.

A rule that qualifies no row at all refuses the generation either way, naming the source: a
document of no lines is not the document that was asked for. An `items` block with no `where`
behaves as before — every source row is a line. An absent value is not a match, so `gt 0` excludes
a row whose field is empty; `value: null` under `eq` / `ne` tests for the absent value itself, as in a
[roll-up's `where`](totals.md#rollups--denormalised-parent-totals).

> **Normative.** A conforming generator MUST create a target line only for a source row on which
> every `where` condition holds. Without `refuse`, an unqualified row MUST be skipped. With
> `refuse`, an unqualified row MUST refuse the whole generation with the authored message, naming
> the rows that failed; a rule that qualifies no row MUST refuse the generation, naming the source,
> whether or not `refuse` is given. Both refusals MUST be decided before the target header is
> built — a refused generation creates nothing, consumes no document number, records no trail
> entry, and leaves the source, including any completion hook on it, exactly as it was. Moments
> MUST resolve at each run of the generation, never be baked into the generated artefact, and MUST
> match the compared field's shape (a date field takes `CURRENT_DATE` and a date-only offset, a
> timestamp field `CURRENT_TIMESTAMP`); a moment against a non-temporal field is refused. A
> condition on the source item's own status relation MAY name the status by its seeded name, which
> is resolved on the ITEM's nomenclature, never the document header's; a value no status can equal
> — a misspelled name, a blank, a moment — MUST be reported by name rather than rendered into a
> rule that matches nothing. When the items source is owned by another model, a status MUST be
> referenced by its numeric seed id; a name MUST be refused, naming the relation and the owner
> model. Each of the following MUST be reported as an authoring error at generation: `refuse`
> without `where`; a `field` the `from` entity does not declare; and `where` or `refuse` on the
> computed (list) form of `items`, which has no source rows to select from and guards its lines
> with its own `when` cell. The same status-name resolution and the same refusal of an
> unresolvable status value apply to a [schedule's `where`](schedules.md#schedules), the construct this rule is
> modelled on. Every refusal of a generation - the authored `refuse` message included - MUST be resolved
> for the reader's language like a check message, naming the action and the entities by their
> translated labels, and MUST carry its translation key; a required `prompt` input left empty MUST be
> refused as the value of that one field is.

> **Normative.** A refusal of a create-from or of its undo that names a record MUST name it by its
> label - the field references to its entity are labelled by, a document's number where the entity
> declares one - and MAY name it by its key only where the entity has no such field or the record
> holds no value in it.

#### Consumed rows — `items.backLink`

The mirror form of `items` MAY name a to-one relation of the items `from` entity to the target. Each
source row that becomes a line is then marked with the created target, and a marked row does not
become a line again:

```yaml
    items:
      from: ExpenseClaimItem
      to: InvoiceItem
      where:
        - { field: billable, op: eq, value: true }
      backLink: BilledInvoice           # a to-one of ExpenseClaimItem to Invoice
      map: { name: description, amount: amount, ExpenseClaimItem: id }   # the row this line carries
```

A row stays consumed only while a line carries it. What deleting the generated document does to
the marks is the relation's `whenTargetDeleted`, and deleting one line does the same to the one row
the line carries: `nullify` frees the row for the next generation, and `restrict` refuses the delete
while a row is marked. A `cascade` or `keep` mark is left to the document's delete.

> **Normative.** A conforming generator MUST set the `backLink` relation of every source row that
> becomes a target line to the created target, in the same unit of work as the target and its
> lines; a refused generation MUST leave every row unmarked. A source row whose `backLink` holds a
> value MUST NOT become a line and MUST NOT be counted as unqualified by `refuse`. A generation that
> finds no unmarked row satisfying `where` MUST be refused as a rule that qualifies no row is.
> Concurrent generations from the same source MUST NOT both select the same unmarked row. The mark
> MUST be written regardless of the row's user-facing immutability. When the items `from` entity
> belongs to the create-from's own model, deleting a line MUST apply the `backLink` relation's
> `whenTargetDeleted` to the row whose key the line carries, when that row is marked with the line's
> document, in the same unit of work as the delete: `nullify` MUST clear the mark, and `restrict`
> MUST refuse the delete. Each of the following MUST be reported as an authoring error: a `backLink`
> that is not a non-composition `manyToOne` or `oneToOne` of the items `from` entity to the
> create-from's `to` entity in the model its `uses` names; a `backLink` whose items `map` copies the
> key of an items `from` entity of the create-from's own model onto no line property; and `backLink`
> on items read from a report.

#### Lines read from a report — `items.fromReport` and `undo`

A create-from's lines MAY be read from a report instead of the source's child rows. A year close
books the ledger's own balances - one closing entry with a line per result account, taking its year
balance off it, and the opposite on the account it closes into - and every one of those numbers is a
row of a `kind: balance` report:

```yaml
generates:
  - name: closeYear
    from: FiscalYear
    to: Journal
    map: { Year: id, date: endDate }         # the source key onto the target: required
    items:
      fromReport: YearBalance                # a kind: balance report
      parameters: { fromDate: startDate, toDate: endDate }
      to: JournalLine
      where:
        - { field: Account.ClosingAccount, op: ne, value: null }
      map: { Account: Account.id, debit: closingCredit, credit: closingDebit }
      counter: { Account: Account.ClosingAccount, debit: closingDebit, credit: closingCredit }
    undo: reverse
```

A column is named by a report dimension (`Account.id`) or by one of the six balance amounts:
`openingDebit`, `openingCredit`, `debit`, `credit`, `closingDebit`, `closingCredit`. Three more
amounts read the closing balance as one number: `closingBalance` (closing debit minus closing
credit), `closingNetDebit` and `closingNetCredit` (that difference on the side it stands on, zero on
the other). `parameters` binds report parameters to properties of the source record, and binds `fromDate` and `toDate`.
`where` takes `{ field, op, value }` conditions over the columns; `value: null` with `eq` or `ne`
asks whether the cell is empty. `counter` declares the counter line: the rows whose counter cells
other than the amounts are equal share one counter line carrying the sum of their amounts.
`undo: reverse` adds an undo action on the source that books the target's
[reversal](transitions-and-postings.md#reversals--a-posted-documents-negated-twin). Once the reversal stands, the closed
document is history and the source may be run again - the year is reopened by the booking an
accountant would make by hand. A reversal that should land in the closed year declares no date
default, so the twin keeps the original's date.

> **Normative.**
> `items.fromReport` MUST name a `kind: balance` report that declares no `correspondence`, and MUST
> NOT be combined with `items.from`, `items.refuse`, an `event:` trigger, or a source or target owned
> by another model. The target's `map` MUST copy the source's key onto the target; a file without it
> MUST be reported as an authoring error, as MUST an unbound `fromDate` or `toDate`, an unknown
> column, an amount mapped into a property that is not a decimal, a dimension mapped into a decimal
> property, and an ordering operator against `null`. The report MUST be run with the values the
> source record holds for the bound properties; a record holding no value for one MUST refuse the
> run, and the report MUST NOT be read with its default window instead. Each row satisfying every
> `where` condition MUST become one line. An amount MUST be written as the exact decimal its
> property holds; a value that would need rounding MUST refuse the run. Rows whose counter cells
> other than the amounts are equal MUST share one counter line whose amounts are their sums. A run in
> which no row qualifies MUST be refused. Every refusal MUST be decided before the target is
> written, so that a refused run writes nothing.
>
> A run MUST be refused while a target back-referencing the source is live: not retired by its
> lifecycle stage, and not reversed by a reversal standing in the status the reversal is offered
> from. Two concurrent runs for one source MUST NOT both succeed. `undo: reverse` requires a
> `reversals:` entry on the target that declares `backLink`; a file without one MUST be reported as
> an authoring error. The undo action MUST book that reversal against the live back-referencing
> target, and MUST refuse a target already reversed, a target not standing in the reversal's `when`
> status, and a source with no live target. `undo: delete` in items mode MUST be reported as an
> authoring error. The derived columns `closingBalance`, `closingNetDebit` and `closingNetCredit`
> MUST be computed exactly from the closing debit and credit. A create-from declaring none of
> `fromReport`, `items.fromReport` and `undo` MUST generate byte-identical output.

##### One record per report row — `fromReport` and `undo: delete`

Next year's opening balances are one record per balance-sheet account - and, where the account keeps
a subledger, per counterparty and open document - carrying its closing balance. Without a header, a
`fromReport` on the generation itself makes every qualifying row one record of its own:

```yaml
generates:
  - name: openingBalances
    from: FiscalYear
    to: OpeningBalance
    fromReport: YearBalance
    parameters: { fromDate: startDate, toDate: endDate }
    where:
      - { field: Account.ClosingAccount, op: eq, value: null }
      - { field: closingBalance, op: ne, value: 0 }
    backReference: Year
    map: { Account: Account.id, Partner: Partner.id, Document: Document.id,
           debit: closingNetDebit, credit: closingNetCredit }
    undo: delete
```

`parameters` and `where` read the report as in items mode. `map` reads the report's columns, as
`items.map` does, and `defaults` sets literals; `backReference` names the record's relation to the
source - written on every record, never mapped. `undo: delete` adds an undo action on the source.
A settled document nets to nothing - its closing debit and credit are equal - so
`closingBalance ne 0` leaves it out, and the net columns carry each open one forward on the side it
stands on.

> **Normative.** `backReference` MUST name a to-one relation of the target to the source, MUST NOT
> be mapped, and every generated record MUST carry the source in it. The report MUST be run with the
> source record's values as in items mode; each qualifying row MUST become one record, its amounts
> written as the exact decimal their properties hold, or the run refused. A refusal of a cell MUST
> name its column by the label the report shows for it, in the language of the refused request -
> never by the column's alias or identifier. The records of one run MUST be written as one unit,
> every refusal decided before the first is written, and a run in which no row qualifies MUST be
> refused. A run MUST be refused while any record of the target back-references the source; two
> concurrent runs for one source MUST NOT both succeed. `undo: delete` MUST delete, as one unit and
> through the target's own rules, exactly the records that back-reference the source, and MUST
> refuse when there is none. `fromReport` MUST NOT be combined with `items`, `prompt`, `link`,
> `sourceStatus`, an `event:` trigger, or a source or target owned by another model, and
> `undo: reverse` in rows mode MUST be reported as an authoring error.

#### Prompted input — `prompt:`

A generates action MAY declare `prompt:` — a small input form shown before the target is created, for the values the source cannot derive. The canonical case is manual payment allocation on an issued invoice: which payment, and how much (an allocation is often partial). It is also the sanctioned way to create a child record on an **immutable** document — the document's panels are read-only by design, while per-record action buttons are not gated on mutability (the same affordance that lets Void work on an issued document).

```yaml
generates:
  - name: allocate-payment
    from: SalesInvoice
    to: SalesInvoiceCustomerPayment  # a composition child of forEntity
    label: Allocate Payment
    map:
      SalesInvoice: id               # the clicked record becomes the child's master FK
      Customer: Customer             # derived values stay mapped — prompt only what cannot be derived
    prompt:
      - { field: CustomerPayment, required: true }   # a to-one relation of the target → a dropdown
      - { field: amount, required: true }            # a field of the target → a typed input
```

- Each entry names a **field or to-one relation of the target** entity. Controls are typed from the target's own definitions, and the target's `dependsOn:` declarations apply unchanged in the dialog — the cascade narrowing and value defaults are authored once, on the target.
- `required: true` MUST be enforced both in the dialog and by the generated endpoint (a missing required input fails the request before anything is written).
- A property MUST NOT be both prompted and mapped/defaulted — every target value has exactly one writer. Prompted values are applied after `map`/`defaults`.
- Constraints: the action's scope MUST be `entity`; a `timestamp` field MUST NOT be prompted. The
  target MAY be any entity - a composition child of `forEntity`, a standalone entity, or an entity
  another model owns (`uses:`); each control is typed from the target's own definitions, a to-one
  as a picker over its target, and for a target another model owns the prompted properties are
  checked against the owning model at generation.
- The create goes through the target's ordinary write layer, so its `-created` event, roll-ups and validations fire unchanged.

> **Normative.** A prompt answer that is not of its field's type - text that is no number for a
> number field, a fraction for a whole number or a to-one's key, a value that is no ISO date for a
> date, an object or a list for any field - MUST be refused with a validation error naming that
> input, before anything is written.

- **`default:`** names a property of the **source** record whose type matches the prompted field's.
  The dialog pre-fills the input from the clicked record, and an input left empty takes the source's
  value; an explicit value wins.

> **Normative.** A prompt entry's `default` MUST be applied by the generated endpoint as well as by
> the dialog: an input the request leaves empty MUST take the source record's value of the named
> property, and `required` MUST be enforced after that assignment, so a request that sends no value
> for a defaulted input is not refused for it. A value the request carries MUST win over the default.

#### The dialog says what the action does

A create-from's dialog MAY say what the action does, caption its run button and explain its inputs,
with the keys a [calling action's dialog](forms-and-actions.md#the-dialog-says-what-it-acts-on) has:

```yaml
generates:
  - name: record-callback
    from: Ticket
    to: Callback
    label: Record Callback
    description: "Records that {Customer} was called back about ticket {number}. No e-mail is sent."
    submit: Record
    map: { Ticket: id }
    prompt:
      - { field: outcome, required: true, help: "What the customer said, in a sentence." }
```

- `description:` is one paragraph under the dialog's title, in the input form of a prompted
  create-from and in the confirmation of one without a prompt. It MAY name properties of the record
  the button was pressed on as `{property}`: a field, a to-one relation (shown by its target's
  display text), the name a `label:` generates, or a collection path the entity's `list:` shows.
- `submit:` is the caption of the dialog's run button.
- `help:` on a prompt entry is one line under that input's control.

> **Normative.** A `{property}` in `description` MUST name a property of the entity whose view shows
> the button, and MUST be reported as an authoring error when it names none, when the action has
> `scope: page`, and when the source is owned by another model. `description`, `submit` and a prompt
> entry's `help` MUST be reported as authoring errors on a create-from declaring `button: false`,
> and `help` MUST be reported on a transition's prompt entry. A conforming generator MUST show the
> description in both dialogs with each placeholder replaced by the record's value - a to-one by its
> target's display text, a property the record does not carry by nothing - and MUST show `submit` as
> the run button's caption and `help` under its input. Where the generator makes an action's label
> translatable, the three texts MUST be translatable the same way, and so MUST a calling action's
> `confirm`, `description`, `submit` and `success`, each of its prompt inputs' caption and `help`,
> and its options' captions and help lines. The keys MUST NOT change the request the dialog sends or
> what the create-from writes, and a create-from declaring none of them MUST generate exactly as
> before.

#### A link row — `link:`

A create-from MAY declare `link:` - one row of a composition child of the **source**, written
between the source and the target the create-from has just created. The canonical case is recording
a payment from the invoice it pays: the payment is the target, and the allocation that ties it to the
invoice is the link row.

```yaml
generates:
  - name: record-payment
    from: SalesInvoice
    to: CustomerPayment
    uses: customer-payments
    map: { Customer: Customer, Currency: Currency }
    prompt:
      - { field: amount, required: true, default: balance }
    link:
      entity: SalesInvoiceCustomerPayment      # a composition child of the source
      map: { amount: amount }                  # link field <- created target's field
      # relation: CustomerPayment              # names the to-one to the target when there are several
```

The link row's composition relation is set to the source, its to-one to the target to the created
target's key, and `map` copies values from the created target onto it. The target is the
create-from's `to`, so the link declares no target of its own; `relation:` only says which to-one of
the link entity points at it when more than one does.

> **Normative.** A conforming generator MUST write the link row after the target and its lines,
> inside the same unit of work, through the link entity's own write path, so that the guards that
> path enforces apply to it. A refused link row MUST take the target back with it - nothing the
> create-from wrote remains - and the caller MUST receive a validation failure. Events of the unit
> MUST dispatch only after the unit commits, so that a reaction to the target's create observes the
> link row. A row check decided only at an entity's own endpoint is not part of its write path and
> does not guard the link row.
>
> Each of the following MUST be reported as an authoring error: a `link.entity` that is not a local
> entity declaring a composition to-one to `from`; a link entity declaring no to-one to `to`, or more
> than one without `relation:` naming which; a `link.map` between fields of different types; and
> `link` on a create-from whose source another model owns.

#### Event-driven creation — `event:`

A create-from MAY declare an `event:` instead of relying on the button — the follow-up document is minted the moment the source reaches a state, with nobody clicking. The canonical case is a document that arrives from the outside and is completed by an earlier step: a fine ingested by a webhook, whose responsible person is identified by a transition, must produce a declaration document from the fine and that person.

```yaml
generates:
  - name: declaration-from-fine
    from: Fine
    to: Declaration
    event: { onTransition: Fine, when: "Status == IDENTIFIED" }   # or { onCreate: Fine }
    map:
      Fine: id                       # REQUIRED with an event — the back-reference, i.e. the guard
      Vehicle: Vehicle
    defaults: { declaredAt: now }
    items:                           # a whole document — header AND items
      - { name: "Fine {number}", amount: Amount }
```

**Normative.** Exactly one trigger MUST be declared: `onTransition` (a status write — a `when: "<StatusRelation> == <status>"` guard is mandatory, the status named or numbered) or `onCreate` (the source's insert — the guard is optional, for a source with no status lifecycle). The entity named there MUST be the entity `from:` declares; the owning model is never repeated (`fromUses:` declares it). The guard MUST be evaluated against the source as re-read at delivery, not against the event payload, which is as-of the event and lacks anything a later step wrote.

The `when:` guard of an `onTransition` create-from MAY be a list: the mandatory status comparison plus
any number of `<StringField> ==|!= <literal>` comparisons over the source's own string fields, the
literal quoted or a bare word. A source whose status converges from an automatic path and a manual one
keeps the bare status guard on the document that must exist once regardless of path, and adds the
trace comparison only on the rules that record how the status was reached:

```yaml
generates:
  - name: log-driver-identified
    from: Fine
    to: FineLog
    event:
      onTransition: Fine
      mode: append
      when:
        - "Status == DRIVER_IDENTIFIED"
        - "resolution == found"        # the lookup's `outcome:` trace field
    map: { Fine: id }
```

> **Normative.**
> On an `onTransition` create-from a list guard MUST contain exactly one status comparison, an
> equality by seeded name or id; a list without it, or with a second numeric comparison, MUST be
> rejected. Every other element MUST compare one of the source's own `string` / `text` fields with a
> literal; a comparison against a field of another type, or against a property the source does not
> carry, MUST be rejected. The same property guarded twice MUST be rejected. All comparisons are
> evaluated against the source as re-read at delivery, as the single guard is. A generator SHOULD
> report - not reject - a literal comparison against a field a user can edit (one not `readOnly`),
> since an edit then changes which automations fire; a field the platform writes, such as a
> [lookup's `outcome:`](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) target, warrants
> no report.

An event-driven create-from binds to **either axis** of the event vocabulary: the source's own
lifecycle (`onTransition` / `onCreate`) or a **process step** — `onStepReached` /
`onStepCompleted: { process, step }`, the same binding notifications, integrations and departures
declare. A step-bound create-from expresses a follow-up document that belongs to a moment in a flow
rather than to a status write.

```yaml
generates:
  - name: log-activation
    from: Claim
    to: LogEntry
    event: { onStepCompleted: { process: ClaimApproval, step: activate }, mode: append }
    map: { Claim: id, amount: amount }
    defaults: { step: "activate", date: now }
```

**Normative.** A step binding MUST name an
existing process that declares a `trigger`, and an existing step that occupies a moment in the flow
(a user task or a service task). The process's trigger entity MUST be the entity `from:` declares —
a step event is about the record its process runs on, and that record is the one the create-from
reads. A step binding whose source is owned by another model MUST be rejected: a process and its
steps belong to the model that declares them. On the step axis the `when:` guard is optional; the
step is the moment.

**Normative.** An event-driven create-from is **at-most-once**: `map` MUST copy the source's primary key onto a to-one relation of the target back to the source, and the generated creation MUST return the already existing target instead of creating a second one. A file declaring an `event` without that back-reference MUST be rejected — a redelivery would otherwise mint a duplicate document. A create-from with no `event` carries no such guard: producing several targets from one source by clicking twice is a legitimate manual act.

The `event` map MAY declare **`mode:`** — the cardinality of the trigger.

**Normative.** `mode` is `once` or `append`; any other value MUST be rejected rather than read as
the default. The default is `once`, which is the at-most-once behaviour above. Under `append` no
existing-target lookup is performed and every delivered event MUST create another target row. The
back-reference `map` entry is REQUIRED in both cardinalities — the dedup key under `once`, the
created row's provenance under `append`. `mode` declared without a trigger MUST be rejected.

`mode: append` is the **absence** of a guard, not a state-aware one: event delivery is at-least-once,
so a redelivery appends a duplicate row, and a replacement for a target that was voided is not what
this cardinality expresses. Anything that must exist at most once per source keeps `mode: once`.

##### A retired target stops blocking its source

What a status **means** is declared once, where the nomenclature is seeded — the
[`stage:`](data-and-naming.md#stage--what-a-status-means-to-the-lifecycle) classification a report's `scope:` resolves
through. The at-most-once guard reads the same classification, so "void and reissue" — a document
retired while keeping its number, and a fresh one raised — is expressible without a second vocabulary
for "this row no longer counts".

**Normative.**
The at-most-once guard of an event-driven create-from MUST be satisfied only by an existing target
that is **not retired**. A target is retired when its `function: EntityStatus` value is a seed row
classified `cancelled` or `void`.
A retired target MUST be left as it is — superseding creates a new record and never edits, deletes or
re-points the retired one, both of which remain readable.
When the target carries no `function: EntityStatus` relation, or its nomenclature carries no `stage:`
classification, the guard MUST remain satisfied by existence alone — the behaviour of a file that
predates this rule is unchanged.
A generator MUST report a warning when an event-driven create-from's target carries a lifecycle whose
nomenclature is unclassified: that is the case where the guard reads as state-aware and is not.
A file that adopts no `stage:` classification MUST regenerate byte-identical output.

A redelivered event finds the live target it created and returns it; only a retired one is stepped
over. Several retired targets may accumulate over repeated void-and-reissue cycles; the guard is
satisfied by the non-retired one, of which there is at most one at any time. A `draft` target does
not retire — it is a document in progress, not a withdrawn one. A target owned by another
model is classified in its owner model, and the guard reads that classification as it reads a
local one.

**Normative.** Declaring an `event` drops the button unless `button: true` is declared as well; `button: false` without an `event` MUST be rejected (the action would have no trigger at all). When both triggers are declared they MUST share one creation path, and therefore one at-most-once guard.

`sourceStatus:` composes unchanged: the flip happens once the target exists, and cannot re-trigger the create-from because the guard has already claimed the source.

##### A declared reopen — `sourceStatusOnRetire`

The completion hook has an **inverse**: where the source returns when the target it produced is
retired. Without it, an event-only rule with a completion hook has no reissue path — the retired
target stops blocking, but the source stands at the post-generation status, no lifecycle edge takes
it back through the trigger's guard, and no qualifying event is ever published again.

```yaml
generates:
  - name: invoice-from-proforma
    from: Proforma
    to: Invoice
    event: { onTransition: Proforma, when: "Status == APPROVED" }
    map: { Proforma: id }
    sourceStatus: INVOICED           # forward: the proforma is done once the invoice exists
    sourceStatusOnRetire: APPROVED   # back: voiding the invoice returns it - and the trigger re-fires
```

Retiring the invoice returns the proforma to APPROVED. That is a real transition of the source, so it
is announced on the source's transition channel like any other, the ordinary trigger re-fires, the
at-most-once guard steps over the retired invoice, and the replacement is minted — **the reissue is
the ordinary path**, assembled from rules already stated, not a second creation route. Returning to a
status a **person** must act on makes a reissue reviewable rather than immediate: the reopen only
announces the transition; the trigger's own guard decides whether anything follows.

**Normative.**
A create-from MAY declare `sourceStatusOnRetire`, the status its SOURCE returns to when a target
generated by that rule becomes retired.
It MUST be rejected unless the rule also declares `sourceStatus`, of which it is the inverse, and it
MUST name a different status - a write that leaves the status where it stands is not a transition and
announces nothing.
It MUST be rejected on a rule that declares neither an `event` nor a `sourceStatus`: such a rule
keeps no guard and no hook, so nothing blocks a replacement and the button is itself the reissue.
On a rule with a `sourceStatus` and no `event`, "no target still satisfies the guard" MUST be read
as "no live target of the rule still references the source", and the return MUST be made under the
same conditions as for an event-driven rule - the completion hook blocks the button exactly as the
guard blocks the trigger, and the declared inverse is the same move back.
It MUST be rejected on an appending rule: such a rule keeps no at-most-once guard, so no slot is ever
consumed for a retired target to free.
It MUST be rejected when the target's retirement cannot be recognised: when the target carries no
`function: EntityStatus` relation, or when its nomenclature carries no `cancelled` or `void`
`stage:` classification.
When a target generated by the rule becomes retired, the source still stands at the rule's
`sourceStatus`, and no target of that source still satisfies the at-most-once guard, the source MUST be
moved to `sourceStatusOnRetire`, and that move MUST be announced on the source's transition channel -
the same channel every other routed status write uses, so a trigger bound to it observes the reopen
exactly as it observes a transition somebody performed. When a target of that source still satisfies
the guard, nothing MUST happen: a creation would hand that target back rather than mint a replacement,
so returning the source would leave it re-opened with a target that still counts against it.
A target generated by the rule that is deleted MUST be treated as retired: when the source still
stands at the rule's `sourceStatus` and no other target of that source still satisfies the guard,
the source MUST be moved to `sourceStatusOnRetire` and the move announced as for a retirement, in
the same unit of work as the delete; a delete that is refused MUST leave the source unchanged.
Only the status MUST be written; no other value of the source may change, and the retired target MUST
be left exactly as it is.
When the source does NOT stand at that status, nothing MUST happen.
The move is a transition, so where the source declares a lifecycle graph the edge from `sourceStatus`
to `sourceStatusOnRetire` MUST be declared - that is where the source stands when the retirement
arrives.
A file that declares no `sourceStatusOnRetire` MUST regenerate byte-identical output.

A target may belong to another model. Its nomenclature is seeded and classified there, and the
reopen reads that classification:

```yaml
generates:
  - name: invoice-from-milestone
    from: Milestone
    to: SalesInvoice
    uses: sales-invoices
    map: { reference: number, milestone: id }
    sourceStatus: INVOICED
    sourceStatusOnRetire: REACHED
```

> **Normative.**
> When the target of a create-from belongs to another model, a generator MUST resolve whether a
> status retires it from the owner model's `stage:` classification of the target's nomenclature,
> and MUST reject a `sourceStatusOnRetire` whose owner target carries no `function: EntityStatus`
> relation or whose owner classifies no seed row `cancelled` or `void`. The reopen MUST be produced
> on the side of the source's model, which already depends on the owner; the owner model MUST NOT
> be required to declare anything about it. The source MUST be moved only after the target's
> retirement has taken effect: a retirement that is refused MUST leave the source unchanged. The
> at-most-once guard of an event-driven create-from over such a target MUST read the same
> classification.

A deleted target returns the source as a retired one does: a draft deleted is the document that
never existed, and `sourceStatusOnRetire` names where the source stood before it. Without the key,
neither a retirement nor a delete moves the source.

The reopen is idempotent by state, not by a marker: the source stands at `sourceStatus` and no target
of it still counts — the second condition is what closes at-least-once redelivery, and it equally
disposes of the retirement of an older target from a previous cycle. A source that has since travelled
further down its own lifecycle is not overruled. Several rules on one source each return it to their
own status and each acts only from their own `sourceStatus`, so they cannot fight over it.

Prefer this over [`posts`](transitions-and-postings.md#posts--derived-rows-on-an-event) when the result is a document with line items — `posts` emits flat mapped rows and cannot reference the freshly created header. Prefer it over a button plus a [`wait`](processes.md#wait--park-the-process-on-a-data-event) step when the step is really waiting for a person to remember to click: an unclicked record parks its process instance indefinitely.
