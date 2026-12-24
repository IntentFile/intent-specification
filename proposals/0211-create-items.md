# createItems - a plain create copies the lines of the document it names

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9194
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9230

## The problem

A create-from (`generates:`) with a mirrored `items:` block copies the lines of a source document
into the document it creates - through its button on the **source**. The same document is usually
also created on its own: from its own New form, or by a client posting it, with the source picked in
a to-one relation. That create gets the header and no lines, and nothing in the format can say
otherwise: `duplicable` copies the entity's own lines, `expansions:` derives rows from a date span,
and a create-from is an action of the source.

A VAT protocol is the concrete case. *Create Protocol* on an approved purchase invoice copies the
invoice's lines. A protocol made from *Protocols > New* with the same invoice picked has none, and
the user types them again.

## The proposed shape

An entity-level key on the document that is created:

```yaml
- name: VatProtocol
  function: Document
  relations:
    - { name: PurchaseInvoice, kind: manyToOne, to: PurchaseInvoice }
  createItems:
    via: PurchaseInvoice          # the to-one of THIS entity that names the source document
    from: PurchaseInvoiceItem     # the source document's line entity
    to: VatProtocolItem           # this entity's own line entity
    map: { name: name, quantity: quantity, price: price }
    defaults: { note: copied }    # optional
```

`from`, `to`, `map` and `defaults` are those of a create-from's mirrored `items:` block. The source
document is not named: it is the target of `via`, in another model when that relation is
cross-model.

## Expected behaviour

- Creating the entity with `via` set creates one `to` row per `from` row of the document `via`
  names, its cells filled by `map` and `defaults` as a create-from's mirrored lines are, each
  pointing at the created record.
- The record and its copied lines are created as one unit: a line the `to` entity refuses means no
  record is created, and the refusal names the source line it was mapped from.
- A copied line is an ordinary line - it passes the `to` entity's own rules when it is created, it
  counts in the record's aggregates, and it is edited and deleted like a line typed by hand.
- The copy happens where the record is created, so it holds for every client of the create - the
  generated form and a client calling the endpoint alike.
- Creating the entity with `via` empty copies nothing. Updating a record copies nothing, whether or
  not it changes `via`.
- A record the application itself creates is not copied into: a create-from that creates the entity
  fills its lines from its own `items:`, and a Duplicate brings the lines of the record it copies.
  No record receives its lines twice.
- A line the caller adds after the create is one more line beside the copied ones.

## Edge rules

- `via` MUST name a `manyToOne` / `oneToOne` relation of the entity that is not its composition.
- `from` MUST hold a to-one named after the source document's entity and pointing at it; `to` MUST
  be a composition child of the entity, by a relation named after the entity. That relation is set
  by the copy and MUST NOT be a key of `map`.
- `map` is required and non-empty; each key is a field or to-one relation of `to`, each value a
  field or to-one relation of `from` (no `relation.field` path). Each `defaults` key is a field or
  to-one relation of `to`.
- With a cross-model `via`, `from` is an entity of that model.
- `where`, `refuse`, `backLink`, `fromReport`, `parameters` and `counter` are keys of a create-from's
  `items:` and are not keys of `createItems`.

## Prior art / workarounds

A hand-written create action in the module, which copies a second time whenever the create-from also
runs, or typing the lines again. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9230.

## Specification text

**Anchor:** a new subsection `#### createItems — a plain create copies the source's lines`, after
*What a copy does not carry over* (the `duplicable` object form) in the entity chapter.

A document that a [create-from](#generates--create-from) makes from a source document is usually
also created on its own, with the source picked in a to-one relation. `createItems` says which lines
that create copies:

```yaml
- name: VatProtocol
  function: Document
  relations:
    - { name: PurchaseInvoice, kind: manyToOne, to: PurchaseInvoice }
  createItems:
    via: PurchaseInvoice          # the to-one of this entity that names the source document
    from: PurchaseInvoiceItem     # the source document's line entity
    to: VatProtocolItem           # this entity's own line entity
    map: { name: name, quantity: quantity, price: price }
```

`from`, `to`, `map` and `defaults` have the meaning they have in a create-from's mirrored `items:`
block; the source document is the record `via` points at.

> **Normative.**
> When a record of an entity declaring `createItems` is created with its `via` relation set, a
> conforming generator MUST create, as one unit with the record, one `to` row for each `from` row
> of the record `via` names, filled by `map` and `defaults` and pointing at the created record; if
> a row is refused, the record MUST NOT be created, and the refusal MUST identify the source row.
> The copy MUST apply to every create a client makes of the entity, not only to the generated form,
> and each copied row MUST pass the rules a row created by hand passes. A create with `via` empty,
> an update of the record, a record created by a create-from, and a Duplicate MUST NOT copy.
> `via` that is not a non-composition to-one of the entity, a `from` that holds no to-one to the
> source document's entity, a `to` that is not a composition child of the entity, an empty `map`, a
> `map` or `defaults` key that `to` does not declare, a `map` value that `from` does not declare,
> and a `map` key naming the `to` row's reference to the record are authoring errors.

## DSL index

| Construct | What it does |
| --- | --- |
| [`createItems`](#createitems--a-plain-create-copies-the-sources-lines) | on an entity: creating a record with the `via` relation set copies the lines of the document it names, as one unit with the record |
