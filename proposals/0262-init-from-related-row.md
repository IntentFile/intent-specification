# A start status read off a related record: init: { from, valueFrom }

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9305
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9675

## The problem

An order's start status depends on how it is paid. A web-shop order starts in a different status
per payment kind:

- card: `AWAITING_PAYMENT -> PAID`
- cash on delivery: `PLACED -> SHIPPED -> PAID`
- bank transfer: `AWAITING_TRANSFER -> PAID`

The payment kind is a seeded nomenclature, so the start status is data on that row, not a constant
of the order.

- `init:` names one fixed record (an id or a seeded name), or the holder of a `single` flag
  (`init: { flag: }`). Neither reads a value off a related record.
- With a [`lifecycle`](../versions/1.19.md#lifecycle--the-legal-status-graph), a record MUST be
  created in its `init:` status, so a create in any other start is refused.
- `dependsOn: { relation, valueFrom }` copies a value in the form only; it is not applied on a create
  that does not go through the form.

A document whose legal start varies per record cannot be expressed.

## The proposed shape

A third form of `init:` on a to-one relation names another to-one of the same entity, `from`, and a
to-one of that relation's target, `valueFrom`:

```yaml
entities:
  - name: ShopPaymentKind
    relations:
      - { name: StartStatus, kind: manyToOne, to: ShopOrderStatus }
  - name: ShopOrder
    relations:
      - { name: Kind,   kind: manyToOne, to: ShopPaymentKind, required: true }
      - { name: Status, kind: manyToOne, to: ShopOrderStatus, function: EntityStatus,
          init: { from: Kind, valueFrom: StartStatus } }
```

## Expected behaviour

- A create that leaves `Status` unset takes the `StartStatus` of the record `Kind` points at, read at
  the time of the create, within the same write and on every write path, not only in a form.
- A create that sets `Status` keeps the value it sent. With a `lifecycle`, the status the related
  record names is the record's legal start: a create in that status is accepted, a create in any
  other status is refused.
- No `Kind`, or a `Kind` whose `StartStatus` is empty, gives no value. The relation stays unset, and
  a `required` relation is refused as missing. With a `lifecycle`, such a record has no declared
  start, so any start is accepted, as for a relation without `init`.
- An update that leaves the relation out keeps the stored value, as for any `init`.
- The value is read when the record is created only. A later change of the related record's value,
  or of the record's `Kind`, does not move an existing record.

## Edge rules

- `from` MUST name a `manyToOne` or `oneToOne` relation of the same entity, whose target is in the
  same model.
- `valueFrom` MUST name a `manyToOne` or `oneToOne` relation of `from`'s target, pointing at the same
  target as the relation carrying `init`. The value is therefore always a record of that target - for
  a status relation, a status of the same nomenclature.
- A seed row of `from`'s target that sets `valueFrom` to a record not seeded in the target is an
  authoring error, when the target is seeded in the same model.
- `flag` and `from` exclude each other, and `from` needs `valueFrom`.
- A record the related row names at run time is held to the target by the reference itself.

## Prior art / workarounds

A workflow step that sets the status after the create (a second write the record can be read
between), or a hand-written create in application code. `dependsOn` reads the same path, but in the
form only.

## Specification text

**Anchor:** Entities & fields > relations > Relation attributes, after the `init: { flag: <field> }`
bullet and its normative block.

- **`init: { from: <relation>, valueFrom: <relation> }`** defaults a to-one relation to the value a
  related record holds: `from` is another to-one of the same entity, `valueFrom` a to-one of its
  target onto the same target as this relation. An order starts in the status its payment kind names:
  `- { name: Status, kind: manyToOne, to: ShopOrderStatus, function: EntityStatus, init: { from: Kind, valueFrom: StartStatus } }`.

> **Normative.**
> For a to-one relation declaring `init: { from: <a>, valueFrom: <b> }`, a conforming generator MUST,
> on a create that leaves the relation unset, set it to the `<b>` of the record `<a>` points at, read
> at the time of the create, within the same write, and MUST leave it unset when `<a>` is unset or the
> record holds no `<b>`. It MUST NOT emit a fixed default for the relation's storage. `<a>` MUST be a
> `manyToOne` or `oneToOne` relation of the same entity whose target is in the same model; `<b>` MUST
> be a `manyToOne` or `oneToOne` relation of `<a>`'s target pointing at the same target as the
> relation; a seed row of `<a>`'s target whose `<b>` is not a seeded record of that target, a mapping
> with `from` and no `valueFrom`, and a mapping with both `flag` and `from` are authoring errors. Where
> the relation is the status of a `lifecycle`, the record MUST be created in the status `<a>`'s record
> names, when it names one. A model declaring no `init: { from: }` MUST generate as before.

In the `lifecycle` normative block, the sentence "Where the status relation declares `init:`, a record
MUST also be *created* in that status" reads:

> Where the status relation declares `init:`, a record MUST also be *created* in that status - with
> `init: { from, valueFrom }`, in the status its related record names, when it names one: entering the
> lifecycle anywhere else skips the graph rather than travelling it.

## DSL index

| Construct | What it does |
| --- | --- |
| [`init: { from, valueFrom }`](#relation-attributes) | a to-one relation defaults to the value a related record holds - a start status per payment kind |
