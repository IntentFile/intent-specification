# The Intent File Specification 1.26 — Roll-ups, aggregates and settlements

[Table of contents](README.md) · previous: [Integrations, inbound, outbound, imports and exports](integration.md) · next: [Expansions and create-from](generates.md)

### rollups — denormalised parent totals

```yaml
rollups:
  - { name: memberLoanCount, entity: Loan, via: member, field: loanCount }        # count
  - { name: invoicePaid, entity: Allocation, via: SalesInvoice, field: paid,      # sum + balance + status
      op: sum, of: amount, capacity: total, balance: balance,
      status: Status, statusWhenFull: 7, statusWhenPartial: 6 }
```

A count roll-up keeps a counter on a parent current as its children change. With `op: sum` the roll-up keeps `field` equal to the sum of the children's `of` field, can maintain a `balance` (= `capacity - sum`), and can flip a `status` relation to `statusWhenFull` / `statusWhenPartial`. Sum roll-ups **compose transitively** across a multi-level composition (a leaf edit updates the mid total, then the top total); recomputation stops when values stop changing.

The summed field and the parent's columns may be counts as well as amounts: a session's seats against
the places of its bookings, a project's hour budget against its timesheets' hours.

> **Normative.**
> A sum roll-up's `of`, `field`, `capacity` and `balance` MAY each be an `integer`, `long` or decimal
> field, in any combination. A conforming generator MUST maintain the total, the balance, the capacity
> check and the refusal placeholders over integral columns as it does over decimal ones, MUST write a
> value into an integral column in that column's type, and MUST compare a recomputed value with the
> stored one in the stored column's type, so a recompute that changes nothing writes nothing. A
> column owned by another model MUST be typed from the owning model.

With `op: latest` the roll-up keeps `field` equal to the `of` value of the child with the greatest
`by` - the parent's current value read off its history, such as a currency's rate from its dated
rate rows:

```yaml
rollups:
  - { name: currentRate, entity: CurrencyRate, via: currency, field: rate,
      op: latest, of: rate, by: validFrom }
```

> **Normative.**
> A roll-up declaring `op: latest` MUST keep the parent's `field` equal to the `of` value of the
> child row with the greatest `by`, recomputed on the child's create, update, delete and
> re-parenting, and MUST leave `field` without a value when the parent has no children. `of` and
> `by` are REQUIRED with `op: latest`; `by` MUST name a `date` or `timestamp` field of the child,
> and `field` MUST have the type of `of`. `capacity`, `balance`, `status`, `statusWhenFull` and
> `statusWhenPartial` together with `op: latest` MUST be reported as authoring errors. Which of
> several children sharing the greatest `by` is copied is not specified.

A status the roll-up sets, it also **relinquishes**. The first move into `statusWhenFull` or `statusWhenPartial` — a move from a status that is neither of the two — records the status the parent held until then; moves between the two roll-up-owned statuses keep that record unchanged; when the sum returns to zero and the parent still holds one of those two statuses, the recorded status is restored and the record cleared. A parent holding any other status at that moment is left unchanged — a document voided by hand while partially paid stays voided when its allocation goes; the roll-up relinquishes only what it set. A declared `statusWhenEmpty` was considered and rejected: a fixed return status is wrong for every document that entered the roll-up's region from a different status than the declared one, and only the roll-up knows which status it displaced.

**Normative.** A conforming implementation MUST restore the displaced status on every path that takes the
sum to zero — the child's create, update, delete and re-parenting — in the same write as the recomputed
amounts, so the parent's consumers observe one change. It MUST relinquish only `statusWhenFull` /
`statusWhenPartial`, never a status set by another writer. It MUST keep the displaced status
system-owned: not editable, not rendered on a generated surface, not overwritten by a user's write of
the parent. A roll-up-owned status with no recorded predecessor is not always a gap. Where the roll-up declares
both seeds, a parent holding `statusWhenFull` when the sum returns to zero MUST be moved to
`statusWhenPartial`, and a parent holding `statusWhenPartial` MUST be left unchanged without a
report: a parent that held `statusWhenPartial` when the sum first moved displaced nothing. Where the
roll-up declares one seed, a roll-up-owned status with no recorded predecessor - a parent set to
the seed by hand, or one that reached it before the implementation kept the record - MUST be left
unchanged and reported, not replaced by a guess. With a declared [`lifecycle`](lifecycle.md#lifecycle--the-legal-status-graph) on the parent, the moves the
roll-up makes back are transitions like the moves in, and the edges MUST be declared for them. The
format has no `statusWhenEmpty`; the key MUST be rejected as unknown.

A roll-up may name one seed. Naming only `statusWhenFull` makes it own the full band, naming only
`statusWhenPartial` the partial one; a sum outside the named band gives the status back as a zero
sum does.

```yaml
rollups:
  - { name: assetDepreciated, entity: Depreciation, via: Asset, field: depreciated,
      op: sum, of: amount, capacity: cost, balance: bookValue,
      status: Status, statusWhenFull: FULLY_DEPRECIATED }
```

> **Normative.**
> A roll-up declaring `status:` MUST declare `statusWhenFull`, `statusWhenPartial` or both; naming
> neither MUST be reported as an authoring error. A roll-up naming only `statusWhenFull` MUST move the
> parent to it while the sum is positive and at or above the capacity, and one naming only
> `statusWhenPartial` while the sum is positive and below it. A sum outside the named band MUST
> relinquish the status as a zero sum does, on every path that changes the sum. A roll-up declaring
> both seeds MUST behave as before.

A flow and a roll-up may both write the same status. While the roll-up holds it, the flow's write
lands on the status the roll-up displaced, so the roll-up hands back the status the flow reached.

> **Normative.**
> While a record stands in a status a capacity roll-up owns (`statusWhenFull` /
> `statusWhenPartial`), a `setRelationField` step that writes that record's status MUST write the
> displaced status instead, so the roll-up restores the status the flow reached, not the one the
> payment found, when its sum returns to zero. A transition naming the owned status in `from` and a
> create-from's `sourceStatus` hook are not redirected.

Roll-ups are recompute-on-event (self-healing), so they are **eventually consistent, not transactionally exact** under heavy concurrency.

**Normative.** A roll-up MUST recompute on the child's create, update and delete, whatever its `op`
reduces the children to — the event set is a property of the construct, not of the aggregation. On an
update the affected parent is the one the child names after the edit. The recompute MUST be a
reduction of the children read back for the parent rather than an applied delta, so recomputing after
an edit that touched nothing the roll-up reads writes nothing.

A child amount that fits its own column can still take its parent's total past the bound of the
parent's column. The child is refused before anything is stored, whichever way the total is kept.

> **Normative.** A child write whose parent total would exceed the bound of the parent's column MUST
> be refused with a validation outcome (400 where the surface is HTTP) naming the field by its label
> in the language of the refused request, the value it would become and the largest value the column
> holds - not by the entity's or the field's identifier - and MUST store nothing: a document item
> and its master's recalculated totals are one unit of work, and a `sum` roll-up onto a local parent
> is pre-checked on the child's write, `where` applied and the incoming row counted. A cross-model
> parent is not pre-checked.

**Normative.** Moving a child to another parent — an edit of its `via` relation and nothing else — MUST
leave both parents' totals right: the parent that received the child recomputes, and so does the parent
it left, which MUST NOT go on counting a child that is no longer its own.

A roll-up may say which children count, and when its ceiling is checked:

```yaml
rollups:
  - { name: contractCommitted, entity: CallOff, via: Contract, field: committed, op: sum, of: total,
      capacity: ceiling,
      where: [ { field: Status, op: ne, value: CANCELLED } ],
      guardAt: ISSUED,
      message: "Only {remaining} left of {capacity}; this call-off asks {requested}." }
```

`where:` is a list of `{ field, op, value }` terms over the child's own properties, `eq` or `ne`,
their AND; only the rows that satisfy it are reduced. `guardAt:` names the child's status at which
the `capacity` check runs - for a child whose amount is a document total that only exists once its
lines are in - instead of on every write. `message:` is the refusal's text, with `{capacity}`,
`{sum}`, `{remaining}` and `{requested}` resolved.

> **Normative.**
> A roll-up declaring `where:` MUST reduce only the children that satisfy every term, MUST recompute
> the parent when a child enters or leaves the set as it does on a create or a delete, and MUST
> count a row the filter excludes against neither the total nor the capacity. `op` MUST be `eq` or
> `ne`; a status value MAY be named by its seeded name. A roll-up declaring `guardAt:` MUST evaluate
> its capacity check when the child is persisted carrying that status, after the child's own derived
> values are computed, and MUST NOT evaluate it on other writes; without `guardAt:` the check MUST
> run on every write of the child as before. A refusal MUST carry `message` with its placeholders
> resolved, or the implementation's default text when none is authored. `guardAt:` without
> `capacity`, `guardAt:` on a child without a `function: EntityStatus` relation, a `where:` term
> naming a property the child does not carry, and an `op` other than `eq` / `ne` MUST be
> reported as authoring errors. A capacity check not gated by `guardAt:` MUST be decided against the children committed together
> with the write it judges: two concurrent child writes that each fit alone but not together MUST NOT
> both commit. An implementation is not required to serialise a check gated by `guardAt:`.
>
> A capacity check not gated by `guardAt:` MUST also hold for a child that leaves its parent -
> deleted, deleted together with a record that owns it, or moved to another parent: when the child
> counts in that parent, its amount is negative and the sum of the children left exceeds the
> capacity, the delete or the move MUST be refused with the refusal the check defines - `{sum}` the
> total with the child, `{requested}` what taking it out adds - decided together with the removal,
> and MUST write nothing. A child whose amount is zero or positive MUST NOT be refused for leaving,
> nor a child deleted together with its parent. A check gated by `guardAt:` is not evaluated on a
> removal.

A `where:` term whose `value` is `null` tests whether the property has a value at all - the one test
that selects the children where it has none, since every other comparison leaves an empty property
out:

```yaml
      where: [ { field: Storno, op: eq, value: null } ]   # not a reversal
```

> **Normative.**
> A `where:` term with `value: null` MUST hold exactly when the property has no value under
> `op: eq`, and exactly when it has one under `op: ne`, on a field and on a to-one relation alike,
> and MUST NOT be reported as an authoring error. A roll-up MUST apply it the same way to the
> children it reduces and to a row its capacity check tests. `null` MUST NOT be read as a string
> literal or as a status name. A schedule's `where` and a create-from's `items: where` read a `null`
> value under `eq` / `ne` the same way.

> **Normative.**
> A roll-up declaring `where` MUST recompute its parent when a transition, a create-from's
> `sourceStatus` flip or a `setRelationField` step moves a child's status, as it does on the
> child's create, update, delete and re-parenting. A roll-up without `where` is not concerned: a
> status move writes no column it reads.

A roll-up reads the columns its child carries as well as those the child declares: a
`function: Attachment` or `function: Snapshot` child's `FileName`, `ContentType`, `FileSize`,
`StoragePath` and `Uuid` (and a snapshot's `Version`), and the `CreatedAt`, `CreatedBy`,
`UpdatedAt` and `UpdatedBy` of a file child or an `audit: true` entity. The newest upload mirrored
onto its parent:

```yaml
rollups:
  - { name: latestLogo, entity: CompanyLogo, via: Company, field: logo,
      op: latest, of: StoragePath, by: CreatedAt }
```

> **Normative.**
> A roll-up's `of`, `by` and `where` MUST accept, matched case-insensitively, the columns its child
> carries: on a `function: Attachment` or `function: Snapshot` child `FileName`, `ContentType`,
> `FileSize`, `StoragePath`, `Uuid` and the four audit columns, on a snapshot also `Version`, and on
> an `audit: true` entity the four audit columns. They MUST be typed as `FileSize` a whole number,
> `CreatedAt` / `UpdatedAt` timestamps, `Version` an integer and the others text, and every type
> rule of the roll-up MUST apply to them. On any other child they MUST be reported as authoring
> errors. With `op: latest`, `of` and `by` are required, `by` MUST be a date or timestamp, `field`
> MUST have the type of `of`, and a parent with no children MUST have no value in `field`.

A capacity may be a measure rather than a limit. With `enforce: false` the roll-up keeps its sum
and its `balance` against the `capacity` and refuses nothing: a budget of hours against the hours
booked, where the overrun is what the record is there to show.

```yaml
rollups:
  - { name: projectActualHours, entity: ProjectTimesheet, via: Project, field: actualHours,
      op: sum, of: approvedHours, capacity: budgetHours, balance: remainingHours,
      enforce: false }
```

> **Normative.**
> A roll-up declaring `enforce: false` MUST NOT install a capacity check on the child, whether or
> not it would be gated, and MUST maintain `field` and `balance` as a capacity roll-up does. For
> such a roll-up a parent whose capacity has no value MUST have no balance, and the balance MUST be
> recomputed from the stored sum on the parent's own create and update, so that an edit of the
> capacity is reflected in the same write. A roll-up without `enforce:`, or declaring
> `enforce: true`, MUST behave as before. `enforce:` without `capacity:`, `enforce: false` together
> with `guardAt:` or `message:`, and `enforce: false` on a roll-up whose parent is owned by another
> model MUST be reported as authoring errors. A check that a total fits the parent's column, where
> one is installed, is not a capacity check and is unaffected. Where the child is owned by another
> model, the report that the capacity check is not installed MUST NOT be made for a roll-up
> declaring `enforce: false`.

A roll-up writes onto the child's own parent. For a total grouped by SEVERAL relations, or one that must live in its own referenceable entity, use [`aggregates`](#aggregates--keyed-cross-entity-totals). Either way the recompute persists only the derived columns, so a concurrent edit to another column of the same row is never reverted.

The fields a roll-up writes belong to it. Declaring a target `readOnly` is not needed and changes
nothing.

> **Normative.**
> The fields a roll-up writes - its `field`, whatever its `op`, and the `balance` of a capacity
> sum - MUST be read-only whether or not the author marks them. A create MUST drop a value sent for
> a target, an update MUST keep the stored value (a differing value is ignored, not refused), and a
> target has no value until the first child arrives. A target declared `required` with no
> server-side source (`defaultValue`, `calculatedOnCreate`) MUST be refused at generation. A
> cross-model parent's target belongs to the model that owns it.

The parent MAY be owned by another model. A roll-up whose `via` relation is a cross-model reference maintains a field on an entity that model owns: the child stays local (it owns the event that drives the recompute) while the parent's coordinates come from the owner's model, so a time-tracking model can keep an `actualHours` total on a project the projects model owns.

A cross-model parent MAY also declare `capacity` and `balance`. Both are arithmetic on the parent's own numeric columns — the capacity is read, the balance is written alongside the sum — and the overdraw check they install belongs to the **child**, which is local on this direction. That is what lets both sides of an n:m allocation be guarded from the module that owns the link rows: an invoice cannot be paid past its payable, and the payment it is paid from cannot be applied past its amount.

**Normative.** For a cross-model parent, the `via` relation's model MUST be declared in [`uses`](relations.md#reuse-dont-redefine--uses), and the parent's `field`, `capacity` and `balance` are validated against the owner's model at generation time rather than against the local document. A conforming generator MUST report a roll-up it cannot resolve (an undeclared model, or a column the owner does not have) instead of dropping it silently, MUST refuse a cross-model `balance` declared without a `capacity` (the balance is defined as `capacity - sum`, so on its own it names a column nothing fills), and MUST enforce the capacity on the child's own write path with the same refusal a same-model roll-up emits. The `status` variant remains local-only: it moves the parent through the owner's own status values, which belong to the model that owns the parent.

#### A child owned by another model — `model` / `parent`

The CHILD may be owned by another model too. An n:m pairing puts the link entity with the document that owns one side of it, and the other side's total is then inexpressible: a `sales-invoices` model owns `SalesInvoiceCustomerPayment` and declares the invoice's `paid` / `balance` locally, but `CustomerPayment.allocated` — the sum of the same rows — belongs to `customer-payments`, whose model may not mention a foreign child. "Is this payment fully applied?" is then answered by a register report instead of a stored, filterable number that a list column, a dashboard figure or a schedule's `where` can read. Two keys on the entry, declared by the module that owns the PARENT:

```yaml
uses:
  - { model: sales-invoices }

entities:
  - name: CustomerPayment
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: amount,    type: decimal }
      - { name: allocated, type: decimal, readOnly: true }
      - { name: unapplied, type: decimal, readOnly: true }

rollups:
  # CustomerPayment.allocated = the sum of the payment's allocation rows, which sales-invoices owns;
  # unapplied = amount - allocated, the operationally interesting figure.
  - { name: paymentAllocated, entity: SalesInvoiceCustomerPayment, model: sales-invoices,
      parent: CustomerPayment, via: CustomerPayment, field: allocated,
      op: sum, of: amount, capacity: amount, balance: unapplied }
```

- **`model:`** — the [`uses`](relations.md#reuse-dont-redefine--uses) alias of the model that owns `entity:`; the same key, with the same meaning, a [schedule](schedules.md#schedules) takes for a cross-model source.
- **`parent:`** — the local entity whose `field:` the total lands on. It is authored rather than derived because a foreign child's relations are not in this document: nothing here can walk `via` to a target the way a local roll-up does.
- **`via:`** — a to-one relation of the FOREIGN child that points at `parent:`.

The mirror direction — a local child, a foreign parent — needs no new key: the child's `via` relation carries its own `model:` alias, as described above. The total is maintained on the same terms as a local roll-up: recomputed from stored rows on every child create, update and delete, written targeted, and written only when it changes. The reads and the subscription are the OWNER's — the aggregate is computed over the rows as the owner stores them, from the events the owner's model publishes about them — so the dependency edge stays one-way (the consuming module already declares `uses:` the owner) and the owner model is unchanged and unaware.

> **Normative.**
> `model:` MUST be a declared `uses` alias. `parent:` is REQUIRED with `model:` and MUST be rejected without it (a local roll-up's parent is the target of `via`, and a second statement of it could only drift), and it MUST name a LOCAL entity — a total landing in a third model is that model's roll-up to declare, and writing it from here would invert the dependency edge. `via:`, `of:` and `by:` name properties of the foreign child and are validated against the owner's generated model, not the local document — the same design-time split every cross-model reference uses; a property the owner does not declare, and a `via` that references an entity other than `parent:`, MUST be rejected rather than generated, since keying the aggregate on foreign ids and looking the parents up by them would produce wrong totals silently.
> `capacity:` / `balance:` / `status:` are writes on the local parent and work as usual. The capacity GUARD does not: the check that refuses a child row overdrawing the parent belongs to the child's own write path, which the owner module generates, and a conforming generator MUST report that the guard is not installed rather than let a `capacity` pass for an enforced limit.
> A foreign row moved from one parent to another leaves the parent it left holding a contribution no event of the row's own names; that side is repaired when the owner model publishes a re-key notice for the relation (it does so for its own aggregates and roll-ups over the same relation). The parent the row moved TO is always correct, and deleting and re-creating the row is exact either way.
> A restricted (`visibleTo:` / `sensitive:`) foreign field does not propagate its restriction to the local total — the flag is not in this document. The restriction MUST be declared on the local field.

### aggregates — keyed cross-entity totals

A running total over the rows of one entity, grouped by one or more of its to-one relations and materialised into a separate entity keyed by the same relations:

```yaml
aggregates:
  - name: onHand
    of: StockMovement           # the source rows
    op: sum                     # sum (default) | count
    sum: quantity               # the summed field (op: sum)
    by: [Product, Store]        # the grouping keys
    into: ProductAvailability   # the target entity, keyed by the same relations
    field: onHand               # the target field holding the total
```

Where [`rollups`](#rollups--denormalised-parent-totals) denormalise a total onto the *parent* of a composition - one key, the child's own parent relation - an aggregate is keyed by **several** relations and lands in **its own entity**, so the result is a first-class row that other records can reference and that surfaces can list: on-hand stock per product and store, open exposure per customer, remaining allowance per employee and year.

**Normative.** Every name in `by` MUST be a to-one relation of both `of` and `into`. On each create, update and delete of a source row, a conforming generator MUST upsert the target row for that row's key-tuple and recompute `field` from every source row sharing the tuple - so a re-delivered or replayed event converges on the same value instead of accumulating. A source row with any grouping key unset belongs to no tuple and MUST be ignored. The recompute MUST persist only the aggregate column, leaving every other column of the target row untouched.

Like roll-ups, aggregates are recompute-on-event: **eventually consistent, not transactionally exact** under concurrency. A target row is ordinary data, so a surface over it carries the same visibility obligations as its source - an aggregate of a `sensitive` field is itself sensitive wherever the target is [personally scoped](roles-and-tools.md#personal-and-partner-surfaces).

Changing a grouping key MOVES a source row between tuples, and both sides are repaired: the tuple it
joined is recomputed, and so is the tuple it left, so no tuple keeps a contribution from a row that is
no longer in it. The previous keys cannot be recovered after the write, so a conforming generator
observes them before it. A tuple whose last contributing row leaves keeps its target row with a zero
total rather than disappearing.

### settlements — payment allocation

Auto-allocate payments across open invoices — the accounts-receivable pattern. Pair it with a `rollups` sum entry that maintains `paid` / `balance` / status.

```yaml
settlements:
  - name: autoAllocate
    junction: SalesInvoiceCustomerPayment
    invoice: SalesInvoice
    payment: CustomerPayment
    amount: amount
    total: total
    paid: paid
    pot: amount
    order: date                       # allocate oldest first; or a list: [date, number]
    match: [Customer, Currency]
    status: Status
    payableStatuses: [3, 4, 6]
```

#### The entry's keys

A settlement names three entities: the settled document, the payment, and the junction between them
that carries one allocated amount per row.

| Key | Names | Meaning |
| --- | --- | --- |
| `name` | - | the settlement's name, unique among the model's settlements; the document-side step is named after it |
| `junction` | an entity of the model | the allocation: a to-one relation to the document, a to-one relation to the payment, and the amount |
| `invoice` | an entity of the model | the settled document |
| `payment` | an entity of the model, or of another model the junction's relation names | the payment the money comes from |
| `amount` | a field of the junction | the amount one junction row allocates |
| `total` | a field of the document | what the document is owed in all; unset, it is zero |
| `paid` | a field of the document | the amount settled so far, kept by the paired roll-up over the junction; the allocation does not read it |
| `pot` | a field of the payment | what the payment carries in all |
| `order` | fields of the document | the order of allocation, described below |
| `match` | to-one relations of the document | the relations a document and a payment must agree on - the payer, the currency; optional |
| `status` | a to-one relation of the document | the document's status; optional |
| `payableStatuses` | identifiers of status records | the statuses in which the document is payable; optional |

The names in `order` and `match` are read on both sides: the payment carries fields and relations
of the same names. A document and a payment MATCH when, for every relation in `match`, both refer to
the same record; with no `match`, every payment matches every document.

A document's OPEN AMOUNT is its `total` less the amounts of its junction rows, and never less than
zero. A payment's UNALLOCATED BALANCE is its `pot` less the amounts of its junction rows. Both are
summed from the junction rows when an allocation runs. Neither is read from `paid`, which follows
the rows with a delay. Where the roll-up that keeps `paid` declares a `where`, the open amount
counts the junction rows that roll-up counts, so a row the roll-up excludes does not hold the
document's capacity.

> **Normative.** `name` MUST be present and MUST be unique among the model's settlements. `junction`
> and `invoice` MUST each name an entity declared in the model, and `payment` MUST be present. The
> junction MUST have a to-one relation to the `invoice` entity and a to-one relation to the
> `payment` entity. `amount` MUST name a field of the junction, and `total` and `paid` MUST each
> name a field of the document. Every name in `match` MUST be a to-one relation of the document.
> `status`, when present, MUST name a to-one relation of the document. A generator MUST report a
> violation of any of these as an authoring error. A generator MUST size every allocation from the
> junction rows as they are stored when the allocation runs, MUST NOT size it from `paid`, and MUST
> allocate only between a document and a payment that match.

#### A payable document — `status` and `payableStatuses`

Only a PAYABLE document is settled. `status` names the document's status relation and
`payableStatuses` lists the identifiers of the status records in which the document takes money -
issued, sent, partially paid. The list holds identifiers, not names.

```yaml
    status: Status
    payableStatuses: [3, 4, 6]
```

> **Normative.** Where the entry declares `status` and a non-empty `payableStatuses`, a document is
> payable when its status is set and its identifier is in the list. Where the entry declares
> `status` and no `payableStatuses`, or an empty one, a document is payable when its status is set.
> Where the entry declares no `status`, every document is payable and `payableStatuses` has no
> effect. A generator MUST NOT allocate to a document that is not payable, in either direction of
> the allocation: the payment-side run MUST pass such a document over and continue with the next
> document in `order`, and the document-side run MUST leave it untouched. Whether a document is
> payable MUST be decided from its stored status when the allocation runs.

> **Normative.** A conforming generator MUST run the allocation on the payment's creation and on
> every subsequent change to the payment record. Each run MUST allocate the payment's unallocated
> balance - its `pot` less every amount already allocated to it through the `junction` - rather than
> allocate the `pot` again: a run with a positive balance spreads it over the payer's open invoices
> in `order`, a run with a zero balance MUST leave the allocation untouched, and a run with a
> negative balance - the payment now covers less than it is allocated to - MUST release the excess
> so that the allocations sum to the payment again. The excess MUST be released from the most
> recently created allocations first, reducing rather than removing the last allocation it touches
> when only part of it is excess. Releases are ordinary junction writes, so the invoice `paid`
> roll-up follows them. Because every run recomputes, a re-delivered or replayed change MUST leave
> the allocation unchanged.

#### The document side — a step the author places

The payment-side run settles documents that are open when a payment is written. Money that arrived
earlier - an advance, the remainder of an overpayment - is on account when a later document becomes
payable, and no payment event will apply it. The document side does: for every settlement a
generator provides a step that draws the payer's money on account onto one document. The step is
named `<Name>OnInvoice`, `<Name>` being the settlement's `name` with its first letter in upper case,
and the author binds it as the `delegate:` of a [service task](processes.md#service-tasks) in a process of the
settled document, at the point where the document has become payable - typically right after
*issue*:

```yaml
processes:
  - name: InvoiceIssue
    trigger: { onCreate: SalesInvoice }
    steps:
      - { name: issue,    kind: serviceTask, args: { setRelationField: Status, value: 3 } }
      - { name: allocate, kind: serviceTask, args: { delegate: AutoAllocateOnInvoice } }
      - { name: done,     kind: end }
```

The step settles the document its process instance carries. It runs only where it is bound: a
settlement whose step no process binds allocates on payment writes and on a growing `total` only.
The step may run some time after the flow moved the document, so it tests the document as stored
when it runs: a document retired in between - voided, cancelled - keeps its balance. It does not
react to an event and so cannot tell an allocation a person removed from one never made: an
allocation deleted by hand before the step runs is drawn again.

> **Normative.** For every settlement a conforming generator MUST provide a step named
> `<Name>OnInvoice` that a service task can bind as its `delegate:`. The step MUST read the document from the store when it runs and MUST allocate nothing when the document
> does not exist, is not payable, or has no open amount. Otherwise it MUST take the payments that
> match the document, ordered by the `order` fields in sequence, ascending, and then by the
> payment's primary key ascending, omitting the key where the author already named it, and MUST
> allocate from each in turn the lesser of the document's remaining open amount and the payment's
> unallocated balance, as one new junction row, until the open amount is covered or no payment is
> left. A payment whose `pot` is unset, or whose unallocated balance is not positive, MUST
> contribute nothing. The step MUST NOT allocate more than the document's open amount nor more than
> a payment's unallocated balance, a repeated run MUST allocate only what is still open and still
> unallocated, and two document-side runs for the same document MUST NOT together allocate more
> than its open amount.

A document's `total` can grow after the document became payable, for example through a debit
note or a charge added to an issued document. The money its payer already has on account then
settles the amount that opened.

> **Normative.** A conforming generator MUST run the document-side allocation when the settled
> document's `total` increases while the document is in one of `payableStatuses`, by the same rules
> as when the document became payable: payments in `order`, matched on `match`, each contributing
> its unallocated balance, up to the document's open amount, the `total` less the amounts already
> allocated to it through the `junction`. A change of the document's `paid` amount alone MUST NOT
> trigger it, so an allocation removed by hand is not restored. A repeated run MUST leave the
> allocation unchanged, and two runs for the same document MUST NOT together allocate more than its
> open amount.

A document can be corrected after it was settled, for example re-filed under another customer. The
money of the payer it no longer belongs to is given back, and the money of the payer it now belongs
to settles it.

> **Normative.** A conforming generator MUST run the following when a change of the settled
> document changes the value of one of its `match` relations. It MUST release every allocation the
> document holds through the `junction` from a payment that no longer matches the document on every
> `match` relation, from the most recently created allocation first, as ordinary junction writes, so
> that the document's `paid` roll-up follows the release. It MUST then run the document-side
> allocation by the same rules as when the document became payable: payments in `order`, matched on
> `match` against the document as it now stands, each contributing its unallocated balance, up to
> the document's open amount, while the document is in one of `payableStatuses`. An allocation from a
> payment that still matches MUST be kept. A change that moves no `match` relation MUST NOT trigger
> it. A repeated run MUST leave the allocation unchanged.

`order` MAY be a list of the settled document's fields; a scalar is the one-element list. The order
it defines is total: the document's primary key, ascending, breaks the ties the authored fields leave.

> **Normative.** A conforming generator MUST order the open documents by the authored `order`
> fields in sequence, ascending, and then by the document's primary key ascending, omitting the key
> where the author already named it, so that two runs over the same rows on any store allocate
> identically. It MUST apply the same order in both directions of the allocation. An empty `order`
> and a name that is not a field of the settled document MUST be reported as authoring errors.

Allocation remains eventually consistent, not transactionally exact, under concurrency.
