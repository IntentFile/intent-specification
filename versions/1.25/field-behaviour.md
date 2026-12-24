# The Intent File Specification 1.25 — Visibility, keys, defaults, calculated fields, numbering and sharing

[Table of contents](README.md) · previous: [Entities and fields](fields.md) · next: [Checks](checks.md)

### Role-scoped field visibility — `visibleTo`

A field is normally as visible as its entity. `visibleTo` narrows one field to the callers holding
**any one** of the listed roles — the salary on an employee, the cost price on an order line, the
credit limit on a customer — without splitting the record into a satellite entity:

```yaml
permissions:
  - { role: Payroll }
  - { role: Administrator }

entities:
  - name: Employee
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: name,      type: string,  required: true }
      - { name: dailyRate, type: decimal, visibleTo: [Payroll, Administrator] }
```

Absent (the default), nothing changes: the field is visible to every caller who may read the
entity. The inverse spelling (`hiddenFor:`) is deliberately not part of the format — a deny-list
fails open (a role added later, or misspelled, would see the value); an allow-list fails closed.

> **Normative.**
> A conforming generator MUST enforce the list where the data leaves the server, never only in the
> presentation layer. On a **read**, the property is absent (or null) in every response of every
> generated surface — the main one and the scoped ones — unless the caller holds one of the roles;
> owning the record, or being the partner it belongs to, grants nothing. On a **write**, a create
> ignores the submitted value and an update keeps the stored one — the rest of the write is
> legitimate and MUST NOT be refused for carrying a field that is not the caller's to set. Where
> the format records a field-level [history](lifecycle.md#history--the-change-trail), a restricted property's
> entries are withheld from a caller who may not read it. A derived value fed by a restricted field
> (a [roll-up](totals.md#rollups--denormalised-parent-totals), an aggregated master total, a
> [keyed aggregate](totals.md#aggregates--keyed-cross-entity-totals)) inherits the same allow-list unless it
> declares its own — a sum of hidden figures is that figure one entity out. The generated UI SHOULD
> omit the column or input for a caller who cannot read the field, and MUST derive that from what
> the server actually withheld, not from a role list evaluated in the client.

Edge rules: every listed role must be granted by the file's [`permissions`](roles-and-tools.md#permissions) (a role
nothing grants hides the field from everybody, which is a typo far more often than an intention);
an empty list is rejected rather than read as "no restriction"; the primary key, the entity's
`identity` field and a document-title field cannot be restricted (hiding them breaks the page, not
the figure); a restricted field cannot be a [`label`](#label--a-stored-display-name) token. A
**report** over a restricted field is a warning, not a rejection — a report carries no field-level
scoping, so the author is told which report re-serves which figure and scopes the report's own
roles accordingly. `sensitive` and `visibleTo` are independent and compose: the first is about a
surface, the second about a role. A relation (a foreign key) cannot be restricted this way.

#### unique: ignoreCase — a key in any letter case

`unique: true` compares a value exactly, so `QALT1` and `qalt1` are two values. A login name or an
e-mail address is one value in any letter case; declare its key so:

```yaml
- { name: username, type: string, length: 64,  unique: { ignoreCase: true } }
- { name: email,    type: string, length: 320, format: email, unique: { ignoreCase: true } }
```

A value another record holds in any letter case is refused, as an exact repeat is. The stored value
keeps the case it was written in; storing it lower-cased is `normalize: lower`, the explicit choice
where the spelling does not matter. `unique: true` is the same as `unique: {}`.

> **Normative.** `unique` MUST accept `true`, `false` or a mapping; a mapping MUST make the field
> unique, and `unique: true` MUST mean the same as an empty mapping. `ignoreCase: true` on a field
> that is not `string` or `text`, and an unknown key inside the mapping, MUST be reported as
> authoring errors. With `ignoreCase: true`, a conforming generator MUST refuse a write that gives
> the field a value another record holds when both are compared ignoring letter case and leading and
> trailing whitespace, with the refusal an exact repeat gets, on every write of the record through
> the generated application. It MUST store the value as written, and MUST NOT refuse a record whose
> stored value is exactly the value being written. A field without `ignoreCase` MUST generate
> byte-identical output. On a `multilingual: true` entity the comparison MUST be made with the other
> records' stored values, never with their translations, so the answer does not depend on the
> language the writer reads in. The same holds for `checks: duplicate`, in its warning and in its
> refusal at a status gate.

#### unique — a business key over more than one field

`unique: true` on a field constrains one column. When what makes a row unique spans several,
declare it on the entity instead:

```yaml
entities:
  - name: TenantApplication
    unique:
      - { fields: [tenant, application], message: "This application is already provisioned for the tenant" }
```

`fields` names fields or to-one relations of the same entity; a to-one relation contributes its
foreign-key column. The key is the combination of those columns - the declared order is how it
reads, and a conforming implementation is not required to give it any physical meaning. `message` is what a caller is told when a
write collides; omitted, an implementation derives one from the names.

A key may name a single to-one relation. It says that at most one row references each target - one shop per company: `unique: [{ fields: [Company], message: "This company already has a shop" }]`.

> **Normative.**
> The key MUST be enforced by the data store, so that it holds for every writer — a form, an import,
> an arriving message, a scheduled creation — and not only for the ones that route through the
> application.
> A colliding write MUST be reported as a conflict that a caller can distinguish from a generic
> failure, carrying the authored `message` when one was given.
> Every name MUST resolve to a field or a to-one relation of the same entity; a to-many MUST be
> rejected, having no column on this side to constrain.
> A key naming a single field MUST be rejected, naming the field-level `unique` it duplicates. A key
> naming a single to-one relation MUST be accepted, and constrains that relation's column alone.
> A name repeated within one key, and a key declared twice on one entity, MUST be rejected.
> An implementation is NOT required to add the constraint to a table that already exists.

#### single — at most one row holds the flag

A `unique` boolean admits two rows, one per value. Where a boolean marks the one row that is the
default - the base currency, the default bank account of a company - declare it `single`:

```yaml
fields:
  - { name: base,      type: boolean, single: true }
  - { name: isDefault, type: boolean, single: { per: company, onConflict: demote } }
  - { name: primary,   type: boolean, single: { per: company, onConflict: refuse } }
```

`single: true` keeps the flag on one row of the entity. `per` names a to-one relation of the same
entity whose value scopes it: one holder per company. `onConflict` decides what a write that sets
the flag does to the row already holding it: `demote` (the default) takes it away from that row,
`refuse` refuses the write.

> **Normative.**
> When a write stores a row with a `single` flag `true`, a conforming generator MUST find the other
> rows holding the flag in the row's scope - every row of the entity, or the rows whose `per`
> relation names the same target - after every other check and guard of the write has passed and in
> the same unit of work as the write. Under `onConflict: demote` it MUST write each of them `false`
> through that row's own update, so the row's checks, history and update event apply, and the
> demotions MUST commit or roll back with the write that caused them. Under `onConflict: refuse` it
> MUST refuse the write as a conflict a caller can distinguish from a generic failure, with a message
> seeded in the translation catalog, and MUST store nothing. A row whose flag is `false` is not
> concerned. A generator MUST reject as an authoring error: `single` on a field that is not
> `boolean`; a `per` that is not a `manyToOne` or `oneToOne` relation of the same entity; an
> `onConflict` other than `demote` and `refuse`; and a value that is neither a boolean nor a mapping.
> An implementation is NOT required to apply the rule to a targeted write of the flag alone, nor to
> serialise two concurrent writes that each find no holder. A model declaring no `single` MUST
> generate byte-identical output.

`required: true` turns the default the flag marks into one that always exists: the holder cannot give
the flag up - by being written `false`, moved to another scope, or deleted - while no other row of its
scope holds it. The flag moves by being set on another row, as before.

```yaml
fields:
  - { name: base, type: boolean, single: { required: true } }
```

> **Normative.**
> For a `single` flag declaring `required: true`, a conforming generator MUST refuse, as invalid input
> naming the flag field and with a message seeded in the translation catalog that names the entity and
> the flag by their translated labels, a write that sets the flag `false` on the row that stores it
> `true`, and a write that moves that row to another `per` scope, unless another row of the scope it gives the flag up in holds the flag, or - for a move - no
> other row remains in that scope. It MUST refuse the delete of that row the same way unless no other
> row remains in its scope. It MUST NOT refuse a write that stores a row without the flag when the row
> is not the holder, including the creation of a scope's first row, and MUST NOT set the flag on it.
> For a `single` flag declaring `onConflict: refuse`, the refusal of a write that sets the flag while
> another row of its scope holds it MUST name the flag field and carry a message seeded in the
> translation catalog that names the entity, the flag and - for a `per` flag - the scope relation by
> their translated labels.
> A model declaring no `required` on a `single` flag MUST generate byte-identical output.

#### renamedFrom / dropped — evolving a table that already holds data

An entity's table outlives the version of the file that created it. Once the application holds
data, renaming a field and retiring one look alike from the file alone - a name disappears and,
for a rename, another appears - so the file says which it is:

```yaml
entities:
  - name: Invoice
    dropped: [legacyCode]
    fields:
      - { name: id, type: integer, primaryKey: true, generated: true }
      - { name: issueDate, type: date, renamedFrom: invoiceDate }
```

`renamedFrom:` on a field names the field it was called before. Applying the file renames the
stored column, so the existing values move with the new name instead of staying behind in the old
column while the new field starts empty. It acts only while the old column exists and the new one
does not, so it is harmless to leave in the file after the rename has run.

`dropped:` on an entity lists former field and to-one relation names whose columns applying the
file removes, data included. It is the explicit contract step of an expand/contract change: a field
is first removed from the file - its column and values are kept - and dropped once nothing reads it
any more.

A field simply deleted from the file is **not** dropped: its column and its values are kept.

> **Normative.**
> Applying a file MUST NOT remove the stored column, or the values, of a field or to-one relation
> that the file no longer declares, unless its name is listed under the entity's `dropped:`; a name
> listed there MUST have its column removed, values included. For a field declaring `renamedFrom:`,
> while the column of the former name exists and the field's own does not, applying the file MUST
> make the former column's values readable under the field's name; once either condition no longer
> holds, `renamedFrom:` MUST have no effect.
>
> Each of the following MUST be reported as an authoring error: a `dropped:` name or a
> `renamedFrom:` source that the entity still declares as a field or a relation, compared by the
> column the name maps to; a field `renamedFrom` its own name; a `renamedFrom:` source also listed
> under `dropped:`; two fields `renamedFrom` the same name; and an empty name in either key.

### Status-gated visibility — `visibleWhen`

A field, or a composition child, may be declared part of the record only from a state on:

```yaml
- name: SalesInvoice
  fields:
    — { name: paidOn, type: date, visibleWhen: "Status == PAID" }
  relations:
    — { name: allocations, kind: oneToMany, to: SalesInvoiceCustomerPayment, composition: true,
        visibleWhen: "Status != DRAFT" }
```

The condition has the grammar of `requiredWhen`'s `when`. A field's input and read-only row, or a
child's whole panel, are left out of the generated views while it does not hold against the record the
page shows.

> **Normative.**
> A conforming generator MUST omit the field or the child panel from every generated view of the
> record while the condition does not hold, and MUST render it as soon as the condition holds. The
> rule is presentation only: the API MUST continue to read and write the property, and a record that
> moves to a state under which a panel is hidden MUST keep that panel's rows unchanged. On a
> composition child the condition MUST be read against the master. `visibleWhen` and `visibleTo`
> compose. A generator MUST reject as an authoring error a condition that does not parse, a property
> the record does not carry, a literal that is not a value of the property's type, and a `required`
> field without a default that is hidden under any state.

### banners — the record page says what needs attention

`visibleWhen` hides what a state makes irrelevant. A banner says what a state makes urgent: a line
at the top of the record page, with the action that resolves it.

```yaml
- name: Order
  related:
    - { entity: Shipment }
  banners:
    - text: "The last shipment failed: {failure}"
      variant: negative
      related: { entity: Shipment, row: latest, when: "status == FAILED" }
      action: RetryShipment
    - text: "This order is on hold."
      variant: warning
      when: "status == ON_HOLD"
```

A banner holds when its condition does: `when` over the record, `related:` over one of the entity's
own [`related:`](relations.md#related--list-the-records-that-reference-this-entity) registers - its newest row
(`row: latest`, the highest key) or any of its rows (`row: any`) - or both, when both hold. The
`{field}` placeholders of its text are read from the row the condition tested: the record, or the
related row. Its `action`, an action, transition or create-from of that row's entity, is offered on
the banner while that row's actions offer it.

| Key | Meaning |
| --- | --- |
| `text` | the message, translatable; `{field}` placeholders name the subject row's own fields |
| `variant` | `information` (default), `warning` or `negative` |
| `when` | a condition over the record, in the `visibleWhen` grammar |
| `related` | `{ entity, via, row, when }` - a condition over a row of one of the entity's registers |
| `action` | an action, transition or `generates:` entry of the subject's entity, offered on the banner |

On the page of an entity whose [`function`](#function--the-presentation-role) is `Document` the
banners are shown while the document is edited as well as in preview: that page is where a document
is worked on, and where its actions are offered.

> **Normative.**
> A conforming generator MUST render each banner whose condition holds on the entity's record page
> while it previews the record - and, on the page of an entity whose `function` is `Document`, also
> while it edits the saved record - as an alert of the banner's `variant` placed between the
> pending-task strip and the form or document. While a record is edited, the banners MUST be
> evaluated against the record as it was last read from the endpoint, not against unsaved edits, and
> MUST be evaluated again whenever the page reads the record again; a record that is not saved yet
> shows none. A banner MUST declare `when`, `related` or both, and with both it holds only when both
> do. `related.row: latest` MUST test only the register's row with the highest key; `related.row:
> any` holds when any row satisfies `related.when`; a register without rows holds no banner, and a
> failed read of the register MUST show none. The text MUST be seeded into the default-language
> catalog and its placeholders filled from the subject row - the record for `when`, the tested
> related row for `related` - a date placeholder formatted as a date. An `action` MUST be rendered
> on the alert only while the subject's actions offer it to that row, and running it MUST evaluate
> the banners again without reloading the page; the page's filled button is not affected. A banner
> is presentation only: it MUST NOT change what the endpoint accepts.

> **Normative.**
> The following MUST be reported as authoring errors: a banner without `text`; a `variant` other
> than `information`, `warning` or `negative`; a banner with neither `when` nor `related`; a `when`
> or `related.when` that is not a valid `visibleWhen` condition, status names resolving against the
> entity for `when` and against the register's source for `related.when`; a `related.entity` that is
> not one of the entity's registers, a match that is ambiguous without `via`, and a cross-model
> register; a `related` without `when`, or with a `row` other than `latest` or `any`; a placeholder
> that is not a field of the subject row, a relation included; and an `action` that is not an
> action, transition or `generates:` entry whose `forEntity` is the subject's entity. A model without
> `banners:` MUST generate as it did before.

### defaultValue — field defaults

`defaultValue` states what a field holds when nobody supplies a value:

```yaml
fields:
  - { name: hours,    type: decimal, required: true, defaultValue: 8 }
  - { name: billable, type: boolean, defaultValue: true }
```

It has three effects at once, which are deliberately one key rather than three:

- it is the **column default**, so a row inserted without the column gets it;
- it **satisfies `required`**, so the caller is not asked for a value the model already guarantees;
- it **seeds a new row in the UI**, so an editor opens on the default instead of on a blank.

> **Normative.**
> A generator MUST apply the default when creating a new record and MUST NOT re-apply it to an
> existing one: a value the user replaced is a value the user chose, and re-defaulting it on the next
> edit would silently undo an intentional change.
> The default is a *starting value*, not a constraint — the user may replace it, and nothing
> revalidates a stored row against it.
> On a to-one relation the equivalent key is [`init`](relations.md#relations), which names a seeded record.

A default is a starting value, and the stored value it started is the one the record keeps: an
update that does not mention the field does not empty it.

> **Normative.**
> An update that leaves out a field carrying `defaultValue`, or a relation carrying `init`, or sends
> it without a value, MUST keep the stored value; such a field never becomes empty on update, and so
> cannot be cleared by one. The kept value MUST be what the update's checks and guards read. A value
> the update carries MUST replace the stored one, as before. An optional field without a default is
> still cleared when left out, and a required field without a default that is left out is still
> refused.

A temporal field may default to the moment the record is made:

```yaml
- { name: date,   type: date,      defaultValue: now }
- { name: period, type: month,     defaultValue: now }
```

`now` is the current moment in the field's own shape - `YYYY-MM-DD`, a timestamp, `YYYY-MM`,
`YYYY-Www` - resolved in the acting user's calendar.

> **Normative.**
> A conforming generator MUST accept `defaultValue: now` on a `date`, `timestamp`, `month` or
> `week` field and MUST reject it on any other type. It MUST seed a new record with the current
> moment rendered in the field's own shape, resolved against the acting user's local calendar for an
> interactive create and against the system clock otherwise, and MUST give it the three effects of
> every `defaultValue`: applied on create, never re-applied, satisfying `required`.

A default is what makes a bulk affordance one action rather than several: a dialog that creates one
line per working day is only useful if the line it creates already carries the usual values.

### fixedAfterCreate — set on create, fixed afterwards

Some values are the user's choice, made once: the employee a timesheet belongs to, a document's
reference, a rate agreed when the record was made. They are neither derived nor seeded, so
`readOnly` does not fit, and the rest of the record stays editable, so a status lock does not fit
either. `fixedAfterCreate: true` declares such a value, on a field or on a plain to-one:

```yaml
- name: Timesheet
  fields:
    - { name: reference, type: string,  fixedAfterCreate: true }
    - { name: rate,      type: decimal, fixedAfterCreate: true }
  relations:
    - { name: employee, kind: manyToOne, to: Employee, fixedAfterCreate: true }
```

The create form takes the value like any other; the edit form shows it read-only. An update that
leaves the value out, or repeats it, saves; one that changes it is refused.

> **Normative.**
> A conforming generator MUST accept a `fixedAfterCreate` member's value on create and MUST render
> it read-only on the record's edit form. A user update that carries a value different from the
> stored one MUST be refused with a 409 and a translatable message naming the member and the entity
> (by default `'<Member>' cannot change once the <Entity> is created`), and MUST store nothing. An
> update that leaves the member out MUST keep the stored value, and one that repeats it MUST save.
> Values MUST be compared as stored: a decimal by value, a value the application normalises before
> storing after that normalisation, a to-one by its key. The rule MUST hold on every surface a user
> writes the record through, the personal and partner surfaces included. It governs user writes
> only: a process step, a create-from, a roll-up and hand-written code MAY write the member.

> **Normative.**
> On a field, `fixedAfterCreate` MUST be reported as an authoring error on the primary key, a
> `generated` or `uuid` field, a `number:` field, a `readOnly: true` field, a calculated field
> (`calculatedOnCreate`, `calculatedOnUpdate`, `calculatedActionOnUpdate`), an `aggregate` field, a
> `dependsOn` field, a `timestamp`, and a translatable string of a `multilingual` entity, the last
> with a message directing the author to `translatable: false`. It MUST be accepted beside
> `calculatedActionOnCreate`, `defaultValue`, `unique`, `pattern` and `format`. On a relation it
> MUST be accepted on a `manyToOne` or `oneToOne` only, and MUST be reported as an authoring error
> on a `function: EntityStatus` relation, a `oneToMany`, a `subset`, a `manyToMany`, and beside
> `calculatedActionOnUpdate`. A model that declares no `fixedAfterCreate` MUST generate as it did
> before.

A `timestamp` is excluded because an edit form shows it to the minute and sends back a different
instant, so an unchanged save would be refused; a `date` round-trips exactly.

### fixedWhenReferenced — fixed while the row is referenced

What a referenced row says is part of what every record pointing at it means: the code of a currency
a payment was made in, the IBAN of an account a transfer went to. `whenTargetDeleted` keeps such a
row from disappearing; `fixedWhenReferenced: true` keeps the member from changing under its
referrers, while leaving it editable as long as nothing references the row:

```yaml
- name: Currency
  fields:
    - { name: code, type: string, fixedWhenReferenced: true }
- name: CompanyBankAccount
  relations:
    - { name: Currency, kind: manyToOne, to: Currency, model: currencies, fixedWhenReferenced: true }
```

The referenced model does not know its referrers; the relations that reference it say so, through
their `whenTargetDeleted` rule, and the same rule that answers a delete answers this update.

> **Normative.**
> A user update that changes a `fixedWhenReferenced` member of a row that other records reference
> MUST be refused with a 409 and a translatable message naming the member and the entity (by default
> `'<Member>' cannot change while other records reference this <Entity>`), and MUST store nothing.
> A row is referenced when a row of any entity, of this model or another, points at it through a
> to-one whose `whenTargetDeleted` rule is `restrict` (declared or defaulted), `nullify` or
> `cascade`; a composition child's reference to its master does not count. The question MUST be
> asked only when the update changes the member, and values MUST be compared as stored: a decimal by
> value, a value the application normalises before storing after that normalisation, a to-one by
> its key. An update that leaves the member out MUST keep the stored value, one that repeats it MUST
> save, and an unreferenced row MUST stay editable. The rule MUST hold on every surface a user writes
> the record through and governs user writes only: roll-ups, postings, process steps and migrations
> MAY write the member. The edit form is not required to lock the input, since whether the row is
> referenced is known only when the update is made.

> **Normative.**
> `fixedWhenReferenced` MUST be reported as an authoring error on a field wherever `fixedAfterCreate`
> is - the primary key and the calculated fields included - and beside `fixedAfterCreate`, which
> already fixes the value outright. On a relation it MUST be accepted on a `manyToOne` or `oneToOne`
> only, and MUST be reported as an authoring error on a `oneToMany`, a `subset`, a `manyToMany`, a
> composition parent, a `function: EntityStatus` relation, and beside `calculatedActionOnUpdate`. A
> model that declares no `fixedWhenReferenced` MUST generate as it did before.

The check reads the referrers before the write, so a reference added between the two is not seen,
as with a `kind: agree` check.

### Calculated fields

A field value can be derived instead of entered:

- **`calculatedOnCreate` / `calculatedOnUpdate`** — an expression assigned to the property. Prefer a **neutral arithmetic expression** for numeric totals (`"Quantity * Price"`, `"round(Net * 0.2, 2)"`): the server evaluates it and the UI previews it live with the same evaluator. Date helpers such as `daysBetween`, `businessDaysBetween` and `monthsBetween` are available.

```yaml
- { name: net,  type: decimal, calculatedOnCreate: "Quantity * Price", calculatedOnUpdate: "Quantity * Price" }
- { name: days, type: decimal, readOnly: true, calculatedOnCreate: "businessDaysBetween(FromDate, ToDate)" }
```

- **`calculatedActionOnCreate` / `calculatedActionOnUpdate`** — a server-side call-out for logic beyond an expression. The value names a hand-written component; the intent emits no code for it. It runs server-side only (no live preview) and takes precedence over an expression on the same slot. To reference it by simple name, declare `imports:` on the entity:

```yaml
entities:
  - name: Invoice
    imports: |
      import example.invoices.InvoiceBarcodeAction;
    fields:
      - { name: barcode, type: string, calculatedActionOnCreate: InvoiceBarcodeAction }
```

The implementation lives in the project's **custom** (escape-hatch) folder, never in the generated folder. For document numbers, use the first-class [`number`](#document-numbering) attribute instead of a calculated action.

A calculated action is part of the record a write would store, so the write's checks see what it
derives. It is therefore a computation, not a side effect.

> **Normative.**
> A conforming generator MUST evaluate the create-time and update-time checks of an entity against
> the record with its calculated actions applied, as it does with its calculated expressions, in
> declaration order, an action taking precedence over an expression on the same slot. The submitted
> record MUST NOT be changed by that evaluation. A calculated action MAY be invoked more than once
> for one write, and for a write that is then refused; an action MUST therefore compute its value
> from the record and change nothing else.

An action that derives a field whatever the request carries does not hide the request's value from
the checks. A value the request sends for such a field is judged as well, in the record it was sent
for, so a check on the field refuses a wrong value instead of the action replacing it unseen.

> **Normative.**
> When a request carries a value of its own for a field a calculated action derives, a conforming
> generator MUST also evaluate the refusing checks of the entity against the record as it will be
> stored with that value in place, and MUST refuse the write when one of them fails. On a create a
> value is the request's own when it is present and differs from the derived value; on an update
> when it is present and differs from both the derived value and the stored one. Numeric values
> MUST be compared by amount. A `readOnly` field's value in a request is never the request's own.
> A value no check refuses MUST be replaced by the derived value, and the calculated actions MUST
> NOT be invoked again for this evaluation.

#### follows — a date that follows another date

A term is a default a person may overrule: an invoice is due the customer's days after its date
unless this invoice was agreed otherwise. `follows:` on a `date` field states the default as one
function, `addDays(<date field>, <days>)` - the date a field of the same entity, the days an integer
field of the entity or of the record one of its to-one relations points at:

```yaml
- { name: due, type: date, follows: "addDays(date, Customer.dueDays)" }
```

The form shows the followed date as soon as its inputs are known and keeps it in step with them; a
date the user enters is theirs and is left alone. A write completes a record that carries no date
and never replaces one.

> **Normative.**
> A conforming generator MUST accept `follows:` only on a `date` field, and only as
> `addDays(<date field>, <days>)`, where the first operand is another `date` field of the same
> entity and the second is an integer field of the entity or `<to-one relation>.<integer field>`.
> It MUST report as an authoring error any other expression, an operand of another type, and
> `follows:` on the primary key, on a generated field, or beside `readOnly`, `aggregate`, a
> calculated expression or action, `dependsOn`, `defaultValue`, `stampOn` or `fixedAfterCreate`.
> A write MUST store the first operand's date plus the days in the field when the field arrives
> empty and both inputs have a value, on a create and on an update of a record that holds no date
> for it; it MUST NOT replace a date the caller sent, and an update that leaves the field out MUST
> keep the stored date. When an input has no value the field MUST be left as it is. The checks of
> the write MUST read the completed record. A generated form that edits the field MUST recompute it
> when an input changes while the field is empty or holds the date the form last computed, and MUST
> NOT change it once it holds another date; opened on a stored record, it MUST treat a date equal to
> the computed one as followed. A model that declares no `follows` MUST generate as it did before.

### Document numbering

`number:` turns a string field into a platform-numbered document field. The intent references a **series by name only** — the number's shape and counter live **outside the model**, and the platform stamps the field automatically; no hand-written number generator.

```yaml
# stamped on create (the number exists the moment the record is saved):
- { name: Number, type: string, number: { series: Proforma, stampOn: create } }

# stamped at a modeled issue step (a placeholder holds the field until then):
- name: Number
  type: string
  number:
    series: Sales Invoice         # documents sharing a sequence pass the same series
    per: Company                  # optional: a to-one relation whose value partitions the series
    stampOn: issue                # create | issue
```

- **`series`** (mandatory) — the sequence identity. Give several document types the **same series** to share one running number (a sales invoice, credit note and debit note drawing one legal range).
- **`per`** (optional) — the name of a to-one relation of the entity whose value **partitions** the series, or a **list** of them (`per: [CashDesk, Kind]`): each distinct combination of values owns its sequence, prefix and width. The canonical use is `per: Company` — two legal entities in one deployment each owe their own sequential range and must never share a counter; `per: [CashDesk, Kind]` keeps one range per cash desk and kind of order. A single name is the one-element list. The values select which sequence to draw from; they never appear in the number. A status relation cannot partition a series, and a relation is listed once. The number is unique within its partition: the key is every listed relation followed by the number.
- **`stampOn`** — `create` stamps the real number on insert; `issue` puts a placeholder on the field at create and stamps the real number when the process reaches the wired step, or when a transition declaring [`stamp: number`](transitions-and-postings.md#stamp--the-transition-issues-the-document-number) moves the record. Stamping is **idempotent** - re-issuing after an amend keeps the same number.

A series partitioned a different way until now keeps its numbers: **a partition new to the series continues from the next free number of its own rows** — the highest sequence already stored for that combination of values (the digits after the series prefix; a placeholder or a number of another prefix does not count) plus one — instead of starting from the series' initial counter. Re-partitioning `per: CashDesk` to `per: [CashDesk, Kind]` therefore leaves every issued number as it is, and a desk whose receipts hold 1 and 3 and whose one payment holds 2 numbers its next receipt 4 and its next payment 3. A partition that holds no numbers starts from the series' initial counter, as before.

**The shape is not the model's to declare.** A number's rendering — a literal prefix plus the sequence zero-padded to a total width — is declared once per module in a **numbering declaration artefact** (a requirement declaration, like roles) and configured per deployment/tenant afterwards, where an operator can adjust prefix, width and the next value. Baking a format into the model was rejected deliberately: it forced a country or customer that wants a different prefix to fork and regenerate the application, when the number's shape is configuration, not intent. Sequences are **continuous and never auto-reset**; allocating from an undeclared series fails loudly rather than minting an unconfigured number.

The field is read-only in the UI. Counters are visible and adjustable in the generated application's document-numbering settings, including seeding a partition's starting number before its first allocation.

A series partitioned by several relations declares one partition source per relation, in the order of `per:`. The settings surface labels a partition by the relations' labels joined with ` / ` ("Main desk / Cash receipt order").

> **Normative.**
> `number.series` is mandatory; `per` must name a to-one relation of the declaring entity, or list several: a name that is not such a relation, a status relation, and a relation listed twice MUST be rejected. Each combination of the listed relations' values MUST own its sequence, and a partition new to the series MUST continue from the next free number of its own rows, or from the series' initial counter where it holds none. The removed keys of earlier drafts — `format`, `scope`, `resetOn` — MUST be **rejected at parse** with a message naming the numbering declaration as the new home of the shape: accepting and ignoring them would quietly lose an authored format. Two modules re-declaring the same series differently MUST fail the declaration naming both.

#### stampOn: { status } — when a record entered a status

A `number:` field is stamped at `create` or at `issue`. A `timestamp` or `date` field may be stamped
when its record enters a status - the field records when, and every writer of the status records it,
not only the one that remembered to:

```yaml
- name: Request
  fields:
    - { name: approvedAt, type: timestamp, stampOn: { status: APPROVED } }
```

The status is named by its seeded name or id, as everywhere a status is referenced. The stamp is
taken on entry: a write that leaves the record in the status does not re-stamp it, a later re-entry
overwrites the stamp, and leaving the status keeps it. A stamped field is read-only; it is the
record's history, not an input.

> **Normative.**
> A conforming generator MUST write the current moment - the current instant into a `timestamp`
> field, the current date into a `date` field - into a field declaring `stampOn: { status: X }`
> whenever its record enters `X` from another status or is created in `X`, on every path that writes
> the record's status: a user update, a `transitions:` button, a process setter, a create whose
> `init:` lands in `X`. It MUST NOT re-stamp a write that does not move the record into `X`, MUST
> overwrite the stamp on a re-entry, and MUST keep it when the record leaves `X`. The stamp MUST be
> taken after the record's checks and guards: a refused move stamps nothing, and a guard that files
> the record into a status stamps by the status the record is stored with. The field MUST be
> read-only: a create drops a value sent for it, an update keeps the stored value, and a form renders
> it read-only. A generator MUST reject as an authoring error: `stampOn: { status }` on a field that
> is not `timestamp` or `date`, on a `required` field, or together with `defaultValue`, `number`, a
> calculation, `aggregate` or `dependsOn`; on an entity without a `function: EntityStatus` relation;
> a status the entity does not seed; an unknown key inside `stampOn`; and two fields stamping the
> same status. On a status relation owned by another model only a numeric id is accepted. A file
> declaring neither `{now}` nor `stampOn: { status }` MUST generate byte-identical output.

### label — a stored display name

A stored, read-only `Name` recomputed on every write, so lookups and dropdowns show a meaningful label instead of a raw id:

```yaml
- name: SalesInvoice
  label: "{Number} - {Date|yyyy MMMM} - {Customer.name}"
```

Tokens are the entity's own fields or **one-hop** to-one relation properties (`{Customer.name}`); `|format` is a date pattern for temporal values — a `month` field's `YYYY-MM` value formats through it too (`{period|yyyy MMMM}` renders "2026 July"). Deeper paths are rejected — compose by referencing the related entity's own label (`{Parent.Name}`). It is not allowed next to an authored `name` field, and a token must never reference a `sensitive` field.

### function — the presentation role

Optional, and authoritative when set; inferred from structure otherwise.

```yaml
- name: SalesInvoice
  function: Document        # header + line items + status pill + totals
- name: SalesInvoiceItem
  function: DocumentItem    # its line items (no "*Item" naming needed)
```

Entity roles: `Document`, `DocumentItem`, `Master`, `Detail`, `List`, `Setting`, `Calendar`, `Attachment`, `Snapshot`. Field role: `DocumentTitle`. Relation role: `EntityStatus` (a managed status badge). `Board`, `Gantt` and `Timeline` are reserved and rejected until those presentations are supported.

**A `DocumentTitle` is not necessarily platform-assigned.** Paired with [`number`](#document-numbering) the platform assigns the value and presents the field read-only. WITHOUT a `number` the title is authored by the user — the counterparty's own reference on an incoming document, for instance — and the create page must offer it as an editable control like any other field. Treating every title as assigned leaves a required field with no way to fill it, and the record cannot be created at all.

### Attachments and snapshots

Two `function` roles attach **files** to a record. Both are composition children of the record they belong to.

**`function: Attachment`** gives the master a *Files* panel — upload, download, delete. The entity's rows carry the file metadata; the binary content lives in the platform's document store:

```yaml
- name: CaseAttachment
  function: Attachment
  relations:
    - { name: Case, kind: manyToOne, to: Case, composition: true, required: true }
```

**`function: Snapshot`** is the immutable, **versioned printed copy** of a document master — the frozen artefact regulations and audits want. Each generation renders the master through its [print template](views-and-print.md#printable-documents) and stores the result as the next version; the copies appear in the same panel, download-only (never uploaded or deleted by the user):

```yaml
- name: SalesInvoiceCopy
  function: Snapshot
  relations:
    - { name: SalesInvoice, kind: manyToOne, to: SalesInvoice, composition: true, required: true }
```

A snapshot requires a **document** master (only a document has a print template to render from). Minting a copy is wired into the workflow: bind the generated snapshot handler (named `<Master>SnapshotGenerator`) as the `delegate:` of a [service task](processes.md#service-tasks) at the step that finalises the document — typically right after *issue*. Re-issuing after an amendment keeps the document's number and mints the next version, which pairs naturally with [`immutableWhen`](lifecycle.md#immutablewhen--immutable--user-write-immutability) and an issue-stamped [document number](#document-numbering).

### share — an issued document through a link

A customer or a supplier has no account in the application, and a document they must read cannot
always travel as an attachment. `share:` on a document entity declares that the **issued copy** of
its records may be opened through a link a user creates on the record and sends on:

```yaml
- name: SalesInvoice
  function: Document
  share:
    when: "status == ISSUED"      # required - only a record in this state can get a link
    copy: SalesInvoiceCopy        # required - the function: Snapshot child whose stored file is served
    serves: created               # optional - created (the default) or latest
    roles: [SalesInvoiceShare]    # required - who may create and revoke links; [] admits nobody
    expiresAfterDays: 0           # optional - 0 (the default) = permanent
    expiry:                       # optional - the first entry the record meets sets the life
      - { when: "Customer.Kind == 2", days: 30 }
```

| Key | Meaning |
| --- | --- |
| `when` | required - a record condition in the grammar of [`visibleWhen`](#status-gated-visibility--visiblewhen); only a record in this state can have a link |
| `copy` | required - the [`function: Snapshot`](#attachments-and-snapshots) composition child of this entity whose stored file a link serves |
| `serves` | optional - which stored copy a link serves: `created`, the default, the copy that was the newest when the link was created; `latest`, the record's newest stored copy whenever the link is opened - see *Which copy* below |
| `roles` | required - the roles, declared under [`permissions`](roles-and-tools.md#permissions), that may create and revoke links; an empty list admits nobody |
| `expiresAfterDays` | optional - the life of a new link in whole days, 0 to 3650; 0, the default, is permanent |
| `expiry` | optional - a list of `{ when, days }`: a link created while the record meets an entry's `when` lives that entry's `days` (the first that holds); `expiresAfterDays` otherwise - see *Life by record* below |

**Which copy.** An invoice is issued once, and its link serves what was issued. A knowledge-base
article, a procedure or a price list is revised and published again under the same number, and its
readers hold a link they expect to read the current text through. `serves: latest` makes a link follow
its record: each open serves the newest copy the record has stored, so a re-publish reaches every link
already handed out. The link still serves a stored copy only, never the live record, so a revision in
progress is not readable until its copy is stored.

**Life by record.** One life for every link of an entity is often wrong: the same invoice type is addressed to a
business, whose link may stay, and to a private individual, whose document carries a home address
and should not be reachable for ever. `expiry` reads the life from the record. Each entry pairs a
condition with a number of days; when a link is created, the first entry whose condition holds for
the record gives the link its life, and `expiresAfterDays` covers every record no entry matches.
The condition is written as a [`forbidWhen`](checks.md#kind-forbidwhen--a-write-refused-while-a-condition-holds)
condition is - the record's own field, or one hop away, such as the customer's kind. The life is
fixed when the link is created and stays with the link.

Sharing is declared, never configured: the entities whose documents an anonymous reader may ever
receive are exactly those that carry a `share:` block, so the question is answered by reading the
intent. A link is a bearer credential - whoever holds it reads the document - which is why a
[personal](roles-and-tools.md#personal-and-partner-surfaces) entity cannot declare one.

> **Normative.**
> **Declaration.** `share:` MUST declare `when`, `copy` and `roles`; a block missing any of them is
> an authoring error reported at parse time. `when` MUST be a record condition that guards a field
> or to-one relation of the declaring entity. `copy` MUST name an entity of the same model that
> declares `function: Snapshot` and is a composition child of the declaring entity, and the
> declaring entity MUST be a printable document; any other `copy` is an authoring error. Every
> entry of `roles` MUST be a role declared under `permissions`. `expiresAfterDays`, when present,
> MUST be a whole number from 0 to 3650; omitted, it is 0. `serves`, when present, MUST be
> `created` or `latest`; omitted, it is `created`. `expiry`, when present, MUST follow
> *Life by record*. `share:` on an entity that carries a
> `personal: true` relation, or whose composition ancestor carries one, MUST be refused at parse
> time.
>
> **Opt-in.** A conforming generator MUST NOT make any file of an entity that declares no `share:`
> reachable through a share link, and MUST NOT offer a setting that does. A deployment MAY let a
> tenant disable sharing or shorten the life of new links; such a setting MUST NOT enable sharing
> for an undeclared entity or lengthen a declared life.
>
> **Creating a link.** A link MUST be created only by an explicit request of an authenticated
> caller holding one of the declared `roles`, or by a notify block of the model that carries
> `{shareUrl}`, on a record that is in the `when` state and has a
> stored copy; any other request MUST be refused. An empty `roles` list MUST admit no caller,
> whatever other roles the caller holds. Issuing a document or minting its copy MUST NOT create a
> link.
>
> **The token.** A link MUST carry a token of at least 128 bits drawn from a cryptographically
> secure random source, independent of every identifier of the record. Only a hash of the token
> MUST be stored, and the link MUST be disclosed once: in the answer that creates it or, for a link a notify block
> creates, in the message it is created for.
>
> **Opening a link.** A link is opened at an unauthenticated URL carrying the token. The file a link
> serves MUST be an immutable stored copy of the link's own record. Under `serves: created`, or
> without `serves`, it MUST be fixed when the link is created - the record's newest `copy` entry at
> that moment; a copy minted later is served only through a new link. Under `serves: latest` it MUST
> be the record's newest stored `copy` entry at the moment of each open, read only after the record
> was found in its `when` state; a record without one MUST receive the not-found answer. The answer
> MUST be that file and nothing else - never the live record, a new render, another record's file or
> a listing. A PDF SHOULD be displayed inline, and a stored file of any other type SHOULD be sent as
> a download. A token MUST resolve only within the tenant its link was created in. A token that is
> unknown, expired, revoked, presented in another tenant, or whose file no longer exists MUST
> receive one and the same not-found answer, indistinguishable between those cases. Opening a link
> MUST NOT read or create an authenticated session and MUST NOT change any record, process or task.
> The answer SHOULD forbid caching and indexing and SHOULD withhold the referrer.
>
> **Revocation and expiry.** A caller holding one of the declared `roles` MUST be able to revoke a
> link, and a revoked link MUST stop answering immediately, on every node of a deployment and
> across restarts. A link whose life has elapsed MUST stop answering; expiry MUST be enforced by
> the server.
>
> **Life by record.** `expiry`, when present, MUST be a non-empty list whose every
> entry declares `when` and `days` and no other key. `when` MUST be a condition in the grammar of a
> `forbidWhen` check's `when`, read off the declaring entity, and is refused at parse time as that
> condition is; `days` MUST be a whole number from 0 to 3650. When a link is created - by a user's request or by a notify block - its life MUST be the `days` of the first entry, in declared order,
> whose every term holds for the stored record at that moment, and `expiresAfterDays` when none
> does; 0 is a permanent link. The life MUST NOT be taken from the request, and MUST NOT change
> once the link is created. A deployment setting that shortens the life of new links MUST apply to
> that life exactly as to `expiresAfterDays`, and MUST NOT lengthen it.
>
> **Leaving the state.** A link of a record that is no longer in the `when` state MUST NOT answer,
> whatever moved the record out of it, and MUST be revoked permanently: a record that returns to
> the state MUST NOT regain it.
>
> **Audit and throttling.** An implementation MUST record who created a link and when, who
> revoked it and when, and each opening of it with its time, the link, the remote address and the
> user agent. The record's users
> holding one of the `roles` MUST be able to see each link's state, expiry, number of openings and
> last opening. The unauthenticated URL MUST be rate limited per remote address and per link, and
> an address that repeatedly presents tokens that do not answer MUST be refused for a time.

### Setting entities

```yaml
- name: Country
  kind: setting
```

`kind: setting` marks an entity as nomenclature / configuration. It is placed under a global **Settings** area instead of getting its own top-level perspective, and any relation targeting it resolves its dropdown there. Settings are still real entities (own table, seeds, FK columns) — only their UI placement differs.
