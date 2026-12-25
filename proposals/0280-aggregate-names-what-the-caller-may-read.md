# An aggregate names a group only to a caller who may read the record it is named by

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9794
- **Implementation:** the pull request that closes the issue
- **Builds on:** [0249 - an aggregate among the tools](0249-tools-aggregate.md)

## The problem

An `aggregate` tool grouped by a to-one relation names each group by the label of the record it points
at. It is offered to every caller who may read the entity it counts. So a caller who may read the
invoices and not the customers learns the customers' names from "invoices by customer", although a
page or a tool over the customers would refuse them.

## The proposed shape

No new key.

```yaml
tools:
  - name: sales_analysis
    description: Counts invoices and sums their totals by customer.
    aggregate: Invoice
    dimensions: [customer]          # a group is named to a caller who may read the customers
    measures: ["sum(total)"]
```

## Expected behaviour

- A caller who may read the target of the relation is answered each group by the target's label.
- A caller who may not is answered the same groups, with the same numbers, each by the key of the
  record it points at.
- The tool is offered to both: the permission that governs it is still that of the entity it counts.

## Edge rules

- Two records that share a label are two groups, for either caller.
- The order of the groups and the bound on their number do not depend on whether they are named.
- Grouping by a relation whose target is labelled by a member the caller may not see (`visibleTo`) is
  refused, as before.
- The lifecycle status is a relation like any other: a caller who may not read the statuses gets
  their keys.

## Prior art / workarounds

Leaving the relation out of `dimensions`, or declaring it `tools: false`, which takes the grouping
away from everybody.

## Specification text

**Anchor:** Scoped surfaces & roles > *aggregate* (0249): the sentence that ends "and MUST name a group
by that record's label", which this extends.

> A to-one dimension MUST group by the record pointed at, so that two records with the same label are
> two groups, and MUST name a group by that record's label to a caller who may read the record, and by
> its key to any other caller. The groups and their numbers MUST be the same for both.

## DSL index

No new row.
