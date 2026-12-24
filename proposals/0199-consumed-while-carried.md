# A source stays processed only while its generated output exists - a deleted line or target frees it

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8977
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9120
- **Builds on:** [0179 - a create-from marks each source row it consumed](0179-generates-items-backlink.md), [0025 - a declared reopen](0025-declared-reopen-on-retire.md), [0180 - a declared reopen whose target another model owns](0180-reopen-cross-model-target.md)

## The problem

A create-from records that its source was processed in two ways, and a delete of what it produced
undoes neither.

**A consumed row and its line.** `items.backLink` marks each source row with the document it became
a line of, and a marked row is never selected again. The mark names the document, not the line.
Deleting the document applies the relation's `whenTargetDeleted` to the marks, but deleting one line
leaves its row marked: the expense is neither on the invoice nor billable by any later generation,
and nothing in the file can tell which row the deleted line carried.

**A source and its target.** `sourceStatus` moves the source on when the target is created, and the
from-status guard then refuses a second generation. `sourceStatusOnRetire` returns the source when
the target is retired. Deleting the target - a draft created by mistake - is accepted and leaves the
source at `sourceStatus` with no target behind it, so every later generation is refused. A source
whose status a lifecycle or a process owns cannot even be moved back by hand.

## The proposed shape

The line names the row it carries through the items `map`, which copies the row's key onto a line
property - as the header names its source through the `map`'s copy of the source's key:

```yaml
generates:
  - name: invoice-billable-expenses
    from: Project
    to: Invoice
    map: { Project: id }
    items:
      from: ExpenseClaimItem
      to: InvoiceItem
      where:
        - { field: billable, op: eq, value: true }
      backLink: BilledInvoice
      map: { name: description, amount: amount, ExpenseClaimItem: id }
```

`InvoiceItem` declares the property the row's key is copied onto:

```yaml
      - { name: ExpenseClaimItem, kind: manyToOne, to: ExpenseClaimItem }
```

A declared reopen needs no new key: deleting the target is a reason to return the source, as
retiring it is.

## Expected behaviour

- **A row stays consumed only while a line carries it.** Deleting a generated line applies the
  mark's own `whenTargetDeleted` to the one row the line carries: `nullify` clears the mark, so the
  next generation selects the row; `restrict` refuses the line's delete while the row is marked with
  the line's document. It happens in the same unit of work as the line's delete.
- **Deleting the document is unchanged.** A document deleted whole applies the rule to each of its
  lines and to its marks, with the same outcome as before.
- **A deleted target returns its source.** When a target of a rule that declares
  `sourceStatusOnRetire` is deleted, the source is returned to that status under the conditions of a
  retirement - it still stands at `sourceStatus`, and no other target of it still counts - in the
  same unit of work as the delete. A deleted draft is the document that never existed, which is
  where `sourceStatusOnRetire` says the source stood. A delete that is refused leaves the source
  unchanged.
- **The return is announced as a retirement's is.** On an event-driven rule the trigger re-fires
  and mints a new target, as after a void.

## Edge rules

- When the items `from` entity belongs to the create-from's own model, `backLink` without an items
  `map` entry copying that entity's key onto a line property is an authoring error. A file that
  declares such a `backLink` is now rejected.
- A line naming a row that is not marked with the line's own document leaves that row alone.
- A `cascade` or `keep` mark is left to the document's delete: a line's delete does not touch it.
- What a line's delete does to a row of a source owned by another model is left to a later
  proposal.
- Without `sourceStatusOnRetire`, deleting the target leaves the source where the completion hook
  put it, as retiring it does: the file declares no way back, and none is inferred.
- A target of another model is covered: the delete is the owner's, and the return is the source
  model's, as for a retirement.
- The mark remains an ordinary writable relation. Holding it against a person's edit is left to a
  later proposal.

## Prior art / workarounds

A person cleared the mark of the row, or set the source's status back, by hand - which a lifecycle
usually forbids, and which also lets a row still on an invoice be billed a second time.

## Specification text

**Anchor 1:** generates — create-from > Which source rows become lines > Consumed rows —
`items.backLink`, replacing the example, the paragraph after it and the normative block.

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

**Anchor 2:** Declarative glue > generates — create-from > Event-driven creation > A declared
reopen — `sourceStatusOnRetire`, in its first normative block, after the sentence ending "with a
target that still counts against it."

> A target generated by the rule that is deleted MUST be treated as retired: when the source still
> stands at the rule's `sourceStatus` and no other target of that source still satisfies the guard,
> the source MUST be moved to `sourceStatusOnRetire` and the move announced as for a retirement, in
> the same unit of work as the delete; a delete that is refused MUST leave the source unchanged.

and the informative paragraph that follows the second normative block of that section begins:

A deleted target returns the source as a retired one does: a draft deleted is the document that
never existed, and `sourceStatusOnRetire` names where the source stood before it. Without the key,
neither a retirement nor a delete moves the source.

## DSL index

No new construct. The rows read:

| Construct | What it does |
| --- | --- |
| [`generates[].items.backLink`](#consumed-rows--itemsbacklink) | a to-one of the items `from` entity to the target: each row that becomes a line is set to the created target in the same unit of work, a row already set never becomes a line again, and deleting the line that carries a row applies the relation's delete rule to it |
| [`generates.sourceStatusOnRetire`](#a-declared-reopen--sourcestatusonretire) | the completion hook's inverse: retiring or deleting the generated target - of this model or of another - returns the source - on an event-driven rule, whose trigger re-fires, or on a button rule with a `sourceStatus` hook |
