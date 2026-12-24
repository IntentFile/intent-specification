# settlements: the document side of an allocation, and what makes a document payable

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/7668
- **Implementation:** Eclipse Dirigible - already implemented; the document-side step's payable test
  is https://github.com/eclipse-dirigible/dirigible/pull/7671
- **Depends on:** [0021](0021-settlement-recompute-on-correction.md) (the payment-side run),
  [0071](0071-settlement-total-order.md) (`order`), [0167](0167-settle-on-total-growth.md) (a total
  that grows)

## The problem

The `settlements` section defines the allocation that runs when a payment is written, and then
requires "the document-side allocation" to run when a document's `total` grows "while the document is
in one of `payableStatuses`, by the same rules as when the document became payable". Neither half of
that sentence has a definition to point at:

1. No rule says what runs when a document becomes payable, or how it is started. A payment that
   arrives before the invoice it pays - an advance - is on account when the invoice is issued, and a
   reader of the specification cannot tell whether, when or how it is applied.
2. `status` and `payableStatuses` appear in one example and nowhere else. Whether the list holds
   names or identifiers, what an entry without them means, and whether the payment-side run also
   honours them is not stated.
3. The entry's other keys - `junction`, `invoice`, `payment`, `amount`, `total`, `paid`, `pot`,
   `match` - are shown in the same example and never described, and no rule says which mistakes in
   them are authoring errors.

## The proposed shape

No new key. The existing declaration, and the step the author places in the document's flow:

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
    order: date
    match: [Customer, Currency]
    status: Status
    payableStatuses: [3, 4, 6]

processes:
  - name: InvoiceIssue
    trigger: { onCreate: SalesInvoice }
    steps:
      - { name: issue,    kind: serviceTask, args: { setRelationField: Status, value: 3 } }
      - { name: allocate, kind: serviceTask, args: { delegate: AutoAllocateOnInvoice } }
      - { name: done,     kind: end }
```

## Expected behaviour

- Every settlement yields a generated step named after it - `AutoAllocateOnInvoice` for
  `autoAllocate`. It runs where the author binds it as the `delegate:` of a service task, normally
  right after the step that moves the document into a payable status. Nothing runs it otherwise: a
  settlement whose step is bound nowhere allocates on payment writes and on a growing total only.
- The step draws the payer's money on account onto the one document its process instance carries:
  the payments that agree with the document on every `match` relation, oldest first by `order` and
  then by the payment's primary key, each giving its unallocated balance, until the document's open
  amount is covered or the payments run out. Each contribution is one new junction row.
- The step reads the document's status when it runs, not when the flow moved it. A document that is
  no longer payable by then - voided between the status move and the step - is not settled.
- The payment-side run applies the same test: a document that is not payable is passed over and the
  payment goes to the next one.
- `payableStatuses` holds identifiers of status records, not their names. An entry with a `status`
  and no `payableStatuses` settles a document in any status, but not one with no status at all. An
  entry with no `status` settles every document.

## Edge rules

- `match`, `status` and `payableStatuses` are optional. `payableStatuses` without `status` has no
  effect.
- The payment may be an entity of another model; the junction's relation to it then carries that
  model. It is the one entity of the three that need not be declared in the model.
- `order` and `match` are named once and read on both sides, so the payment carries fields and
  relations of the same names.
- A document whose `total` is unset has nothing open. A payment whose `pot` is unset contributes
  nothing.
- The open amount counts the junction rows that the roll-up keeping `paid` counts: where that
  roll-up has a `where`, a junction row it excludes does not hold the document's capacity.
- The step does not react to an event, so it cannot tell an allocation a person removed from one
  that was never made: an allocation deleted by hand before the step runs is drawn again.
- Rejected at parse: an entry with no `name`, a repeated `name`, an undeclared `junction` or
  `invoice`, a missing `payment`, a junction with no to-one relation to the document or to the
  payment, an `amount` that is not a junction field, a `total` or `paid` that is not a field of the
  document, a `status` or a `match` name that is not a to-one relation of the document.

## Prior art / workarounds

The behaviour exists in the reference implementation and is described in its own guide; the
specification carries one example of the keys and a rule that refers to the undefined run.
Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/7671.

## Specification text

**Anchor:** Declarative glue > "### settlements — payment allocation", in two places. The
subsections *The entry's keys* and *A payable document — `status` and `payableStatuses`* follow the
section's example (the `settlements:` YAML block) and precede its first Normative block (the one on
the payment's creation and changes). The subsection *The document side — a step the author places*
follows that first Normative block and precedes the paragraph beginning "A document's `total` can
grow after the document became payable".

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

#### The document side — a step the author places

The payment-side run settles documents that are open when a payment is written. Money that arrived
earlier - an advance, the remainder of an overpayment - is on account when a later document becomes
payable, and no payment event will apply it. The document side does: for every settlement a
generator provides a step that draws the payer's money on account onto one document. The step is
named `<Name>OnInvoice`, `<Name>` being the settlement's `name` with its first letter in upper case,
and the author binds it as the `delegate:` of a [service task](#service-tasks) in a process of the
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

## DSL index

| Construct | What it does |
| --- | --- |
| [`settlements[].junction` / `invoice` / `payment` / `amount` / `total` / `paid` / `pot` / `match`](#the-entrys-keys) | the three entities of a settlement and their fields: the junction row's amount, the document's total and paid amount, the payment's pot, and the relations a document and a payment must agree on |
| [`settlements[].status` / `payableStatuses`](#a-payable-document--status-and-payablestatuses) | the document's status relation and the status identifiers in which it is payable - a document outside them is settled from neither side |
| [`<Name>OnInvoice`](#the-document-side--a-step-the-author-places) | the generated document-side step of a settlement, bound as a service task's `delegate:` where the document becomes payable: draws the payer's unallocated payments, oldest first, onto the document's open amount |
