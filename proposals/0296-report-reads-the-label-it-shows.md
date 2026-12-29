# A report reads the label of a to-one relation it shows

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9870
- **Implementation:** pending
- **Builds on:** [0004 - role-scoped field visibility](0004-role-scoped-field-visibility.md), [0286 - a report reads what its anti-join compares](https://github.com/IntentFile/intent-specification/pull/393)

## The problem

A report over a field restricted with `visibleTo` is a warning: the report carries no field-level
scoping, so it serves the value to everyone who may open it. A to-one relation named alone among a
report's dimensions shows the related record by its label. When that label is a restricted field,
the report serves it all the same, and the author is not told. An export that takes the column from
the report writes the value for a caller it is withheld from.

## The proposed shape

No new syntax.

```yaml
permissions:
  - { role: Auditor }
entities:
  - name: Customer
    fields:
      - { name: id,   type: integer, primaryKey: true, generated: true }
      - { name: name, type: string, visibleTo: [Auditor] }
  - name: SalesOrder
    fields:
      - { name: id,    type: integer, primaryKey: true, generated: true }
      - { name: total, type: decimal }
    relations:
      - { name: customer, kind: manyToOne, to: Customer }
reports:
  - name: SalesByCustomer
    source: SalesOrder
    dimensions: [customer]
    measures: ["sum(total)"]
```

## Expected behaviour

The author is told that `SalesByCustomer` reads `Customer.name`, which `Customer` restricts to
`Auditor`, as for `dimensions: [customer.name]`. An export field taken from the report's `customer`
column is written empty for a caller who may not read `Customer.name`, as one taken from a column over
any restricted field is.

## Edge rules

- The relations a report shows by label are those named alone among its dimensions, columns or
  correspondence, and the to-one relation a `relation.relation` dimension ends in.
- The label read is the one the report shows for the relation.
- Only the label is read: another restricted field of the target is not.
- A to-one relation compared by its key - in a `filter`, a parameter or an anti-join - reads no label.
- A relation to an entity of another model is not looked into: that model states its own restrictions.

## Alternatives

Leaving it to the author. The report warning exists because a restricted figure re-served by a report
is easy to miss, and a label shown under the relation's name is the easiest to miss of all.

## Prior art / workarounds

Name the label field in the dimension, `customer.name`, which is warned about today.

## Specification text

**Anchor:** Entities & fields > Role-scoped field visibility - `visibleTo` > the edge rules, after
"...scopes the report's own roles accordingly."

A to-one relation a report shows - named alone among its dimensions, columns or correspondence, or
ending a `relation.relation` dimension - is shown by the label of its target, so the report reads that
label; one compared by its key does not.

> **Normative.**
> A report that shows a to-one relation by its target's label reads that label. A conforming
> generator MUST treat a restricted label so read as it treats any restricted field the report reads:
> the author MUST be told, and an export value taken from that column MUST be withheld from a caller
> who may not read the label.
