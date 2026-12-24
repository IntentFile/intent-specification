# The Intent File Specification 1.26 — Relations and multi-model

[Table of contents](README.md) · previous: [Immutability, lifecycle, history and hierarchy](lifecycle.md) · next: [Processes](processes.md)

## Relations & multi-model

### relations

```yaml
relations:
  - { name: customer, kind: manyToOne, to: Customer }
  - { name: orders,   kind: oneToMany, to: Order }
  - { name: order,    kind: manyToOne, to: Order, composition: true }
```

Relation kinds: `oneToMany`, `manyToOne`, `oneToOne`, `manyToMany`. The foreign key lives on the to-one side; the `oneToMany` / `manyToMany` sides are navigation-only (the column is on the child).

- **`required: true` on a to-one** makes the FK NOT NULL but keeps the entity top-level with its own perspective (a plain dropdown).
- **`composition: true` on a to-one** makes it a master-detail composition: the owning entity becomes **dependent** (managed as details under its parent's perspective), and the FK is NOT NULL. Only a `manyToOne` / `oneToOne` can be a composition; an entity's first composition to-one is its composition parent. Declare the inverse `oneToMany` on the master so the child is managed as its detail. A composition child's reference to its master is fixed once the child exists: a line moves to another document by being deleted and added there, never by an update.

> **Normative.**
> A user update of a composition child that names a master other than the stored one MUST be
> refused with a 409 and a translatable message naming the child and the master (by default
> `This <Child> belongs to its <Master> - to move it, delete it and add it to the other <Master>`),
> and MUST store nothing; an update that leaves the master out or repeats it MUST save. The rule
> needs no key and MUST hold on every surface, the personal and partner surfaces included, where a
> different parent MUST be refused rather than replaced by the stored one. The edit form MUST render
> the master read-only. System writers are not governed by it, as for `fixedAfterCreate`.

A to-one relation is read by its column far more often than it is written: a master's lines, the
rows a roll-up aggregates, the references a delete counts. A generator therefore indexes the stored
column of every to-one relation. Nothing is declared for it.

> **Normative.**
> A generator MUST give the stored column of every to-one relation (`manyToOne`, `oneToOne`) an
> access path that does not scan the entity's rows - on a relational store, a non-unique index over
> the column - unless the column already leads another index or key of the entity. The index MUST
> exist for an entity created by the generation and MUST be added, without loss of rows and without
> a change to the file, to an entity stored by an earlier generation. It MUST NOT restrict what a
> write may store. A generator MUST NOT remove an index it finds on a generated entity and did not
> declare, and MUST NOT remove the index of a relation the file no longer declares.

Composition is **opt-in** — most required FKs are plain associations, and composition is explicit.

#### Relation attributes

```yaml
- { name: Currency, kind: manyToOne, to: Currency, size: 4 }              # form control width
- { name: Payment,  kind: manyToOne, to: Payment,  show: [date, number] } # extra read-only lookup columns
- { name: Status,   kind: manyToOne, to: OrderStatus, function: EntityStatus, init: 1 }  # managed badge, seeded default

# Depends-on - cascade, narrow-to-referenced, or auto-populate:
- { name: City,  kind: manyToOne, to: City,    dependsOn: { relation: Country, filterBy: Country } }
- { name: UoM,   kind: manyToOne, to: UoM,     dependsOn: { relation: Product, valueFrom: UoM } }
- { name: price, type: decimal,                dependsOn: { relation: Product, valueFrom: price } }

# Static option filter - e.g. only stock-tracked products:
- { name: Product, kind: manyToOne, to: Product, where: { Type: 1 } }

# Follows - found from what the user types:
- { name: Parent, kind: manyToOne, to: Account, follows: "longestPrefix(number)" }   # follows until the user picks one
```

- **`function: EntityStatus`** marks the relation as the entity's managed status badge; `init:` seeds its default at the database level (a race-free start). This relation is what [`immutableWhen`](lifecycle.md#immutablewhen--immutable--user-write-immutability), [`transitions`](transitions-and-postings.md#transitions--guarded-status-flips) and [`postings`](transitions-and-postings.md#postings--source-document-to-ledger) key on.
- **`init: { flag: <field> }`** defaults a to-one relation to the target row holding the named
  [`single`](field-behaviour.md#single--at-most-one-row-holds-the-flag) boolean, instead of a fixed record: `- { name: Company, kind: manyToOne, to: Company, init: { flag: base } }`.

> **Normative.**
> For a to-one relation declaring `init: { flag: <field> }`, a conforming generator MUST, on a create
> that leaves the relation unset, set it to the target record whose `<field>` is `true` at the time of
> the create, within the same write, and MUST leave it unset when no target record holds the flag. It
> MUST NOT emit a fixed default for the relation's storage. A generated create form MUST preselect the
> holder when it opens. `<field>` MUST be a `boolean` of the target with a `single` that is not scoped
> by `per`; any other field, a scoped flag, a mapping without `flag`, and the `flag` form on a
> `function: EntityStatus` relation are authoring errors. A model declaring no `init: { flag: }` MUST
> generate as before.

- **`init: { from: <relation>, valueFrom: <relation> }`** defaults a to-one relation to the value a
  related record holds: `from` is another to-one of the same entity, `valueFrom` a to-one of its
  target onto the same target as this relation. An order starts in the status its payment kind names:
  `- { name: Status, kind: manyToOne, to: ShopOrderStatus, function: EntityStatus, init: { from: Kind, valueFrom: StartStatus } }`.

> **Normative.**
> For a to-one relation declaring `init: { from: <a>, valueFrom: <b> }`, a conforming generator
> MUST, on a create that leaves the relation unset, set it to the `<b>` of the record `<a>` points
> at, read at the time of the create, within the same write, and MUST leave it unset when `<a>` is
> unset or the record holds no `<b>`. It MUST NOT emit a fixed default for the relation's storage.
> `<a>` MUST be a `manyToOne` or `oneToOne` relation of the same entity whose target is in the same
> model; `<b>` MUST be a `manyToOne` or `oneToOne` relation of `<a>`'s target pointing at the same
> target as the relation; a seed row of `<a>`'s target whose `<b>` is not a seeded record of that
> target, a mapping with `from` and no `valueFrom`, and a mapping with both `flag` and `from` are
> authoring errors. Where the relation is the status of a `lifecycle`, the record MUST be created in
> the status `<a>`'s record names, when it names one. A model declaring no `init: { from: }` MUST
> generate as before.

- **`show: [<field>, ...]`** adds read-only columns of the target beside the picker. Where the target has
  neither a `label:` nor a `name` field, the first `show:` entry that is a field of the target is also the
  text the target is shown by - in the picker, a form's held value, a list column and a filter: a fiscal
  year, which has no name, referenced with `show: [year]` is offered by its year, never by its key. The
  text is, in this order: the target's `label:`; else its `name` field; else that `show:` entry; else its
  `function: DocumentTitle` field; else its first string field that is not a `text` field; else its key.

> **Normative.** A generator MUST NOT label a picker by the target's key while the relation's
> `show:` names a field of the target that can label it and the target has no name.

- **`dependsOn`** links one dropdown to another: `filterBy` narrows the options to those matching the parent selection; `valueFrom` copies a value from the referenced record (a snapshot).
- **Conditional source** (field only): `valueFrom` may be `{ by: <path>, cases: { <literal>: <property> }, default: <property>? }` — the copied property is picked by a classifier resolved from the `by` path: an own property, a one-hop `<Relation>.<property>` (the related record is fetched), or — on a document item — a path starting at the composition parent relation, i.e. the open document header. No matching case and no `default` = no copy.

```yaml
- name: price
  type: decimal
  dependsOn:
    relation: Product
    valueFrom:
      by: SalesOrder.Customer.priceLevel     # the open document's customer carries the classifier
      cases: { 1: wholesalePrice, 2: retailPrice }
      default: retailPrice
```

- **Header-mediated source** (field on a document item): `relation` may be a two-segment path `<Parent>.<Relation>` — the first segment is the item's composition parent, the second a to-one relation of that parent. The value is copied from the record the OPEN DOCUMENT HEADER points at, so a line defaults from the document's counterparty rather than from a relation of its own:

```yaml
- name: discount
  type: decimal
  dependsOn: { relation: SalesOrder.Customer, valueFrom: standardDiscount }
```

  Fields only, and `valueFrom` is required (there is no option list to `filterBy`). The copy happens when a NEW line is opened; an existing line is never re-copied, so a later change to the header leaves already-entered lines untouched.

- **Several triggers** (relation only): `dependsOn` may be a list of the mappings above. Each
  trigger that holds a value narrows the picker, an empty one does not, so a City picker can
  follow the Region when one is picked and the Country otherwise:

```yaml
- name: City
  kind: manyToOne
  to: City
  dependsOn:
    - { relation: Country, filterBy: Country }
    - { relation: Region, filterBy: Region }
```

> **Normative.**
> For a to-one relation whose `dependsOn` is a list, a conforming generator MUST offer in its picker
> the target rows that meet one condition per trigger holding a value - the target's `filterBy`
> equal to the trigger record's `valueFrom` - all of them together, and no condition for a trigger
> that is empty; with no trigger holding a value it MUST offer the rows it offers without
> `dependsOn`. A change of a trigger MUST narrow the offer again. Each entry MUST be validated as the
> one-trigger form is. A list on a field, an empty list and a trigger named twice are authoring
> errors. A model whose `dependsOn` mappings are all single MUST generate as before.

- **`where`** filters the dropdown to options matching a static condition.

- **`pickable`** decides which of the TARGET's rows the relation's picker offers, and what it does
  with a row that does not qualify:

```yaml
- { name: Customer, kind: manyToOne, to: Customer, model: customers,
    pickable: { when: [registrationNumber != null, address != null],
                else: mark, message: "Registration data incomplete" } }
- { name: Product, kind: manyToOne, to: Product, pickable: { when: "active == true", else: hide } }
```

  `when` is one term or a list of terms, which is their AND; a term is
  `<target property> ==|!= <literal>` or `<target property> ==|!= null`, over a field or to-one
  relation of the target row itself. `== null` tests that the property is absent, `!= null` that it
  is present - neither absent nor blank. `else: mark` (the default) lists a failing row, not
  choosable, with `message` - or, absent a message, the condition text - shown next to its name;
  `else: hide` leaves it out. A value the record already holds is always shown with its label and
  stays listed, not choosable, when it fails the rule.

  `pickable` governs the picker, not the write: declare the write-side rule as a
  [`checks`](checks.md#checks--declarative-validations) entry, typically a
  [`requiredWhen`](checks.md#kind-requiredwhen--a-value-required-only-under-a-condition) gated on the
  status that needs the value.

> **Normative.** A conforming generator MUST apply a `pickable` rule to every picker it generates
> for the relation, including a picker narrowed by `dependsOn` or `where`, and MUST NOT offer a row
> that fails the rule as a choice. Under `else: mark` (the default) a failing row MUST be listed as
> not choosable, together with the authored `message`, or the authored condition when no message is
> given. Under `else: hide` a failing row MUST NOT be listed. A value the record already holds MUST
> be displayed with its label even when it fails the rule, and MUST remain listed, not choosable.
> Where a picker would select the only remaining option automatically, it MUST do so only when
> exactly one remaining row is pickable. `== null` MUST hold when the property is absent, and
> `!= null` when it is neither absent nor blank; a presence test MAY name a property of any type. A
> value comparison MUST be on a string, integer or boolean field or a to-one relation's key, and a
> literal that is not a value of the compared property's type MUST be reported as an authoring
> error. `pickable` MUST NOT be read as a constraint on writes: a write that does not come through a
> picker is not governed by it.
>
> Each of the following MUST be reported as an authoring error: `pickable` on a relation that is not
> a `manyToOne` or `oneToOne`, on a `subset`, on a composition parent or on a `function: EntityStatus`
> relation; `pickable` together with `leafOnly`; a missing `when`; an `else` other than `mark` or
> `hide`; a term that names a path, or a property that is not a field or to-one relation of the
> target; and a term without the comparison shape, which MUST NOT be read as always true nor as
> always false. For a target owned by another model the properties MUST be checked against the
> owning model at generation.

- **`whenTargetDeleted: restrict | nullify | cascade | keep`** says what deleting the referenced
  record does to the rows of this entity that point at it. `restrict` (the default, also when the
  key is absent) refuses the delete while any row references the target; `nullify` clears the
  reference; `cascade` deletes the referencing rows with it; `keep` leaves the reference in place,
  pointing at a target that no longer exists - the reference outlives its target, which is what a
  [reversal bound to the source's delete](transitions-and-postings.md#an-amended-source-rewrites-its-posting) follows. The rule
  is declared on the referencing relation and holds across models; `keep` is accepted on a relation
  to a target owned by another model only.

> **Normative.**
> A conforming generator MUST refuse the delete of a record that is referenced through relations
> declaring or defaulting to `restrict` with ONE validation outcome naming every referencing entity
> and the number of its rows, resolved for the reader's language like a check message, the
> entities named by their translated labels. Under `nullify` it MUST clear the referencing rows' key, and under
> `cascade` it MUST delete the referencing rows through their own delete path so that their rules
> apply in turn - both in the same unit of work as the target's delete, so a failure leaves the
> target in place. Under `keep` it MUST NOT refuse the target's delete and MUST leave the referencing
> rows, their key included, unchanged; a read of the relation then resolves to no target. A generator
> MUST reject `keep` on a relation whose target is owned by the declaring model. The rule MUST hold
> whether or not the target is owned by the declaring model, and
> for system and workflow deletes alike. A generator MUST reject `nullify` on a `required` relation,
> and `whenTargetDeleted` on a composition relation or on a `function: EntityStatus` relation. A
> file that declares no `whenTargetDeleted` MUST behave as if every plain to-one declared `restrict`.

A to-one names a record that exists. A create or an update that names a target with no row behind it
is refused, whichever model owns the target.

> **Normative.**
> A conforming generator MUST refuse a create or an update that names a to-one target with no row
> behind it with a 400 naming the relation and the id, same-model and cross-model alike, a
> self-reference and a composition master included; an attachment upload MUST check its master
> before it stores the file. The check is in the generated application, never a database
> constraint. It MUST run before a document number is drawn, so a refused create spends no number.
> An update MUST be asked only about the references it changes, so a row stored earlier stays
> editable. A target whose model is not deployed is let through with a warning. A relation declaring
> `whenTargetDeleted: keep` is exempt, because its reference outlives its target by declaration.
>
> The refusal is a catalog entry, `checks.fieldReferenceMissing`, naming the relation by its label
> and the id, and carries the relation as its field; a conforming generator MUST seed it into the
> default-language catalog with the other refusals it makes on its own.

- **`fixedAfterCreate: true`** on a plain `manyToOne` / `oneToOne`: the target is picked on create
  and fixed afterwards, with the rules of
  [fixedAfterCreate](field-behaviour.md#fixedaftercreate--set-on-create-fixed-afterwards). A composition's master is
  fixed already, so the key is accepted there and changes nothing.
- **`fixedWhenReferenced: true`** on a plain `manyToOne` / `oneToOne`: the reference cannot be
  re-picked by a user update while other records reference this row, with the rules of
  [fixedWhenReferenced](field-behaviour.md#fixedwhenreferenced--fixed-while-the-row-is-referenced) - the update-side
  counterpart of `whenTargetDeleted`.

> **Normative.** A `composition: true` to-one declares that the owning entity's rows are OWNED by
> the referenced record. Deleting the referenced record MUST NOT leave them behind. A conforming
> generator MUST, for every composition, either delete the children with the master or reject the
> master's deletion; the choice is `whenMasterDeleted` on the composition relation, and its default
> is `cascade`.

- **`whenMasterDeleted: cascade`** (the default; the key may be omitted) - deleting the master
  deletes every child of this relation first. Each child's deletion MUST be a deletion in full: its
  own composition children are deleted with it, the reactions bound to its deletion observe it (so
  aggregates and roll-ups over the child relinquish what they counted), and whatever the model
  records about a deleted row is recorded. The master's deletion and the children's MUST be one
  atomic unit: either all of them are durable, or none is and the master still exists.
- **`whenMasterDeleted: refuse`** - deleting the master MUST be rejected while any child of this
  relation exists, with a message naming the master and the child entity, resolved for the
  reader's language like a check message, the entities named by their translated labels, and
  nothing MUST be deleted. The master becomes deletable once the children have been removed.

> **Normative.** Where a master owns several compositions, every `refuse` MUST be decided before the
> first cascade deletes a child row, so a refused deletion touches no child - including whatever a
> child's deletion would have recorded or triggered outside the transaction.

> **Normative.** Both outcomes MUST hold for every writer that can delete the master, not only for a
> deletion requested through a generated interface: a reaction, a scheduled write and a cascade from
> a further master reach the same rows.

A row deleted by a cascade is refused what its own delete is refused. The cascade asks first, so a
refused row leaves everything in place.

> **Normative.**
> A cascade MUST ask each row it would delete the refusals that row's own delete meets - its period
> lock, `immutableWhen` / `immutable`, and a `forbidWhen` covering the delete - before anything is
> written: no nullify, no earlier cascade, no history row. The master's delete is refused with the
> child's own message and status (409 for a lock, 400 for a `forbidWhen`), and the whole delete
> stays all-or-nothing. A child with nothing to refuse adds no check. The inherited master lock and
> a process `whenDeleted: refuse` are the master's own concern and are not asked again per child.

`whenMasterDeleted` is valid only on a relation that declares `composition: true`, and only on the
entity's first composition (its composition parent). Elsewhere, and for any value other than
`cascade` or `refuse`, it MUST be rejected.

- **`inlineCreate: false`** on a to-one relation removes the inline "New" from every picker generated
  for it - the record form, the document header and the document item dialog - so a target row is
  created only through its own surfaces or a declared create-from. The default is `true`.

> **Normative.** A conforming generator MUST NOT offer inline creation of the target in any picker
> it generates for a to-one relation declaring `inlineCreate: false`. `inlineCreate` on a relation
> that is not a to-one, and on a subset relation, MUST be reported as an authoring error.

#### follows — a to-one that follows a lookup

A value the system will fill should be visible, and changeable, before the save. `follows:` on a
to-one relation states how the record is found from what the user types, in one of three shapes:

```yaml
- { name: Parent,          kind: manyToOne, to: Account,         follows: "longestPrefix(number)" }
- { name: Category,        kind: manyToOne, to: Category,        follows: "lookup(id, substring(number, 1, 1))" }
- { name: SettlementClass, kind: manyToOne, to: SettlementClass, follows: "Parent.SettlementClass" }
```

The parent of account `5081` is the account numbered `508` if there is one, else `50`, else `5`; its
category is the one whose key is the first digit; its class is the one its parent carries.

> **Normative.** `follows:` is valid on a same-model `manyToOne` / `oneToOne` that is not
> `function: EntityStatus`, a composition, `personal`, `partner`, `owner`, calculated, `dependsOn`,
> `fixedAfterCreate`, `fixedWhenReferenced`, `init`-ed or a subset, as
> `longestPrefix(<text field>[, <target field>])`, `lookup(<target field>, <text field>)`,
> `lookup(<target field>, substring(<text field>, <from>, <length>))` or `<to-one>.<to-one>`; any
> other expression, an operand of another type, and a path that does not end at the relation's own
> target are authoring errors. A write MUST store the found record when the relation arrives empty,
> MUST NOT replace a record the caller sent, MUST, on an update that leaves the relation out, keep
> or follow the stored record as stated below, MUST leave the relation as it is when no record, or
> several records, match, and MUST evaluate the lookups by text before the `<to-one>.<to-one>`
> relations, and each of those after the relation it reads through. A `longestPrefix` MUST consider
> proper prefixes only. A generated form that edits the relation MUST recompute it when an input
> changes while it is empty or holds the record the form last computed, and MUST NOT change it once
> it holds another. A read-only following relation is derived instead, by the rules below.

A following relation may name the record it takes when there is nothing to follow, and may be
read-only:

```yaml
- { name: SettlementClass, kind: manyToOne, to: SettlementClass, required: true,
    follows: { of: Parent.SettlementClass, otherwise: None } }       # the parent's class, else None
- { name: Category, kind: manyToOne, to: Category, required: true, readOnly: true,
    follows: "lookup(id, substring(number, 1, 1))" }                 # derived on every write
```

`follows: { of, otherwise }` is the scalar form plus a fallback: `otherwise` is a record of the
relation's target, by key or by the name of a seeded row. Beside `readOnly: true` the relation is
derived - shown, never picked, and computed again on every write.

> **Normative.** `follows:` on a to-one relation is an expression or a mapping
> `{ of: <expression>, otherwise: <key or seeded name> }`; any other key in the mapping, a mapping
> without `of`, a name that is no seeded row of the target and a key the model's own seeds of the
> target do not hold are authoring errors. A write that would store the relation empty MUST store
> the `otherwise` record instead, and a following relation that names one MAY be `required`.
> `follows:` MAY stand beside `readOnly: true`; such a relation MAY be `required`, and the field it
> follows MUST NOT be `readOnly` or numbered. Every write of the record - a create and an update, by
> any writer - MUST store for a read-only following relation what its expression gives for the
> record as written, or the `otherwise` record when it gives nothing, and MUST NOT store a value the
> caller sent for it or keep the stored one. When it gives nothing, no `otherwise` is named and the
> relation is `required`, the write MUST be refused as a validation error naming the field or
> relation it follows, unless that input is itself missing. A generated form MUST render a read-only
> following relation disabled, MUST NOT require it of the user, and - where it previews `follows:` -
> MUST show the `otherwise` record where the expression gives nothing and recompute a read-only
> relation on every change of its input.

An update that leaves a following relation out does not always keep the stored record. A record the
user picked stays, and one that was followed follows its input: renumbering account `71235` to
`7Q123` leaves it without a parent, unless the user had filed it under an account of their choice.

> **Normative.** On an update in which a following relation that is not read-only arrives empty or
> is left out, a write MUST keep the stored record when the input the relation follows is unchanged,
> and when the stored record differs from what the stored input gives at the time of the write - its
> `otherwise` record included. In every other case the write MUST store what the changed input
> gives: the matching record, the `otherwise` record, or none. For a `<to-one>.<to-one>` relation
> the input is the relation it reads through, as this write stores it. A `required` relation left
> without a record MUST be refused as a missing required value.

### Many-to-many

There is no `manyToMany` materialisation - the kind is parsed but never turned into a join table. Model n:m as an **explicit intermediate entity** holding a `composition` to one side, a `manyToOne` to the other (which may be cross-model via `model:`), plus any bridge fields:

```yaml
- name: SalesInvoiceCustomerPayment
  fields:
    - { name: id,     type: integer, primaryKey: true, generated: true }
    - { name: amount, type: decimal, precision: 18, scale: 2, required: true }  # partial allocation
  relations:
    - { name: SalesInvoice,    kind: manyToOne, to: SalesInvoice,    composition: true, required: true }
    - { name: CustomerPayment, kind: manyToOne, to: CustomerPayment, model: customer-payments, required: true }
```

The intermediate entity is a real entity you can read, seed and report on — which is usually what a real n:m relationship needs anyway.

### Subset — a value set, not a row set

The Many-to-many section holds that a real n:m is an explicit intermediate entity — a real
entity you can read, seed and report on, which is usually what an n:m relationship needs anyway.
*Usually* has one principled exception: the record that merely holds a SUBSET of a small
lookup's rows. There is no data on the pairing, no navigation from the lookup back, and no
consumer of the pairs as rows — the intermediate entity would be pure overhead, and the author
would be writing a real entity to express a checkbox group.

`subset` says that directly:

```yaml
relations:
  - { name: payerTypes, kind: subset, to: PayerType, required: true }
```

The record stores the selected target keys as one value — comma-separated, in ascending numeric
order, de-duplicated; an empty selection is the absent value, never an empty string. That shape
is normative and not authorable: no attribute may set the delimiter, the ordering or a length,
and `required` means at least one selected (the stored value is non-null). A seed row sets the
value by the relation's authored name in the same shape (`payerTypes: "1,3"`).

The target must be an entity of this model; `where` narrows the offered rows exactly as it does
on a to-one; `major` and `size` keep their meanings. Everything that describes a to-one foreign
key or a row set is rejected at parse: `composition`, `init`, `function`, `dependsOn`,
`through`, `personal` / `partner`, calculated actions, `show`, `leafOnly`, and a cross-model
`model:`.

A conforming generator SHOULD render a multi-select over the target's rows and SHOULD resolve
the stored keys to the target's labels wherever the value is read. The moment the pairing
carries data, needs reverse navigation, or must be consumed as rows — per-row fan-out, reverse
registers, roll-ups, reports — it has outgrown a value: model the intermediate entity. A report
dimension or filter over a `subset`, and a uniqueness key spanning it, are rejected for the
same reason.

### Multi-model applications

A non-trivial domain is rarely one project. The intent layer lets you split it into **several intent projects** — one `*.intent` each — that reference each other across models, **reuse** single master-data entities instead of redefining them, and contribute their screens to one **shared shell**.

Each module can be its own repository, versioned and shipped independently as a build artefact and consumed by others as a dependency — so a `currencies` or `customers` module is published once and reused across many applications.

#### Reuse, don't redefine — `uses`

Master / reference data (`Customer`, `Country`, `Currency`, `UoM`) is owned by **one** project. Every other project that needs it stores an **integer FK** and renders a dropdown sourced from the owner's service — it does **not** generate the owner's table or API.

Declare the dependencies in a top-level `uses:` block, then point a `manyToOne` / `oneToOne` relation at the alias with `model:`:

```yaml
name: customers
uses:
  - { model: countries }                        # project defaults to the model alias
  - { model: currencies, project: currencies }  # set project only when it differs from the alias
entities:
  - name: Customer
    fields:
      - { name: id,   type: integer, primaryKey: true, generated: true }
      - { name: name, type: string,  required: true }
    relations:
      - { name: Country,  kind: manyToOne, to: Country,  model: countries }
      - { name: Currency, kind: manyToOne, to: Currency, model: currencies }
```

> **Normative.**
> A cross-model relation must be `manyToOne` / `oneToOne`, its `model:` must be listed in `uses:`, and it **cannot** be `composition: true` — a detail cannot be owned across models. The consumer stores a projection of the owner entity so the FK dropdown resolves against the owner's live service.

#### A dependency that may be absent — `optional`

A model may use another for one feature only - expense lines billed to a project - while some
applications ship it without the other model. Marking the `uses:` entry `optional: true` lets the
model be generated either way: where the other model is available it means what a `uses:` entry
always meant; where it is not, the model is generated without it and without everything that
depends on it, and the generator says what it left out.

```yaml
uses:
  - { model: projects, optional: true }
```

Left out where the optional model is absent: the relations to it, every list item naming it by its
alias (an `exists` / `notExists` check, a `related` register, a `generates`, a roll-up, a schedule, a
report's union member), and every construct naming such a relation by a path from its own entity -
the entity's `order`, `list` and `subtitle` entries and checks, a form's fields, a roll-up `via` it,
and a report, which goes whole.

> **Normative.**
> `optional`, when present, MUST be a boolean; omitted, it is `false`. A relation whose `model:` is
> an optional entry MUST NOT be `required: true`, part of a `unique` key or the `per` of a number
> series. A generator MUST treat an optional model as ABSENT when, at generation, it cannot read
> that model's generated definition, and MUST then generate the declaring model exactly as if it
> declared none of: the `uses:` entry; every list item whose `model`, `uses` or `fromUses` names
> the entry; every relation to the model; and every `order`, `list` or `subtitle` entry, check,
> form field, roll-up `via` and report that names such a relation by a path walked from its own
> entity over relations of the same model. A check that stays MUST keep the message translation key
> it has when nothing is left out. The generator MUST report what it left out, and MUST NOT emit
> anything that refers to the absent model. A model that would not be valid with its optional
> entries left out this way MUST be rejected at parse time, whether or not the models are
> available. Where an optional model is available, a generator MUST treat the entry as a `uses:`
> entry without `optional`.

#### One shared shell — contributions, not app-hopping

Each project generates its own standalone shell (handy to run one domain in isolation). They **also** contribute their entities as grouped perspectives to a single **shared shell**, so the user never jumps between per-project UIs. Two pieces drive this:

**1. `group:` on an entity** places its perspective under a named navigation group:

```yaml
entities:
  - name: Customer
    group: partners        # appears under the "Partners" group in the shared shell
```

The entity references the group **id** only.

**2. A navigation project defines each group once.** Group ids are declared in one dedicated project so they are not redeclared per domain (the shell drops duplicate group ids). The domain entities then reference these ids (`group: sales`, `group: settings`, ...), and the shared shell aggregates every contributed perspective into its sidebar, ordered by each group's declared order.

#### Generate leaf-first, then publish everything

Cross-model dropdowns read the **owner's already-generated model** at generation time and call the **owner's live service** at runtime, so order matters:

1. **Generate the owners (leaves) first**, then their consumers.
2. **Publish everything** — every owner must be live for a consumer's cross-model dropdown to resolve.
3. **Open the shared shell** — one grouped sidebar over every module.

Because table names are [intent-prefixed](data-and-naming.md#naming-and-tables), the projects share one schema without colliding.

### related — list the records that reference this entity

An entity page shows its own fields, and a document shows its composition items. An entity that is
the **target** of associations has no way to show the records pointing at it — a project-month and
its per-employee timesheet lines, a customer and its invoices, an account and its journal entries,
a supplier and its purchase orders. `related:` declares that register, on the referenced entity:

```yaml
- name: ProjectTimesheet
  related:
    - entity: EmployeeTimesheet          # the referencing entity
      model: employee-timesheets         # omit when it is declared in this model
      via: projectTimesheet              # omit when it points here exactly once
      label: Employee Timesheets         # omit for the pluralised entity name
      show: [number, employee, totalHours, status]   # omit for the source's own list columns
```

The register renders on the referenced record's page, filtered to that record, and each row opens
the referencing record's own page.

It is a **window, not an owner**. The listed records belong to their own entity — their own
lifecycle, their own pages, their own processes — so the register lists them and stops there. That
is what separates it from a composition child, which *is* edited in place as a detail or
document-items collection.

**Why the referenced side declares it.** Generation is per model and leaf-first: the model being
referenced is generated before, and generally knows nothing about, the models that reference it.
A declaration on the referencing side could therefore never reach the page it wants to appear on.

> **Normative.**
> `entity` is required; a `model:` must be listed in `uses:`.
> `via:` is required when — and only when — the referencing entity reaches this one through more
> than one relation (an invoice naming the same company as both issuer and recipient). A generator
> MUST reject an ambiguous register rather than choose a relation for it.
> Every `show:` name MUST be a field or relation of the referencing entity or, when that entity is
> `audit: true`, one of its four audit columns, matched case-insensitively. An audit column named on
> a source that is not `audit: true` MUST be reported as an authoring error whose message names the
> missing flag. The `show:` names of a cross-model register are resolved against the owner model, as
> its columns are.
> A generator MUST NOT offer create, update or delete affordances in a register — the referencing
> entity's own pages own those.
> A composition child MUST be rejected rather than listed: it is already rendered as an editable
> collection, and a second read-only rendering of the same rows is two panels over one collection.
> A generator MUST resolve a cross-model register against the owner model, and MUST fail loudly when
> that model cannot be found, rather than emitting a register with no columns.
> Field visibility rules (a role-scoped or otherwise withheld property) apply to a register's columns
> exactly as they apply to the referencing entity's own lists.

> **Normative.**
> Each row of a same-model register MUST offer the referencing record's own per-record actions that
> apply to that row, decided by the row's status and the caller's roles, and the register MUST read
> its rows again once one has run. This does not relax the register's
> read-only rule: the actions are the source entity's declared operations, guarded by their own
> endpoints. A cross-model register MUST NOT offer actions.
